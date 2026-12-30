"""Tests for scripts/validate.py: plant one problem at a time in a copy of the repo."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:
    import yaml  # noqa: F401
except ImportError:
    yaml = None


@unittest.skipUnless(yaml, "needs PyYAML")
class Validate(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = os.path.join(folder.name, "repo")
        shutil.copytree(ROOT, self.repo, ignore=shutil.ignore_patterns(".git", "__pycache__", "tests"))
        self.names = os.path.join(folder.name, "names.txt")

    def check(self, *args):
        done = subprocess.run([sys.executable, os.path.join(self.repo, "scripts/validate.py"), *args],
                              capture_output=True, text=True)
        self.assertNotIn("Traceback", done.stderr)
        return done.returncode, done.stdout

    def add(self, path, text):
        with open(os.path.join(self.repo, path), "a", encoding="utf-8") as fh:
            fh.write(text)

    def assertFinds(self, what, *args):
        code, out = self.check(*args)
        self.assertEqual(code, 1, out)
        self.assertIn(what, out)

    def test_the_repo_is_clean(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_files_a_skill_names(self):
        skill = "org-build/skills/ui-design/SKILL.md"
        self.add(skill, "\nRun `${CLAUDE_SKILL_DIR}/scripts/paint.py`, see `references/nope.md` and [x](../../README.md).\n")
        code, out = self.check()
        self.assertEqual(code, 1)
        for ref in ("scripts/paint.py", "references/nope.md", "../../README.md"):
            self.assertIn(f"{skill} -> {ref}", out)

    def test_frontmatter_keys_an_upload_accepts(self):
        path = os.path.join(self.repo, "org-build/skills/ui-design/SKILL.md")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        for old, new, why in [("metadata:\n  status: ready", "status: ready", "'status' is not allowed"),
                              ("description: ", "description: <b> ", "ANGLE BRACKETS")]:
            with self.subTest(why):
                self.assertIn(old, text)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text.replace(old, new, 1))
                self.assertFinds(why)

    def test_plugin_root_does_not_work_for_a_skill_installed_alone(self):
        self.add("org-build/skills/ui-design/SKILL.md", "\n${CLAUDE_PLUGIN_ROOT}/x\n")
        self.assertFinds("CLAUDE_PLUGIN_ROOT")

    def test_versions_agree(self):
        path = os.path.join(self.repo, "org-build/.claude-plugin/plugin.json")
        with open(path) as fh:
            manifest = json.load(fh)
        manifest["version"] = "9.9.9"
        with open(path, "w") as fh:
            json.dump(manifest, fh)
        self.assertFinds("9.9.9")

    def test_private_content(self):
        for text, why in [
            ("mail maya" + "@acme-corp.com", "email"),
            ("open /Users/" + "maya/notes", "home folder"),
            ("call 212 555" + " 0142", "phone number"),
            ("key ghp_" + "a" * 36, "a key"),
            ("run it with --dangerously" + "-skip-permissions", "permission prompts"),
        ]:
            with self.subTest(text):
                path = os.path.join(self.repo, "planted.md")
                with open(path, "w") as fh:
                    fh.write(text + "\n")
                self.assertFinds(why, "--leaks")
        os.remove(path)
        with open(self.names, "w") as fh:
            fh.write("Acme Robotics\nMaya Okafor\n\n")
        self.assertEqual(self.check("--leaks", "--names", self.names)[0], 0)
        self.add(".github/workflows/validate.yml", "\n# ask maya okafor about acme_robotics\n")
        code, out = self.check("--leaks", "--names", self.names)
        self.assertEqual(code, 1)
        self.assertIn("'maya okafor'", out)
        self.assertIn("'acme_robotics'", out)


if __name__ == "__main__":
    unittest.main()
