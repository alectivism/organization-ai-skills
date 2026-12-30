---
name: ui-design
description: "Rules for building or restyling any interface (site, web app, internal tool, phone screen) so it looks designed on purpose and a visitor can tell what to do next. Sets up the project's DESIGN.md, then has a fresh subagent judge the finished page cold. Use before the first UI edit of a session, and for \"build a page\", \"make this look better\", \"why does this look AI-generated\", or \"redesign this screen\"."
metadata:
  status: ready
---

# UI design

A list of things to avoid is not enough. A page can break none of the rules and still look generic, because its copy is slogans and its next step is unclear. Decide what the visitor should do first, then style it.

## Before the first edit

1. Read `DESIGN.md` at the project root. If it is missing and the work is more than a small fix, create it from the template below, using the code and what the user has told you. Keep it under 40 lines.
2. Reuse the project's components, tokens, and fonts before adding new ones.
3. Design around real content: the actual copy, representative data, the empty state, the longest label.

If the user's organization has a brand guide (for example a filled-in `brand-voice` skill), its colors, fonts, and logo rules go into `DESIGN.md` and win over the defaults here.

## Rules

- **Next step:** each screen has one user goal and an obvious next action. Use one primary button per view. Alternatives, such as a second platform or a waitlist, are secondary links. Dashboards and reference pages may have several actions, but none competes with the main one.
- **Copy:** labels name the action ("Edit goal"). Headings say what is there ("Records"), with no subtext that repeats them. Functional screens have no taglines, slogans, or cheer lines. Show a finished state through styling: a color plus a second cue such as a check or strikethrough. No exclamation marks or emoji in interface text.
- **Internal tools:** open straight into the working view, with compact spacing. No hero, no tagline, no landing-page frame.
- **Direction:** `DESIGN.md` names one reference and why it fits, the typefaces, and exact hex values for the ground, the ink, and one accent. A choice that matches a default below needs a stated reason.
- **Defaults that look machine-made:** avoid these unless `DESIGN.md` gives a reason. One colored word in the headline, purple or faint top-of-page gradients, glass cards, floating blobs, a generic software hero, stock icon grids, small eyebrow text in spaced capitals or monospace, 01/02/03 numbering, accent bars on cards, cream with a serif and rust, black with lime, amber, or neon, and Inter or Bricolage Grotesque for everything.
- **Motion:** keep it minimal. If the project animates, `DESIGN.md` fixes the durations, the easing, and what may move. Nothing readable starts hidden, blank, or at 0; a number that counts up shows its real value at load. Turn off nonessential motion under `prefers-reduced-motion`.
- **Everyone can use it:** body text has a contrast ratio of at least 4.5:1, every control works from the keyboard with a visible focus ring, and nothing depends on color alone.

## After it ships

Get one cold read per new or reworked screen. Start a fresh subagent that has a browser tool, and give it [references/critic-brief.md](references/critic-brief.md) with two things filled in: the URL and one sentence on what a visitor should get done. Do not give it the code, `DESIGN.md`, or your reasons, because a critic who knows the intent stops seeing the page. If you cannot start a subagent, open a new chat and paste the brief there.

Fix what you agree with. One pass is enough. When the user corrects a design choice, change the rule in `DESIGN.md` itself instead of adding a dated note.

## DESIGN.md template

```markdown
# Design
Audience and job: <who uses it, what they come to do>
Reference: <one site or app>, because <why it fits>
Type: <display font>, <body font>
Color: ground #…, ink #…, accent #… (one accent)
Motion: <none, or durations, easing, and what may animate>

## Screens
- <screen>: goal <…>; primary action <…>

## Project rules
- <overrides of the defaults above, each with its reason>
```
