import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


class SparingTest(unittest.TestCase):
    def setUp(self):
        self.skill = read("skills", "skeptic", "SKILL.md")
        self.reviewers = read("skills", "skeptic", "references", "reviewers.md")

    def test_no_list_file_is_asked_for(self):
        for text in (self.skill, self.reviewers):
            self.assertNotIn("findings.txt", text)
            self.assertNotIn("list of findings", text)

    def test_later_rounds_use_one_reviewer(self):
        self.assertIn("one fresh reviewer checks the fixes", self.skill)
        self.assertIn("Round 2: one reviewer", self.skill)
        self.assertIn("Start one fresh reviewer.", self.reviewers)
        self.assertIn("a later round one", self.reviewers)
        for text in (self.skill, self.reviewers):
            self.assertNotIn("three fresh reviewers", text)
            self.assertNotIn("three reviewers", text)

    def test_reviewers_are_told_to_be_sparing(self):
        for phrase in ("Be sparing with steps", "five at most", "three at most", "give reviewers a mid-size one"):
            self.assertIn(phrase, self.reviewers)

    def test_skill_survives_compaction(self):
        self.assertLess(len(self.skill), 19000)

    def test_hooks_point_at_the_script(self):
        hooks = json.loads(read("hooks", "hooks.json"))["hooks"]
        self.assertEqual(sorted(hooks), ["PostToolUse", "UserPromptSubmit"])
        self.assertEqual(hooks["PostToolUse"][0]["matcher"], "Edit|Write")
        for groups in hooks.values():
            for group in groups:
                for hook in group["hooks"]:
                    self.assertEqual(hook["command"], 'python3 "${CLAUDE_PLUGIN_ROOT}/hooks/watch.py"')
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "hooks", "watch.py")))


if __name__ == "__main__":
    unittest.main()
