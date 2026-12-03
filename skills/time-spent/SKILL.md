---
name: time-spent
description: Estimate how many hours have been spent on the current project, from git commit timestamps and Claude Code session logs, grouped into work sessions with a per-day breakdown. Use whenever the user asks how much time or how many hours went into a project or repository, how long they have been working on something, wants a rough time sheet or effort estimate for past work, or asks for time spent in a date range ("this week", "since the release").
license: MIT
compatibility: Needs Python 3.8+ and git. The Claude Code log figures need local Claude Code session logs, so they are only available in Claude Code.
---

# Time spent

Estimate past working time on a project by grouping activity timestamps into sessions: a pause longer than an idle limit ends a session, and each session counts from its first to its last event plus a little padding for the work before the first event.

## Run the script

The script is `scripts/time_spent.py` in this skill's directory. It needs only Python 3.8+ and git, reads local data only, and changes nothing.

```bash
python3 -I "${CLAUDE_SKILL_DIR}/scripts/time_spent.py" [repo] [options]
```

- `repo` defaults to the current directory. Use the project's root directory, because Claude Code stores its logs per start directory (`~/.claude/projects/<path with / replaced by ->`, or under `$CLAUDE_CONFIG_DIR` if set).
- `--since YYYY-MM-DD` / `--until YYYY-MM-DD` for a period ("this week", "in November"), in local time. Convert relative dates to absolute ones first. `--until` is exclusive: to include today, pass tomorrow's date.
- `--author TEXT` to count only one person's commits in a shared repository.
- `--include-subdirs` when sessions were also started in subfolders of the project. It also matches sibling folders whose names start the same way (`parity-old`), so check the folder count it prints.
- `--include-bots` to count bot commits (left out by default, they are not anyone's working time).

The script prints two sources:

- **Claude Code logs**: user messages (including tool results) in the session logs. Primary: idle gap 30 min, +10 min per session; lenient: 60 min gap. This is the closer figure when the work was done with Claude Code, and it catches sessions without commits.
- **Git commits**: tight (1 h gap, +30 min), primary (2 h gap, +30 min), lenient (3 h gap, +1 h). Commits cover only the time up to the last commit of a session and miss sessions without commits, so for one person's work treat this as a lower bound. In a shared repository everyone's commits merge into one timeline and the figure overstates one person's time: use `--author` there.

## Report

Lead with one range answer, then the evidence:

1. The total as a range, mainly from the Claude Code figures (primary to lenient), with the span of calendar days and the number of working days.
2. A per-day table from the primary Claude figures (or git, if there are no logs).
3. One line on the git figure as a lower bound, with the commit count.
4. One line on what neither source sees: work outside these sessions (reading, thinking, manual testing, meetings), so the real time is likely somewhat higher.

Present it as an estimate from timestamps, not a time log. If neither source has data, say so and stop rather than guessing.
