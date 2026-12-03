# FixForMe plugin (Claude Code and Codex)

Let your coding agent run an independent, open-source FixForMe audit on your own agent: is it
doing the job it's supposed to do, given your business rules and org structure? It discovers your
setup, builds the test fixture, names the cost before anything is billed, runs the audit on the
model(s) and judge(s) you pick, then walks you through the scorecard. No flags or fixtures to
write.

## Install

**Claude Code** — from inside [Claude Code](https://claude.com/claude-code):

```
/plugin marketplace add Iranna0311/FixForMe
/plugin install fixforme@fixforme-community
```

Restart Claude Code or run `/reload-plugins` if it doesn't show up right away. Already on
`fixforme@fixforme-ai`? That keeps working, and to move to the new marketplace name you run
`/plugin marketplace remove fixforme-ai` first, then the two commands above.

**Codex** — in your terminal:

```
codex plugin marketplace add Iranna0311/FixForMe
codex plugin add fixforme@fixforme-community
```

Codex asks once to trust the plugin's hook, then provisions the engine on the first session.
Already on `fixforme@fixforme-ai`? `codex plugin marketplace upgrade` fails on the renamed
marketplace, so run `codex plugin marketplace remove fixforme-ai` first, then the two commands above.

## Run

Just ask your agent in plain English:

> run FixForMe on my setup

In Claude Code you can also type the slash command `/fixforme:fixforme`.

Your agent takes it from there. Full project docs: https://github.com/Iranna0311/FixForMe#readme
