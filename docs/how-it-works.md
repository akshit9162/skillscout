# How it works

The crawl is the same for everyone, so it runs once a week in this repo's [index workflow](.github/workflows/index.yml) and is published as `index.json.gz`. `skillscout discover` downloads that one file (seconds, no GitHub token, your keywords never leave your machine) and scores it locally. `show` and `approve` fetch the skill and scan it again on your machine, so nothing is installed on the index's word. `discover --local` runs the whole crawl yourself instead.

Each published index carries a signed [build attestation](https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations): proof that this repo's index workflow built that exact file. Check one with `gh attestation verify ~/.skillscout/index.json.gz --repo akshit9162/skillscout`, or set `verify = true` under `[index]` and `discover` checks every download and refuses one that fails.

| Step | What happens |
|---|---|
| **Discover** (weekly job, or `--local`) | Runs your GitHub searches (topics like `claude-skills`, `agent-skills`) plus your trusted repos, then follows every repo linked from curated lists (your `lists`, plus any `awesome-*` repo it finds). Drops archived, stale (no push in a year), unpopular and huge repos. |
| **Clone** | Sparse, shallow clones: only folders that contain a `SKILL.md`, minus media and archives, 16 repos at a time. Repos with no push since the last run aren't fetched again. Repo code is never run. |
| **Scan** | Static checks on every file in the skill, reported with file and line ([in the README](../README.md#what-gets-flagged)). A skill whose folder (git tree hash) and the scanner's rules are both unchanged keeps its last result instead of being read again. |
| **Audit** (weekly job) | Asks [skills.sh](https://skills.sh) for its Gen, Socket and Snyk audits of each skill and stores them in the index. Your machine never calls skills.sh ([below](#second-opinion-from-skillssh)). |
| **Score** (your machine) | 65% relevance to your keywords (phrases match in order, singular or plural, not where the skill says it does *not* do something, and not on puffery like "best" or "powerful"; descriptions longer than the index average are scaled down, as in BM25), 20% momentum (stars gained per week, measured on your machine between runs, or averaged since the repo was created, so a new repo that is taking off can match an old one with thousands of stars), 15% freshness, plus a bonus for trusted repos. A repo that first appears this week gets a small boost. Skills like ones you installed move up a little; skills like ones you rejected move down more. The report spreads its top picks so near-copies of one idea don't fill it (`diversity` under `[scoring]`). |
| **Conflicts** | Compared against your `~/.claude/skills` and plugin skills: same name, or a description close enough that both would fire on the same prompt. |
| **Report** | What's new since your last run, recommended skills, and relevant ones that are blocked and why. |
| **Approve** | You pick one. It's fetched and scanned again on your machine (that scan decides), then copied (symlinks dropped) and pinned in `~/.skillscout/skills.lock.json` with its commit and a content hash. |
| **Update** | `skillscout updates` diffs each pinned skill against upstream and applies nothing. Taking an update re-runs the scan, builds the new copy beside the old one and swaps them; if any step fails, the old copy and its pin stay. `skillscout rollback <id>` puts back the version an update replaced. |

## Measuring the ranking

Ranking changes are measured against a hand-graded pool of 71 real skills (`tests/eval/pool.json`, `python -m skillscout.evaluate`). The grades are one judge's, so corrections are welcome.

## Second opinion from skills.sh

[skills.sh](https://skills.sh) runs three outside audits (Gen, Socket and Snyk) and shows them before
`npx skills add`. skillscout's weekly job fetches the same audits and puts them in the signed index, so the
report and `show` list them next to skillscout's own flags, and your machine makes no extra calls.

A skill that two or more auditors rate high or critical is blocked like a high-risk flag (`--accept-risk`
to override). One auditor alone is shown as a note: they disagree often. On the 8 Nov 2026 index, skills.sh
had audits for 21,509 of 32,895 skills; 399 had two or more severe ratings, and only 108 of those were also
high under skillscout's rules. The two catch different things, which is the point of having both.

## Network and rate limits

With the index, `discover` makes no GitHub API calls at all. If your network resets GitHub release downloads, it fetches the same signed file from a mirror (raw.githubusercontent.com, then jsDelivr). For `--local` and `index`, set `GITHUB_TOKEN`, or just be logged in with the GitHub CLI (`gh auth login`), for higher API rate limits (5,000 requests an hour instead of 60). Following lists costs one lookup per linked repo: up to 1,500 a run with a token, 40 without; links not yet checked go first, so later runs reach the rest. A token is optional: without it, a rate limit means waiting rather than failing. A weekly run with few upstream changes takes about 25 seconds; the first run takes a few minutes. Scheduled jobs don't see your shell's environment, so add the token to the job if you want it there.
