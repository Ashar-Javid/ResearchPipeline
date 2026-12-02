# Brief template: visual pass (fill every <...>)

Task: make every data figure in the <VENUE, e.g. IEEE journal> manuscript at <MANUSCRIPT_DIR> look professional and
print-ready, consistent across the whole paper, with no text/line overlaps. The data must not change: every figure is
redrawn from its existing results file.

Inputs:
- Manuscript: main.tex, sections\*.tex (find every \includegraphics with its caption and label), figures\ (existing
  figures, any make_<fig>.py scripts, and the shared style module _figutil.py copied from the paper-finalize skill).
- Data: results files under <RESULTS_DIR> (read existing scripts to find which file feeds which figure). Figures with
  no script get one, so every figure is reproducible.
- Visualization guidance (read): <DATAVIZ_DIR>\references\anti-patterns.md, marks-and-anatomy.md, color-formula.md,
  palette.md. Validate the categorical palette:
  `node <DATAVIZ_DIR>\scripts\validate_palette.js "<hex,...>" --mode light` and fix any FAIL. The web, hover and dark-mode
  parts do not apply to print.

Style (all of it lives in figures\_figutil.py, used by every script):
- Sizes: single column <3.5> in wide, double column <7.16> in; heights by content (single column typically 2.2-2.6 in).
  Vector PDF plus a 300-dpi PNG preview, saved at exact size; included at \columnwidth or \textwidth.
- Fonts: <Times-like serif with STIX mathtext>, 8 pt labels and ticks, 7-8 pt legends, never below 7 pt at final size.
- Light major grid on both axes, behind the data; minor grid only on log axes and only if light.
- One encoding per method across all figures (color + marker + line style), readable in black-and-white print:
  <list the methods/roles and which one is "ours">. Theory and bound curves black/gray dashed or dotted without markers.
- 95% confidence bands or light error bars where the data has seeds/repetitions.
- No in-plot titles (the caption is the title); axis labels with units; legends never cover data (empty corner, or one
  row above the panels); panels tagged (a), (b) consistently.
- No overlaps or clipping of tick labels, legends, annotations; use constrained layout and check.
- Log scales where data spans decades; sensible limits; no empty plot regions; no dual y-axes (use a stacked subpanel).
- Replace internal code names with the paper's terminology in legends and labels.

Process: for EACH figure, regenerate it, open the PNG with the Read tool and look at it; fix collisions, clipping,
unreadable labels, crowded legends and inconsistent styling. Merge closely related single panels into one multi-panel
figure where that reads better; update \includegraphics, captions (self-contained) and keep labels working.
Rebuild the manuscript (<BUILD COMMANDS>) and fix errors. Do not change text other than captions and \includegraphics
lines (the editorial pass follows). Do not edit the bibliography. Delete build byproducts afterwards.

Final reply (under 200 words): figures regenerated (label -> script), figures merged or redesigned, the palette and its
validator result, anything not fixed.
