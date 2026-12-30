---
name: create-verification-skill
description: "Write or maintain a verify skill inside one project that starts the app, uses it the way a person would, and saves proof that it works. Use when a project has no scripted way to check a page, tool, command, or automation, and for \"make a skill that tests this app\", \"how do we know this works\", or \"audit the verify skill\". Not for unit tests."
metadata:
  status: ready
---

# Create a verification skill

Write a project-local skill called `verify-<app>` that starts the app, tries it as a user would, saves evidence, and cleans up. Write it for an agent that has never seen the app and will read it in the middle of a task.

Put it where the project's agent looks for skills: `<project>/.claude/skills/verify-<app>/` for Claude Code, `<project>/.agents/skills/verify-<app>/` for Codex and other agents.

Adapted from the `create-verification-skill` and `maintain-verification-skill` skills in pstack (cursor/plugins, MIT License, copyright 2026 Lauren Tan). The license is in `LICENSE` beside this file.

## 1. Inspect the project

Answer these from the project. Ask the user only what you cannot see.

- **Surface:** what the user touches (web page, command, scheduled job, API, chat bot, automation). Pick the main one and note the rest.
- **Run:** the project's own documented command first (README, Makefile, package scripts). Note ports, environment variables, seed data, and sign-in. Name secrets by variable, and never write a value into the skill.
- **Drive:** an existing harness first, such as a test script, a Playwright spec, or an endpoint you can call with `curl`. Only then a general one: a browser tool for pages, plain HTTP for services, a subprocess for commands. For pages behind a real sign-in, use a browser the user is already signed in to, and say in the skill that they have to open it.
- **Observe:** what can be saved as evidence. Screenshots, accessibility snapshots, response bodies, log lines, exit codes, data rows, delivered messages.
- **Isolate:** whether two copies can run side by side (ports, data folders, profiles). If they cannot, say so in the new skill, so nobody drives a shared copy and corrupts it or posts twice.

If the project does not start as it is, fix that first, or report exactly what fails. A skill written against a broken app teaches the wrong steps.

## 2. Write the skill

`verify-<app>/SKILL.md` needs YAML frontmatter with `name: verify-<app>` and a `description` that names the app, the surface, and when to use it. Without frontmatter it never loads. Then write these sections from what you found, with no placeholders left.

- **Launch:** the exact command, and how to tell the app is ready (a log line, a rendered element). Ready means usable, not just that a port answers. Start from an empty data folder and include any setup and seed data. Name the timeout and what failure looks like; on a timeout, save what evidence exists, clean up, and report the step that failed. Include how to stop it. A short command or job has nothing to keep running: install or build once, then run each check on its own.
- **Doctor:** one read-only check that this copy is worth testing: the process is up, it is the right version, the port is ours, sign-in works, the data is fresh. An agent runs this first whenever something looks wrong.
- **Drive:** the steps, with real selectors, routes, or commands from this project. Prefer handles that last (accessible roles and names, data attributes, route paths, exact flags) over screen coordinates.
- **Evidence:** what to save and where, for example `<project>/verification-evidence/<run-id>/`. Take the real user path, not internal setters or test-only endpoints. Save the action and the state it led to. Check side effects (files written, rows changed, messages sent) as well as what is on screen. If the safe path is a dry-run flag, watch files, network calls, and git to learn what it skips; do not trust its name. List every write that reaches other people or shared data before running it. Use a separate test destination when there is one, and ask the user before a live write.
- **Cleanup:** how to remove what the run created. Stop only the processes the run started, never by process name. Cleanup never deletes the evidence.
- **Helpers:** any script the skill ships is executable, and the skill shows how to call it.

## 3. Start the feature map

Create `verify-<app>/features/README.md` and one file per feature a user would name. Start with the top three to five, from routes, commands, menus, or docs. Copy the shape in [references/feature-map-example/README.md](references/feature-map-example/README.md).

Each feature file says what the feature is, every way a user reaches it, the steps, and what a person would see when it works. It has four H2 sections: `Sub-features`, `How to get to it (user POV)`, `Driving it with <harness>`, and `Gotchas`. A check that covers one way in is incomplete when the map lists others. If the data a step needs is missing, report a failure and write the reason under `Gotchas`. Never weaken a step to make it pass.

## 4. Prove the new skill works

Run its own instructions once from start to finish: launch, doctor, one mapped feature, evidence, cleanup. After cleanup, confirm the evidence is still where the skill says. Fix what fails, and run the cleanup after every failed try so nothing is left running.

A skill that was never run is a draft. Tell the user which feature you drove, what you saw, and where the evidence is. If you proved it on a stand-in, such as a container in place of the real machine, list the setup steps that the stand-in did for you. Those stay unproven.

## 5. Maintain it

Run this pass when asked ("audit the verify skill") or when the project changes shape. End with one of three outcomes, and say which:

- **Clean:** every feature was read in the source and tried live, and nothing needs changing.
- **Changed:** one commit of corrections you proved.
- **Blocked:** you could not finish, or a proven fix was not safe to make. Say exactly what blocked it.

Edit only the verification skill's own folder. Never change product code during this pass.

1. **Index:** compare `features/README.md` with the files beside it. Fix missing, extra, duplicate, or dead entries.
2. **Read the source:** start one read-only subagent per feature file, together, on a mid-tier model. Each explains how the feature works from the source, cites anything the map gets wrong, and returns one recipe for a live check. Subagents never run the app or edit files. With no subagents, do this one feature at a time.
3. **Reconcile:** every feature file has a report. Merge recipes that share an app state. Check the cited errors; leave clean claims alone. Look through recent commits for features the map lacks, and point to the source file before calling one missing.
4. **Try it live:** always, even when the source looks clean, and do all of it yourself. Run the doctor before the first step and after any failed one. Evidence must survive every cleanup. Nothing a step started outlives the run. Call a feature `verified-unreachable` only with the exact thing that is missing (sign-in, access, outside state) and the route you tried.
5. **Sort what you found:** a wrong or missing description is an error in the map, so fix it. Working behavior that the harness cannot reach is a gap in the harness, so fix it and try again live. Behavior that is broken in the app is a bug: report it to the user and keep it out of this commit.
6. **Finish:** for "changed", re-read every edited file, then make one commit if the user wants commits. For "clean" or "blocked", commit nothing and report what was covered.
