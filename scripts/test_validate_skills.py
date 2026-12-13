"""Exercise the validator CLI against temporary repositories."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


VALIDATOR = Path(__file__).with_name("validate_skills.py")
SKILL = "skills/example-skill/SKILL.md"
FRONTMATTER = "---\nname: example-skill\ndescription: Use when testing skills.\n---\n"


class ValidateSkillsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.write(SKILL, FRONTMATTER)
        self.write("README.md", "[Skill](skills/example-skill/SKILL.md#overview)\n")
        self.write("CONTRIBUTING.md", "# Contributing\n")
        self.write(".claude-plugin/plugin.json", "{}\n")
        self.write(".cursor-plugin/plugin.json", "{}\n")

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def run_validator(self):
        return subprocess.run(
            [sys.executable, str(VALIDATOR), "--root", str(self.root)],
            capture_output=True,
            text=True,
            check=False,
        )

    def assert_problem(self, location, message):
        result = self.run_validator()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(f"{location}: {message}", result.stdout)
        self.assertTrue(result.stdout.splitlines()[-1].endswith("1 problem(s)."))

    def test_good_skill(self):
        self.write(SKILL, FRONTMATTER + "[Notes][notes]\n\n[notes]: <references/my notes.md>\n")
        self.write("skills/example-skill/references/my notes.md", "# Notes\n")
        self.write(
            "CONTRIBUTING.md",
            "[Web](https://example.com/) [Email](mailto:user@example.com) [Here](#anchor)\n"
            "`[literal](not-a-link.md)`\n\n```md\n[example](not-a-link.md)\n```\n",
        )
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 1)

    def test_name_mismatch(self):
        self.write(SKILL, FRONTMATTER.replace("name: example-skill", "name: wrong-name"))
        self.assert_problem(f"{SKILL}:2", "name must match directory 'example-skill'")

    def test_invalid_name(self):
        self.write("skills/Invalid--name/SKILL.md", FRONTMATTER.replace("example-skill", "Invalid--name"))
        self.assert_problem("skills/Invalid--name/SKILL.md:2", "name must be")

    def test_missing_description(self):
        self.write(SKILL, "---\nname: example-skill\n---\n")
        self.assert_problem(f"{SKILL}:1", "missing description")

    def test_overlong_description(self):
        self.write(SKILL, FRONTMATTER.replace("Use when testing skills.", "x" * 1025))
        self.assert_problem(f"{SKILL}:3", "description must be 1..1024 characters")

    def test_folded_description(self):
        self.write(SKILL, "---\nname: 'example-skill'\ndescription: >-\n  Use when\n  testing skills.\n---\n")
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_broken_link(self):
        self.write("README.md", '# Links\n[Missing](./gone.md#where "Optional title")\n')
        self.assert_problem("README.md:2", "broken relative link './gone.md#where'")

    def test_broken_reference_link_in_nested_skill_doc(self):
        name = "skills/example-skill/references/notes.md"
        self.write(name, "[Missing][missing]\n\n[missing]: ../gone.md\n")
        self.assert_problem(f"{name}:3", "broken relative link '../gone.md'")

    def test_link_to_directory_is_not_a_file(self):
        self.write("CONTRIBUTING.md", "[Directory](skills/example-skill/)\n")
        self.assert_problem("CONTRIBUTING.md:1", "broken relative link 'skills/example-skill/'")

    def test_bad_json(self):
        for manifest in (".claude-plugin/plugin.json", ".cursor-plugin/plugin.json"):
            with self.subTest(manifest=manifest):
                self.write(manifest, '{\n  "broken":\n}\n')
                self.assert_problem(f"{manifest}:3", "invalid JSON")
                self.write(manifest, "{}\n")


if __name__ == "__main__":
    unittest.main()
