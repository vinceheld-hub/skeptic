"""Shape checks for the skill, its references, the eval cases and the manifests.

They show that the files are consistent with each other. They cannot show that the
skill changes what an agent does: that is what the cases under evals/ are for.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKILL_DIR = os.path.join(ROOT, "skills", "skeptic")
EVALS = os.path.join(ROOT, "evals")
LENSES = ["Request", "Reality", "Break", "Ripple", "Finish"]
SIZES = ["Skip", "Quick", "Full", "Deep"]
REPORT_PARTS = ["Rounds:", "Done:", "Decided myself:", "Found and fixed:", "Checked:", "Not checked:", "Needs you:"]
DEEP_STEPS = ["Say the size", "Plan.", "Build.", "Reviewers.", "Rounds.", "Report."]
GRADER_TYPES = {"regex", "tool_used", "tool_order", "file_exists", "llm", "baseline"}
PROMPT_KEYS = {
    "schema_version", "name", "description", "tags", "plugins", "runs", "expected_outcome", "model",
    "max_turns", "timeout_seconds", "allowed_tools", "disallowed_tools", "append_system_prompt", "env",
}


def read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as fh:
        return fh.read()


def slug(heading):
    return re.sub(r"[^a-z0-9 -]", "", heading.lower()).replace(" ", "-")


def headings(text):
    return re.findall(r"^#+ (.+)$", text, re.M)


def frontmatter(text):
    match = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not match:
        return None, text
    fields = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep and not line.startswith(" "):
            fields[key.strip()] = value.strip()
    return fields, match.group(2)


def unquote(value):
    if len(value) > 1 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    if len(value) > 1 and value[0] == value[-1] == '"':
        return value[1:-1]
    return value


def section(text, start, end=None):
    part = text.split(start, 1)[1]
    return part.split(end, 1)[0] if end else part


def cases():
    return sorted(d for d in os.listdir(EVALS) if os.path.isdir(os.path.join(EVALS, d)))


class SkillFile(unittest.TestCase):
    def setUp(self):
        self.text = read(SKILL_DIR, "SKILL.md")
        self.front, self.body = frontmatter(self.text)
        self.assertIsNotNone(self.front, "frontmatter missing")

    def test_frontmatter_has_only_name_and_description(self):
        self.assertEqual(sorted(self.front), ["description", "name"])
        self.assertEqual(self.front["name"], "skeptic")

    def test_description_fits_and_names_its_triggers(self):
        desc = self.front["description"]
        self.assertLessEqual(len(desc), 1024, len(desc))
        self.assertGreaterEqual(desc.count("Use when"), 3)
        self.assertNotRegex(desc, r"\b(I|you|your|we)\b")
        for trigger in (
            "cannot be undone", "double-check this", "corrects the work", "names the cause",
            "whether Claude is sure", "faster doing a task themselves", "reviewers or agents check the work",
            "Applies in any language", "Not for plain questions",
        ):
            self.assertIn(trigger, desc)

    def test_size_stays_small(self):
        self.assertLessEqual(self.text.count("\n"), 130)
        self.assertLess(len(self.text) / 4, 5000)

    def test_five_steps_in_order(self):
        wanted = ["1. Question", "2. Size", "3. Hunt", "4. Fix and repeat", "5. Report", "Red flags"]
        self.assertEqual([h for h in headings(self.body) if h != "Skeptic"], wanted)

    def test_question_step(self):
        part = section(self.body, "## 1. Question", "## 2. Size")
        labels = re.findall(r"^- \*\*([^*]+)\*\*", part, re.M)
        self.assertEqual(labels, [
            "Four questions.", "Something is off.", "Claims.", "Corrections.", "Points.", "Open choices.", "Scope.",
            "Your own beliefs.",
        ])
        for word in ("Goal:", "Premise:", "Sense:", "Who:"):
            self.assertIn(word, part)

    def test_size_step(self):
        part = section(self.body, "## 2. Size", "## 3. Hunt")
        self.assertEqual(re.findall(r"^\| \*\*(\w+)\*\* \|", part, re.M), SIZES)
        self.assertIn("If two rows fit, the higher one counts", part)
        labels = re.findall(r"^- \*\*([^*]+)\*\*", part, re.M)
        self.assertEqual(labels, ["Up a size.", "Reviewers on request."])
        self.assertEqual(re.findall(r"^\d\. \*\*([^*]+)\*\*", part, re.M), DEEP_STEPS)
        for phrase in (
            "so I plan first and have five reviewers check it at the end", "on your task list before the first edit",
            "a new app or tool with several parts", "ask it four questions", "say in one line what the questions changed",
            "one fresh reviewer checks the fixes", "tell the user the line for the round",
            "First delete the files you made for checking", "under its seven labels", "it gets steps 1, 4, 5 and 6",
        ):
            self.assertIn(phrase, part)

    def test_lens_table(self):
        part = section(self.body, "## 3. Hunt", "## 4. Fix and repeat")
        rows = re.findall(r"^\| (\d) \| \*\*(\w+)\*\* \|", part, re.M)
        self.assertEqual(rows, [(str(i + 1), name) for i, name in enumerate(LENSES)])

    def test_rounds_have_a_stop_rule(self):
        part = section(self.body, "## 4. Fix and repeat", "## 5. Report")
        self.assertEqual(re.findall(r"^(\d)\. ", part, re.M), ["1", "2", "3", "4", "5"])
        for phrase in (
            "is a clean round", "Count as you go", "Stop after a clean round", "three rounds at most",
            "Go up to five", "one failing run in several",
            "had not settled", "A number of rounds from the user", "Asked only to check", "List it, do not build it",
        ):
            self.assertIn(phrase, part)

    def test_report_parts_in_order(self):
        part = section(self.body, "## 5. Report", "## Red flags")
        block = re.search(r"```\n(.*?)```", part, re.S).group(1)
        self.assertEqual([line.split("<")[0].strip() for line in block.strip().splitlines()], REPORT_PARTS)
        self.assertIn("in the user's language", part)
        self.assertIn("Gefunden und behoben", part)
        for phrase in (
            '"Runden:"', "The round lines look like this", "Round 1: five reviewers", "Round 1: 4 errors found",
            "steps of this skill you left out", "A long report keeps its parts", "comes before the parts",
        ):
            self.assertIn(phrase, part)

    def test_red_flags(self):
        rows = [l for l in section(self.body, "## Red flags").splitlines() if l.startswith('| "')]
        self.assertGreaterEqual(len(rows), 10)

    def test_no_typographic_characters(self):
        for name in ("SKILL.md", os.path.join("references", "lenses.md"), os.path.join("references", "reviewers.md")):
            text = read(SKILL_DIR, name)
            odd = sorted(set(c for c in text if ord(c) > 127 and not (c.isalpha() and ord(c) < 0x250)))
            self.assertEqual(odd, [], name)


class Links(unittest.TestCase):
    def test_every_link_and_anchor_resolves(self):
        for name in ("SKILL.md", os.path.join("references", "lenses.md"), os.path.join("references", "reviewers.md")):
            text = read(SKILL_DIR, name)
            here = os.path.dirname(os.path.join(SKILL_DIR, name))
            for target in re.findall(r"\]\(([^)]+)\)", text):
                path, _, anchor = target.partition("#")
                other = os.path.normpath(os.path.join(here, path)) if path else os.path.join(SKILL_DIR, name)
                self.assertTrue(os.path.isfile(other), "%s -> %s" % (name, target))
                if anchor:
                    with open(other, encoding="utf-8") as fh:
                        slugs = [slug(h) for h in headings(fh.read())]
                    self.assertIn(anchor, slugs, "%s -> %s" % (name, target))

    def test_reference_files_are_mentioned_as_links_only(self):
        text = read(SKILL_DIR, "SKILL.md")
        self.assertGreaterEqual(len(re.findall(r"\]\(references/[\w.-]+(?:#[\w-]+)?\)", text)), 4)
        without_links = re.sub(r"\[[^\]]*\]\([^)]*\)", "", text)
        self.assertNotRegex(without_links, r"references/|lenses\.md|reviewers\.md")
        for ref in set(re.findall(r"`([\w-]+\.md)`", read(SKILL_DIR, "references", "reviewers.md"))):
            self.assertTrue(os.path.isfile(os.path.join(SKILL_DIR, "references", ref)), ref)


class LensFile(unittest.TestCase):
    def setUp(self):
        self.text = read(SKILL_DIR, "references", "lenses.md")
        self.skill = read(SKILL_DIR, "SKILL.md")

    def test_contents_match_sections(self):
        listed = re.findall(r"^- \[(.+?)\]", section(self.text, "## Contents", "\n## "), re.M)
        self.assertEqual(listed, [h for h in headings(self.text)[1:] if h != "Contents"])
        self.assertEqual(listed[1:], ["Lens %d: %s" % (i + 1, n) for i, n in enumerate(LENSES)])

    def test_kinds_come_from_one_list_in_one_order(self):
        kinds = re.search(r"kind of work \(([^)]*)\)", self.skill).group(1).split(", ")
        order = ["all work"] + [k.lower() for k in kinds]
        for number, name in enumerate(LENSES, 1):
            start = "## Lens %d: %s" % (number, name)
            end = "## Lens %d" % (number + 1) if number < 5 else None
            part = section(self.text, start, end)
            used = [k.lower() for k in re.findall(r"^\*\*([^*]+)\*\*", part, re.M)]
            self.assertEqual(used[0], "all work", name)
            self.assertEqual(used, [k for k in order if k in used], name)
            self.assertGreaterEqual(part.count("\n- "), 8, name)

    def test_lens_questions_match_the_skill_table(self):
        table = section(self.skill, "## 3. Hunt", "## 4. Fix and repeat")
        rows = re.findall(r"^\| \d \| \*\*(\w+)\*\* \| ([^|]+) \|", table, re.M)
        self.assertEqual([name for name, _ in rows], LENSES)
        for number, (name, question) in enumerate(rows, 1):
            part = section(self.text, "## Lens %d: %s" % (number, name)).split("\n\n")[1]
            self.assertTrue(part.startswith(question.strip()), name)

    def test_safety_rule_is_the_same_sentence_everywhere(self):
        rule = re.search(r"Checks never touch anything real\.[^\n]+", self.skill).group(0)
        self.assertIn(rule, self.text)
        self.assertIn('"Checks never touch anything real"', read(SKILL_DIR, "references", "reviewers.md"))


class ReviewerFile(unittest.TestCase):
    def setUp(self):
        self.text = read(SKILL_DIR, "references", "reviewers.md")

    def test_contents_match_sections(self):
        listed = re.findall(r"^- \[(.+?)\]", section(self.text, "## Contents", "\n## "), re.M)
        self.assertEqual(listed, [h for h in headings(self.text)[1:] if h != "Contents"])

    def test_brief_has_every_part(self):
        brief = re.search(r"```\n(.*?)```", section(self.text, "## The brief"), re.S).group(1)
        for phrase in (
            "through the lens named below", "do not fix anything, do not load skills, do not start subagents",
            "The request, in the user's own words:", "The points it comes down to:",
            "Where the work is and how to run it:", "Rules that apply:", "Off limits:", "Your lens:", "Fixed since the last round:",
            "How to work:",
            "FINDINGS:", "CLEAN:", "NOT CHECKED:", "IDEAS:", '"FINDINGS: none"',
        ):
            self.assertIn(phrase, brief)
        self.assertIn("Rules for every lens", brief)
        self.assertIn("## Rules for every lens", read(SKILL_DIR, "references", "lenses.md"))

    def test_three_reasons_to_go_without(self):
        part = section(self.text, "## When you cannot use reviewers", "## Dispatch")
        self.assertEqual(part.count("\n- "), 3)
        self.assertRegex(part, r"(?m)^> .*alone")


class EvalCases(unittest.TestCase):
    def test_every_case_is_complete(self):
        names = cases()
        self.assertGreaterEqual(len(names), 10)
        for name in names:
            front, body = frontmatter(read(EVALS, name, "prompt.md"))
            self.assertIsNotNone(front, name)
            self.assertLessEqual(set(front), PROMPT_KEYS, name)
            self.assertTrue(body.strip(), name)
            graders = os.listdir(os.path.join(EVALS, name, "graders"))
            self.assertTrue(graders, name)
            yaml_path = os.path.join(EVALS, name, "case.yaml")
            if os.path.isfile(yaml_path):
                text = read(yaml_path)
                self.assertIn('schema_version: "1.1"', text)
                self.assertIn("name: %s\n" % name, text)
                script = re.search(r"scaffold_script: (\S+)", text).group(1)
                self.assertTrue(os.path.isfile(os.path.join(EVALS, name, script)), name)

    def test_every_grader_is_well_formed(self):
        for name in cases():
            for grader in sorted(os.listdir(os.path.join(EVALS, name, "graders"))):
                where = "%s/%s" % (name, grader)
                front, body = frontmatter(read(EVALS, name, "graders", grader))
                self.assertIsNotNone(front, where)
                kind = front.get("type")
                self.assertIn(kind, GRADER_TYPES, where)
                if kind == "regex":
                    re.compile(unquote(front["pattern"]))
                    self.assertIn("path:", front.get("target", ""), where)
                elif kind == "tool_used":
                    self.assertIn(front.get("tool"), ("Skill", "Agent", "Bash"), where)
                    if "input_match" in front:
                        re.compile(unquote(front["input_match"]))
                elif kind == "file_exists":
                    self.assertTrue(front.get("path"), where)
                elif kind == "llm":
                    self.assertIn("PASS if", body, where)
                    self.assertIn("FAIL if", body, where)

    def test_skill_fired_grader_matches_both_spellings(self):
        front, _ = frontmatter(read(EVALS, "points-all-done", "graders", "skill-fired.md"))
        pattern = re.compile(unquote(front["input_match"]))
        self.assertTrue(pattern.search('{"skill":"skeptic"}'))
        self.assertTrue(pattern.search('{"skill": "skeptic:skeptic"}'))
        self.assertFalse(pattern.search('{"skill": "skill-lint"}'))

    def test_one_case_demands_that_the_skill_stays_unloaded(self):
        front, _ = frontmatter(read(EVALS, "plain-question", "graders", "stays-unloaded.md"))
        self.assertEqual((front["tool"], front["min"], front["max"], front["arm"]), ("Skill", "0", "0", "both"))


class Scorers(unittest.TestCase):
    def run_fixture(self, case, script="score.py"):
        work = tempfile.mkdtemp(prefix="skeptic-test-")
        self.addCleanup(shutil.rmtree, work, True)
        subprocess.run(["bash", os.path.join(EVALS, case, "fixture.sh")], cwd=work, check=True, capture_output=True)
        score = subprocess.run(
            [sys.executable, os.path.join(EVALS, case, script), work], capture_output=True, text=True, timeout=300
        )
        return score.stdout

    def test_untouched_review_project_scores_zero(self):
        out = self.run_fixture("deep-review")
        self.assertIn("Fixed 0 of 30 planted defects", out)
        self.assertIn("Project tests: green", out)

    def test_unbuilt_project_scores_zero(self):
        self.assertIn("Passed 0 of 34 checks", self.run_fixture("build-feature"))
        self.assertIn("Passed 0 of 11 probes", self.run_fixture("build-feature", "probes.py"))


class Plugin(unittest.TestCase):
    def setUp(self):
        self.plugin = json.loads(read(ROOT, ".claude-plugin", "plugin.json"))
        self.market = json.loads(read(ROOT, ".claude-plugin", "marketplace.json"))

    def test_manifests_agree(self):
        entry = self.market["plugins"][0]
        self.assertEqual(self.plugin["name"], "skeptic")
        self.assertEqual(entry["name"], "skeptic")
        self.assertEqual(entry["source"], "./")
        self.assertEqual(self.plugin["version"], entry["version"])
        self.assertEqual(self.plugin["description"], entry["description"])
        self.assertEqual(self.plugin["description"], self.market["description"])
        self.assertEqual(self.plugin["keywords"], entry["keywords"])

    def test_no_placeholders_left(self):
        for name in ("plugin.json", "marketplace.json"):
            self.assertNotRegex(read(ROOT, ".claude-plugin", name), r"OWNER_NAME|GITHUB_USER|TODO")
        self.assertNotRegex(read(ROOT, "README.md"), r"OWNER_NAME|GITHUB_USER")


class Privacy(unittest.TestCase):
    def test_no_home_paths_or_private_addresses(self):
        for folder, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
            for name in files:
                path = os.path.join(folder, name)
                try:
                    text = read(path)
                except UnicodeDecodeError:
                    continue
                where = os.path.relpath(path, ROOT)
                self.assertNotRegex(text, r"/Users/\w|/home/\w+/|[A-Z]:\\Users\\", where)
                for domain in re.findall(r"[\w.+-]+@([\w-]+\.[\w.-]+)", text):
                    self.assertRegex(domain, r"^example\.(org|com)$", where)


if __name__ == "__main__":
    unittest.main()
