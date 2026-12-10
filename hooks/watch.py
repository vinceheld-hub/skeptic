#!/usr/bin/env python3
"""Notices three moments in a Claude Code session and tells Claude one line about each.

Runs as a hook of the skeptic plugin. After an Edit or Write it keeps a tally of the
files and lines changed since the user's last message and speaks once when that work
reaches the size the skeptic skill calls Deep. On a new prompt it speaks when the user
seems to repeat a complaint or asks whether Claude is sure. Otherwise it prints nothing.
It never blocks, and any error ends it silently.
"""
import json
import os
import re
import sys
import tempfile
import time

DEEP_FILES = 10
DEEP_LINES = 500
KEEP_DAYS = 7
SURE_MAX = 300

LOCKFILES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "poetry.lock", "uv.lock",
    "Pipfile.lock", "Cargo.lock", "Gemfile.lock", "composer.lock", "go.sum",
}
SKIP_DIRS = {"node_modules", "dist", "build", ".git", "__pycache__", "vendor", ".next", "target", ".venv", "venv"}
SKIP_ENDINGS = (".min.js", ".min.css", ".map", ".lock", ".snap")

REPEAT = re.compile(
    r"immer noch|schon wieder|wieder nicht|nach wie vor|zum wiederholten mal"
    r"|\b(schon|bereits|doch) (\w+ )?gesagt\b"
    r"|\bstill (not|broken|wrong|fails?|failing|the same|doesn'?t|isn'?t|won'?t|can'?t)\b"
    r"|\b(yet|once) again\b|\bi (already |just )?told you\b|\bas i said\b|\bnot fixed\b"
    r"|\bsame (error|bug|problem|issue|mistake)\b",
    re.I,
)
SURE = re.compile(
    r"\bbist du (dir )?(da )?(wirklich |ganz )?sicher\b|\b(are|r) you (really |absolutely )?sure\b"
    r"|^\s*(wirklich|sicher|echt|really|sure)\s*\?+\s*$",
    re.I,
)

REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)

DEEP_LINE = (
    "skeptic: since the user's last message this session has changed {files} (about {lines} lines). "
    "By the sizes of the skeptic skill that is Deep work. If you have not said the size line yet, say it now, "
    "and plan the review by the skill's six steps before you report. "
    "Ignore this if the changes are generated or mechanical."
)
REPEAT_LINE = (
    "skeptic: if the user is saying that something is still wrong or that they said it before, do not patch "
    "the shown spot again. Reproduce it first, find why the last fix did not hold, fix every place with the "
    'same error and name the rule (skeptic skill, "Corrections").'
)
SURE_LINE = (
    "skeptic: the user asks whether you are sure. Check again by doing something (run it, open the source) "
    "before you agree or disagree, and say first what you checked. Change your answer only if the check gives "
    'a reason (skeptic skill, "Claims").'
)


def state_path(session_id):
    folder = os.environ.get("SKEPTIC_WATCH_DIR") or os.path.join(tempfile.gettempdir(), "skeptic-watch")
    name = re.sub(r"[^A-Za-z0-9_-]", "_", str(session_id or "session"))[:80]
    return os.path.join(folder, name + ".json")


def load(path):
    try:
        with open(path, encoding="utf-8") as handle:
            state = json.load(handle)
    except (OSError, ValueError):
        return {}
    return state if isinstance(state, dict) else {}


def forget_old(folder):
    limit = time.time() - KEEP_DAYS * 86400
    for name in os.listdir(folder):
        full = os.path.join(folder, name)
        try:
            if name.endswith(".json") and os.path.getmtime(full) < limit:
                os.remove(full)
        except OSError:
            pass


def save(path, state):
    folder = os.path.dirname(path)
    fresh = not os.path.exists(path)
    os.makedirs(folder, exist_ok=True)
    if fresh:
        forget_old(folder)
    part = "%s.%d.tmp" % (path, os.getpid())
    with open(part, "w", encoding="utf-8") as handle:
        json.dump(state, handle)
    os.replace(part, path)


def counted(path, root):
    """True for a file that is real work: inside the project, not a lockfile, not generated."""
    full = os.path.realpath(path if os.path.isabs(path) else os.path.join(root or os.getcwd(), path))
    parts = full.split(os.sep)
    if root:
        base = os.path.realpath(root)
        if full != base and not full.startswith(base.rstrip(os.sep) + os.sep):
            return False
        parts = os.path.relpath(full, base).split(os.sep)
    name = parts[-1]
    if name in LOCKFILES or name.endswith(SKIP_ENDINGS):
        return False
    return not any(part in SKIP_DIRS for part in parts[:-1])


def lines_of(value):
    return len(value.splitlines()) if isinstance(value, str) else 0


def note_change(data, state):
    """Adds one Edit or Write to the tally. Returns True when the tally changed."""
    tool_input = data.get("tool_input")
    if not isinstance(tool_input, dict):
        return False
    path = tool_input.get("file_path")
    root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ""
    if not isinstance(path, str) or not path or not counted(path, root):
        return False
    files = state.get("files")
    if not isinstance(files, dict):
        files = state["files"] = {}
    entry = files.get(path)
    if not isinstance(entry, dict):
        entry = {}
    if data.get("tool_name") == "Write":
        written = lines_of(tool_input.get("content"))
        if not written and not entry:
            return False
        entry["written"] = max(int(entry.get("written", 0)), written)
    else:
        size = max(lines_of(tool_input.get("old_string")), lines_of(tool_input.get("new_string")))
        entry["edited"] = int(entry.get("edited", 0)) + size
    files[path] = entry
    return True


def deep_line(state):
    files = state.get("files")
    entries = [entry for entry in files.values() if isinstance(entry, dict)] if isinstance(files, dict) else []
    lines = sum(int(entry.get("written", 0)) + int(entry.get("edited", 0)) for entry in entries)
    if state.get("told") or (len(entries) < DEEP_FILES and lines < DEEP_LINES):
        return None
    count = "1 file" if len(entries) == 1 else "%d files" % len(entries)
    return DEEP_LINE.format(files=count, lines=lines)


def on_edit(data, path):
    if data.get("tool_name") not in ("Edit", "Write"):
        return []
    state = load(path)
    changed = note_change(data, state)
    said = []
    if not data.get("agent_id"):
        line = deep_line(state)
        if line:
            said.append(line)
            state["told"] = True
            changed = True
    if changed:
        save(path, state)
    return said


def own_words(prompt):
    """The prompt without the reminder blocks a harness puts around what the user wrote."""
    return REMINDER.sub("", prompt).strip() if isinstance(prompt, str) else ""


def on_prompt(data, path):
    prompt = own_words(data.get("prompt"))
    if not prompt or prompt.startswith(("/", "<")):
        return []
    if os.path.exists(path):
        save(path, {})
    said = []
    if len(prompt) <= SURE_MAX and SURE.search(prompt):
        said.append(SURE_LINE)
    if REPEAT.search(prompt):
        said.append(REPEAT_LINE)
    return said


def main():
    if os.environ.get("SKEPTIC_WATCH", "").strip().lower() in ("0", "off", "false", "no"):
        return 0
    data = json.load(sys.stdin)
    if not isinstance(data, dict):
        return 0
    event = data.get("hook_event_name")
    path = state_path(data.get("session_id"))
    if event == "PostToolUse":
        said = on_edit(data, path)
    elif event == "UserPromptSubmit":
        said = on_prompt(data, path)
    else:
        return 0
    if said:
        answer = {"hookSpecificOutput": {"hookEventName": event, "additionalContext": "\n".join(said)}}
        json.dump(answer, sys.stdout)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
