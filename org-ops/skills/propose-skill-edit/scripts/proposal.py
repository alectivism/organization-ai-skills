#!/usr/bin/env python3
"""propose-skill-edit helper — the deterministic half of the feedback loop.

Staff cannot open pull requests against a private repo they have no seat on, and
prose feedback ("the X skill should mention Y") pushes all the work onto the
maintainer. So a proposal here carries a real unified diff against the
installed plugin file. The maintainer applies it with one command or rejects it.

This script does the filesystem and git work. The submission itself goes through
whatever channel the staffer actually has (Slack, a project tracker, email),
which the agent drives through its MCP tools.

Commands:
  locate [NAME]              Find the installed plugin root, and the file for a
                             skill, agent, or CLAUDE.md if NAME is given.
  draft NAME                 Copy the target file to a scratch working copy and
                             print both paths. Edit the copy, never the install.
  diff ORIGINAL EDITED       Unified diff, paths rewritten repo-relative.
  bundle --title T ...       Write a proposal bundle to the outbox.
  channels                   Report which submission channels look available.
  list                       List proposals in the outbox.
  apply FILE                 Maintainer side: check and apply a bundle's diff.

Outbox: ~/Documents/skill-proposals (override with SKILL_PROPOSAL_DIR).

Plugin root: by default this script finds its own install location (it lives at
<plugin root>/skills/propose-skill-edit/scripts/proposal.py, so it walks up from
its own path). Override with the CLAUDE_PLUGIN_ROOT environment variable, or by
writing a single path to ~/.config/propose-skill-edit/root, which helps when you
run this script outside a plugin install. `apply --repo` names the maintainer's
checkout when this copy is not in it.

Other plugins from the same repo are found by themselves, in a checkout or as
Claude Code installs them. No plugin names are hardcoded.
"""
from __future__ import annotations

import argparse
import difflib
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OUTBOX = os.path.expanduser(
    os.environ.get("SKILL_PROPOSAL_DIR", "~/Documents/skill-proposals"))

CONFIG_FILE = os.path.expanduser("~/.config/propose-skill-edit/root")

# Claude Code runs !`command` and ```! blocks in a skill wherever they appear on a line,
# so an added line holding either makes Markdown executable.
RUNS_CODE = re.compile(r"^\+.*(?:!`|```!)", re.M)
# Folders whose files run as code or configure the plugin. A proposal never touches them.
CODE_FOLDERS = {"hooks", "scripts", ".claude-plugin"}

# This script's own install location: .../<plugin root>/skills/propose-skill-edit/scripts
SELF_DIR = os.path.dirname(os.path.abspath(__file__))
SELF_PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SELF_DIR)))


def _read_config_root() -> str:
    if os.path.isfile(CONFIG_FILE):
        with open(CONFIG_FILE, encoding="utf-8") as fh:
            line = fh.readline().strip()
            if line:
                return os.path.expanduser(line)
    return ""


def find_root() -> str:
    """Return the installed plugin directory (the one holding this skill)."""
    candidates = [
        os.environ.get("CLAUDE_PLUGIN_ROOT", ""),
        _read_config_root(),
        SELF_PLUGIN_ROOT,
    ]
    for cand in candidates:
        if not cand:
            continue
        p = os.path.expanduser(cand)
        if os.path.isdir(os.path.join(p, "skills")):
            return p
    # Search only the plugins folder: a download elsewhere could hold a look-alike.
    base = os.path.expanduser("~/.claude/plugins")
    for dirpath, dirnames, _ in os.walk(base):
        if dirpath.count(os.sep) - base.count(os.sep) > 4:
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if not d.startswith(".git")]
        if os.path.isdir(os.path.join(dirpath, "skills", "propose-skill-edit")):
            return dirpath
    sys.exit("Could not find an installed plugin root. Set CLAUDE_PLUGIN_ROOT, "
             "or write its path to ~/.config/propose-skill-edit/root, and retry.")


def plugin_name(folder: str) -> str:
    """The name in the folder's plugin.json, or "" when it has none."""
    try:
        with open(os.path.join(folder, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            return str(json.load(fh)["name"])
    except (OSError, ValueError, KeyError, TypeError):
        return ""


def repo_root(root: str) -> str:
    """The multi-plugin checkout above this plugin, when there is one."""
    return os.path.dirname(root)


def discover_siblings(root: str) -> list[str]:
    """Other plugins from the same repo, in a checkout (repo/plugin) or as Claude Code
    installs them (marketplace/plugin/version). No hardcoded names."""
    base, own = repo_root(root), plugin_name(root)
    if own and os.path.basename(base) == own:  # installed: beside this one are its old versions
        found = {}
        for path in sorted(glob.glob(os.path.join(os.path.dirname(base), "*", "*")), key=os.path.getmtime):
            if plugin_name(path) not in ("", own):
                found[plugin_name(path)] = path  # the newest install wins
        return [found[name] for name in sorted(found)]
    return [path for path in sorted(glob.glob(os.path.join(base, "*")))
            if path != root and (os.path.isdir(os.path.join(path, "skills"))
                                 or os.path.isdir(os.path.join(path, "agents")))]


def find_target(root: str, name: str) -> str:
    """Resolve a skill, agent, or reference name to a file in the install."""
    name = name.strip().lower().replace(" ", "-")
    if name in ("claude.md", "claude-md", "always-on", "context"):
        return os.path.join(root, "CLAUDE.md")
    hits = []
    for plugin_dir in [root] + discover_siblings(root):
        for sub in ("skills", "agents"):
            d = os.path.join(plugin_dir, sub)
            if not os.path.isdir(d):
                continue
            for entry in sorted(os.listdir(d)):
                if entry.startswith("."):
                    continue
                stem = entry[:-3] if entry.endswith(".md") else entry
                if name not in stem.lower():
                    continue
                path = os.path.join(d, entry)
                if os.path.isdir(path):
                    path = os.path.join(path, "SKILL.md")
                if os.path.isfile(path):
                    hits.append(path)
        for ref in _walk_refs(plugin_dir, name):
            hits.append(ref)
    if not hits:
        sys.exit(f"No skill, agent, or reference file matching '{name}'. "
                 f"Run `locate` with no argument to list what is installed.")
    if len(hits) > 1:
        exact = [h for h in hits if os.path.basename(os.path.dirname(h)).lower() == name
                 or os.path.basename(h).lower() == f"{name}.md"]
        if len(exact) == 1:
            return exact[0]
        sys.exit("Ambiguous. Name one of:\n  " + "\n  ".join(hits))
    return hits[0]


def _walk_refs(plugin_dir: str, name: str):
    for dirpath, _, files in os.walk(os.path.join(plugin_dir, "skills")):
        if os.path.basename(dirpath) != "references":
            continue
        for f in files:
            if f.endswith(".md") and name in f[:-3].lower():
                yield os.path.join(dirpath, f)


def cmd_locate(args):
    root = find_root()
    print(f"plugin root: {root}")
    print(f"repo root:   {repo_root(root)}")
    if args.name:
        target = find_target(root, args.name)
        print(f"target:      {target}")
        print(f"repo path:   {rel(target, root)}")
        return 0
    for plugin_dir in [root] + discover_siblings(root):
        names = []
        for sub in ("skills", "agents"):
            d = os.path.join(plugin_dir, sub)
            if os.path.isdir(d):
                names += [e[:-3] if e.endswith(".md") else e
                          for e in sorted(os.listdir(d)) if not e.startswith(".")]
        if names:
            print(f"\n{plugin_name(plugin_dir) or os.path.basename(plugin_dir)}: {', '.join(names)}")
    return 0


def rel(path: str, root: str) -> str:
    """The file's path in the repo, such as org-ops/skills/x/SKILL.md, with forward slashes
    on every system, so the diff applies in the maintainer's checkout. An installed copy sits
    in a versioned folder (org-ops/1.2.0/skills/...), so the plugin folder is the one holding
    .claude-plugin/plugin.json, named as that file says."""
    here = Path(os.path.abspath(path))
    for folder in here.parents:
        name = plugin_name(str(folder))
        if name:
            return "/".join([name, *here.relative_to(folder).parts])
    try:
        return os.path.relpath(path, repo_root(root)).replace(os.sep, "/")
    except ValueError:
        return path


def cmd_draft(args):
    root = find_root()
    target = find_target(root, args.name)
    os.makedirs(OUTBOX, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", args.name.lower()).strip("-")
    work = os.path.join(OUTBOX, f"working-{slug}-{os.path.basename(target)}")
    shutil.copy2(target, work)
    print(f"original: {target}")
    print(f"working:  {work}")
    print(f"repo path: {rel(target, root)}")
    print("\nEdit the working copy only. The install stays untouched.")
    return 0


def unified(original: str, edited: str, root: str) -> str:
    a = open(original, encoding="utf-8").read().splitlines(keepends=True)
    b = open(edited, encoding="utf-8").read().splitlines(keepends=True)
    r = rel(original, root)
    return "".join(difflib.unified_diff(a, b, fromfile=f"a/{r}", tofile=f"b/{r}", n=3))


def cmd_diff(args):
    root = find_root()
    d = unified(args.original, args.edited, root)
    if not d.strip():
        print("No changes between the two files.", file=sys.stderr)
        return 1
    sys.stdout.write(d)
    return 0


def cmd_bundle(args):
    root = find_root()
    target = find_target(root, args.name)
    diff = unified(target, args.edited, root) if args.edited else ""
    if args.edited and not diff.strip():
        return _fail("The working copy is identical to the installed file.")
    os.makedirs(OUTBOX, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", args.title.lower()).strip("-")[:50]
    stamp = time.strftime("%Y-%m-%d")
    out = os.path.join(OUTBOX, f"{stamp}-{slug}.md")
    author = args.author or os.environ.get("USER", "unknown")
    parts = [
        f"# Proposal: {args.title}", "",
        f"- **Target** `{rel(target, root)}`",
        f"- **From** {author}",
        f"- **Date** {stamp}",
        f"- **Type** {args.type}", "",
        "## What is wrong today", "", args.problem.strip(), "",
        "## What it should say instead", "", (args.fix or "See the diff below.").strip(), "",
    ]
    if args.evidence:
        parts += ["## Evidence", "", args.evidence.strip(), ""]
    if diff:
        parts += ["## Patch", "", "```diff", diff.rstrip("\n"), "```", ""]
        parts += ["Maintainer: `proposal.py apply " + out + "`", ""]
    else:
        parts += ["No patch attached: this is a description, not a drafted edit.", ""]
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts))
    print(out)
    return 0


def _fail(msg):
    print(msg, file=sys.stderr)
    return 1


def cmd_channels(_args):
    """Report what a submission could travel through. The agent does the sending."""
    root = find_root()
    repo = repo_root(root)

    def ok(*cmd):
        try:
            return subprocess.run(cmd, capture_output=True, timeout=15).returncode == 0
        except Exception:
            return False
    git_repo = os.path.exists(os.path.join(repo, ".git"))  # a file in a worktree
    gh = ok("gh", "auth", "status")
    push = git_repo and gh and ok("git", "-C", repo, "ls-remote", "--exit-code", "origin")
    print(f"github pr      {'yes' if push else 'no'}  "
          f"(git checkout: {git_repo}, gh auth: {gh})")
    print("chat           agent: does the session have a Slack/Teams MCP or connector")
    print("project tracker agent: does the session have an Asana/Jira-style connector")
    print("email          agent: does the session have a mail MCP or connector")
    print(f"\noutbox         {OUTBOX}")
    print("fallback       hand the bundle file to your maintainer directly")
    return 0


def cmd_list(_args):
    if not os.path.isdir(OUTBOX):
        print(f"No outbox yet at {OUTBOX}")
        return 0
    rows = [f for f in sorted(os.listdir(OUTBOX)) if f.endswith(".md")
            and not f.startswith("working-")]
    for f in rows:
        first = ""
        with open(os.path.join(OUTBOX, f), encoding="utf-8") as fh:
            first = fh.readline().strip().removeprefix("# Proposal:").strip()
        print(f"{f}  {first}")
    print(f"\n{len(rows)} proposal(s) in {OUTBOX}")
    return 0


def read_bundle(text: str):
    """Return the header's Target and the one diff under `## Patch`, or None.

    The problem and evidence text is untrusted and can hold its own diff blocks."""
    targets = re.findall(r"^- \*\*Target\*\* `([^`\n]+)`", text.split("\n## ", 1)[0], re.M)
    sections = re.split(r"^## Patch[ \t]*$", text, flags=re.M)
    blocks = re.findall(r"^```diff[ \t]*\n(.*?\n)```[ \t]*$", sections[-1], re.M | re.S)
    if len(targets) == 1 and len(sections) == 2 and len(blocks) == 1:
        return targets[0], blocks[0]
    return None


def code_path(path: str) -> bool:
    """True for anything but a repo-relative .md file outside the code folders."""
    parts = path.replace("\\", "/").split("/")
    return (not path.endswith(".md") or path.startswith("/") or ":" in parts[0]
            or ".." in parts or bool(CODE_FOLDERS & set(parts)))


def other_settings(front: str):
    """Frontmatter lines other than the description's."""
    kept, in_description = [], False
    for line in front.splitlines():
        if line[:1] not in ("", " ", "\t"):
            in_description = line.startswith("description:")
        if not in_description:
            kept.append(line)
    return kept


def settings_problem(before: str, after: str):
    """Why the patch changes a frontmatter setting other than the description, or None.
    Keys such as hooks, allowed-tools, and tools decide what Claude Code runs."""
    fronts = [re.match(r"---[ \t]*\n(.*?)^---[ \t]*$", t, re.S | re.M) for t in (before, after)]
    old, new = (m.group(1) if m else None for m in fronts)
    if old == new:
        return None
    reason = ("Refused: a proposal can change a skill's description but no other frontmatter "
              "setting, such as hooks, allowed-tools, or tools.")
    if old is None or new is None or other_settings(old) != other_settings(new):
        return reason
    # A quoted or block description can swallow the lines after it, so compare parsed values.
    try:
        import yaml
    except ImportError:
        return None if self_contained_description(new) else reason
    try:
        parsed = [yaml.safe_load(old), yaml.safe_load(new)]
    except yaml.YAMLError:
        return reason
    if not all(isinstance(value, dict) for value in parsed):
        return reason
    description = parsed[1].pop("description", None)
    parsed[0].pop("description", None)
    return None if parsed[0] == parsed[1] and isinstance(description, str) else reason


def self_contained_description(front: str) -> bool:
    """Without PyYAML: True when the one description line cannot run into the lines after
    it or stop YAML from reading the frontmatter. Every other line is already unchanged, so
    the other settings then read the same as before."""
    lines = front.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith("description:")]
    if len(starts) != 1:
        return False
    if not re.match(r"description:(\s|$)", lines[starts[0]]):
        return False
    value = lines[starts[0]][len("description:"):].strip()
    following = [line for line in lines[starts[0] + 1:] if line.strip()]
    continued = bool(following) and following[0][:1] in (" ", "\t")
    if value[:1] in ("|", ">"):  # a block: its lines are indented, so they hold no setting
        return bool(re.fullmatch(r"[|>][1-9+-]{0,2}\s*(#.*)?", value))
    if continued:
        return False
    if value[:1] == '"':
        return bool(re.fullmatch(r'"(?:[^"\\]|\\.)*"\s*(#.*)?', value))
    if value[:1] == "'":
        return bool(re.fullmatch(r"'(?:[^']|'')*'\s*(#.*)?", value))
    # Plain text: no YAML indicator first, and no ": " or trailing ":" that reads as a key.
    return (bool(value) and not re.match(r"[-?:,\[\]{}#&*!%@`]", value)
            and ": " not in value and not value.endswith(":"))


def patched(before: bytes, target: str, patch: bytes) -> bytes:
    """The target's bytes after the patch, worked out in a scratch repository."""
    with tempfile.TemporaryDirectory() as scratch:
        copy = os.path.join(scratch, target)
        os.makedirs(os.path.dirname(copy), exist_ok=True)
        with open(copy, "wb") as fh:
            fh.write(before)
        subprocess.run(["git", "init", "-q", scratch], check=True, capture_output=True)
        subprocess.run(["git", "-C", scratch, "apply"], input=patch, check=True,
                       capture_output=True)
        with open(copy, "rb") as fh:
            return fh.read()


def as_text(data: bytes) -> str:
    return data.decode("utf-8").replace("\r\n", "\n")


def cmd_apply(args):
    repo = os.path.abspath(os.path.expanduser(args.repo)) if args.repo else repo_root(find_root())
    with open(os.path.expanduser(args.file), encoding="utf-8") as fh:
        bundle = read_bundle(fh.read())
    if not bundle:
        return _fail("Expected one Target line and one ```diff block under one `## Patch` "
                     "heading. Apply it by hand.")
    target, patch_text = bundle
    # Every check and the final write use these bytes; no file another session could swap.
    patch = patch_text.encode("utf-8")

    def git_apply(*flags):
        return subprocess.run(["git", "-C", repo, "apply", *flags], input=patch,
                              capture_output=True)

    print(f"Target: {target}\n\n{patch_text}")
    # One "added<TAB>deleted<TAB>path" row per file; a rename adds its two paths as rows.
    files, binary = set(), False
    for row in git_apply("--numstat", "-z").stdout.decode("utf-8", "replace").split("\0"):
        fields = row.split("\t")
        binary |= "-" in fields[:-1]
        if fields[-1]:
            files.add(fields[-1])
    if files - {target}:
        return _fail("Refused: the patch also touches " + ", ".join(sorted(files - {target})))
    full = os.path.join(repo, target)
    if not os.path.exists(full):
        return _fail(f"{full} does not exist. If your checkout is elsewhere, pass --repo.")
    # A summary line means a created, deleted, renamed, or mode-changed file.
    if binary or code_path(target) or git_apply("--summary").stdout.strip() \
            or RUNS_CODE.search(patch_text) or not os.path.isfile(full) \
            or os.path.realpath(full) != os.path.join(os.path.realpath(repo), *target.split("/")):
        return _fail("Refused: a proposal can only edit the text of an existing .md file "
                     "outside hooks, scripts, and .claude-plugin folders, and cannot add a "
                     "command that Claude Code would run when the skill loads.")
    with open(full, "rb") as fh:
        before = fh.read()
    try:
        after = patched(before, target, patch) if files else None
    except subprocess.CalledProcessError as exc:
        print(exc.stderr.decode("utf-8", "replace"), file=sys.stderr)
        after = None
    if after is None:
        return _fail("Patch does not apply cleanly. The file changed since the "
                     "proposal was written; re-apply the intent by hand.")
    problem = settings_problem(as_text(before), as_text(after))
    if problem:
        return _fail(problem)
    if args.check:
        print("Patch applies cleanly. Re-run without --check to apply it.")
        return 0
    with open(full, "rb") as fh:
        if fh.read() != before:
            return _fail("The file changed while the patch was being checked. Run apply again.")
    with open(full, "wb") as fh:
        fh.write(after)
    print(f"Applied to {repo}. Review with `git -C {repo} diff`, then commit.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("locate"); p.add_argument("name", nargs="?"); p.set_defaults(fn=cmd_locate)
    p = sub.add_parser("draft"); p.add_argument("name"); p.set_defaults(fn=cmd_draft)
    p = sub.add_parser("diff"); p.add_argument("original"); p.add_argument("edited")
    p.set_defaults(fn=cmd_diff)
    p = sub.add_parser("bundle")
    p.add_argument("name", help="skill, agent, or file the proposal targets")
    p.add_argument("--title", required=True)
    p.add_argument("--problem", required=True, help="what is wrong today")
    p.add_argument("--fix", help="what it should say instead")
    p.add_argument("--evidence", help="where the correct version came from")
    p.add_argument("--edited", help="the edited working copy, to diff against the install")
    p.add_argument("--author", help="who is proposing this")
    p.add_argument("--type", default="correction",
                   choices=["correction", "addition", "clarification", "removal", "bug"])
    p.set_defaults(fn=cmd_bundle)
    p = sub.add_parser("channels"); p.set_defaults(fn=cmd_channels)
    p = sub.add_parser("list"); p.set_defaults(fn=cmd_list)
    p = sub.add_parser("apply"); p.add_argument("file")
    p.add_argument("--check", action="store_true", help="dry run")
    p.add_argument("--repo", help="your checkout of the skills repo (default: the one this script is in)")
    p.set_defaults(fn=cmd_apply)

    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
