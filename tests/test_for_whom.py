"""Checks that the skill asks for whom the result is, and that the lenses carry the walk-through and the swap test."""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL = (ROOT / "skills" / "skeptic" / "SKILL.md").read_text(encoding="utf-8")
LENSES = (ROOT / "skills" / "skeptic" / "references" / "lenses.md").read_text(encoding="utf-8")


class ForWhomTest(unittest.TestCase):
    def test_open_choices_are_made_for_the_person(self):
        for phrase in (
            "**Open choices.**", "write the user at most three lines", "who it is for, what that person wants to know first",
            "the order, the look and the tone", "everyone's first idea", "Then build that.",
            'gets the lines on who it is for first ("Open choices")', 'gets the lines on who it is for with it ("Open choices")',
            "with your file tool", "output that was cut off is not read",
            "What it works without is an addition: list it, do not build it.",
        ):
            self.assertIn(phrase, SKILL)

    def test_report_names_the_choices_with_a_reason(self):
        for phrase in (
            "Decided myself: <the order, the look, the tone and what else the request left open, each with the reason from the side of the person",
            '"Selbst entschieden:"',
        ):
            self.assertIn(phrase, SKILL)

    def test_lenses_carry_the_walk_through_and_the_swap_test(self):
        for phrase in (
            "Go through it as the person it is for, from the top down.",
            "That stands at the top, before they choose or fill in anything.",
            "What they read is written for them.",
            "The swap test: put another name on it.",
            "What the request left open (order, place, look, wording, defaults) was decided for the person",
            "The order of the request is not the order of the result.",
        ):
            self.assertIn(phrase, LENSES)


if __name__ == "__main__":
    unittest.main()
