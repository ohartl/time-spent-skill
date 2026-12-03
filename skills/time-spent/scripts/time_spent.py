#!/usr/bin/env python3
"""Estimate time spent on a project from git commits and Claude Code session logs.

Timestamps are grouped into work sessions: a gap longer than the idle limit
starts a new session. Each session counts from its first to its last
timestamp, plus padding for work before the first event.
"""

import argparse
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys


def sessions(ts, gap_s):
    out = []
    if not ts:
        return out
    start = prev = ts[0]
    for t in ts[1:]:
        if t - prev > gap_s:
            out.append((start, prev))
            start = t
        prev = t
    out.append((start, prev))
    return out


def summarize(name, ts, gap_min, pad_min, per_day):
    ses = sessions(ts, gap_min * 60)
    pad = pad_min * 60
    total = sum(e - s + pad for s, e in ses) / 3600
    print(f"{name}: {len(ts)} events, {len(ses)} sessions, {total:.1f} h "
          f"(idle gap {gap_min} min, +{pad_min} min per session)")
    if per_day:
        days = {}
        for s, e in ses:
            k = dt.datetime.fromtimestamp(s).date()
            days[k] = days.get(k, 0) + (e - s + pad) / 3600
        for k in sorted(days):
            print(f"  {k} {k.strftime('%a')}  {days[k]:5.1f} h")
    return total


def git_times(repo, include_bots, author):
    cmd = ["git", "-C", repo, "log", "--all", "--format=%at\t%an\t%ae"]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    ts = set()
    for line in out.splitlines():
        t, name, email = line.split("\t", 2)
        if not include_bots and ("[bot]" in name or "[bot]" in email):
            continue
        if author and author.lower() not in (name + " " + email).lower():
            continue
        ts.add(int(t))
    return sorted(ts)


def claude_dirs(repo, include_subdirs):
    config = os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude"
    base = os.path.join(os.path.expanduser(config), "projects")
    enc = re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(repo))
    dirs = [os.path.join(base, enc)]
    if include_subdirs:
        dirs += sorted(glob.glob(os.path.join(base, glob.escape(enc) + "-*")))
    return [d for d in dirs if os.path.isdir(d)]


def claude_times(dirs):
    ts = []
    for d in dirs:
        for f in glob.glob(os.path.join(d, "*.jsonl")):
            with open(f, errors="ignore") as fh:
                for line in fh:
                    try:
                        j = json.loads(line)
                    except ValueError:
                        continue
                    if j.get("type") != "user" or "timestamp" not in j:
                        continue
                    try:
                        t = dt.datetime.fromisoformat(j["timestamp"].replace("Z", "+00:00"))
                    except ValueError:
                        continue
                    ts.append(t.timestamp())
    return sorted(ts)


def date_arg(value):
    try:
        return dt.datetime.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected YYYY-MM-DD, got {value!r}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo", nargs="?", default=".")
    p.add_argument("--since", type=date_arg,
                   help="only count events on or after this local date (YYYY-MM-DD)")
    p.add_argument("--until", type=date_arg,
                   help="only count events before this local date, exclusive (YYYY-MM-DD)")
    p.add_argument("--author", help="only count commits whose author name/email contains this")
    p.add_argument("--include-bots", action="store_true")
    p.add_argument("--include-subdirs", action="store_true",
                   help="also count Claude logs of sessions started in subdirectories")
    p.add_argument("--no-days", action="store_true", help="omit the per-day breakdown")
    a = p.parse_args()

    lo = a.since.timestamp() if a.since else None
    hi = a.until.timestamp() if a.until else None

    def window(ts):
        return [t for t in ts if (lo is None or t >= lo) and (hi is None or t < hi)]

    repo = os.path.abspath(a.repo)
    print(f"Project: {repo}\n")

    dirs = claude_dirs(repo, a.include_subdirs)
    cts = window(claude_times(dirs))
    if cts:
        first = dt.datetime.fromtimestamp(cts[0])
        last = dt.datetime.fromtimestamp(cts[-1])
        print(f"Claude Code logs ({len(dirs)} folder(s)), {first:%Y-%m-%d %H:%M} to {last:%Y-%m-%d %H:%M}")
        summarize("  primary   ", cts, 30, 10, not a.no_days)
        summarize("  lenient   ", cts, 60, 10, False)
    else:
        print("Claude Code logs: none found")
    print()

    gts = git_times(repo, a.include_bots, a.author)
    if gts is None:
        print("Git: not a git repository")
    elif not window(gts):
        print("Git: no matching commits")
    else:
        gts = window(gts)
        first = dt.datetime.fromtimestamp(gts[0])
        last = dt.datetime.fromtimestamp(gts[-1])
        print(f"Git commits, {first:%Y-%m-%d %H:%M} to {last:%Y-%m-%d %H:%M}")
        summarize("  tight     ", gts, 60, 30, False)
        summarize("  primary   ", gts, 120, 30, not a.no_days)
        summarize("  lenient   ", gts, 180, 60, False)


if __name__ == "__main__":
    sys.exit(main())
