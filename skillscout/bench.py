"""A/B an agent setup on its own past work, using Tidegate's replays.

`skillscout bench DIR --agent fix --set steward.json:tidyPass=false` copies the project, changes one
setting, deploys it and an unchanged copy as versions that do not go live, and reruns the agent's last N real inputs
and on an unchanged copy. Then it compares the two on what Tidegate already measures (ok rate,
each eval's pass rate, tokens, time) and says which did better, or that N is too small to tell.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

API = "http://localhost:8787"


def parse_set(spec: str) -> tuple[str, str, object]:
    """'steward.json:tidyPass=false' -> ('steward.json', 'tidyPass', False). Values are JSON when they parse."""
    file, _, rest = spec.partition(":")
    key, eq, raw = rest.partition("=")
    if not file or not key or not eq:
        raise SystemExit(f"--set wants FILE:KEY=VALUE, got {spec!r}")
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        value = raw
    return file, key, value


def variant(src: Path, sets: list[tuple[str, str, object]], dest: Path) -> None:
    """Copy the project's tracked files into dest and apply the settings."""
    files = subprocess.run(["git", "ls-files"], cwd=src, capture_output=True, text=True, check=True).stdout.split()
    for f in files:
        (dest / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / f, dest / f)
    for file, key, value in sets:
        path = dest / file
        data = json.loads(path.read_text())
        if key not in data:
            raise SystemExit(f"{file} has no {key!r}; refusing to invent a setting")
        data[key] = value
        path.write_text(json.dumps(data, indent=2) + "\n")


def compare(a: dict, b: dict, *, min_gap: int = 2) -> dict:
    """Compare two scorecard rows run on the same inputs. A rate differs only when it is at least
    `min_gap` runs apart; fewer is noise at the sizes we replay. Returns {metric: (a, b, winner)}, winner
    in 'a', 'b', 'tie'; plus an overall verdict."""
    out: dict[str, tuple] = {}

    def rate(name, ra, na, rb, nb, higher_better=True):
        if ra is None or rb is None or not na or not nb:
            return
        gap = abs(ra * na - rb * nb) if na == nb else abs(ra - rb) * min(na, nb)
        win = "tie" if gap < min_gap or ra == rb else (("a" if ra > rb else "b") if higher_better else ("a" if ra < rb else "b"))
        out[name] = (round(ra, 3), round(rb, 3), win)

    rate("ok_rate", a.get("ok_rate"), a.get("runs"), b.get("ok_rate"), b.get("runs"))
    for name in sorted(set(a.get("evals", {})) & set(b.get("evals", {}))):
        ea, eb = a["evals"][name], b["evals"][name]
        rate(name, ea.get("pass_rate"), ea.get("n"), eb.get("pass_rate"), eb.get("n"))
    for name in ("median_tokens", "median_seconds"):  # cost: lower is better, call it only past 20%
        va, vb = a.get(name), b.get(name)
        if va and vb:
            out[name] = (va, vb, "tie" if abs(va - vb) / max(va, vb) < 0.2 else ("a" if va < vb else "b"))
    wins = [w for (_, _, w) in out.values()]
    a_w, b_w = wins.count("a"), wins.count("b")
    verdict = "tie: no difference bigger than noise" if a_w == b_w == 0 else ("a" if a_w > b_w else "b" if b_w > a_w else "mixed")
    return {"metrics": out, "verdict": verdict}


def _token(project: str, api: str) -> str:
    creds = json.loads((Path.home() / ".tidegate" / "credentials.json").read_text())
    return creds[api][project]


def _scorecard(project: str, agent: str, api: str) -> dict:
    req = urllib.request.Request(f"{api}/api/projects/{project}/scorecard?agent={agent}", headers={"authorization": f"Bearer {_token(project, api)}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def _tidegate(args: list[str], cwd: Path) -> str:
    cli = shutil.which("tidegate") or str(Path.home() / "projects" / "agent-host" / "cli" / "tidegate.mjs")
    cmd = [cli, *args] if cli.endswith("tidegate") else ["node", cli, *args]
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"tidegate {' '.join(args)} failed:\n{(r.stdout + r.stderr)[-800:]}")
    return r.stdout


def _deploy(src: Path, project: str, agent: str, sets: list, last: int) -> str:
    """Deploy src (with sets applied) as a version that does not go live, replaying `last` inputs on it."""
    with tempfile.TemporaryDirectory(prefix="bench-") as tmp:
        variant(src, sets, Path(tmp))
        out = _tidegate(["deploy", tmp, "--name", project, "--no-promote", "--replay", f"{agent}:{last}"], Path(tmp))
    m = re.search(r"This version: https?://[\w-]+--(\w+)\.", out) or re.search(r"Replaying \w+'s last \d+ inputs on (\w+)", out)
    if not m:
        raise SystemExit(f"could not read the new version from:\n{out[-800:]}")
    return m.group(1)


def parse_rubric(spec: str | None) -> dict[str, float]:
    """'tests_pass=3,guard_ok=2,median_tokens=-1' -> weights. Rates count as given (0..1); cost metrics
    (median_tokens, median_seconds) count relative to the baseline, so -1 means 'twice the cost costs 1'."""
    if not spec:
        return {}
    out = {}
    for part in spec.split(","):
        k, _, v = part.partition("=")
        try:
            out[k.strip()] = float(v)
        except ValueError:
            raise SystemExit(f"--rubric wants NAME=WEIGHT,..., got {part!r}")
    return out


def score(row: dict, base: dict, rubric: dict[str, float]) -> float | None:
    """A version's rubric score. With no rubric: ok rate plus every eval's pass rate, equally. Pure."""
    def value(name):
        if name in ("median_tokens", "median_seconds"):
            return row[name] / base[name] - 1 if row.get(name) and base.get(name) else None
        if name == "ok_rate":
            return row.get("ok_rate")
        return (row.get("evals", {}).get(name) or {}).get("pass_rate")
    weights = rubric or {"ok_rate": 1, **{k: 1 for k in row.get("evals", {})}}
    parts = [(w, value(k)) for k, w in weights.items()]
    parts = [(w, v) for w, v in parts if v is not None]
    return round(sum(w * v for w, v in parts) / sum(abs(w) for w, _ in parts), 3) if parts else None


def run(src: Path, project: str, agent: str, variants: list[list[str]], last: int = 10, rubric: str | None = None, api: str = API, wait_min: int = 120) -> dict:
    """Deploy an unchanged copy and one copy per variant (each a list of FILE:KEY=VALUE), replay the same
    inputs on all, then compare each variant with the unchanged copy and rank all by the rubric. Every
    side comes from the same folder, so the settings are the only difference (live may be older code)."""
    weights = parse_rubric(rubric)
    base_ver = _deploy(src, project, agent, [], last)
    vers = [_deploy(src, project, agent, [parse_set(s) for s in v], last) for v in variants]
    deadline = time.time() + wait_min * 60
    while True:  # replays run in Tidegate's queue; wait for every side to finish
        rows = {(r["version"], r["kind"]): r for r in _scorecard(project, agent, api)["scorecard"]}
        got = [rows.get((v, "replay")) for v in [base_ver, *vers]]
        if all(g and g["runs"] >= last for g in got):
            break
        if time.time() > deadline:
            raise SystemExit(f"replays not finished after {wait_min} min ({[g and g['runs'] for g in got]} of {last})")
        time.sleep(30)
    base, rest = got[0], got[1:]
    sides = [{"version": base_ver, "change": [], "score": score(base, base, weights)}]
    for v, change, row in zip(vers, variants, rest):
        sides.append({"version": v, "change": change, "score": score(row, base, weights), **compare(base, row)})
    ranked = sorted(sides, key=lambda x: -(x["score"] if x["score"] is not None else -9))
    return {"runs": last, "rubric": weights or "equal weights", "baseline": base_ver, "ranked": ranked}


def render(r: dict) -> str:
    lines = [f"{r['runs']} replayed inputs on each side; rubric: {r['rubric']}", ""]
    for i, x in enumerate(r["ranked"], 1):
        what = ", ".join(x["change"]) or "unchanged"
        lines.append(f"{i}. {x['version']}  score {x['score']}  ({what})")
        for name, (va, vb, w) in x.get("metrics", {}).items():
            if w != "tie":
                lines.append(f"     {name:<16} unchanged {va!s:<8} this {vb!s:<8} {'better' if w == 'b' else 'worse'}")
        if x["change"]:
            lines.append(f"     vs unchanged: {'better' if x['verdict'] == 'b' else 'worse' if x['verdict'] == 'a' else x['verdict']}")
    best = r["ranked"][0]
    lines += ["", f"Best: {', '.join(best['change']) or 'the unchanged setup'}" + (" (but no metric moved more than noise)" if best["change"] and best.get("verdict", "").startswith("tie") else "")]
    return "\n".join(lines)
