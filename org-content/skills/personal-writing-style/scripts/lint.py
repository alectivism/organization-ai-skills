#!/usr/bin/env python3
"""Find the mechanical signs of AI writing in a draft.

  lint.py FILE                 check a file
  lint.py --stdin              check piped text
  lint.py --rules FILE ...     use another word list than lint-rules.json
  lint.py --strict ...         reject every em dash, even as a list separator
  lint.py --allow-em-dashes    for a sender whose real style uses them

Two kinds of finding. "Fix" findings exit 1. "Consider" findings have honest
uses, so they are printed and exit 0. A bad file or word list exits 2.

The word lists are in lint-rules.json beside this script. Its "off" list
switches a check off for a sender who really writes that way.

Skipped: fenced and inline code, web addresses (for word checks), YAML
frontmatter, and any file with <!-- no-lint --> in its first ten lines. One em dash is allowed as the separator in a list item or heading.

A finding is a prompt to look again, not proof of who wrote the text.

Rules partly adapted from the unslop skill in pstack (cursor/plugins, MIT,
Lauren Tan) and blader/humanizer (MIT, Siqi Chen); see THIRD-PARTY-LICENSES.md.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

RULES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lint-rules.json")
FIX, CONSIDER = "fix", "consider"

QUOTES = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"'})
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)(.*?)\1(?!`)")
URL = re.compile(r"https?://[^\s)>\]]+")
LIST_OR_HEADING = re.compile(r"^\s*(?:[-*+]\s|\d+[.)]\s|#|\|)")
MARKUP = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+|#{1,6}\s+|>\s*)|\*\*|__")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'-]*")

ARROW = re.compile("\u2192|(?<![-<=])->|=>")
MENU_PATH = re.compile(r"\b[A-Z][\w.]*[*_]* (?:→|->) (?=[*_]*[A-Z])")  # Settings → Plugins
STATISTICS = re.compile(r"\bp\s*[<=]", re.I)
ANTITHESIS = [
    ("'not only X but Y': state both plainly", FIX,
     re.compile(r"\bnot (?:only|just|merely|simply)\b[^.!?]{0,80}?\bbut\b", re.I)),
    ("'no X, just Y': state Y", FIX,
     re.compile(r"\bno\s+[\w'-]+(?:\s+[\w'-]+){0,5}?,\s*just\b", re.I)),
    ("'it isn't X, it's Y': say what it is", CONSIDER,
     re.compile(r"(?:\b(?:is|are|was|were)n't|\b(?:is|are|was|were) not|'(?:s|re) not)\b"
                r"[^.!?;]{1,60}[,;.\u2014]\s*(?:it|they|this|that|these|those)(?:'s|'re| is| are)\b", re.I)),
]
VAGUE = re.compile(
    r"\b(?:experts?|analysts|observers|critics|pundits|industry (?:reports|leaders)|studies|research)"
    r"\s+(?:believe|say|agree|suggest|argue|show|indicate|predict|estimate|warn)s?\b"
    r"(?!\s+(?:that\s+)?(?:(?-i:[A-Z])[\w.&-]*|\d))", re.I)
ING_TAIL = re.compile(
    r",\s+(?:highlighting|ensuring|reflecting|showcasing|fostering|underscoring|signal?ling|demonstrating"
    r"|reinforcing|emphasizing|enabling|paving the way|setting the stage)\b", re.I)
PASTED = [
    ("the assistant names itself", re.compile(
        r"\bas an ai\b(?![\s-]+(?:lead|officer|director|architect|program|team|strategy|company|startup)\b)", re.I)),
    ("unfilled date", re.compile(r"\b\d{4}-XX-XX\b", re.I)),
    ("citation markup", re.compile(
        r"\[attached_file:\d+\]|\boaicite\s*:\s*\d+|\bgrok_card\b"
        r"|\bturn\d+(?:search|view|fetch|file|news|image)\d+\b", re.I)),
    ("AI tool tag in a link", re.compile(
        r"(?:utm_source=(?:chatgpt|claude|perplexity|copilot|openai)|referrer=grok\.com)", re.I)),
]
SMALL_TALK = {
    "thanks", "thank you", "thanks again", "many thanks", "best", "best regards", "kind regards", "regards",
    "cheers", "talk soon", "see you then", "see you soon", "sounds good", "will do", "agreed", "noted", "hi",
    "hello", "good morning", "good afternoon", "good evening", "take care", "bye", "goodbye", "sincerely",
    "all the best", "have a good day",
}


class BadRules(Exception):
    pass


# ---------------------------------------------------------------- word lists

def inflected(word):
    """The word plus common endings, so leverage also catches leveraging. In a phrase
    only a leading verb such as "align with" changes form."""
    first, space, rest = word.partition(" ")
    stem = first[:-1] if first.endswith("e") and len(first) > 3 else first
    tail = r"\s+" + re.escape(rest) if space else ""
    pattern = re.escape(stem).replace(r"\-", "[- ]") + r"(?:e|es|ed|d|ing|s|ly|ely|ment)?" + tail
    return r"(?<![\w-])" + pattern + r"(?![\w-])"


def compile_words(words):
    return [(w, re.compile(inflected(w), re.I)) for w in words]


def load_rules(path=RULES_FILE):
    try:
        with open(path, encoding="utf-8") as fh:
            raw = json.load(fh)
        phrase = lambda p: re.compile(r"(?<!\w)(?:" + p + r")(?!\w)", re.I)
        return {
            "off": {name.lower() for name in raw.get("off", [])},
            "always_replace": compile_words(raw.get("always_replace", [])),
            "name_exempt": {w.lower() for w in raw.get("name_exempt", [])},
            "consider": compile_words(raw.get("consider", [])),
            "intensifiers": compile_words(raw.get("empty_intensifiers", [])),
            "candor": [(p, phrase(re.escape(p))) for p in raw.get("candor_markers", [])],
            "fingerprints": [p.lower() for p in raw.get("copy_paste_fingerprints", [])],
            "filler": [(phrase(p), advice) for p, advice in raw.get("filler_phrases", {}).items()],
            "advisory": [(advice, [phrase(p) for p in patterns])
                         for advice, patterns in raw.get("advisory_phrases", {}).items()],
        }
    except (OSError, ValueError, AttributeError, TypeError, re.error) as error:
        raise BadRules(f"Cannot read the word list {path}: {error}") from None


# -------------------------------------------------------------------- checks

def is_surname(match, line):
    """Capitalized inside a sentence ("ask Dana Foster"). At the start it may be the verb."""
    before = re.split(r"[.!?]\s+|[\"']", line[:match.start()])[-1]
    return match.group()[0].isupper() and bool(re.search(r"[A-Za-z0-9]", MARKUP.sub("", before)))


def clipped(line):
    """Two or more sentences in a row of four words or fewer: "Eight pages. Two ways in." """
    text = MARKUP.sub("", line).strip()
    if not text or len(text) > 120 or text[0] in "|>" or text[-1] not in ".!?":
        return False
    parts = [WORD.findall(p) for p in SENTENCE_END.split(text) if p.strip()]
    if len(parts) < 2 or any(not 1 <= len(p) <= 4 for p in parts):
        return False
    return not all(" ".join(p).lower() in SMALL_TALK for p in parts)


# A list of three or more short items without the comma before "and" or "or".
STOP = r"[^,;:.!?()\[\]\"|]"
SERIAL = re.compile(rf"(?P<pre>{STOP}*?),\s+(?P<mid>(?:{STOP}+?,\s+)*{STOP}+?)\s+(?P<joint>and|or)\s+[^\s,;:.!?]+")
ITEM_WORD = re.compile(r"[\w$%'&+/-]+")
BEFORE_LIST = set("is are was were of to like include includes including covers cover uses use using with for from by "
                  "between on in at about across and spanning has have had got get gets need needs want wants the our "
                  "your their his her".split())
CLAUSE_START = set("if when while although though because since after before as once unless until yes no hi hey hello "
                   "thanks so but also today tomorrow yesterday then now well ok okay however still first second "
                   "finally meanwhile instead otherwise again sure oh dear initially later here there in on at for by "
                   "with from during over under".split())
NOT_AN_ITEM = BEFORE_LIST - {"the", "our", "your", "their", "his", "her"} | CLAUSE_START | set(
    "or nor not which who where that it they we you i he she".split())
HAS_VERB = re.compile(r"\b(?:is|are|was|were|will|would|can|could|should|did|does|do|has|have|had|\w+(?:ed|es|s))\s+"
                      r"(?:the|a|an|your|our|their|his|her|its|it|them|to)\b", re.I)


def first_item(before):
    """The words of the first list item, or None when the text before the comma is a clause."""
    words = ITEM_WORD.findall(before)
    if not words or words[0].lower() in CLAUSE_START:
        return None
    if len(words) <= 3:
        return words
    tail = words[-4:]
    for k in range(len(tail) - 2, -1, -1):
        if tail[k].lower() in BEFORE_LIST:
            return tail[k + 1:]
    return None


def missing_serial_comma(line):
    """The list that lacks the comma, or None. Skips what is probably a pair inside one
    item: "sentence case or lowercase, emoji, ..." and "a legal or compliance view"."""
    text = MARKUP.sub("", line)
    for m in SERIAL.finditer(text):
        items = [s.strip() for s in m.group("mid").split(",")]
        after = re.search(r"[,;:.!?]|$", text[m.end():])
        if (after.group() == "," or len(items) == 1 and m.group("joint") == "or" or not first_item(m.group("pre"))
                or any(HAS_VERB.search(s) or not 1 <= len(ITEM_WORD.findall(s)) <= 3
                       or s.split()[0].lower() in NOT_AN_ITEM for s in items)):
            continue
        return m.group(0).strip()
    return None


def repeated_openers(paragraph):
    """The word that opens three sentences in a row, or None."""
    openers = []
    for sentence in SENTENCE_END.split(MARKUP.sub("", paragraph)):
        words = WORD.findall(sentence)
        openers.append(words[0].lower() if words else "")
    for a, b, c in zip(openers, openers[1:], openers[2:]):
        if a not in ("", "x") and a == b == c:  # x stands for a code span or an address
            return a
    return None


def after_frontmatter(lines):
    """How many lines of YAML frontmatter to skip at the top."""
    if len(lines) > 2 and lines[0].strip() == "---" and re.match(r"[\w-]+:", lines[1]):
        for i, line in enumerate(lines[1:], 2):
            if line.strip() == "---":
                return i
    return 0


def lint(text, rules=None, strict_dashes=False, allow_em_dashes=False):
    """Return [(line number, "fix" or "consider", finding, snippet)]."""
    rules = rules or load_rules()
    lines = text.splitlines()
    if any("<!-- no-lint -->" in line for line in lines[:10]):
        return []
    hits, off = [], set(rules["off"])
    if allow_em_dashes:
        off |= {"em dash", "double hyphen"}

    def hit(level, check, detail="", at=None):
        if check not in off:
            where = at or number
            hits.append((where, level, f"{check}: {detail}" if detail else check, lines[where - 1].strip()[:90]))

    fence, paragraph, paragraph_at, in_list = None, [], 0, False
    body = after_frontmatter(lines)
    for number, original in enumerate(lines + [""], 1):
        if number <= body:
            continue
        marker = FENCE.match(original)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence = marker[1]
        line = INLINE_CODE.sub("X", original).translate(QUOTES)
        words = URL.sub("X", line)
        listed = bool(LIST_OR_HEADING.match(line))

        # Sentences run across wrapped lines, so these two checks read whole paragraphs.
        in_list = listed or in_list and line[:1] in (" ", "\t")
        if marker or in_list or not line.strip():
            whole = " ".join(paragraph)
            opener = repeated_openers(whole)
            if opener:
                hit(CONSIDER, "repeated opener", f"three sentences in a row start with '{opener}'", paragraph_at)
            if clipped(whole):
                hit(FIX, "clipped fragments", "join them into one sentence", paragraph_at)
            paragraph = []
        else:
            paragraph_at = paragraph_at if paragraph else number
            paragraph.append(words)
        if marker or not line.strip():
            continue

        if "\u2014" in line and (strict_dashes or not (listed and line.count("\u2014") == 1)):
            hit(FIX, "em dash", "use a comma, period, colon, or parentheses")
        if re.search("[^\\w\\s]\u2013|\u2013[^\\w\\s]|\\s\u2013|\u2013\\s", line):
            hit(FIX, "en dash", "keep it for tight ranges such as 2024\u20132026")
        if re.search(r"\S\s--\s\S", line) and (strict_dashes or not (listed and line.count(" -- ") == 1)):
            hit(FIX, "double hyphen", "use a comma, period, colon, or parentheses")
        if not (listed or line.lstrip().startswith(">")) and ARROW.search(MENU_PATH.sub("", line)):
            hit(FIX, "arrow", "write the sentence out")

        for word, rx in rules["always_replace"]:
            if any(word not in rules["name_exempt"] or not is_surname(m, words) for m in rx.finditer(words)):
                hit(FIX, "overused word", word)
        for word, rx in rules["consider"]:
            if rx.search(words):
                hit(CONSIDER, "overused word", word)
        if not STATISTICS.search(line):
            for word, rx in rules["intensifiers"]:
                if rx.search(words):
                    hit(FIX, "intensifier", f"{word} (cut it, or give the fact)")
        for word, rx in rules["candor"]:
            if rx.search(words):
                hit(FIX, "candor marker", f"{word} (state the point)")
        for rx, advice in rules["filler"]:
            found = rx.search(words)
            if found:
                hit(FIX, "filler", f"'{found.group()}' ({advice})")
        for advice, patterns in rules["advisory"]:
            found = next((m for m in (rx.search(words) for rx in patterns) if m), None)
            if found:
                hit(CONSIDER, advice, f"'{found.group()}'")

        for detail, level, rx in ANTITHESIS:
            if rx.search(words):
                hit(level, "antithesis", detail)
                break
        if VAGUE.search(words):
            hit(CONSIDER, "vague attribution", "name the source, or cut the claim")
        if ING_TAIL.search(words):
            hit(CONSIDER, "-ing tail", "cut it, or state the fact it points at")
        for mark in rules["fingerprints"]:
            if mark in line.lower():
                hit(FIX, "pasted from a chat", mark)
        for label, rx in PASTED:
            if rx.search(line):
                hit(FIX, "pasted from a chat", label)
        if re.match(r"\s*(?:[-*+]\s+)?\*\*[^*]+\.\*\*", line):
            hit(FIX, "list label", "end it with a colon, not a period")
        if listed and clipped(line):
            hit(FIX, "clipped fragments", "join them into one sentence")
        missing = None if words.lstrip().startswith("|") else missing_serial_comma(words)
        if missing:
            hit(CONSIDER, "serial comma", f"'{missing[:60]}' has none before the last item")
    return hits


def report(hits, name):
    for level, heading in ((FIX, "to fix"), (CONSIDER, "to consider")):
        found = [h for h in hits if h[1] == level]
        if found:
            print(f"{name}: {len(found)} {heading}", file=sys.stderr)
            for number, _, what, snippet in found:
                print(f"  L{number}: {what}  |  {snippet}", file=sys.stderr)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Find the mechanical signs of AI writing in a draft.")
    ap.add_argument("file", nargs="?", help="the draft; leave out to read from stdin")
    ap.add_argument("--stdin", action="store_true", help="read the draft from stdin")
    ap.add_argument("--rules", default=RULES_FILE, help="word list to use instead of lint-rules.json")
    ap.add_argument("--strict", action="store_true", help="reject every em dash")
    ap.add_argument("--allow-em-dashes", action="store_true", help="the sender really uses them")
    args = ap.parse_args(argv)
    if args.stdin and args.file:
        ap.error("choose either a file or --stdin")
    if args.strict and args.allow_em_dashes:
        ap.error("--strict and --allow-em-dashes contradict each other")
    try:
        rules = load_rules(os.path.expanduser(args.rules))
        if args.file:
            with open(os.path.expanduser(args.file), encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        else:
            text = sys.stdin.read()
    except (BadRules, OSError) as error:
        print(error, file=sys.stderr)
        return 2
    hits = lint(text, rules, args.strict, args.allow_em_dashes)
    report(hits, os.path.basename(args.file) if args.file else "draft")
    return 1 if any(level == FIX for _, level, _, _ in hits) else 0


if __name__ == "__main__":
    sys.exit(main())
