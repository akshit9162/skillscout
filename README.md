<p align="center">
  <img src="https://akshit9162.github.io/skillscout/assets/header.svg" width="760" alt="skillscout: keep your agent's skills current, for every kind of work you do" />
</p>

<p align="center">
  <a href="https://akshit9162.github.io/skillscout">Website</a> &ensp;·&ensp;
  <a href="https://akshit9162.github.io/skillscout/report.html">Report: what's inside 6,726 skills</a> &ensp;·&ensp;
  <a href="#install">Install</a> &ensp;·&ensp;
  <a href="#personas">Personas</a> &ensp;·&ensp;
  <a href="#a-week-with-skillscout">A week with it</a> &ensp;·&ensp;
  <a href="#results">Results</a> &ensp;·&ensp;
  <a href="#how-it-works">How it works</a> &ensp;·&ensp;
  <a href="#what-gets-flagged">What gets flagged</a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT licence" /></a>
  <a href="https://github.com/akshit9162/skillscout/actions/workflows/ci.yml"><img src="https://github.com/akshit9162/skillscout/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-blue.svg" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/dependencies-0-brightgreen.svg" alt="No dependencies" />
</p>

<p align="center">
  <img src="https://akshit9162.github.io/skillscout/assets/demo.svg" width="760" alt="Terminal demo: init drafts keywords from one line; persona add creates a brand persona; discover scores 32,895 skills with a section for the brand persona; persona build writes its agent; claude --agent brand starts it" />
</p>

```bash
claude plugin marketplace add akshit9162/skillscout && claude plugin install skillscout@skillscout
# or the CLI on its own
pipx install skillscout-cli
```

**skillscout keeps your agent's skills current, for each kind of work you do.** Every week it scores a
shared index of every public skill it can find against what you work on, tells you what is new and worth
having, and shows what changed in the skills you already use.

## The problem

- **AI tooling moves weekly.** New skills and plugins land on GitHub every day; the ones you installed change upstream.
- **Nobody can watch hundreds of repos.** 32,895 skills from 1,211 repos at the last index build.
- **You do more than one kind of work.** Coding on Monday, a landing page on Tuesday, investor emails on Friday.
- **A skill runs with your permissions.** 198 of 6,726 hand-checked skills had at least one high-risk flag.

## What it does

<table>
<tr>
<td width="33%" valign="top">

### Finds
- Scores a **weekly signed index** on your machine; your keywords never leave it
- **What's new** since your last run, ranked by relevance, momentum and freshness
- **Diffs** of upstream changes to skills you use

</td>
<td width="33%" valign="top">

### Organises
- **Personas**: one per kind of work, in your words
- Each gets its **own search and Claude Code agent**
- **`persona use`** lists only that work's skills

</td>
<td width="33%" valign="top">

### Keeps you safe
- **Scans every file**; high-risk flags block install
- **Nothing installs** without `approve`
- **Pinned** to a commit and content hash; updates re-scanned
- **skills.sh audits** shown beside its own flags

</td>
</tr>
</table>

It's a zero-dependency Python CLI, and it also ships as a skill, so your agent can run the whole loop for
you and still ask before every install. Why it exists, at length: **[docs/why.md](docs/why.md)**.

## Personas

A persona is one side of your work, in your words. skillscout doesn't ship any: yours might be "builder",
"brand" and "outreach", someone else's "trading" and "thesis".

```text
You     "set up personas for me"           (in Claude Code, with the plugin)
Agent   reads your recent sessions on this machine, with your OK (skillscout history)
        → proposes: builder · brand · outreach, each with the sessions it came from
You     keep brand and builder, rename outreach to launches
Agent   skillscout persona add brand --about "D2C marketing: ad copy, landing pages, Instagram reels"
        → keywords drafted from terms skills actually use: instagram reels, ad copy, landing pages...
        skillscout discover                → a "For your brand work" section in the report
        skillscout persona build brand     → ~/.claude/agents/brand.md, skills: copy, landing-page-design, script...
You     claude --agent brand
```

### Switch persona, and the rest stays out of the way

Every installed skill's description loads into every Claude Code session, so a big collection crowds out
the work. Switch to the persona you're in and Claude Code lists only its skills:

```sh
skillscout persona use brand            # or say "switch to brand" to the agent
#  active: brand
#    hid 31: fastapi, postgres-patterns, seo-audit, ...
#    plugins on 1: marketing@knowledge-work-plugins
#    plugins off 2: sales@knowledge-work-plugins, android-skills@android-skills
skillscout persona use brand builder    # several at once
skillscout persona start brand          # switch, then start Claude Code (with brand's agent if built)
skillscout persona use --core           # no persona: only [switch] core and unclaimed skills
skillscout persona use --clear          # everything back as it was
```

How switching, claiming and agent builds work, and what history reads: **[docs/personas.md](docs/personas.md)**.

The CLI works without the agent too:

```sh
skillscout persona add brand --about "D2C marketing: ad copy, landing pages, Instagram reels"
skillscout persona list            # keywords, best installed skills, what's worth installing
skillscout persona build --all     # write or update ~/.claude/agents/<name>.md
```

**Your history stays on your machine.** `skillscout history` reads `~/.claude/projects` only when you run it and sends nothing anywhere.

## A week with skillscout

Example session (counts vary week to week):

```text
Monday 10:00   skillscout discover --notify     (weekly, via schedule)
               → "23 recommended for you (4 new this run), 11 relevant but flagged high-risk"
               → plus a section per persona: "For your brand work", "For your builder work"
You            skillscout show github/awesome-copilot:eval-driven-dev
               → flags with file:line, the full SKILL.md, overlaps with what you have
You            skillscout approve eval-driven-dev   → copied, pinned to its commit
Later          skillscout updates               → upstream changed it; here's the diff
You            skillscout approve eval-driven-dev --update   → re-scanned, then replaced
```

## Install

### As a Claude Code plugin (the agent drives it)

```sh
claude plugin marketplace add akshit9162/skillscout
claude plugin install skillscout@skillscout
```

Then ask: *"find me skills for my Python and React work"*, or *"set up personas for me"*. The agent installs the CLI, runs the search,
summarises the report and shows you each skill's flags before asking to install it.

### As a CLI

```sh
pipx install skillscout-cli     # or: uv tool install skillscout-cli
skillscout init --about "backend in Python, code review, RL evals, Postgres"
```

`init` writes `~/.skillscout/profile.toml` and drafts `[keywords]` from your line, using only terms that skills
actually use. Check them, then:

```sh
skillscout discover          # score this week's index; writes ~/.skillscout/reports/<date>.md
skillscout list              # ranked; REC = recommended
skillscout show <id>         # every flag plus the full SKILL.md, before you decide
skillscout approve <id>      # copy into ~/.claude/skills and pin the commit
skillscout reject <id>       # never recommend it; rank look-alikes lower (--undo takes it back)
```

`<id>` is `owner/repo:skill-name`. The bare skill name works when it's unique. If one repo has two skills with the same name, the second is `owner/repo:path/to/skill`.

## How it works

- The crawl runs **once a week** in this repo's [index workflow](.github/workflows/index.yml) and is published as a signed `index.json.gz`.
- `discover` downloads that one file and **scores it locally**: no token, no API calls.
- `show` and `approve` fetch the skill and **scan it again on your machine**, so nothing installs on the index's word.
- `discover --local` runs the whole crawl yourself.

Every step, the scoring formula, attestation checks, skills.sh audits and rate limits:
**[docs/how-it-works.md](docs/how-it-works.md)**.

## Results

```text
$ python -m skillscout.evaluate
nDCG@10 73.9  precision@10 80
  2  0.933  huggingface/skills:trl-training
  2  0.843  github/awesome-copilot:eval-driven-dev
  2  0.833  foryourhealth111-pixel/Vibe-Skills:pufferlib
  2  0.827  a5c-ai/babysitter:eval-harness
  1  0.804  alirezarezvani/claude-skills:senior-prompt-engineer
  0  0.804  elie222/inbox-zero:test-feature
```

| | |
|---|---|
| Index | 32,895 skills from 1,211 repos at the last build |
| Ranking | nDCG@10 73.9, precision@10 80 on a hand-graded pool of 71 real skills (`tests/eval/pool.json`) |
| Scanner, hand-checked | 6,726 skills in 95 repos on 27 Oct 2026: 198 with a high-risk flag, mostly `sudo` and `curl \| sh` ([report](https://akshit9162.github.io/skillscout/report.html)) |
| Against skills.sh | 8 Nov 2026 index: audits for 21,509 skills; 399 had two or more severe ratings, 108 of those also high under skillscout's rules |

Where this is thin:
- **One judge.** The 71 grades are mine; corrections are welcome.
- **The scanner catches known patterns.** It can't prove a skill is safe, so read `show` before you approve.
- **Relevance is keyword matching,** not semantic search. Tune the weights.
- **The scanner is rules, deliberately.** A skill is text written to steer a model, so a model judging it can be steered by it.
- **Every installed skill's description loads into every session.** `persona use` keeps only the active personas' skills listed; without it, keep the total to a few dozen.
- **A persona's `skills:` load in full when its agent starts.** `max_skills` (default 5) keeps that small.
- **The scanner and skills.sh disagree often.** One outside auditor alone is a note, not a block.

### Tested on

| | |
|---|---|
| CI | Ubuntu, macOS and Windows × Python 3.11 and 3.13 |
| Local | macOS 26.5, Python 3.14, Claude Code 2.1 |
| Dependencies | none (standard library only) |

## What gets flagged

| Level | Patterns |
|---|---|
| **High**, blocks install | Download piped into a shell · `sudo` · broad `rm -rf` · reading SSH keys or the keychain · decode-and-execute · uploading local files · hidden or direction-changing Unicode · "ignore previous instructions" · "don't tell the user" |
| **Medium** | Reading `.env` or API keys · force pushes · editing shell profiles or Claude settings · skipping permission prompts · hooks · scripts that make network calls · symlinks · binaries |
| **Low** | Other bundled scripts · no licence |

High-risk skills need `--accept-risk`, which the bundled skill tells the agent never to pass on its own.

## Safety rails

- Nothing installs without an explicit `approve`.
- `approve` never overwrites a folder skillscout didn't install, and never follows symlinks.
- A skill can't name its way out of the skills folder: a `name:` like `../../x` falls back to the folder's own name, and a path that leads outside its repo is refused. The install name comes from the `SKILL.md` fetched on your machine, not from the index.
- Every install is pinned to a commit and a content hash.
- Updates are a diff first, and re-scanned before they replace anything. The test suite includes an upstream
  update that slips in `sudo rm -rf /`, and checks that re-approval refuses it.

## Every command

| Command | Does |
|---|---|
| `skillscout discover [--local [--full]] [--notify]` | Score the weekly index against your profile and write the report. `--local` crawls and scans GitHub on your machine instead; `--full` then ignores the caches; `--notify` sends a desktop notification (macOS, or Linux with `notify-send`) |
| `skillscout index [--out FILE] [--full]` | Crawl and scan the ecosystem and write the shared index (what the weekly job runs); `--full` ignores the caches |
| `skillscout list [--all] [-n N]` | Ranked candidates; copies of one skill in forks show once |
| `skillscout show <id>` | Flags, skills.sh audits, conflicts and the full SKILL.md |
| `skillscout approve <id> [--update] [--commit SHA] [--accept-risk] [--to DIR]` | Install and pin. `--update` installs exactly the commit `updates` showed you (or `--commit`), and refuses if upstream moved since. `--to`, or `dir` under `[install]` in your profile, installs into another agent's skills folder |
| `skillscout reject <id> [--undo]` | Never recommend this skill again, and push skills like it down the next ranking. Kept in `~/.skillscout/rejected.json` |
| `skillscout installed` · `skillscout remove <id> [--force]` · `skillscout rollback <id>` | Pinned skills · uninstall (`--force` if you edited it) · undo the last update |
| `skillscout updates` | Diff pinned skills against upstream; symlinks are named, never read |
| `skillscout collisions [--top N]` | Skills you already have that fight each other: one name in two places, descriptions that trigger on the same prompts, generic names like `review`, and descriptions that order the agent to use them |
| `skillscout bench DIR --name P --agent A (--set FILE:KEY=VALUE \| --variant FILE:KEY=VALUE[,...]...) [--rubric NAME=WEIGHT,...]` | A/B/n test setups of an agent you run on [Tidegate](https://github.com/akshit9162/tidegate). It deploys an unchanged copy and one copy per variant (none go live), reruns the agent's last 10 real inputs on each, and ranks them by a rubric over ok rate, eval pass rates and cost (`median_tokens=-1` charges for tokens against the unchanged copy). Each variant is also compared with the unchanged copy; a rate counts as different only when 2+ runs apart. |
| `skillscout init [--about "..."]` | Write the profile; `--about` drafts your keywords from one line |
| `skillscout history [--days N]` | A local digest of your recent Claude Code sessions, to draft personas from |
| `skillscout persona add <name> --about "..." [--keywords "a=3,b=2"] [--agent NAME]` | Add a persona; keywords drafted from the line unless given; `--agent` names its agent file if not the persona's name |
| `skillscout persona list` | Each persona: keywords, best installed skills, what's worth installing |
| `skillscout persona build <name> \| --all [--dry-run]` | Write `~/.claude/agents/<name>.md`, or update only its `skills:` list |
| `skillscout persona use [<name>...] [--core] [--clear]` | List only these personas' skills and plugins in Claude Code; `--clear` undoes it |
| `skillscout persona start <name>...` | `persona use`, then start Claude Code |
| `skillscout --version` | The installed version |
| `skillscout schedule` | Set up weekly discovery: launchd on macOS, a systemd timer on Linux (cron line without systemd), a `schtasks` command on Windows. It prints the one command that turns it on |

## Development

```sh
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/python -m pytest -q
```

## License

MIT
