# AGENTS.md

## Commands

```sh
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/python -m pytest -q          # the full suite, as CI runs it
.venv/bin/python -m skillscout.evaluate   # ranking on the 71-skill graded pool; report nDCG@10 before and after a scoring change
```

## Rules

- No runtime dependencies. Standard library only (`pyproject.toml` has none, keep it that way).
- Nothing installs without `approve`, and high-risk flags need `--accept-risk`. The bundled skill must never pass it on its own.
- `approve` re-scans on the user's machine; that scan decides, never the index.
- Never follow or copy symlinks. Every path goes through the root check in `install.py` (`../`, absolute paths and symlinked folders are refused).
- A skill's install name comes from the `SKILL.md` fetched locally; unsafe names fall back to the folder name (`skill.safe_name`).
- Updates build the new copy beside the old one and swap; a failure keeps the old copy and its pin.
- `persona build` rewrites only an agent's `skills:` list.
- A scanner rule change needs a test with a real-world example, and the scoring formula change needs an `evaluate` run.
