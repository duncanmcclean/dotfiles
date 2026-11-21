#!/usr/bin/env python3
"""Digest this week's Amp threads into one block per thread."""

import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

IDLE_GAP = timedelta(minutes=10)
BRIEF_MINUTES = 5
PROMPT_LIMIT = 200
PROMPTS_PER_THREAD = 8
SUMMARY_LIMIT = 400
SEARCH_LIMIT = 100
EXPORT_WORKERS = 8

EDIT_TOOLS = {"edit_file", "create_file"}
SPAWNED_MARKER = "this message was sent by Amp thread"
AUTOMATED_PROMPTS = (
    "GitHub update",
    "Scheduled wake-up",
    "Worker report from",
    "Push the changes to a feature branch",
    "A background subagent you started has ended",
)
URL_PATTERN = re.compile(
    r"https://(?:github\.com/[\w.-]+/[\w.-]+/(?:pull|issues|discussions|releases/tag)/[\w.-]+"
    r"|linear\.app/[\w-]+/issue/[\w-]+"
    r"|[\w-]+\.sentry\.io/issues/\d+)"
)
REPOSITORY_PATTERN = re.compile(r"github\.com/[\w.-]+/([\w.-]+)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--since", help="ISO date to start from (defaults to this Monday)")
    args = parser.parse_args()

    since = start_of_week() if args.since is None else datetime.fromisoformat(args.since).astimezone()

    with ThreadPoolExecutor(EXPORT_WORKERS) as executor:
        threads = list(executor.map(lambda thread_id: digest(thread_id, since), thread_ids(since)))

    threads = [thread for thread in threads if thread and thread["prompts"]]
    threads.sort(key=lambda thread: (thread["project"], thread["started"]))

    print(f"Threads since {since:%A %d %B %Y}: {len(threads)}\n")

    for thread in threads:
        print(render(thread))


def start_of_week():
    today = datetime.now().astimezone().replace(hour=0, minute=0, second=0, microsecond=0)
    return today - timedelta(days=today.weekday())


def thread_ids(since):
    """Search returns 100 threads at most and only filters by date, so ask for one day at a time."""
    ids = []
    day = since.date()

    while day <= datetime.now().astimezone().date():
        query = f"author:me after:{day} before:{day + timedelta(days=1)}"
        found = amp_json("threads", "search", query, "--limit", str(SEARCH_LIMIT), "--json")

        if len(found) == SEARCH_LIMIT:
            print(f"Warning: {day:%A} has {SEARCH_LIMIT}+ threads, so some are missing.\n", file=sys.stderr)

        ids.extend(thread["id"] for thread in found)
        day += timedelta(days=1)

    return list(dict.fromkeys(ids))


def digest(thread_id, since):
    exported = amp_json("threads", "export", thread_id)

    thread = {
        "id": thread_id,
        "title": exported.get("title") or "Untitled",
        "status": ((exported.get("meta") or {}).get("statusMessage") or {}).get("text"),
        "timestamps": [],
        "repository": None,
        "mentioned_repositories": [],
        "branches": set(),
        "prompts": [],
        "urls": set(),
        "edits": 0,
        "commits": 0,
        "pull_requests": 0,
        "github_actions": set(),
        "last_reply": "",
        "spawned": False,
    }

    for tree in ((exported.get("env") or {}).get("initial") or {}).get("trees") or []:
        repository = tree.get("repository") or {}
        thread["repository"] = thread["repository"] or repository_name(repository.get("url") or "")
        thread["branches"].add((repository.get("ref") or "").removeprefix("refs/heads/"))

    for message in exported.get("messages") or []:
        timestamp = parse_timestamp(message.get("createdAt"))
        if timestamp is None or timestamp < since:
            continue

        thread["timestamps"].append(timestamp)

        blocks = message.get("content") or []
        text = " ".join(block.get("text", "") for block in blocks if block.get("type") == "text")

        if message.get("role") == "user":
            add_prompt(thread, text)

        if message.get("role") == "assistant":
            if text.strip():
                thread["last_reply"] = text
            for block in blocks:
                if block.get("type") == "tool_use":
                    record_tool_use(thread, block.get("name"), block.get("input") or {})

    return finish(thread)


def add_prompt(thread, text):
    if not text.strip() or text.startswith(AUTOMATED_PROMPTS):
        return

    if SPAWNED_MARKER in text and not thread["prompts"]:
        thread["spawned"] = True

    text = text.split("When you call send_thread_message")[0].split("<setup_failure>")[0].strip()

    thread["urls"].update(URL_PATTERN.findall(text))
    thread["prompts"].append(" ".join(text.split()))


def record_tool_use(thread, name, tool_input):
    if name in EDIT_TOOLS:
        thread["edits"] += 1

    command = json.dumps(tool_input)

    if "git commit" in command:
        thread["commits"] += 1
    if "gh pr create" in command:
        thread["pull_requests"] += 1
    for action in re.findall(r"gh (?:pr review|pr comment|pr merge|release create|workflow run)", command):
        thread["github_actions"].add(action)

    thread["mentioned_repositories"].extend(REPOSITORY_PATTERN.findall(command))


def finish(thread):
    if not thread["timestamps"]:
        return None

    timestamps = sorted(thread["timestamps"])
    active = sum(
        (later - earlier for earlier, later in zip(timestamps, timestamps[1:]) if later - earlier <= IDLE_GAP),
        timedelta(),
    )

    for url in thread["urls"]:
        thread["mentioned_repositories"].extend(REPOSITORY_PATTERN.findall(url))

    thread["started"] = timestamps[0]
    thread["active_minutes"] = round(active.total_seconds() / 60)
    thread["project"] = thread["repository"] or most_mentioned(thread["mentioned_repositories"])
    thread["branches"].discard("")

    return thread


def repository_name(url):
    match = REPOSITORY_PATTERN.search(url)
    return match.group(1).removesuffix(".git") if match else None


def most_mentioned(repositories):
    """Threads that start in a bare workspace clone what they need, so go by what they talked about."""
    if not repositories:
        return "unknown"

    return max(dict.fromkeys(repositories), key=repositories.count).removesuffix(".git")


def render(thread):
    if thread["spawned"]:
        return f"- {thread['project']} — {thread['started']:%a %H:%M} spawned agent: {truncate(thread['prompts'][0], 120)}\n"

    if is_brief(thread):
        return f"- {thread['project']} — {thread['started']:%a %H:%M} brief, no changes: {truncate(thread['prompts'][0], 120)}\n"

    prompts = thread["prompts"]
    shown = prompts[:PROMPTS_PER_THREAD]

    lines = [
        f"## {thread['project']} — {thread['started']:%a %d %b %H:%M} ({thread['active_minutes']} active mins)",
        f"Thread: {thread['title']} — https://ampcode.com/threads/{thread['id']}",
        f"Branches: {', '.join(sorted(thread['branches'])) or '-'}",
        f"Changes: {thread['edits']} edits, {thread['commits']} commits, {thread['pull_requests']} PRs opened"
        + (f", {', '.join(sorted(thread['github_actions']))}" if thread["github_actions"] else ""),
    ]

    if thread["urls"]:
        lines.append(f"Links: {' '.join(sorted(thread['urls']))}")

    lines.append("Prompts:")
    lines.extend(f"- {truncate(prompt, PROMPT_LIMIT)}" for prompt in shown)

    if len(prompts) > len(shown):
        lines.append(f"- … {len(prompts) - len(shown)} more")

    if thread["status"]:
        lines.append(f"Status: {thread['status']}")

    if thread["last_reply"]:
        reply = thread["last_reply"].split("<suggested-replies>")[0]
        lines.append(f"Last reply: {truncate(' '.join(reply.split()), SUMMARY_LIMIT)}")

    return "\n".join(lines) + "\n"


def is_brief(thread):
    changed = thread["edits"] or thread["commits"] or thread["pull_requests"] or thread["github_actions"]
    return thread["active_minutes"] < BRIEF_MINUTES and not changed


def truncate(text, limit):
    return text if len(text) <= limit else text[:limit] + "…"


def parse_timestamp(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def amp_json(*arguments):
    return json.loads(subprocess.run(["amp", *arguments], capture_output=True, text=True, check=True).stdout)


if __name__ == "__main__":
    main()
