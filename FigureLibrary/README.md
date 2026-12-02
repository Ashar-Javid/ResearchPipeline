# FigureLibrary

Shared Blender figure library for all papers: 3D isometric/perspective system models, flat
vector-style icon schematics, architecture/block diagrams and timing diagrams, at IEEE quality.

| Path | What |
|---|---|
| `GUIDE.md` | The guide: setup (Blender + MCP), workflow, API, recipes per diagram type, IEEE standards, checklist, troubleshooting, online resources |
| `lib/wfig.py` | Core: materials, geometry, rich text, arrows/braces, cameras (ortho, isometric, perspective), Freestyle outlines, render presets |
| `lib/assets3d.py` | 3D models: quadrotor, person, building, tree, base station, RIS panel (exact rows x cols), antenna array (ULA/UPA), vehicle |
| `lib/icons.py` | Flat icons: drone, person, base station, RIS, antenna, signal waves, neural net, graph, server, cloud, phone, satellite, car, building |
| `lib/palettes.py` | Okabe-Ito, Paul Tol schemes, wireless role colours, panel tints, IEEE sizes |
| `templates/` | Starter scripts: `tpl_3d_isometric`, `tpl_icon_schematic`, `tpl_architecture`, `tpl_timeline` |
| `gallery/` | Rendered template previews + editable `.blend` files |
| `references/REFERENCES.md` | Literature style survey (which published figures each convention comes from) |
| `render.ps1` | Headless render honouring the local CPU rule |

Quick start:

```powershell
S:\Research\FigureLibrary\render.ps1 S:\Research\FigureLibrary\templates\tpl_3d_isometric.py
```

Using it from a paper repo: copy a template into `docs/figures/blender/`, and at the top of the
build script resolve the library (the global copy first, a vendored snapshot as fallback, so the
paper repo stays reproducible on other machines):

```python
FIGLIB = os.environ.get("FIGLIB", r"S:\Research\FigureLibrary\lib")
sys.path.insert(0, FIGLIB if os.path.isdir(FIGLIB) else os.path.join(HERE, "lib"))
```

Refresh the vendored snapshot before committing paper figures:
`Copy-Item S:\Research\FigureLibrary\lib\*.py <repo>\docs\figures\blender\lib\`

Papers using the library: DRL_UAV (`A:\TheManitobaChapter\TheResearch\LiteratureReview\Paper1\docs\figures\blender`).
