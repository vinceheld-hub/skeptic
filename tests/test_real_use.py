import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFS = os.path.join(ROOT, "skills", "skeptic", "references")


def read(name):
    with open(os.path.join(REFS, name), encoding="utf-8") as f:
        return f.read()


class RealUseFindings(unittest.TestCase):
    def test_brief_passes_on_what_is_off_limits(self):
        text = read("reviewers.md")
        brief = re.search(r"```\n(.*?)```", text[text.index("## The brief"):], re.S).group(1)
        self.assertLess(brief.index("Rules that apply:"), brief.index("Off limits:"))
        self.assertLess(brief.index("Off limits:"), brief.index("Your lens:"))
        self.assertIn("word for word", brief)
        self.assertIn('"Nothing" if there is nothing.', brief)
        self.assertIn("do not open it, run it or name it in a command", brief)

    def test_a_visual_change_is_checked_on_the_element(self):
        text = read("lenses.md")
        reality = text[text.index("## Lens 2"):text.index("## Lens 3")]
        self.assertIn("read the computed value on the element in each mode", reality)
        self.assertIn("a later rule or a missing dark value cancels it", reality)


if __name__ == "__main__":
    unittest.main()
