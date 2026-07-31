#!/usr/bin/env python3
"""Validate semantic invariants of a Bridge Open Flow v0 snapshot."""

import argparse
import json
import re
from pathlib import Path


STATUS_TO_SEMAPHORE = {
    "QUEUED": "blue",
    "CLAIMED": "blue",
    "EXECUTING": "green",
    "SELF_CHECK": "green",
    "HANDOFF": "yellow",
    "REVIEW": "yellow",
    "WAITING_USER": "yellow",
    "BLOCKED": "red",
    "CONFLICT": "red",
    "INTEGRATED": "blue",
}

ALLOWED_TRANSITIONS = {
    None: {"QUEUED"},
    "QUEUED": {"CLAIMED", "BLOCKED"},
    "CLAIMED": {"EXECUTING", "BLOCKED"},
    "EXECUTING": {"SELF_CHECK", "WAITING_USER", "BLOCKED", "CONFLICT"},
    "SELF_CHECK": {"HANDOFF", "EXECUTING", "BLOCKED"},
    "HANDOFF": {"REVIEW", "EXECUTING", "BLOCKED"},
    "REVIEW": {"INTEGRATED", "EXECUTING", "CONFLICT", "BLOCKED"},
    "WAITING_USER": {"EXECUTING", "BLOCKED"},
    "BLOCKED": {"CLAIMED", "EXECUTING", "WAITING_USER"},
    "CONFLICT": {"CLAIMED", "EXECUTING", "BLOCKED"},
    "INTEGRATED": set(),
}

SECRET_MARKER = re.compile(
    r"(?:ghp_|github_pat_|sk-[A-Za-z0-9]|Bearer\s+[A-Za-z0-9._-]+)"
)


def validate(snapshot):
    problems = []
    required = {
        "version", "taskId", "sessionId", "taskClass", "actor", "project", "scope",
        "status", "semaphore", "nextActor", "inputMode", "writeAuthority", "events",
    }
    missing = sorted(required - snapshot.keys())
    if missing:
        problems.append(f"missing fields: {', '.join(missing)}")
        return problems

    if snapshot["version"] != "open-flow.v0":
        problems.append("unsupported version")

    status = snapshot["status"]
    if status not in STATUS_TO_SEMAPHORE:
        problems.append(f"unknown status: {status}")
    elif snapshot["semaphore"] != STATUS_TO_SEMAPHORE[status]:
        problems.append(f"semaphore does not match status {status}")

    if not snapshot["scope"]:
        problems.append("scope must not be empty")
    if not re.fullmatch(r"[0-9a-fA-F]{7,64}", snapshot["project"].get("baseSha", "")):
        problems.append("project.baseSha must be a Git SHA")

    if snapshot["writeAuthority"] == "lease":
        lease = snapshot.get("writeLease")
        if not isinstance(lease, dict):
            problems.append("writeAuthority=lease requires writeLease")
        elif lease.get("holder") != snapshot["sessionId"]:
            problems.append("writeLease.holder must match sessionId")
    elif snapshot.get("writeLease") is not None:
        problems.append("writeLease must be null when writeAuthority=none")

    previous = None
    seen_ids = set()
    for event in snapshot["events"]:
        event_id = event.get("id")
        if not event_id or event_id in seen_ids:
            problems.append(f"duplicate or missing event id: {event_id}")
        seen_ids.add(event_id)
        if event.get("from") != previous:
            problems.append(f"event {event_id} has from={event.get('from')!r}, expected {previous!r}")
        target = event.get("to")
        if target not in ALLOWED_TRANSITIONS.get(previous, set()):
            problems.append(f"invalid transition {previous!r} -> {target!r}")
        previous = target

    if previous != status:
        problems.append(f"snapshot status {status} does not match final event {previous}")
    if SECRET_MARKER.search(json.dumps(snapshot, ensure_ascii=False)):
        problems.append("possible credential marker found")
    return problems


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    snapshot = json.loads(args.path.read_text(encoding="utf-8"))
    problems = validate(snapshot)
    if problems:
        print("OPEN FLOW INVALID")
        for problem in problems:
            print(f"- {problem}")
        return 1
    print("OPEN FLOW VALID")
    print(f"- task: {snapshot['taskId']}")
    print(f"- status: {snapshot['status']} / {snapshot['semaphore']}")
    print(f"- events: {len(snapshot['events'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
