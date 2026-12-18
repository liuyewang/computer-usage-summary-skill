"""Opt-in, local project evidence. Never assign time from background events."""

import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from .intervals import clip_event, overlap, parse_time


def _foreground(windows, active, start, end, markers, titles):
    # Split at every boundary. Competing observations cannot earn the
    # same second twice, even if one of them has no project marker.
    changes = defaultdict(Counter)
    for event in windows:
        left, right = clip_event(event, start, end)
        if right <= left:
            continue
        title = event["data"].get("title") or ""
        matches = {name for name, pattern in markers.items() if pattern.search(title)}
        if (event["data"].get("app") or "").casefold() in {
            "chatgpt",
            "codex",
        } and title in titles:
            matches.add(titles[title])
        key = next(iter(matches)) if len(matches) == 1 else None
        changes[left][key] += 1
        changes[right][key] -= 1
    totals = Counter()
    live = Counter()
    previous = start
    for moment, change in sorted(changes.items()):
        if len(live) == 1 and None not in live:
            totals[next(iter(live))] += overlap(previous, moment, active)
        live.update(change)
        live = +live
        previous = moment
    return totals


def _commits(folder, start, end):
    if not (folder / ".git").exists():
        return None
    try:
        output = subprocess.check_output(
            [
                "git",
                "--no-pager",
                "-C",
                str(folder),
                "log",
                "--no-show-signature",
                "--format=%ct %H",
                "--since-as-filter=@" + str(int(start.timestamp())),
                "--until=@" + str(int(end.timestamp())),
                "HEAD",
            ],
            stderr=subprocess.DEVNULL,
            timeout=12,
            text=True,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return [
        sha[:10]
        for row in output.splitlines()
        for stamp, sha in [row.split()]
        if start.timestamp() <= int(stamp) < end.timestamp()
    ]


def _progress(folder, day):
    hits = {}
    for name in ("PROGRESS.md", "LOOP-PROGRESS.md"):
        path = folder / name
        if path.is_file() and not path.is_symlink():
            with path.open(encoding="utf-8", errors="replace") as stream:
                hits[name] = [
                    i
                    for i, line in enumerate(stream, 1)
                    if line.lstrip().startswith("#") and day in line
                ]
    return hits or None


def _sessions(root, folders, start, end):
    """Include older threads updated that day. Ignore message bodies and child agents."""
    root = Path(root).expanduser()
    if not root.is_dir():
        raise ValueError("Invalid sessions directory")
    threads = {}
    skipped = 0
    for file in root.glob("*/*/*/rollout-*.jsonl"):
        if file.is_symlink() or file.stat().st_mtime < start.timestamp():
            continue
        try:
            with file.open("rb") as stream:
                header = json.loads(stream.readline())
                meta = header["payload"]
                if header["type"] != "session_meta" or isinstance(
                    meta.get("source"), dict
                ):
                    continue
                folder = Path(meta["cwd"]).resolve()
                if folder not in folders:
                    continue
                for line in stream:
                    if (
                        b'"event_msg"' not in line[:200]
                        or b'"task_started"' not in line[:300]
                    ):
                        continue
                    event = json.loads(line)
                    if (
                        event["type"] == "event_msg"
                        and event["payload"]["type"] == "task_started"
                    ):
                        stamp = parse_time(event["timestamp"])
                        if start <= stamp < end:
                            threads[meta["id"]] = folder
                            break
        except (ValueError, KeyError, TypeError, AttributeError, OSError):
            skipped += 1
    return threads, skipped


def _thread_titles(index, threads):
    # A repeated or renamed title is not a stable project identifier.
    owners = defaultdict(set)
    latest = {}
    with open(index, encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if (
                not isinstance(row, dict)
                or not isinstance(row.get("thread_name"), str)
                or not isinstance(row.get("id"), str)
            ):
                raise TypeError("Invalid Codex session index")
            name = row["thread_name"]
            latest[row["id"]] = name
            owners[name].add(row["id"])
    return {
        name: threads[key].name
        for key, name in latest.items()
        if key in threads
        and len(owners[name]) == 1
        and len(name.strip()) >= 4
        and name.casefold() not in {"chatgpt", "codex", "new chat", "untitled"}
    }


def collect_projects(
    paths, sessions, index, aliases, windows, active, start, end, allowed, safe
):
    folders = [Path(path).expanduser().resolve() for path in paths]
    names = {p.name for p in folders}
    if (
        not folders
        or len(names) != len(folders)
        or not all(p.is_dir() for p in folders)
    ):
        raise ValueError("Supply distinct, existing --project directories")
    if not isinstance(aliases, dict) or set(aliases) - names:
        raise ValueError("Project aliases must refer to listed directories")
    markers = {}
    for name in names:
        extra = aliases.get(name, [])
        if not isinstance(extra, list) or not all(
            isinstance(x, str) and x.strip() for x in extra
        ):
            raise ValueError("Expected a list of nonempty project aliases")
        if not allowed({"app": name}) or safe(name) != name:
            raise ValueError("Choose a non-sensitive project directory name")
        terms = [re.escape(x.strip()) for x in [name, *extra]]
        markers[name] = re.compile(
            r"(?<![a-z0-9])(?:" + "|".join(terms) + r")(?![a-z0-9])", re.IGNORECASE
        )
    if index and not sessions:
        raise ValueError("--session-index requires --codex-sessions")
    threads, skipped = _sessions(sessions, folders, start, end) if sessions else ({}, 0)
    counts = Counter(threads.values())
    titles = _thread_titles(index, threads) if index else {}
    totals = _foreground(windows, active, start, end, markers, titles)
    rows = []
    for folder in folders:
        rows.append(
            {
                "project": folder.name,
                "foreground_seconds": round(totals[folder.name], 3),
                "commits": _commits(folder, start, end),
                "progress_lines": _progress(folder, start.date().isoformat()),
                "codex_sessions": counts.get(folder, 0) if sessions else None,
            }
        )
    return sorted(rows, key=lambda row: -row["foreground_seconds"]), skipped
