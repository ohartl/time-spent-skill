# time-spent

An [Agent Skill](https://code.claude.com/docs/en/skills) for Claude Code that estimates how many hours went into a project. Ask Claude something like:

- "How much time have I spent on this project?"
- "How many hours did I work on this repo last week?"
- "Give me a rough timesheet for November."

Claude runs a small script that reads two local sources, groups their timestamps into work sessions, and reports a range with a per-day breakdown:

- **Claude Code session logs** (`~/.claude/projects/<project>/*.jsonl`): when you were actively working with Claude. This is usually the closer figure.
- **Git commit timestamps**: a lower bound for one person's work, because they miss time after the last commit and sessions without commits.

A pause longer than an idle limit ends a session. Each session counts from its first to its last event, plus some padding for the work before the first event. The script prints several gap settings (tight, primary, lenient), so the answer is a range, not a single number.

## Install

### As a Claude Code plugin

```
/plugin marketplace add ohartl/time-spent-skill
/plugin install time-spent@time-spent
```

### As a plain skill

Copy the skill folder into your personal (or a project's) skills directory:

```bash
git clone https://github.com/ohartl/time-spent-skill
cp -r time-spent-skill/skills/time-spent ~/.claude/skills/
```

## Requirements

- Python 3.8+ (standard library only)
- git

## Running the script directly

```bash
python3 skills/time-spent/scripts/time_spent.py [repo] [--since YYYY-MM-DD] [--until YYYY-MM-DD] \
    [--author TEXT] [--include-subdirs] [--include-bots] [--no-days]
```

| Option | Meaning |
| --- | --- |
| `repo` | Project root (default: current directory). |
| `--since` / `--until` | Local-date window. `--until` is exclusive. |
| `--author` | Count only commits whose author name or email contains this text. Use it in shared repositories. |
| `--include-subdirs` | Also count Claude Code sessions started in subfolders of the project. |
| `--include-bots` | Count `[bot]` commits, which are skipped by default. |
| `--no-days` | Omit the per-day tables. |

## Privacy

The script reads only your local git history and Claude Code logs. It makes no network requests and writes nothing. It respects `CLAUDE_CONFIG_DIR` if you moved your Claude Code config directory.

## Limits

These figures are estimates from timestamps, not a time log. Neither source sees work done away from the keyboard or outside Claude Code sessions, such as reading, thinking, meetings, or manual testing. The Claude Code figures only exist where Claude Code logs are stored, so in claude.ai only the git figures are available.

## License

[MIT](LICENSE)
