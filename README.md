# Collaib

Give your coding agent the routine decisions. Keep the ones that change how your product works.

Collaib is a skill for **Codex and Claude Code**. Your agent reads the project conventions and relevant skills first. When a real choice remains, it can open a local board with two to four options, show the trade-offs and recommend one. Pick an option, mix compatible parts, or leave comments for another round.

## Install with your agent

Open the project where you want to try Collaib. Paste this into your coding agent.

> Install Collaib from https://github.com/CalQuity/collaib for this project. Follow INSTALL.md for the agent you're running in. Preserve my existing skills and settings, verify the installation, then tell me how to try it.

For all your projects, replace “for this project” with “for my user account”. The [installation guide](INSTALL.md) covers manual setup, checks, updates and removal.

## Try your first decision

In a fresh session, use `$collaib` in Codex or `/collaib` in Claude Code at the start of this prompt.

> Our CSV export takes 90 seconds. What happens if the user closes the tab? Show me a comparison board with the trade-offs for progress and recovery. Wait for my choice before changing code.

Open the link the agent provides, review the options, then confirm your direction or request changes. If the agent has stopped waiting, tell it you've submitted feedback so it can read the saved response.

## When should it ask?

| Situation | What the agent should do |
| --- | --- |
| The app already uses the same region picker on similar forms | Reuse it, including its styling and copy conventions. |
| A long list opens inside a mobile invoice form | If the pattern is unresolved, compare an anchored menu that keeps the invoice visible with full-screen search that gives results more room. |
| A meeting assistant claims it emailed minutes but has no sending tool | Fix the false confirmation. If scope is open, compare adding verified sending with explaining the limitation and offering copyable minutes. |
| Tests already specify the required behaviour | Restore that behaviour without a decision round. |

Agents can discover the skill from its description. Explicit invocation is the most reliable way to request a review. Collaib uses the context your agent can access and doesn't change your other skills.

## Preview without installing

From a checkout with Python 3.10 or newer, run

```sh
python3 collaib/scripts/collaib.py serve examples/boards/homepage.json examples/boards/exports.json
```

Open the printed URL on the same machine. Try the homepage and backend tabs. This standalone demo saves choices locally. It has no agent listening to implement them. Press Ctrl+C to stop the server.

The board uses Python's standard library and a browser. It needs no separate API key or model. The printed URL is private to the session. Board files and replies remain in the printed session directory after shutdown. Keep sensitive data out of previews. Your coding agent still uses its own provider and permissions.

[Skill instructions](collaib/SKILL.md) · [Board format](collaib/references/board.md) · [Example boards](examples/boards)
