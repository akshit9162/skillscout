import json
import subprocess

import pytest

from skillscout.bench import compare, parse_rubric, parse_set, render, score, variant


def row(runs, ok, **evals):
    return {"runs": runs, "ok_rate": ok, "median_tokens": 1000, "median_seconds": 60,
            "evals": {k: {"n": n, "pass_rate": r} for k, (n, r) in evals.items()}}


def test_parse_set_reads_json_values_and_falls_back_to_text():
    assert parse_set("steward.json:tidyPass=false") == ("steward.json", "tidyPass", False)
    assert parse_set("steward.json:model=sonnet") == ("steward.json", "model", "sonnet")
    with pytest.raises(SystemExit):
        parse_set("steward.json:tidyPass")


def test_compare_calls_small_gaps_a_tie_and_real_gaps_a_win():
    a = row(10, 0.9, tests_pass=(10, 0.5), guard_ok=(10, 0.9))
    b = row(10, 0.8, tests_pass=(10, 0.8), guard_ok=(10, 0.9))
    r = compare(a, b)
    assert r["metrics"]["ok_rate"][2] == "tie"          # 9 vs 8 runs: noise
    assert r["metrics"]["tests_pass"][2] == "b"         # 5 vs 8 runs: real
    assert r["metrics"]["guard_ok"][2] == "tie"
    assert r["verdict"] == "b"


def test_rubric_ranks_variants_and_charges_for_cost():
    base = row(10, 0.9, tests_pass=(10, 0.5))
    cheap = {**row(10, 0.9, tests_pass=(10, 0.6)), "median_tokens": 500}
    pricey = {**row(10, 0.9, tests_pass=(10, 0.7)), "median_tokens": 3000}
    rub = parse_rubric("tests_pass=3,median_tokens=-1")
    assert rub == {"tests_pass": 3.0, "median_tokens": -1.0}
    s_base, s_cheap, s_pricey = (score(x, base, rub) for x in (base, cheap, pricey))
    assert s_cheap > s_base and s_cheap > s_pricey      # pricey is 3x the tokens for +0.1
    assert score(base, base, {}) == 0.7                  # equal weights: (0.9 + 0.5) / 2
    with pytest.raises(SystemExit):
        parse_rubric("tests_pass=lots")


def test_render_ranks_and_names_the_best():
    r = {"runs": 10, "rubric": "equal weights", "baseline": "v0", "ranked": [
        {"version": "v2", "change": ["s.json:model=opus"], "score": 0.9, **compare(row(10, 0.5), row(10, 0.9))},
        {"version": "v0", "change": [], "score": 0.5},
    ]}
    out = render(r)
    assert out.splitlines()[2].startswith("1. v2  score 0.9  (s.json:model=opus)")
    assert "ok_rate" in out and "better" in out
    assert out.endswith("Best: s.json:model=opus")


def test_compare_with_nothing_apart_says_so():
    r = compare(row(10, 0.9, x=(10, 1.0)), row(10, 0.9, x=(10, 1.0)))
    assert r["verdict"].startswith("tie")


def test_variant_copies_tracked_files_and_refuses_unknown_settings(tmp_path):
    src, dest = tmp_path / "src", tmp_path / "dest"
    src.mkdir()
    (src / "steward.json").write_text(json.dumps({"tidyPass": True}))
    (src / "untracked.txt").write_text("x")
    subprocess.run(["git", "init", "-q"], cwd=src, check=True)
    subprocess.run(["git", "add", "steward.json"], cwd=src, check=True)
    dest.mkdir()
    variant(src, [("steward.json", "tidyPass", False)], dest)
    assert json.loads((dest / "steward.json").read_text()) == {"tidyPass": False}
    assert not (dest / "untracked.txt").exists()
    with pytest.raises(SystemExit):
        variant(src, [("steward.json", "nope", 1)], tmp_path / "d2")
