import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WATCH = os.path.join(ROOT, "hooks", "watch.py")


class WatchCase(unittest.TestCase):
    def setUp(self):
        self.box = os.path.realpath(tempfile.mkdtemp(prefix="skeptic-watch-test-"))
        self.project = os.path.join(self.box, "project")
        self.state = os.path.join(self.box, "state")
        os.makedirs(self.project)

    def tearDown(self):
        shutil.rmtree(self.box, ignore_errors=True)

    def run_hook(self, payload, raw=None, **env):
        full_env = dict(os.environ, SKEPTIC_WATCH_DIR=self.state, CLAUDE_PROJECT_DIR=self.project)
        full_env.pop("SKEPTIC_WATCH", None)
        full_env.update(env)
        text = raw if raw is not None else json.dumps(payload)
        done = subprocess.run(
            [sys.executable, WATCH], input=text, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            universal_newlines=True, env=full_env, timeout=20,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stderr, "")
        return done.stdout

    def said(self, out, event):
        answer = json.loads(out)
        self.assertEqual(list(answer), ["hookSpecificOutput"])
        self.assertEqual(answer["hookSpecificOutput"]["hookEventName"], event)
        return answer["hookSpecificOutput"]["additionalContext"]

    def write(self, name, lines=5, session="s1", **extra):
        path = name if os.path.isabs(name) else os.path.join(self.project, name)
        payload = {
            "session_id": session, "cwd": self.project, "hook_event_name": "PostToolUse", "tool_name": "Write",
            "tool_input": {"file_path": path, "content": "x\n" * lines},
        }
        payload.update(extra)
        return self.run_hook(payload)

    def edit(self, name, old="a\n", new="b\n", session="s1"):
        payload = {
            "session_id": session, "cwd": self.project, "hook_event_name": "PostToolUse", "tool_name": "Edit",
            "tool_input": {"file_path": os.path.join(self.project, name), "old_string": old, "new_string": new},
        }
        return self.run_hook(payload)

    def prompt(self, text, session="s1"):
        payload = {"session_id": session, "cwd": self.project, "hook_event_name": "UserPromptSubmit", "prompt": text}
        return self.run_hook(payload)


class GrowthTest(WatchCase):
    def test_silent_below_the_deep_size(self):
        for number in range(9):
            self.assertEqual(self.write("f%d.py" % number), "")

    def test_speaks_once_at_ten_files(self):
        for number in range(9):
            self.write("f%d.py" % number)
        text = self.said(self.write("f9.py"), "PostToolUse")
        self.assertIn("10 files", text)
        self.assertIn("about 50 lines", text)
        self.assertIn("Deep work", text)
        self.assertEqual(self.write("f10.py"), "")
        self.assertEqual(self.edit("f1.py"), "")

    def test_speaks_at_five_hundred_lines_in_one_file(self):
        self.assertEqual(self.write("big.py", lines=499), "")
        text = self.said(self.edit("big.py"), "PostToolUse")
        self.assertIn("1 file ", text)
        self.assertIn("about 500 lines", text)

    def test_rewriting_a_file_counts_its_lines_once(self):
        for _ in range(4):
            self.assertEqual(self.write("page.html", lines=200), "")

    def test_edits_add_the_longer_side(self):
        self.write("a.py", lines=400)
        self.assertEqual(self.edit("a.py", old="x\n" * 3, new="y\n" * 90), "")
        self.assertIn("about 500 lines", self.said(self.edit("a.py", old="x\n" * 10, new="y\n"), "PostToolUse"))

    def test_lockfiles_generated_files_and_empty_files_do_not_count(self):
        skipped = [
            "package-lock.json", "uv.lock", "node_modules/x/index.js", "dist/app.js", "static/app.min.js",
            ".venv/lib/site.py", "web/__pycache__/a.py",
        ]
        for name in skipped:
            self.assertEqual(self.write(name, lines=600), "", name)
        for number in range(12):
            self.assertEqual(self.write("empty%d.py" % number, lines=0), "")
        self.assertFalse(os.path.exists(os.path.join(self.state, "s1.json")))

    def test_files_outside_the_project_do_not_count(self):
        outside = os.path.join(self.box, "elsewhere")
        for number in range(12):
            self.assertEqual(self.write(os.path.join(outside, "copy%d.py" % number), lines=100), "")

    def test_a_subagent_adds_to_the_tally_but_is_not_spoken_to(self):
        for number in range(12):
            self.assertEqual(self.write("f%d.py" % number, agent_id="a1", agent_type="general-purpose"), "")
        self.assertIn("13 files", self.said(self.write("main.py"), "PostToolUse"))

    def test_a_new_prompt_starts_the_tally_again(self):
        for number in range(9):
            self.write("f%d.py" % number)
        self.assertEqual(self.prompt("Jetzt bitte noch die Farbe ändern."), "")
        for number in range(9):
            self.assertEqual(self.write("g%d.py" % number), "")
        self.assertIn("10 files", self.said(self.write("g9.py"), "PostToolUse"))

    def test_sessions_do_not_share_a_tally(self):
        for number in range(9):
            self.write("f%d.py" % number, session="one")
        self.assertEqual(self.write("f9.py", session="two"), "")

    def test_other_tools_are_ignored(self):
        payload = {
            "session_id": "s1", "cwd": self.project, "hook_event_name": "PostToolUse", "tool_name": "Bash",
            "tool_input": {"command": "ls", "file_path": os.path.join(self.project, "x.py"), "content": "x\n" * 900},
        }
        self.assertEqual(self.run_hook(payload), "")


class PromptTest(WatchCase):
    def test_repeated_complaints_are_noticed(self):
        prompts = [
            "Die blaue Linie ist immer noch da.", "Das geht schon wieder nicht.", "Das habe ich doch gesagt!",
            "Wie schon mehrfach gesagt: kein Blau.", "The button is still broken.", "It still doesn't save.",
            "I already told you to keep the header.", "Same error as before.", "Der Abstand ist nach wie vor falsch.",
        ]
        for text in prompts:
            out = self.said(self.prompt(text), "UserPromptSubmit")
            self.assertIn("Reproduce it first", out, text)
            self.assertNotIn("whether you are sure", out, text)

    def test_doubt_is_noticed(self):
        for text in ("Bist du dir sicher?", "bist du sicher, dass das stimmt", "Are you sure about that?", "Wirklich?"):
            out = self.said(self.prompt(text), "UserPromptSubmit")
            self.assertIn("whether you are sure", out, text)
            self.assertNotIn("Reproduce it first", out, text)

    def test_both_lines_when_both_fit(self):
        out = self.said(self.prompt("Bist du sicher? Der Fehler ist immer noch da."), "UserPromptSubmit")
        self.assertEqual(out.count("skeptic:"), 2)

    def test_ordinary_prompts_stay_silent(self):
        prompts = [
            "Setz den Timeout in config.py bitte auf 60.", "Mach das bitte nochmal mit anderen Farben.",
            "Was macht diese Funktion?", "Bau mir eine kleine Seite für die Werkstatt.", "Run the tests again.",
            "Ich bin sicher, dass es an round() liegt.", "Make sure the footer stays.", "",
            "/model sonnet", "<task-notification>still not done</task-notification>",
            "Hier der Text der Seite: " + "Lorem ipsum. " * 40 + 'Not "Are you sure?" but "Delete 3 files?"',
        ]
        for text in prompts:
            self.assertEqual(self.prompt(text), "", text)


class SafetyTest(WatchCase):
    def test_switch_turns_it_off(self):
        for value in ("0", "off", "False"):
            self.assertEqual(self.run_hook({"hook_event_name": "UserPromptSubmit", "prompt": "immer noch"},
                                           SKEPTIC_WATCH=value), "")

    def test_broken_input_ends_silently(self):
        for raw in ("", "not json", "[]", "null", '{"hook_event_name": "PostToolUse", "tool_input": 5}',
                    '{"hook_event_name": "PostToolUse", "tool_name": "Write", "tool_input": {"file_path": 7}}',
                    '{"hook_event_name": "UserPromptSubmit", "prompt": 3}', '{"hook_event_name": "Stop"}'):
            self.assertEqual(self.run_hook(None, raw=raw), "", raw)

    def test_broken_state_is_replaced(self):
        os.makedirs(self.state)
        with open(os.path.join(self.state, "s1.json"), "w") as handle:
            handle.write("{broken")
        for number in range(9):
            self.assertEqual(self.write("f%d.py" % number), "")
        self.assertIn("10 files", self.said(self.write("f9.py"), "PostToolUse"))

    def test_old_state_files_are_forgotten(self):
        os.makedirs(self.state)
        old = os.path.join(self.state, "old.json")
        with open(old, "w") as handle:
            handle.write("{}")
        stamp = time.time() - 8 * 86400
        os.utime(old, (stamp, stamp))
        self.write("a.py")
        self.assertFalse(os.path.exists(old))
        self.assertTrue(os.path.exists(os.path.join(self.state, "s1.json")))

    def test_no_state_is_written_for_prompts_alone(self):
        self.prompt("Hallo")
        self.assertFalse(os.path.exists(self.state))

    def test_lines_stay_short(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("watch", WATCH)
        watch = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(watch)
        for line in (watch.DEEP_LINE, watch.REPEAT_LINE, watch.SURE_LINE):
            self.assertLess(len(line), 420)
            self.assertTrue(line.startswith("skeptic: "))


if __name__ == "__main__":
    unittest.main()
