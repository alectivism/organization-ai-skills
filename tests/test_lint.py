"""Tests for the personal-writing-style linter."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "org-content/skills/personal-writing-style/scripts/lint.py")
spec = importlib.util.spec_from_file_location("personal_lint", SCRIPT)
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)


def found(text, **kw):
    return [(level, what) for _, level, what, _ in lint.lint(text, **kw)]


class Findings(unittest.TestCase):
    def assertFlags(self, text, level, start, **kw):
        hits = found(text, **kw)
        self.assertTrue(any(l == level and w.startswith(start) for l, w in hits), f"{text!r} -> {hits}")

    def assertClean(self, text, **kw):
        self.assertEqual(found(text, **kw), [], text)

    def test_ordinary_messages_are_clean(self):
        for text in [
            "Hi Maya,\n\nThe invoice is ready. Can you check the total on page 2 by Friday?\n\nThanks,\nSam",
            "Thanks! Talk soon.",
            "We moved the launch from March 3 to March 10 because the printer lost our order.",
            "- **Owner:** Maya\n- **Due:** Friday",
            "If you can, call Maya and ask about the room.",
            "Open the file, then send it to Maya and the rest of the team.",
            "She is not in the office today, but Sam is.",
        ]:
            self.assertClean(text)

    def test_dashes(self):
        self.assertFlags("The plan \u2014 the new one \u2014 is ready.", "fix", "em dash")
        self.assertClean("- **Owner** \u2014 Maya")
        self.assertFlags("- **Owner** \u2014 Maya", "fix", "em dash", strict_dashes=True)
        self.assertClean("The plan \u2014 the new one \u2014 is ready.", allow_em_dashes=True)
        self.assertFlags("The plan \u2013 the new one.", "fix", "en dash")
        self.assertClean("The 2024\u20132026 plan is ready.")
        self.assertFlags("The plan -- the new one.", "fix", "double hyphen")

    def test_words_match_their_endings_but_not_surnames_or_addresses(self):
        self.assertFlags("We are leveraging the list.", "fix", "overused word: leverage")
        self.assertFlags("It fostered trust.", "fix", "overused word: foster")
        self.assertFlags("Foster a habit of asking.", "fix", "overused word: foster")
        self.assertClean("Please ask Dana Foster about the room.")
        self.assertClean("The page is at https://example.com/landscape/robust for now.")
        self.assertClean("Run `leverage --now` to start.")
        self.assertFlags("The robust version is ready.", "consider", "overused word: robust")
        self.assertFlags("That aligns with the budget.", "consider", "overused word: align with")

    def test_intensifiers_leave_statistics_alone(self):
        self.assertFlags("Sales rose significantly.", "fix", "intensifier")
        self.assertClean("The groups differed significantly (p < 0.05).")

    def test_filler_and_candor(self):
        self.assertFlags("We met in order to decide.", "fix", "filler")
        self.assertFlags("It\u2019s worth noting that the room is small.", "fix", "filler")
        self.assertFlags("Honestly, the room is small.", "fix", "candor marker")

    def test_antithesis(self):
        self.assertFlags("It is not only fast but also cheap.", "fix", "antithesis")
        self.assertFlags("There is no vendor pitch, just notes.", "fix", "antithesis")
        self.assertFlags("This isn't a tool, it's a movement.", "consider", "antithesis")
        self.assertFlags("The report is not a summary. It's a plan.", "consider", "antithesis")

    def test_clipped_fragments(self):
        self.assertFlags("Eight pages. Two ways in.", "fix", "clipped fragments")
        self.assertFlags("## One source. Two doors.", "fix", "clipped fragments")
        self.assertClean("Eight pages, and two ways to read them.")
        self.assertClean("We asked Maya and Sam to agree on\na date. The team left early.")
        self.assertClean("- The first item runs on to\n  a date. The team left.")

    def test_repeated_openers_cross_wrapped_lines(self):
        text = "The team met. The team agreed on\na date. The team left early."
        self.assertFlags(text, "consider", "repeated opener")
        self.assertEqual([h[0] for h in lint.lint("Hello Maya, one note.\n\n" + text)], [3])
        self.assertClean("`a.py` needs Python here. `b.py` needs Node here. `c.py` needs nothing at all.")
        self.assertClean("The team met. They agreed on a date. The room was cold.")
        self.assertClean("- Send the file today\n- Send the note today\n- Send the bill today")

    def test_serial_comma(self):
        self.assertFlags("Bring the apples, pears and plums.", "consider", "serial comma")
        self.assertClean("Bring the apples, pears, and plums.")
        self.assertFlags("We need chairs, tables, a screen and two mics.", "consider", "serial comma")
        self.assertClean("When you arrive, ask Maya and Sam.")
        self.assertClean("Take the front door, not the side or back.")
        self.assertClean("Use the hall for lunch, with coffee and tea.")

    def test_vague_sources_and_tails(self):
        self.assertFlags("Experts believe the market will grow.", "consider", "vague attribution")
        self.assertClean("Research shows that 41% of buyers wait.")
        self.assertFlags("We moved the date, ensuring alignment.", "consider", "-ing tail")

    def test_pasted_from_a_chat(self):
        for text in ["I hope this helps", "Dear [Your Name],", "As an AI, I cannot say.", "Due 2026-XX-XX.",
                     "See https://example.com/?utm_source=chatgpt.com", "The rate rose turn0search3 last year."]:
            self.assertFlags(text, "fix", "pasted from a chat")
        self.assertClean("She works as an AI program lead.")

    def test_arrow_only_in_sentences(self):
        self.assertFlags("Open the file \u2192 press save.", "fix", "arrow")
        self.assertClean("- Excel \u2192 PowerPoint")
        self.assertClean("Go to Settings \u2192 **Plugins** \u2192 Add.")

    def test_skips(self):
        self.assertClean("```\nleverage\n```\n~~~\ndelve\n```\n~~~")
        self.assertClean("---\nname: x\ndescription: leverage\n---\nThe room is small.")
        self.assertFlags("---\n\nWe leverage it.\n\n---", "fix", "overused word")
        self.assertClean("<!-- no-lint -->\nWe leverage it.")

    def test_every_word_and_pattern_in_the_rules_file_can_match(self):
        with open(lint.RULES_FILE, encoding="utf-8") as fh:
            raw = json.load(fh)
        for key in ("always_replace", "consider", "empty_intensifiers", "candor_markers"):
            for word in raw[key]:
                self.assertTrue(found(f"We saw {word} here today."), word)


class CommandLine(unittest.TestCase):
    def run_lint(self, *args, text=""):
        done = subprocess.run([sys.executable, SCRIPT, *args], input=text, capture_output=True, text=True,
                              encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        return done.returncode, done.stderr

    def test_exit_codes(self):
        self.assertEqual(self.run_lint("--stdin", text="The room is small.")[0], 0)
        self.assertEqual(self.run_lint("--stdin", text="We leverage it.")[0], 1)
        code, err = self.run_lint("--stdin", text="The robust version is ready.")
        self.assertEqual(code, 0)
        self.assertIn("to consider", err)
        code, err = self.run_lint("/no/such/draft.md")
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", err)

    def test_own_word_list_and_switched_off_checks(self):
        with tempfile.TemporaryDirectory() as folder:
            rules = os.path.join(folder, "rules.json")
            with open(rules, "w", encoding="utf-8") as fh:
                json.dump({"always_replace": ["circle back"], "off": ["clipped fragments"]}, fh)
            self.assertEqual(self.run_lint("--rules", rules, text="Two pages. One plan.")[0], 0)
            code, err = self.run_lint("--rules", rules, text="Let's circle back on Friday.")
            self.assertEqual(code, 1)
            self.assertIn("circle back", err)
            with open(rules, "w", encoding="utf-8") as fh:
                fh.write("{not json")
            code, err = self.run_lint("--rules", rules, text="x")
            self.assertEqual(code, 2)
            self.assertNotIn("Traceback", err)


if __name__ == "__main__":
    unittest.main()
