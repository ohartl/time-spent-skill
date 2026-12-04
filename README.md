# time-spent

An [Agent Skill](https://agentskills.io) that estimates how many hours went into a project. It works in Claude Code, OpenAI Codex, GitHub Copilot (CLI and VS Code), Gemini CLI, Cursor, OpenCode, Windsurf/Devin, Goose, Amp, and any other agent that reads `SKILL.md` skills.

Ask your agent something like:

- "How much time have I spent on this project?"
- "How many hours did I work on this repo last week?"
- "Give me a rough timesheet for November."

The agent runs a small Python script that reads local activity timestamps, groups them into work sessions and reports a range with a per-day breakdown. It uses two sources:

- **Agent session logs**: when you were working with an AI coding agent in this project. This is usually the closer figure. The script reads:
  - Claude Code: `~/.claude/projects/` (or `$CLAUDE_CONFIG_DIR`)
  - OpenAI Codex: `~/.codex/sessions/` (or `$CODEX_HOME`)
  - GitHub Copilot, CLI and VS Code agent sessions: `~/.copilot/session-state/` (or `$COPILOT_HOME`)

  All three are merged into one timeline, so an hour spent with two agents at once counts once.
- **Git commit timestamps**: a lower bound for one person's work, because commits miss the time after the last commit and sessions without commits.

A pause longer than an idle limit ends a session. Each session counts from its first to its last event, plus some padding for the work before the first event. The script prints several gap settings, so the answer is a range rather than a single number.

## Install

Pick the line for your agent. All of them install the same `skills/time-spent` folder.

### Any agent, with the skills CLI

[`npx skills`](https://github.com/vercel-labs/skills) installs into about 70 agents:

```bash
npx skills add ohartl/time-spent-skill            # into this project, choose agents interactively
npx skills add ohartl/time-spent-skill -g -a codex -a github-copilot -a gemini-cli   # user-wide, chosen agents
```

### Claude Code

```
/plugin marketplace add ohartl/time-spent-skill
/plugin install time-spent@time-spent
```

### GitHub Copilot CLI

```bash
copilot plugin install ohartl/time-spent-skill
```

### GitHub Copilot in VS Code

Run **Chat: Install Plugin from Source** from the Command Palette and enter `https://github.com/ohartl/time-spent-skill`.

### OpenAI Codex

```bash
npx skills add ohartl/time-spent-skill -g -a codex
```

Or add the repository as a plugin marketplace, then open `/plugins` in Codex, install **time-spent**, and start a new session:

```bash
codex plugin marketplace add ohartl/time-spent-skill
```

### Gemini CLI

```bash
gemini extensions install https://github.com/ohartl/time-spent-skill
```

### Windsurf / Devin

```bash
devin plugins install ohartl/time-spent-skill
```

### Goose

```bash
goose plugin install https://github.com/ohartl/time-spent-skill.git
```

### Amp

```bash
npx skills add ohartl/time-spent-skill -g -a amp
```

### Manual install (Cursor, OpenCode and any other agent)

Copy the skill folder into a skills directory your agent reads:

```bash
git clone https://github.com/ohartl/time-spent-skill
cp -r time-spent-skill/skills/time-spent ~/.agents/skills/
```

| Directory | Read by |
| --- | --- |
| `~/.agents/skills/` or `<project>/.agents/skills/` | Codex, Copilot, Gemini CLI, Cursor, OpenCode, Windsurf/Devin, Goose, Amp |
| `~/.claude/skills/` or `<project>/.claude/skills/` | Claude Code, Cursor, OpenCode, Goose (and Copilot, project folder only) |

## Requirements

- Python 3.8+ (standard library only)
- git
- An agent that can run shell commands

## Running the script directly

```bash
python3 skills/time-spent/scripts/time_spent.py [repo] [--since YYYY-MM-DD] [--until YYYY-MM-DD] \
    [--author TEXT] [--include-subdirs] [--include-bots] [--no-days]
```

| Option | Meaning |
| --- | --- |
| `repo` | Project root (default: current directory). Agent sessions are matched by the directory they were started in. |
| `--since` / `--until` | Local-date window. `--until` is exclusive. |
| `--author` | Count only commits whose author name or email contains this text. Use it in shared repositories, where everyone's commits otherwise merge into one timeline. |
| `--include-subdirs` | Also count agent sessions started in subfolders of the project. |
| `--include-bots` | Count `[bot]` commits, which are skipped by default. |
| `--no-days` | Omit the per-day tables. |

## Privacy

The script reads only your local git history and agent session logs. It makes no network requests and writes nothing.

## Limits

- These figures are estimates from timestamps, not a time log. Work away from the keyboard or outside agent sessions, such as reading, thinking, meetings or manual testing, does not appear.
- Session logs are read for Claude Code, Codex and GitHub Copilot only. Time spent in other agents shows up only through git commits.

## Repository layout

```
skills/time-spent/              the skill itself (SKILL.md + scripts/)
plugin.json                     Agent Plugins manifest (Codex, Copilot, VS Code, Cursor, Goose, Devin)
.claude-plugin/plugin.json      Claude Code plugin manifest
.claude-plugin/marketplace.json Claude Code / Copilot CLI marketplace
.agents/plugins/marketplace.json Codex marketplace
gemini-extension.json           Gemini CLI extension manifest
```

When releasing, bump `version` in `plugin.json`, `.claude-plugin/plugin.json` and `gemini-extension.json` together.

## License

[MIT](LICENSE)
