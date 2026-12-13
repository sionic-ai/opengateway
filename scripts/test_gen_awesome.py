"""Exercise the generator CLI in an isolated repository fixture."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("gen_awesome.py")
GUIDE = "skills/opengateway-coding-agents/references/setup.md"


class AwesomeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        script = self.root / "scripts" / SCRIPT.name
        script.parent.mkdir()
        shutil.copyfile(SCRIPT, script)
        (self.root / "awesome").mkdir()
        self.apps = self.root / "awesome/apps.json"
        self.readme = self.root / "awesome/README.md"
        guide = self.root / GUIDE
        guide.parent.mkdir(parents=True)
        guide.write_text("## Example (BYOK)\n\n```md\n## Not an anchor\n```\n", encoding="utf-8")
        (self.root / "packages/provider").mkdir(parents=True)
        self.external = dict(
            name="Zeta", url="https://zeta.example/", category="editor",
            format="openai-chat", setup=f"../{GUIDE}#example-byok",
            source="https://zeta.example/docs/custom-endpoint",
        )
        self.local = dict(
            name="SDK", url="../packages/provider", category="framework",
            format="openai-chat", setup=None,
        )

    def write_apps(self, entries):
        self.apps.write_text(json.dumps(entries), encoding="utf-8")

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "../scripts/gen_awesome.py", *args],
            cwd=self.root / "awesome", capture_output=True, text=True,
        )

    def test_valid_list_renders_deterministically(self):
        alpha = dict(self.external, name="alpha", setup=None)
        entries = [self.local, self.external, alpha]
        self.write_apps(entries)
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        output = self.readme.read_bytes()
        text = output.decode("utf-8")
        self.assertLess(text.index("## Editors"), text.index("## Frameworks"))
        self.assertLess(text.index("[alpha]"), text.index("[Zeta]"))
        self.assertIn(f"[Setup]({self.external['setup']})", text)
        self.assertIn(f"[Upstream docs]({alpha['source']})", text)
        self.assertIn("[SDK](../packages/provider)", text)
        self.write_apps(list(reversed(entries)))
        result = self.run_cli("--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.readme.read_bytes(), output)

    def test_invalid_apps_fail_check_without_touching_output(self):
        cases = [
            ({"apps": []}, "JSON array"),
            ([42], "object"),
            ([dict(self.external, category="unknown")], "category"),
            ([dict(self.external, format="unknown")], "format"),
            ([self.external, dict(self.external, name="zeta")], "duplicate name"),
            ([dict(self.external, url="http://zeta.example/")], "HTTPS"),
            ([dict(self.external, url="https:///no-host")], "HTTPS"),
            ([dict(self.external, setup="../missing.md#example")], "setup"),
            ([dict(self.external, setup=f"../{GUIDE}#wrong")], "setup"),
            ([dict(self.external, setup=f"../{GUIDE}#not-an-anchor")], "setup"),
            ([dict(self.external, source=None)], "source"),
            ([dict(self.local, url="../packages/missing")], "packages directory"),
        ]
        self.readme.write_bytes(b"unchanged\n")
        for entries, message in cases:
            with self.subTest(entries=entries):
                self.write_apps(entries)
                result = self.run_cli("--check")
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(message, result.stderr)
                self.assertEqual(self.readme.read_bytes(), b"unchanged\n")

    def test_malformed_json_fails_check(self):
        self.apps.write_text("[", encoding="utf-8")
        result = self.run_cli("--check")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("apps.json", result.stderr)

    def test_missing_and_stale_readme_fail_check_without_writing(self):
        self.write_apps([self.external])
        result = self.run_cli("--check")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("stale", result.stderr)
        self.assertFalse(self.readme.exists())
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.write_apps([dict(self.external, name="Renamed")])
        previous = self.readme.read_bytes()
        result = self.run_cli("--check")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("stale", result.stderr)
        self.assertEqual(self.readme.read_bytes(), previous)
