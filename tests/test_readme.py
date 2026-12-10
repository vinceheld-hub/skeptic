import json
import os
import html
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINE = re.compile(r'<text x="18" y="\d+" xml:space="preserve"(?: class="t")?>(.*?)</text>')


def shown_lines(svg):
    """The lines of the picture as plain text, without the color spans."""
    return [html.unescape(re.sub(r"</?tspan[^>]*>", "", body)) for body in LINE.findall(svg)]


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def section(text, title):
    """The text of one second-level section of the README, without its heading."""
    start = text.index("## " + title + "\n")
    end = text.find("\n## ", start + 1)
    return text[start:end if end != -1 else len(text)]


class ReadmeForAVisitor(unittest.TestCase):
    def setUp(self):
        self.readme = read("README.md")
        self.plugin = json.loads(read(".claude-plugin", "plugin.json"))["name"]
        self.market = json.loads(read(".claude-plugin", "marketplace.json"))["name"]

    def test_install_comes_before_the_details(self):
        order = [self.readme.index("## " + t + "\n") for t in ("What you get", "Install", "Make it start", "How it works")]
        self.assertEqual(order, sorted(order))
        self.assertLess(self.readme[: order[1]].count("\n"), 40)

    def test_install_commands_match_the_manifests(self):
        install = section(self.readme, "Install")
        self.assertIn("/plugin install %s@%s\n" % (self.plugin, self.market), install)
        self.assertRegex(install, r"/plugin marketplace add [\w.-]+/%s\n" % re.escape(self.plugin))
        self.assertIn("Use the skeptic skill", install)

    def test_copying_the_folder_works_in_a_fresh_home(self):
        install = section(self.readme, "Install")
        copy = "cp -r skeptic/skills/skeptic ~/.claude/skills/"
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "skills", "skeptic", "SKILL.md")))
        self.assertLess(install.index("git clone "), install.index("mkdir -p ~/.claude/skills\n"))
        self.assertLess(install.index("mkdir -p ~/.claude/skills\n"), install.index(copy))

    def test_both_ways_to_call_it_are_named(self):
        start = section(self.readme, "Make it start")
        self.assertIn("`/%s:skeptic` after the plugin install" % self.plugin, start)
        self.assertIn("`/skeptic` if you copied the folder", start)

    def test_names_of_other_sections_exist(self):
        titles = set(re.findall(r"^## (.+)$", self.readme, re.M))
        own = "\n".join(line for line in self.readme.split("\n") if not line.startswith(">"))
        named = re.findall(r'(?:under|see) "([^"]+)"', own)
        self.assertGreaterEqual(len(named), 4)
        for name in named:
            self.assertIn(name, titles)

    def test_first_screen_shows_the_picture(self):
        first = self.readme[: self.readme.index("## What you get\n")]
        self.assertIn('<img src="assets/demo.svg"', first)
        self.assertLess(first.count("\n"), 16)
        svg = read("assets", "demo.svg")
        self.assertTrue(svg.startswith('<svg xmlns="http://www.w3.org/2000/svg"'))
        self.assertTrue(svg.rstrip().endswith("</svg>"))

    def test_picture_shows_the_text_file(self):
        self.assertEqual(shown_lines(read("assets", "demo.svg")), read("assets", "demo.txt").rstrip("\n").split("\n"))

    def test_picture_quotes_the_real_reply(self):
        lines = read("assets", "demo.txt").rstrip("\n").split("\n")
        start = next(i for i, line in enumerate(lines) if line.startswith("Claude:"))
        end = max(i for i, line in enumerate(lines) if line.startswith("#"))
        self.assertLess(start, end)
        reply = "\n".join(lines[start:end]).replace("Claude:", "", 1)
        said = [" ".join(part.split()) for part in re.split(r"\n\s*\n", reply) if part.strip()]
        quote = [line[1:].strip() for line in section(self.readme, "What it looks like").split("\n") if line.startswith(">")]
        real = " ".join(" ".join(quote).replace("`", "").split())
        self.assertGreaterEqual(len(said), 4)
        for part in said:
            self.assertIn(part, real)
        asked = " ".join(lines[: lines.index("")])
        task = read("evals", "wrong-diagnosis", "prompt.md")
        for fact in ("89.96", "98.96", "round()", "Decimal"):
            self.assertIn(fact, asked)
            self.assertIn(fact, task)

    def test_badge_counts_the_tests(self):
        shown = re.search(r"badge/tests-(\d+)%20passing", self.readme)
        self.assertIsNotNone(shown)
        found = unittest.TestLoader().discover(os.path.join(ROOT, "tests")).countTestCases()
        self.assertEqual(int(shown.group(1)), found)


if __name__ == "__main__":
    unittest.main()
