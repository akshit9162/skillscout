# Why skillscout

AI tooling moves weekly. New skills, plugins and agent workflows land on GitHub every day, the ones you
installed keep changing upstream, and last month's best practice is already stale. Nobody has time to
watch hundreds of repos.

**skillscout keeps your agent current, for each kind of work you do.** Every week a shared index of every
public skill it can find (32,895 from 1,211 repos at the last build) is rebuilt. skillscout scores it on your
machine against what *you* work on, tells you what's new and worth having, and shows you exactly what
changed in the skills you already use.

You probably don't do one kind of work. Coding on Monday, a landing page on Tuesday, investor emails on
Friday. So skillscout keeps **personas**: one per kind of work, each with its own search and its own Claude
Code agent, loaded with the best skills for that work and kept up to date as better ones appear.

Keeping up fast is only useful if it's safe. A skill is a set of instructions your agent follows
**with your permissions**, so skillscout scans every file for dangerous patterns, installs nothing without
your approval, pins each install to an exact commit, and re-scans every update before it can replace anything.

In a hand-checked run on 27 Oct 2026 over **6,726 skills in 95 repos**, 198 had at least one high-risk flag,
mostly `sudo` and `curl | sh` install steps, plus prompt-injection-style text and hidden Unicode.
The [report](https://akshit9162.github.io/skillscout/report.html) reads every one of the scariest flags: they were defenders.

It's a zero-dependency Python CLI, and it also ships as a skill, so your agent can run the whole loop for you
and still ask before every install.
