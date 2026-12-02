# Blender Figure Guide (all papers)

How we make publication figures for wireless-communication and learning papers with Blender:
3D isometric/perspective system models, flat vector-style icon schematics, architecture/block
diagrams, and timing diagrams. Library: `S:\Research\FigureLibrary\lib`. Templates: `templates\`.

---

## 1. Setup (done once on this workstation)

| Item | Location / command |
|---|---|
| Blender 5.3 | `S:\Programs\blender.exe` (portable) |
| uv / uvx | `%LOCALAPPDATA%\Microsoft\WinGet\Packages\astral-sh.uv_...\uvx.exe` |
| Blender MCP add-on | "MCP for Blender" 2.0 (ahujasid/blender-mcp), enabled in user prefs, auto-starts a socket on `localhost:9876`; telemetry off |
| Claude Code MCP server | user scope: `claude mcp add blender -s user -e DISABLE_TELEMETRY=true -- uvx blender-mcp` (check: `claude mcp get blender`) |

Two ways to drive Blender:

1. **Scripted, headless (canonical).** Every figure is a Python build script. Reproducible, diffable,
   one command per figure: `blender -b -t 3 --python build_figX.py -- [--final]`.
2. **Interactive via MCP.** Open Blender (the add-on starts its server), then a Claude session uses
   the `blender` MCP tools to inspect the scene, take viewport screenshots and try tweaks. Port any
   change you keep back into the build script, so the script stays the source of truth.

Local CPU rule: render with `-t 3`, one figure at a time; check machine load first.

## 2. Choosing the tool for a figure

| Figure | Tool |
|---|---|
| System model with geometry (UAVs, BS, RIS, users, buildings), 3D trajectories | **Blender 3D** (`assets3d`, isometric or perspective camera) |
| Top-down topology / protocol schematic with icons | **Blender 2D** (`icons`, ortho top camera) or TikZ |
| Learning architecture, block diagram, pipeline | **Blender 2D** (panels, `neural_net` glyphs), or TikZ when the figure is mostly math |
| Timing / frame structure | **Blender 2D** (`tpl_timeline`) or TikZ |
| Data plots (curves, bars, CDFs) | **matplotlib**, not Blender (see the `dataviz` and `paper-finalize` skills) |

Image generators (e.g. Nano Banana) are only for mood boards: they cannot preserve exact topology,
element counts or data, so they never produce a final figure.

## 3. Workflow per figure

1. **Spec first.** Write a short spec (message, data source, element counts, print size, palette).
   Every number comes from the system model or a data file (JSON exported from the simulator).
2. **Copy the closest template** from `templates\` into the paper repo (`docs/figures/blender/`).
3. **Build geometry** with the library; one collection per layer; name objects `F<fig>_<role>_<idx>`.
4. **Preview at 150 dpi** (`resolution_percentage = 25`) and inspect the PNG.
5. **Correct**: overlaps, label collisions, line weights, colour contrast, greyscale legibility.
6. **Final at 600 dpi** with `--final`: PNG + `.blend` into the paper's `figures/`.
7. Keep the `.blend` editable: Text objects stay text, no applied modifiers that hide parameters.

## 4. Library API (lib/)

```python
sys.path.insert(0, r"S:\Research\FigureLibrary\lib")
import wfig as W, assets3d as A3, icons as IC
from palettes import ROLE, LANES, TOL_BRIGHT, OKABE_ITO, IEEE
```

**wfig** (core)
- Scene: `reset()`, `collection(name, parent)`, `empty()`, `args()`.
- Colour/materials: `lin(hex)`, `darken(hex, f)`, `emission(hex, alpha)`, `principled(hex, alpha, rough)`, `gradient_emission(a, b)`.
- Geometry: `tube(pts, r, mat, dashed=(dash, gap))`, `curve_obj`, `dash`, `box2d` (rounded, optional dashed edge), `circle2d`, `fill2d`, `outline2d`, `arrow2d` (polyline with head), `rounded_path` (orthogonal connectors), `brace2d`, `star_pts`, `arrow3d`, `cone`, `cylinder`, `uv_sphere`, `torus`, `disc`, `mesh`.
- Text: `rich_text(name, markup, loc, size, align)` with `{b:..}` `{i:..}` `{sub:..}` `{sup:..}` (nestable),
  `rich_lines`, `measure`, `wrap(..., style)`, `fit_lines(lines, size, max_w, max_h, min_size)`.
- Cameras/render: `ortho_top_camera` (2D), `iso_camera(target, scale, azimuth, elevation)` (true isometric 45/35.264),
  `persp_camera`, `fit_ortho(cam, points, margin)`, `setup_render(w, h, percent)`, `world_color`, `sun`,
  `outlines(collection, hex, thickness_px_at_600dpi)`, `billboard(obj, cam)`, `save_and_render(blend, png)`.

**assets3d**: `quadrotor`, `person`, `building` (window-grid facade shader), `tree`, `base_station` (sector panels),
`ris_panel(rows, cols)` (exact element count, stored as custom props), `antenna_array(n_x, n_y)` (ULA/UPA), `vehicle`.

**icons** (flat 2D): `drone`, `person`, `base_station`, `ris(rows, cols)`, `antenna`, `signal_waves`, `neural_net`,
`graph`, `server`, `cloud`, `phone`, `satellite`, `car`, `building`.

## 5. Recipes by diagram type

### 5.1 3D isometric / perspective system model (`tpl_3d_isometric.py`)
- Camera: orthographic true isometric (`iso_camera`, azimuth 45, elevation 35.264) for technical
  scenes; perspective (lens 35-50 mm) only for large areas where depth helps. Fit with `fit_ortho`.
- Lighting: one sun (strength ~2.1, angle 8 deg, rotation (50, 0, 35)) + white world 0.5, Standard
  view transform. Calibrate so the ground renders at its base colour (sample a pixel).
- Outlines: Freestyle on the icon collection only (`outlines`), ~2.5 px at 600 dpi; never on ground/grid/links.
- Context objects (buildings, trees, terrain) must not contradict the channel model: with a LoS
  model keep buildings outside the service area and below the flight altitude.
- Icons enlarged for legibility -> caption says "icons not to scale"; keep enlarged icons from
  overlapping when the real objects do not (e.g. UAV pairs closer than the icon span).
- Labels: billboarded rich text, floored at 7 pt at print size (compute BU/mm from camera distance).
- Legend: flat icons parented to the camera, in empty frame space (a top strip works for perspective scenes).

### 5.2 Flat icon schematic (`tpl_icon_schematic.py`)
- 1 BU = 1 mm, ortho top camera, emission materials only, no lights.
- Same icon in the legend as in the drawing; one icon size per entity type.

### 5.3 Architecture / block diagram (`tpl_architecture.py`)
- Panels with tinted header bars and an icon (agent/drone) in the per-agent panel.
- Learned blocks carry a `neural_net` glyph; rule-based blocks stay plain; guarantees get a badge.
- Training-only parts: dashed grey border and dashed connectors.
- Connectors: `rounded_path` orthogonal routes; never through a box or a label; labels italic 6.5 pt.

### 5.4 Timing diagram (`tpl_timeline.py`)
- One axis per time scale, icon column + bold row labels (positions computed from measured text widths).
- Zoom connectors (dashed grey) when one row is a magnification of another; braces for durations.

## 6. Standards (IEEE default)

| Rule | Value |
|---|---|
| Widths | single column 3.5 in (88.9 mm), double column 7.16 in (181.8 mm) |
| Resolution | line art > 600 dpi; colour > 300 dpi -> we render all figures at 600 dpi |
| Pixels | column-wide >= 1050 px, page-wide >= 2150 px (at 300 ppi) |
| Fonts | Times New Roman (matches IEEEtran): titles 8 pt bold, body 7 pt, smallest 6.5 pt |
| Lines | >= 0.1 mm printed; box borders 0.3-0.35 mm; arrows 0.35 mm, head 1.8 mm |
| Margins | 2 mm free at every frame edge |
| Output | PNG, RGBA, 16 bit, transparent film; `.blend` alongside |

Line-style code for links (colour AND pattern, survives greyscale):

| Link | Style |
|---|---|
| desired / serving | solid, entity colour |
| interference | dashed, `#c0392b` |
| RIS-reflected / relayed | long dash, `#2f9a68` |
| backhaul / backbone | dashed, `#8a8a8a` |
| control / coordination (active) | solid thick, `#222222` |
| training-only | dashed, `#555555` |

Colour: qualitative sets from `palettes.py` (Okabe-Ito, Paul Tol bright/vibrant/muted), used as
given; never encode meaning by colour alone.

## 6b. Data plots (matplotlib): best practices from reference figures

Distilled from the user's reference set (IEEE/ComMag figures with grouped dual-axis bars and
line plots). Data plots are matplotlib, never Blender or draw.io.

**Encoding**
- One colour per method, fixed across every figure of a paper (proposed method always the same,
  strongest colour; oracle/optimal a neutral dark or gold; random/baselines muted).
- Second metric on a twin axis: draw it as a narrower bar *inside* each primary bar (overlap bars),
  same hue family but darker, with a hatch pattern (`//`, `xx`, `..`) so print/greyscale separates
  the two metrics; or a line with markers on the twin axis (line-bar combo).
- Lines: distinct colour + marker (o, s, D, ^, v) + line style (solid, dashed, dotted, dash-dot)
  per method; markers every point for <= 10 points, `markevery` otherwise; open markers for a
  derived/best-of selection.
- Log or symlog axis when values span orders of magnitude (relative gains in %).

**Annotations**
- Value labels on bars: rotated 90 deg, small (6-6.5 pt), placed just above the bar, units
  included ("1.37 dB", "+516.1%"); two stacked values when two metrics share a bar group.
- Reference lines (Rayleigh distance, thresholds) dotted grey with a short text label.
- Confidence bands: translucent fill (alpha 0.2) around the mean line; state seeds in the caption.

**Legends and axes**
- Boxed legends with a bold title naming the metric ("SINR gain", "Relative EE gain"); one
  legend per axis, placed at the matching side (left legend for left axis, right for right).
- Legends in empty plot space (top corners), 2 columns when entries are many; never over data.
- Bold axis labels with units in parentheses; both twin axes labelled; ticks inward or outward
  consistently; light dotted horizontal grid only (major ticks); frame on all four sides.
- Times New Roman (matches IEEEtran) or the paper's text font, 8 pt labels, 7 pt ticks/legend.

**Layout**
- Single-column width 3.5 in (height 2.2-2.6 in); double column 7.16 in for grouped bars with
  many groups; stacked subplots share the x-axis and use (a)/(b) labels.
- Export vector PDF (`savefig(..., bbox_inches="tight", pad_inches=0.02)`) plus a 600 dpi PNG preview.

## 6c. Architecture / framework diagrams: best practices from reference figures

- **Layered or phased panels** with a coloured title strip (vertical strip on the left for
  stacked layers, or a header bar on top), one tint per layer; dashed panel for training-only or
  optional parts.
- **Icons on every block that is a thing** (LLM, database/knowledge base, server, BS tower, RIS
  grid, UAV, users, phone, satellite); text-only boxes for operations. Icons sit at the block's
  left or top-left, same size within a figure.
- **Pills/chips** (small rounded tags) for lists of sub-components inside a panel
  (e.g. "Rician fading", "Rayleigh fading").
- **Numbered step badges** (circled 1, 2, 3...) when a sequence matters; a coloured legend strip
  for message types or link types.
- **Arrows**: thick, filled heads, orthogonal routing, colour-coded by meaning; data flow solid,
  feedback/training dashed; labels sit on a white plate next to the arrow, never on top of it.
- **Inline mini-scene** (small isometric/flat illustration) for the physical environment instead
  of a plain "Environment" box.
- Tools: draw.io generated from Python (vector PDF via `draw.io.exe -x -f pdf --crop`), icons from
  `icons_svg/` or draw.io libraries; TikZ when the diagram is mostly math.

## 6d. Global format rule (user standard, all papers)

- **Shape**: square-ish single column (3.5 in wide, 2.6-3.5 in high) OR wide-and-compact double
  column (7.16 in wide, 2.4-3.2 in high). Nothing else.
- **White space**: crop to content; no empty bands around a 3D scene; legends never pad the canvas.
- **Labels**: direct labelling next to the element (on a light plate if it crosses lines); a legend
  only when direct labels would clutter; self-explanatory items (a drone, a person, a building)
  carry no label.
- **Colour**: muted, light-to-mid tones (Tol muted/light family or the role palette); avoid
  saturated brights and heavy dark fills; at most one strong accent per figure.
- **Clutter**: remove context objects that do not carry the message; keep motion, links and
  geometry readable first.

## 7. Pre-export checklist
- [ ] Every count (antennas, RIS elements, UAVs, users) and coordinate matches the system model.
- [ ] No element within 2 mm of the frame edge; no label overlaps another element.
- [ ] Smallest text >= 6.5 pt at print size; strokes >= 0.1 mm.
- [ ] Greyscale preview readable (each element type has its own shape or line style).
- [ ] Caption states anything stylized (icons not to scale, illustrative context objects).
- [ ] Final PNG at 600 dpi and editable `.blend` saved together.

## 8. Blender 5.x notes / troubleshooting
- Engine id `BLENDER_EEVEE`; transparency via `material.surface_render_method = "BLENDED"`.
- New materials already have node trees; `use_nodes` is deprecated (harmless).
- Set `view_settings.view_transform = "Standard"` (the default AgX washes out flat colours).
- Freestyle line thickness is in render pixels: scale it with `resolution_percentage`.
- Parenting: library meshes are built in world coordinates with identity transforms, so parenting
  needs no inverse matrix. Avoid `bpy.ops` primitives in scripts (context-dependent, slow).
- Text width measurement needs `view_layer.update()`; `wfig` caches measurements.
- PowerShell mangles multi-line `--python-expr`; always run script files.

## 9. Online resources
- Blender manual: https://docs.blender.org/manual/en/latest/ ; Python API: https://docs.blender.org/api/current/
- Blender MCP: https://github.com/ahujasid/blender-mcp
- IEEE graphics (resolution and size): https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-graphics-for-your-article/resolution-and-size/
- Colour: Paul Tol schemes https://personal.sron.nl/~pault/ ; Okabe-Ito https://jfly.uni-koeln.de/color/
- CC0 assets (if a detailed model is ever needed): Poly Haven https://polyhaven.com , ambientCG https://ambientcg.com , Kenney https://kenney.nl
- Icon references (we draw icons procedurally, so no licence obligations): Tabler (MIT), Material Symbols (Apache-2.0)
- Style references: `references\REFERENCES.md`

## 6e. Data-plot rules from UAV / DRL / communication-control papers (2026-11-27)

Reviewed: DHiDRL (updated), MAHPPO-AM UAV swarm (2509.23905), GCA-DRL comm-control (2410.11316), CMDP UAV swarm (2303.10398),
Eisen comm-control codesign (2202.03976), Zeng-Xu-Zhang rotary-wing UAV (TWC, 1804.02238).
- **Training curves:** faint raw + smoothed solid, constraint level as a dash-dot line in the series colour, multiplier on an aligned
  panel, zoom inset with a connector for transients, legend outside the curves.
- **Distributions:** CDF step lines (sparse markers, tail inset), box/strip for few groups; never overlaid histograms.
- **Trajectories:** equal aspect, start/end markers, time stamps along the path, companion speed-vs-time panel.
- **Sweeps:** same grid for all methods, marker + line style per method, shared y across a row, training condition as a vertical
  dash-dot line. **Reliability:** success versus requirement with a worst-seed lower bound in a table.
- **Seeds:** with two seeds show each seed as a marker and the mean as the filled marker; a min-max band only from three seeds.
- **Palette:** validate every categorical set with the dataviz validator (`validate_palette.js`); neutral grey for references; give
  every low-contrast hue a marker and a direct label.
