---
name: subagent-delegation
description: "Use BEFORE starting any multi-part task (research or comparisons across several sources, reading or summarizing long documents and transcripts, bulk updates across many items, audits, or checking a draft or numbers before they go out). Also use when about to spawn any subagent or worker, or when a task needs 3+ searches or tool calls. Routes gathering, reading, and bulk work to cheaper worker models, and escalates hard reasoning or a final check to a stronger model only when that actually helps."
metadata:
  status: ready
---

# Subagent Delegation

The session model plans, judges, and writes the final output. Gathering, reading, checking, and bulk work go to cheaper worker subagents, which also keep their search results and logs out of the conversation.

How much this saves depends on the work. In [Anthropic's cost guide](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) (read 2026-12-30), Opus with Sonnet subagents cost about a third less than Opus alone at about the same score, on work larger than one context window. When the work was one dependent chain, or fit in a single context, one model at lower effort usually won.

## When to delegate

- The task needs 3+ web searches, document reads, or integration calls.
- The search results, file contents, or logs would fill the conversation and be re-read on every later turn.
- Two or more parts are independent. Spawn those workers in parallel, in one message.
- A high-stakes send, number, or decision needs a check by someone who did not write it.

## When not to

- One quick lookup, or a handful of calls whose target you already know. Spawning costs more than it saves.
- Work where each step depends on the last, or that needs the user's judgment at several points.
- Editing text that is already in the conversation, and anything in someone's personal voice.
- Bulk work on fewer than five items.
- When you cannot write a clear brief. That means the task is not understood well enough to hand off.

## Start with what's installed

Do not assume a named agent exists. Check the subagent list for this session first, and treat a role as usable only when it shows up there.

- **This pack's agents are installed:** use them by name. Model, effort, and return format are set in each one.
- **They are not** (for example, only this skill was installed): start a general-purpose subagent, set its model and effort from the table, and paste the matching return format from the end of this skill into its prompt.

## The roles

| Role | Claude | Codex | Use for |
|---|---|---|---|
| `org-researcher` | Sonnet / medium | Sol / medium | web and file research; 3+ searches or sources |
| `org-summarizer` | Sonnet / low | Sol / medium | long documents, threads, transcripts into a tight brief |
| `org-bulk-worker` | Haiku / low | Luna / low | repetitive work with a decided rule, across many items |
| `org-fact-checker` | Sonnet / medium | Sol / medium | claim-by-claim check of a draft against sources it opens itself; returns a verdict, never a rewrite |
| `org-problem-solver` | Opus / high | Sol / high | one hard problem: a cause another worker could not find, a plan across many files, a multi-step calculation |
| `org-verifier` | Opus / high | Sol / medium | the high-stakes gate: drafts, numbers, and claims before a send or a decision |

The names are model families, so the table stays right when a new version ships. Always set the model on a subagent that has none: left unset, it usually inherits the session's model, which is the expensive one.

## Down by default, up only when it helps

- **Down** (researcher, summarizer, bulk worker, fact checker) is the default. Sonnet does most of the work. Use Haiku only when the rule fits in the prompt and no item needs judgment.
- **Up** (problem solver, verifier) needs a reason. Say which one applies:
  - A cheaper worker already returned wrong, thin, or conflicting output on this task.
  - An error would change a decision: a budget, a public recommendation, a published number.
  - The task is one hard problem, such as an unclear cause or a multi-step calculation.
- If the session already runs on a top model (Fable or Opus), plan and reason in the main conversation. A second model of the same strength rarely adds anything and doubles the bill. The verifier is the exception: fresh context catches the errors an author shares with its own draft.
- If the user names a model, use it. If the user is close to a usage limit, ask before starting an Opus worker.

## Rules

1. Workers start blank: they see none of the conversation. Put everything the worker needs in its prompt, including the task, the boundaries (what NOT to do), paths, names, and any rules that matter.
2. One bounded task per worker. A worker that reports the job is bigger than briefed gets re-planned, not pushed harder.
3. Give each worker exclusive ownership of the sources, paths, records, or questions it covers, so two workers never duplicate the same search or edit. Don't re-run a worker's searches yourself while waiting; spot-check the returned evidence or rerun only the narrow query needed to confirm it. Assigning the same item to a second worker is fine only when that second pass is an explicit read-only verification.
4. Never delegate voice work (emails, messages, anything in someone's personal style). Draft that in the main conversation.
5. Keep planning, synthesis, and final drafting in the main conversation, unless you sent planning up for one of the reasons above.
6. Two layers is the ceiling: workers do not spawn their own workers unless the middle layer genuinely compresses (a researcher fanning out per-source readers).
7. A worker's report is a claim. Before you report the work done, re-open the file, re-run the query or test, or send high-stakes output through the verifier. If no verifier is available, do one narrow second pass yourself and say what is still uncertain.

## What each worker returns

Ask for this format and nothing else. The installed agents already use it.

- **Researcher:** SUMMARY (3-5 usable bullets); FINDINGS (each with the claim, the source as a name plus link or path, the date, and a label: confirmed, single source, or inferred; conflicts shown both ways); UNVERIFIED (including sources that could not be reached, and why); SEARCHED (queries and sources tried, including the ones that found nothing).
- **Summarizer:** HEADLINE (one sentence); KEY POINTS (3-7, each ending on a fact, number, name, or date); DECISIONS / ACTIONS (who, what, by when, if present); OPEN (disagreements and unanswered questions, if present); OMITTED (what was left out or unreadable, and where it is).
- **Bulk worker:** RULE (one sentence); DONE (count out of the total); SKIPPED (each item and why); SAMPLE (3 results to spot-check). It skips an item the rule does not cover, and stops if more than a tenth of the items do not fit.
- **Fact checker:** VERDICT (clear to send, fix first, or blocked); WRONG (claim as written, what the source says, source and date); UNVERIFIED (claim, where it looked, what would settle it); RIGHT BUT MISLABELED (value correct, framing wrong); CHECKED AND CORRECT (a count).
- **Problem solver:** ANSWER; WHY (steps and evidence); RULED OUT (alternatives and why each fails); CONFIDENCE (and what would change it); OPEN.
- **Verifier:** VERDICT (pass, fail, or pass-with-issues); ISSUES (location, what is wrong, evidence); UNVERIFIED. It never edits, sends, or fixes.

## On ChatGPT and Codex

This is the Claude edition. The Codex edition, with agent files for Codex and a script that installs them, is the separate `org-agents-gpt` plugin.
