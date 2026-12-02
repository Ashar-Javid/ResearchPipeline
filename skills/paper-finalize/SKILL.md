---
name: paper-finalize
description: Finalize a LaTeX research paper in two passes, first a visual pass that redraws every data figure in one professional journal style (IEEE by default) with no overlaps, grids, consistent method encodings and a validated colorblind-safe palette, then an editorial pass that reads the whole paper for coherence, argument, interpretation of results and trade-offs, diagrams, writing style and page layout. Use when the user asks to finalize, polish or make submission-ready a paper or manuscript, to make plots cleaner or professional or IEEE style, to fix figure placement or page gaps, or to give a paper a thorough read for coherence.
---

# Paper finalize: visual pass, then editorial pass

Two passes, always in this order, never in parallel: the editorial pass places and sizes figures, so it must see the
final figures, and two agents editing the same files collide.

## 0. Inventory (lead, before any agent)
1. Locate the manuscript folder (`main.tex`, `sections\`, `figures\`, `refs.bib`) and the code/results folder the figures
   come from. Every data figure must be reproducible from a results file (CSV); list figures with no script yet.
2. Identify the venue style. Default IEEE two-column (column 3.5 in, text 7.16 in, Times, 8 pt). For other venues set the
   widths and font in the style module (section 1) and say so in the briefs.
3. Collect the paper's sources of truth (proofs, code records, result files, logs) so the editorial agent can check every
   number. Collect pending corrections (stale numbers, renamed methods, decided titles) and the author's style rules
   from CLAUDE.md files (e.g. "no limitations sections, no hedging").
4. Check the build: the LaTeX engine path (MiKTeX `pdflatex` + `bibtex`, or Tectonic), and that it compiles now.

## 1. Visual pass (one agent, model: opus)
- Copy `assets/ieee_figstyle.py` into the manuscript's `figures\` folder as `_figutil.py` and set `RUNS` and the `STYLE`
  map (one entry per method/role used in the paper; keep "ours" the strong solid line, theory/bounds black or gray
  dashed/dotted). Brief: `references/figure-pass.md` (fill the placeholders).
- Load the `dataviz` skill first and give the agent the absolute paths of its `references/anti-patterns.md`,
  `marks-and-anatomy.md`, `color-formula.md`, `palette.md` and `scripts/validate_palette.js`. The palette must pass the
  validator (light mode, adjacent pairs); series also differ by marker and line style for black-and-white print.
- The agent must render every figure to PNG and look at it (Read tool) before calling it done.

## 2. Editorial pass (one agent, model: opus, after the visual pass reports)
- Brief: `references/editorial-pass.md` (fill the placeholders: paper path, sources of truth, required corrections,
  author style rules, page budget, remaining TBD slots).
- The agent reads the whole paper first, then edits section by section, checks every number against the sources,
  adds a trade-offs / design-guidance discussion, fixes diagrams and layout, compiles to zero errors, zero undefined
  references and zero overfull boxes, and inspects rendered pages if PyMuPDF is available.

## 3. Lead checks after each pass
- Rebuild yourself and grep the log for `^!`, `undefined`, `Overfull`; report the page count and where the body ends.
- Spot-check three numbers in the text against their result files.
- Relay to the user: what changed, figures merged or redesigned, numbers corrected, remaining TBD slots, and anything the
  agents could not verify. Never claim a figure looks right without having rendered it.

## Rules that hold for every paper
- Data never changes in these passes: figures are redrawn from the existing results, text numbers must match them.
- Theorem statements are never strengthened and hypotheses never dropped; check against the proof sources.
- No dual y-axes; no rainbow palettes; legends never cover data; no text below 7 pt at final size; vector PDF output
  included at `\columnwidth` or `\textwidth` so fonts are not rescaled.
- Respect the author's writing rules from CLAUDE.md (they override generic style guides) and the Schulzrinne
  "Writing Technical Articles" conventions otherwise.
- Agents write each file as soon as it is finished so an interruption loses little; keep local compute small.
