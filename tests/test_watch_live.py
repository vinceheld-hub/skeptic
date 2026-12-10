import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WATCH = os.path.join(ROOT, "hooks", "watch.py")
REMINDER = "<system-reminder>\nThe user started this session without choosing a project folder.\n</system-reminder>"


def run(payload, folder):
    env = dict(os.environ, SKEPTIC_WATCH_DIR=folder)
    env.pop("SKEPTIC_WATCH", None)
    env.pop("CLAUDE_PROJECT_DIR", None)
    done = subprocess.run([sys.executable, WATCH], input=json.dumps(payload), capture_output=True, text=True, env=env)
    return done.returncode, done.stdout


def prompt(text):
    """A prompt with the keys the Claude desktop app sent on 2026-12-09."""
    return {
        "hook_event_name": "UserPromptSubmit", "session_id": "live", "prompt": text, "prompt_id": "p1",
        "cwd": "/project", "permission_mode": "default", "scratchpad_dir": "/tmp/s",
        "transcript_path": "/tmp/t.jsonl",
    }


def write(path, lines, root):
    """A Write with the keys the Claude desktop app sent on 2026-12-09."""
    return {
        "hook_event_name": "PostToolUse", "session_id": "live", "tool_name": "Write", "tool_use_id": "t1",
        "tool_input": {"file_path": os.path.join(root, path), "content": "\n".join("line %d" % n for n in range(lines))},
        "tool_response": {"type": "create"}, "cwd": root, "duration_ms": 12, "effort": "low",
        "permission_mode": "default", "prompt_id": "p1", "scratchpad_dir": "/tmp/s", "transcript_path": "/tmp/t.jsonl",
    }


class PayloadsAsTheAppSendsThem(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)

    def said(self, payload):
        code, out = run(payload, self.folder)
        self.assertEqual(code, 0)
        return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out else ""

    def test_reminder_in_front_of_the_users_words(self):
        self.assertIn("asks whether you are sure", self.said(prompt(REMINDER + "\n\nBist du sicher?")))

    def test_reminder_behind_the_users_words(self):
        self.assertIn("asks whether you are sure", self.said(prompt("Are you sure?\n\n" + REMINDER)))

    def test_a_long_reminder_does_not_count_against_the_length_limit(self):
        long = "<system-reminder>" + "x" * 5000 + "</system-reminder>"
        self.assertIn("asks whether you are sure", self.said(prompt(long + "\nBist du sicher?")))

    def test_complaint_behind_a_reminder(self):
        self.assertIn("still wrong", self.said(prompt(REMINDER + "\n\nDas geht immer noch nicht.")))

    def test_reminder_alone_stays_silent(self):
        self.assertEqual(self.said(prompt(REMINDER)), "")

    def test_automated_event_behind_a_reminder_stays_silent(self):
        event = "<side-sessions-event>Bist du sicher?</side-sessions-event>"
        self.assertEqual(self.said(prompt(REMINDER + "\n\n" + event)), "")

    def test_write_payload_of_the_app_is_counted(self):
        root = os.path.realpath(self.folder)
        self.assertEqual(self.said(write("small.txt", 3, root)), "")
        self.assertIn("2 files (about 523 lines)", self.said(write("large.txt", 520, root)))


if __name__ == "__main__":
    unittest.main()
