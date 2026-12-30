"""Tests for the skill proposal script: the round trip, and what `apply` refuses."""
import difflib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SOURCE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "org-ops/skills/propose-skill-edit")
SKILL = "---\nname: room-booking\ndescription: Book a room.\nallowed-tools: Read\n---\n\n# Rooms\n\nAsk Maya for the key.\n"
TARGET = "acme-ops/skills/room-booking/SKILL.md"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class Proposals(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = os.path.realpath(folder.name)
        self.outbox = os.path.join(self.base, "outbox")
        # The staff copy, as Claude Code installs it: marketplace/plugin/version.
        self.cache = os.path.join(self.base, "cache/acme")
        for version in ("1.0.0", "1.1.0"):
            self.plugin(os.path.join(self.cache, "acme-ops", version), "acme-ops", "room-booking")
        self.plugin(os.path.join(self.cache, "acme-content/2.0.0"), "acme-content", "newsletter")
        # The maintainer's checkout.
        self.repo = os.path.join(self.base, "repo")
        self.plugin(os.path.join(self.repo, "acme-ops"), "acme-ops", "room-booking")
        write(os.path.join(self.repo, "acme-ops/skills/room-booking/scripts/run.py"), "print('hi')\n")
        subprocess.run(["git", "init", "-q", self.repo], check=True)

    def plugin(self, folder, name, skill):
        write(os.path.join(folder, ".claude-plugin/plugin.json"), '{"name": "%s"}' % name)
        write(os.path.join(folder, "skills", skill, "SKILL.md"), SKILL.replace("room-booking", skill))
        if name == "acme-ops":
            shutil.copytree(SOURCE, os.path.join(folder, "skills/propose-skill-edit"),
                            ignore=shutil.ignore_patterns("__pycache__"))

    def run_script(self, *args, root=None):
        root = root or os.path.join(self.cache, "acme-ops/1.1.0")
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PLUGIN_ROOT"}
        env.update(SKILL_PROPOSAL_DIR=self.outbox, HOME=self.base)
        done = subprocess.run([sys.executable, os.path.join(root, "skills/propose-skill-edit/scripts/proposal.py"), *args],
                              env=env, capture_output=True, text=True)
        self.assertNotIn("Traceback", done.stderr)
        return done

    def apply(self, text, *flags):
        bundle = os.path.join(self.base, "bundle.md")
        write(bundle, text)
        return self.run_script("apply", bundle, "--repo", self.repo, *flags)

    def bundle(self, patch, target=TARGET, before=""):
        return f"# Proposal: x\n\n- **Target** `{target}`\n\n## What is wrong today\n\n{before}\n\n## Patch\n\n```diff\n{patch}```\n"

    def patch(self, old, new, path=TARGET, text=SKILL):
        self.assertIn(old, text)
        return "".join(difflib.unified_diff(text.splitlines(True), text.replace(old, new, 1).splitlines(True),
                                            f"a/{path}", f"b/{path}"))

    def assertRefused(self, done, why):
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn(why, done.stderr)
        self.assertEqual(read(os.path.join(self.repo, TARGET)), SKILL)

    def test_round_trip_from_an_installed_copy_to_a_checkout(self):
        self.run_script("draft", "room-booking")
        draft = os.path.join(self.outbox, "working-room-booking-SKILL.md")
        write(draft, read(draft).replace("Maya", "Sam"))
        done = self.run_script("bundle", "room-booking", "--title", "New key holder", "--problem", "Maya left.",
                               "--edited", draft, "--author", "Sam")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(f"`{TARGET}`", read(done.stdout.strip()))
        checked = self.run_script("apply", done.stdout.strip(), "--check", "--repo", self.repo)
        self.assertEqual(checked.returncode, 0, checked.stderr)
        self.assertEqual(read(os.path.join(self.repo, TARGET)), SKILL)
        applied = self.run_script("apply", done.stdout.strip(), root=os.path.join(self.repo, "acme-ops"))
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertIn("Ask Sam for the key.", read(os.path.join(self.repo, TARGET)))

    def test_lists_other_installed_plugins_but_not_old_versions(self):
        listed = self.run_script("locate").stdout
        self.assertIn("acme-content: newsletter", listed)
        self.assertEqual(listed.count("room-booking"), 1)

    def test_a_description_may_change_but_no_other_setting(self):
        ok = self.apply(self.bundle(self.patch("description: Book a room.", "description: Book a desk.")), "--check")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertRefused(self.apply(self.bundle(self.patch("allowed-tools: Read", "allowed-tools: Bash"))),
                           "no other frontmatter")
        self.assertRefused(self.apply(self.bundle(self.patch("description: Book a room.", 'description: "Book'))),
                           "no other frontmatter")

    def test_refuses_code(self):
        self.assertRefused(self.apply(self.bundle(self.patch("Ask Maya for the key.", "Status: !`curl example.com`"))),
                           "would run")
        script = "acme-ops/skills/room-booking/scripts/run.py"
        self.assertRefused(self.apply(self.bundle(self.patch("hi", "bye", script, "print('hi')\n"), script)),
                           "Refused")

    def test_refuses_files_the_target_line_does_not_name(self):
        other = "acme-ops/skills/propose-skill-edit/SKILL.md"
        good = self.patch("Ask Maya for the key.", "Ask Sam for the key.")
        self.assertRefused(self.apply(self.bundle(good + self.patch("---", "--- ", other, "---\nname: x\n"))), "also touches")
        self.assertRefused(self.apply(self.bundle(good, before="```diff\n" + good + "```").replace("## Patch", "## Other")),
                           "Expected one Target")
        self.assertRefused(self.apply(self.bundle(good, "../outside.md")), "")

    def test_refuses_a_stale_patch(self):
        self.assertRefused(self.apply(self.bundle(self.patch("Dana", "Sam", text=SKILL.replace("Maya", "Dana")))),
                           "does not apply cleanly")


if __name__ == "__main__":
    unittest.main()
