---
name: subagent-delegation
description: "MANDATORY before starting any multi-part task, spawning any subagent, doing 3+ searches or tool calls, reading or summarizing long material, bulk-processing items, or independently checking important claims. Inspect the active subagent types first, route bounded work to the cheapest advertised suitable worker, prevent duplicate work, and keep synthesis in the main conversation."
metadata:
  status: ready
---

# Subagent Delegation

Treat the main session as the orchestrator. Keep planning, user judgment,
synthesis, and final drafting in the main conversation. Delegate bounded
gathering, reading, checking, and repetitive work when doing so saves time,
cost, or main-context space.

Do not assume that a named agent, model, or reasoning level exists. ChatGPT
Work uses hosted agents. Local Codex can also load custom TOML agents. The
available catalog can differ by product, account, client, and release.

## Start with the active runtime

Before spawning anything, inspect the collaboration or subagent tool schema
shown in the session. Treat a role, model, and effort combination as available
only when that schema advertises it.

Apply this order:

1. Use `org-researcher`, `org-summarizer`, `org-bulk-worker`, `org-fact-checker`,
   `org-problem-solver`, or `org-verifier` when the runtime advertises those
   installed agents. Use `terra-ingest` for long-context ingestion and
   `sol-reviewer` for an adversarial read-only review when available.
2. Choose the specialist by task, not by model preference:
   - `org-researcher`: default for multi-source and source-constrained research.
   - `org-summarizer`: default for faithful compression of long notes,
     documents, threads, or transcripts.
   - `org-bulk-worker`: fast-tier route for high-volume, bounded work whose rule
     is already decided.
   - `org-fact-checker`: claim-by-claim check of a draft against sources it
     opens itself; read-only, returns a verdict, not a rewrite.
   - `terra-ingest`: large source sets or broad file/repository sweeps that need
     sustained context.
   - `org-problem-solver`: one hard problem at high effort. Use it only when
     another worker already returned wrong or thin output, an error would change
     a decision (a budget, a public recommendation, a published number), or the
     task is an unclear cause, a plan across many files, or a multi-step
     calculation.
   - `org-verifier`: independent, read-only check before an important send.
   - `sol-reviewer`: adversarial review on the most expensive tier. Once per
     item, for a verdict that matters.
3. Otherwise choose the smallest advertised built-in role that fits the work.
   Common examples include:
   - `luna-leaf`: one small, sharply bounded lookup or mechanical leaf task
     on the fast tier. Describe its model and effort only as the runtime
     advertises them.
   - `ops-executor`: three or more integration operations when that role is
     advertised and the user has authorized those operations.
4. Use an explicit `model` or reasoning override only when the active tool
   schema lists that exact value. Never invent a model slug or claim an effort
   level the runtime did not provide.
5. If no suitable lower-cost worker is advertised, work inline. Do not spawn an
   inherited or unknown-cost agent merely to say the task was delegated.
6. If no subagent capability is available, work inline and never imply that a
   worker ran.

## When delegation pays

Delegate when at least one condition applies:

- Two or more independent, bounded work units can run in parallel.
- The task needs at least three searches, document reads, or integration calls.
- Intermediate source material, logs, or tool output would pollute the main
  context and can be compressed into a short return contract.
- An independent read-only check materially reduces the risk of an important
  send, published number, or difficult-to-reverse decision.

Handle the task inline when it is one quick lookup, requires the user's judgment
at several points, edits text already in the conversation, is bulk work on fewer
than five items, or is a chain where each step depends on the last. Keep emails,
messages, public-facing prose, and other voice work in the main context. If you
cannot write a clear brief, the task is not understood well enough to hand off.
Spawning has fixed overhead and every worker consumes tokens.

## Assign work without duplication

Give each worker one bounded task and exclusive ownership of its sources,
paths, records, or questions. Include all context the worker needs because a
worker may start blank:

- objective and definition of done;
- exact sources, paths, records, or questions it owns;
- sources, paths, and actions it must not touch;
- whether the task is read-only or permits edits or external actions;
- relevant names, dates, org rules, and user constraints;
- exact return contract.

Do not repeat a worker's searches in the main session while waiting. Spot-check
the returned evidence or rerun only the narrow query needed for verification.
Assigning the same item twice is allowed only when the second assignment is an
explicit read-only verification pass.

Keep delegation to two layers. Allow a worker to fan out only when that middle
layer genuinely compresses several sources into one result and the runtime
permits the additional depth.

## Return contracts

Use the contract that matches the job.

**Researcher**

- `SUMMARY`: 3-5 usable bullets.
- `FINDINGS`: each claim with source name, link or path, date, and a label
  (confirmed, single source, or inferred); show conflicting evidence both ways.
- `UNVERIFIED`: anything not confirmed, and any source that could not be reached.
- `SEARCHED`: queries and sources tried, including the ones that found nothing.

**Summarizer**

- `HEADLINE`: one sentence.
- `KEY POINTS`: 3-7 concrete bullets.
- `DECISIONS / ACTIONS`: who, what, and by when, only when present.
- `OPEN`: disagreements and unanswered questions, only when present.
- `OMITTED`: what was excluded or unreadable, and where it remains available.

**Bulk worker**

- `RULE`: the rule applied, in one sentence.
- `DONE`: count processed, out of the total.
- `SKIPPED`: each skipped item and reason.
- `SAMPLE`: three processed results to spot-check.
- Skip an item the rule does not cover. Stop instead of improvising when more
  than 10 percent of items do not fit.

**Fact checker**

- `VERDICT`: clear to send, fix first, or blocked.
- `WRONG`: claim as written, what the source says, source and date.
- `UNVERIFIED`: claim, where you looked, what would settle it.
- `RIGHT BUT MISLABELED`: value correct, framing wrong.
- `CHECKED AND CORRECT`: a count.
- Read-only: reports the gap, never rewrites the draft.

**Problem solver**

- `ANSWER`: the conclusion in one to three sentences.
- `WHY`: checkable steps and evidence.
- `RULED OUT`: alternatives checked and why each fails.
- `CONFIDENCE`: high, medium, or low, and what would change it.
- `OPEN`: what remains unsettled and what would settle it.

**Verifier**

- `VERDICT`: pass, fail, or pass-with-issues.
- `ISSUES`: exact location, problem, and evidence.
- `UNVERIFIED`: claims that could not be checked.
- Remain read-only. Do not edit, send, post, or fix.

## Local Codex custom agents

Local Codex recognizes standalone TOML agents in `~/.codex/agents/` for one
user or `.codex/agents/` for a trusted project. Hosted ChatGPT Work does not
have a documented mechanism for importing or persisting these local TOML
files.

This skill includes ten Codex templates under `assets/codex-agents/` and a safe
installer that never overwrites a file:

```bash
bash "${CLAUDE_SKILL_DIR}/scripts/install-codex-agents.sh"
```

`${CLAUDE_SKILL_DIR}` is this skill's folder. Codex does not fill it in, so use
the path relative to the skill folder. Run the installer only when the user asks
for the local agents.

The templates are tagged by tier, and the installer pins the current model for
each tier from Codex's catalog:

- **Frontier** (newest Astra): `sol-reviewer`. Its credits cost four times Sol's
  (OpenAI's Codex pricing page, read 2026-12-30).
- **Standard** (newest Sol, the everyday workhorse): verification, research,
  summaries, fact checks, ingestion, council members, and hard problems.
- **Fast** (newest Luna): `org-bulk-worker` and `luna-leaf`.

All run at medium effort except bulk work at low and the problem solver at high.
Rerun with `--sync` after a new GPT release. The names `sol-reviewer` and
`terra-ingest` date from an earlier model line-up; the tag decides the model, not
the name.

## Verification

A worker's report is a claim. Re-open changed files, rerun the relevant test or
query, and spot-check worker claims before reporting completion. Use a read-only verifier when stakes
justify the extra cost. If no suitable verifier is available, perform a narrow
inline second pass and label remaining uncertainty.
