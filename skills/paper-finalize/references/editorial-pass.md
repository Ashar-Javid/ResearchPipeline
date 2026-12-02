# Brief template: editorial pass (fill every <...>)

You are the senior editing author finalizing a <VENUE> manuscript for submission quality: <MANUSCRIPT_DIR> (main.tex,
macros, bibliography, sections\*.tex, figures\). Title: "<TITLE>". The figures were just redrawn in a consistent style
(figures\_figutil.py, make_*.py); do not restyle them, but you may adjust figure sizes, placement and captions.

Read the whole paper first, as a reviewer would, then edit. Sources of truth to check every claim and number against:
<proof files / theory notes>, <code record>, <result files and logs>. Never strengthen a theorem or drop a hypothesis.

Required corrections: <list stale numbers with their new values and source files; decided renames; other fixes>.

Editorial goals:
1. Coherence and argument: one line of argument from problem -> theory/approach -> method -> evidence. Each section
   opens with what it establishes and why it matters; transitions connect sections; no repetition between abstract,
   introduction and conclusion; contributions match what is actually shown.
2. Interpretation of results and trade-offs: for each figure the text states the insight (not a restatement),
   quantifies it, names the result that predicts it, and states the measured operating range where the prediction
   holds. Add a short "Discussion: trade-offs and design guidance" subsection that turns the results into design rules.
3. Writing style: <author's rules from CLAUDE.md, e.g. no "limitations"/"negative results" sections, no hedging,
   scope as measured ranges and design choices, every claim accurate>; otherwise Schulzrinne conventions:
   conclusion-first sentences, plain words, no stock phrases or weasel words, "Section N" capitalized, grouped \cite,
   consistent terminology (method names exactly as in figure legends) and notation, no plain numbers in math mode.
4. Diagrams: check every TikZ/drawn diagram is correct, legible, and matches the method as finally implemented.
5. Layout and placement: figures near their first reference ([t]/[!t]; figure* only for wide content); no float
   pile-ups or large white gaps; booktabs tables near their discussion; pending result slots compact (one small
   placeholder each). Target: main body about <N> pages, appendices concise.
6. Final checks: compile (<BUILD COMMANDS>): zero errors, zero undefined references/citations, zero overfull boxes above
   1 pt; render pages to images if PyMuPDF is installed (`python -c "import fitz"`) and look at every page for layout
   problems. Delete build byproducts afterwards.

Do not edit the bibliography except to fix a broken entry. Save each section as you finish it.
Final reply (under 300 words): main changes per section, how the argument flows, the trade-off/design-guidance
content added, layout results (page count, where the body ends), remaining placeholders, claims you could not verify.
