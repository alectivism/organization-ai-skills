"""Tests for the Codex agent installer, with a made-up model catalog."""
import glob
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest

SKILL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     "org-agents-gpt/skills/subagent-delegation")
TEMPLATES = sorted(glob.glob(os.path.join(SKILL, "assets/codex-agents/*.toml")))


def model(slug, priority, visibility="list", upgrade=None):
    return {"slug": slug, "priority": priority, "visibility": visibility, "upgrade": upgrade}


class Installer(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = folder.name
        self.agents = os.path.join(self.home, "agents")

    def catalog(self, *models):
        with open(os.path.join(self.home, "models_cache.json"), "w") as fh:
            json.dump({"models": models}, fh)

    def install(self, *args, path=None):
        env = dict(os.environ, CODEX_HOME=self.home)
        if path:
            env["PATH"] = path
        return subprocess.run(["/bin/bash", os.path.join(SKILL, "scripts/install-codex-agents.sh"), *args],
                              env=env, capture_output=True, text=True)

    def pinned(self, name):
        with open(os.path.join(self.agents, name + ".toml")) as fh:
            return re.search(r'^model = "(.*)"', fh.read(), re.M).group(1)

    @unittest.skipUnless(shutil.which("jq"), "needs jq")
    def test_picks_the_newest_version_in_each_family(self):
        self.catalog(model("gpt-6-astra", 1), model("gpt-6.2-astra", 9), model("gpt-7-astra", 0, "hide"),
                     model("gpt-6.10-sol", 5), model("gpt-6.9-sol", 1), model("gpt-6-luna", 3))
        done = self.install()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(f"installed={len(TEMPLATES)} skipped=0", done.stdout)
        self.assertEqual(self.pinned("sol-reviewer"), "gpt-6.2-astra")
        self.assertEqual(self.pinned("org-verifier"), "gpt-6.10-sol")
        self.assertEqual(self.pinned("org-bulk-worker"), "gpt-6-luna")

    @unittest.skipUnless(shutil.which("jq"), "needs jq")
    def test_never_overwrites_and_sync_changes_only_the_model(self):
        self.catalog(model("gpt-6-sol", 1))
        self.install()
        mine = os.path.join(self.agents, "org-researcher.toml")
        with open(mine, "a") as fh:
            fh.write("# my note\n")
        self.catalog(model("gpt-6.2-sol", 1))
        self.assertIn("installed=0", self.install().stdout)
        self.assertEqual(self.pinned("org-researcher"), "gpt-6-sol")
        self.install("--sync")
        self.assertEqual(self.pinned("org-researcher"), "gpt-6.2-sol")
        with open(mine) as fh:
            self.assertIn("# my note", fh.read())

    def test_without_a_catalog_or_jq_it_installs_the_shipped_names(self):
        self.assertIn("no model catalog" if shutil.which("jq") else "jq is not installed", self.install().stdout)
        tools = os.path.join(self.home, "bin")
        os.mkdir(tools)
        for tool in ("dirname", "basename", "mkdir", "grep", "sed", "mktemp", "cp", "cat", "ln", "rm"):
            os.symlink(shutil.which(tool), os.path.join(tools, tool))
        shutil.rmtree(self.agents)
        done = self.install(path=tools)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("jq is not installed", done.stdout)
        self.assertEqual(self.pinned("org-verifier"), "gpt-6.2-sol")

    def test_templates_are_complete(self):
        for path in TEMPLATES:
            with open(path) as fh:
                text = fh.read()
            name = os.path.basename(path)[:-5]
            self.assertRegex(text, r"(?m)^# codex-tier: (frontier|standard|fast) ", name)
            self.assertIn(f'name = "{name}"', text)
            self.assertEqual(text.count('"""'), 2, name)


if __name__ == "__main__":
    unittest.main()
