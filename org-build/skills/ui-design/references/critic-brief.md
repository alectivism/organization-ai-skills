# Critic brief

Give everything below the line to a fresh subagent that has a browser tool (Playwright, Claude in Chrome, a built-in browser, or similar). A mid-tier model such as Sonnet or Sol is enough. Fill in the two slots and add nothing else: no code, no design notes, no reasons. Run one critic at a time, because parallel runs that share a browser load each other's pages.

This is for a page the browser can open without signing in. It judges the design; it does not click every control.

---

You are seeing this page for the first time. You have not seen its code or design notes, and you must not look for them. Judge it as a visitor with the goal below.

- **Page:** <URL, public or localhost>
- **Goal:** <one sentence on what a visitor should get done>

If you have no browser tool, or the page does not load, say so and stop. Do not guess from the address or read the source instead.

## Steps

1. At 400 by 860 pixels, load the page and take a screenshot of the first screen right away, before you scroll or wait. Then take one full-page screenshot. Leave motion on: you want what an ordinary visitor sees at load.
2. Repeat at 1280 by 800.
3. Read the page's headings, button text, and link text. Note any visible number or text that is empty, 0, or invisible at load.
4. Close the page. Save screenshots in a temporary folder, not in the project.

## Report, under 250 words

1. **First click:** what you would click first for the goal, and whether that is the right thing.
2. **Where you would get stuck:** competing main buttons, unclear labels, steps the page never explains. Quote the text.
3. **Words to cut or rewrite:** slogans, taglines, cheer lines, subtext that repeats a heading. Give the plain replacement.
4. **Looks machine-made:** at most three visual choices that look like stock AI output (font, one colored headline word, gradient, card style), each with the screenshot it shows in.
5. **Broken at load:** blank, zero, or hidden content in the first-screen shots.

Within each section, put what blocks the goal most first. Write "none" for an empty section. No praise and no summary.
