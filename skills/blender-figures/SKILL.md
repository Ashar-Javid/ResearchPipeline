---
name: blender-figures
description: Make publication figures in Blender for any paper - 3D isometric or perspective system models (UAVs, base stations, RIS, users, buildings), flat vector-style icon schematics, architecture/block diagrams, and timing diagrams - using the shared library at S:\Research\FigureLibrary. Use when the user asks for a system model figure, diagram, schematic, architecture figure, 3D scene, isometric figure, or anything involving Blender or the Blender MCP.
---

# Blender figures

The shared library and guide live at `S:\Research\FigureLibrary`. Read `GUIDE.md` there before
building or editing a figure; it is the source of truth for workflow, API and standards.

Core rules:
1. **Accuracy first.** Every count, coordinate and topology comes from the paper's system model or
   a data export; never invent parameters; ask when a configuration is ambiguous. Context objects
   (buildings, trees) must not contradict the channel model.
2. **Scripted and editable.** Each figure is a build script (start from `templates\`), run headless:
   `S:\Research\FigureLibrary\render.ps1 <script> [-Final]` (3 threads, BelowNormal; local CPU rule).
   The `.blend` stays editable: named objects, one collection per layer, text as Text objects.
   The `blender` MCP server (Blender add-on on localhost:9876) is for interactive inspection and
   tweaks; port kept changes back into the script.
3. **Preview, inspect, correct, then final.** 150 dpi preview -> look at the PNG -> fix overlaps,
   label collisions, line weights, greyscale legibility -> `--final` 600 dpi PNG + `.blend`.
4. **IEEE defaults**: 3.5 in / 7.16 in widths, Times New Roman, text >= 6.5 pt, strokes >= 0.1 mm,
   2 mm margins, link types distinguished by colour AND line style (see GUIDE section 6).
5. Data plots are matplotlib (dataviz / paper-finalize skills), not Blender. Image generators are
   never used for final figures.
6. Format rule (global): square-ish single column (3.5 in) or wide-compact double column (7.16 x 2.4-3.2 in); minimal white space; direct labels over legends; muted light-to-mid colours; no clutter (GUIDE 6d).
7. Flat diagrams (architecture, timing, 2D schematics) are draw.io generated from Python with `lib/drawiofig.py` (vector PDF, MathJax labels); 3D scenes are Blender.
8. New reusable assets or icons go into `S:\Research\FigureLibrary\lib` (then re-vendor into the
   paper repo's `docs/figures/blender/lib`), with a template or gallery render when useful.
