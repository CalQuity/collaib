# Install Collaib

These steps work for a person or a coding agent. Run them when asked to install Collaib. Reading the repository or requesting a comparison alone does not grant permission to install anything.

## 1. Choose the destination

Identify the running agent from its environment. If unclear, ask which agent to set up. Use the original project's root for a project trial. For an explicit request covering future projects, use the user scope. Install only for the requested agent. Check both scopes for existing copies before adding another.

| Agent | Project directory | User directory | Invoke |
| --- | --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/collaib` | `~/.agents/skills/collaib` | `$collaib` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/collaib` | `~/.claude/skills/collaib` | `/collaib` |

Keep the host project's instructions, dependencies and settings intact. Project installs create files that Git can track. Leave staging and committing to the project owner unless requested.

## 2. Install one package

Use Python 3.10+ and Git. The following commands use a POSIX shell. Start in the target project and keep that working directory. If you already have a trusted checkout, set `src` to its absolute path and skip the clone.

```sh
python3 --version
src="$(mktemp -d)" && git clone --depth 1 https://github.com/CalQuity/collaib.git "$src"
```

Stop if a prerequisite or clone fails. Review the installer and the chosen package before running it. Pick **one** command.

```sh
# Codex, current project
python3 "$src/install.py" codex --project "$PWD"

# Claude Code, current project
python3 "$src/install.py" claude --project "$PWD"

# Codex, all projects for this user
python3 "$src/install.py" codex --user

# Claude Code, all projects for this user
python3 "$src/install.py" claude --user
```

On Windows, use a local checkout and run e.g. `py -3.10 C:\path\to\collaib\install.py codex` from the project with an installed Python 3.10 interpreter. Use an available newer version if needed. The skill's example commands use `python3`, so substitute the working interpreter when running the board.

**Manual alternative.** Extract the matching ZIP into an empty temporary directory. Copy the whole `collaib/` folder from `collaib.zip` for Codex, or the nested `.claude/skills/collaib/` folder from `collaib-claude-code.zip` for Claude Code, to the exact destination above. The destination should contain `SKILL.md` directly. Never merge into an existing folder.

## 3. Verify and hand off

Repeat the selected installer command with `--check`. It compares installed files to the bundle and runs the installed CLI help. It does not modify the installation. Report the destination and check result. If the directory differs, stop and report the conflict.

In a fresh session in the target project, check the skill picker and try the [sample request](README.md#try-your-first-decision). Confirm the board opens and the agent reads a submitted choice before claiming an end-to-end test. If you cannot start a fresh session, report discovery as unverified. If loopback is blocked or the browser is on another machine, compare options in chat. Keep the server local.

## 4. Use the installed skill

Follow the installed `SKILL.md` for the board workflow. Apply existing project conventions and relevant skills first. Surface consequential unresolved UX, backend and scope decisions with a recommendation. Skip routine details. Never turn a comparison into permission to expand capabilities or perform external actions.

## Update or remove

The installer accepts an identical installation and refuses to overwrite differences. For an update, inspect local changes, move the old skill folder outside all skill directories as a backup, then install and verify from a fresh checkout. For a symlink, move only the link and preserve its target. To uninstall, move only the selected Collaib folder or link out of the skill directory and restart the agent. Restore the backup if needed.
