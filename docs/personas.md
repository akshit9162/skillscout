# Personas in detail

It writes `skillOverrides` and `enabledPlugins` in `~/.claude/settings.json`: nothing moves on disk.
A persona claims the skills that fit its keywords, plus any you pin with `skills = [...]`, minus `exclude`.
Plugins switch whole, so you pin them with `plugins = [...]` (`persona add` drafts them from the plugins
whose skills fit). skillscout restores only what it changed, never overwrites an override you set, and a
skill you approve later joins whichever personas it fits. A new session picks the switch up; in an open
one, run `/reload-skills` and `/reload-plugins`.

From then on, each weekly report has a section per persona, and `persona build` swaps in a better skill when
one arrives (after you've read and approved it). `persona build` only ever rewrites the agent's `skills:` list:
its prompt, tone, tools, model and memory are yours.

**Your history stays on your machine.** `skillscout history` reads `~/.claude/projects` only when you run it,
keeps only what you typed (no tool output, no pasted blocks, no links) and sends nothing anywhere. Grouping
sessions into personas is left to you or the agent in your own session: counting words can't tell short chat
messages apart reliably, and a wrong persona is worse than none.
