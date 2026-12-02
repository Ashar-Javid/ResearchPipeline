# ResearchPipeline

Claude instruction manual for writing, reviewing and finalizing research papers: writing guides, a two-pass finalization skill (visual pass, then editorial pass), and a figure toolchain (Blender and draw.io) for system-model and architecture figures.

## Contents
| Path | What it is |
|---|---|
| `guides/paper-writing-guide.md` | Section-by-section writing guide (abstract, introduction, related work, system model, problem, method, theory, results, conclusion, sentence style). |
| `guides/abstract-guide.md` | Abstract rules drawn from an analysis of 16 strong abstracts. |
| `skills/paper-finalize/` | Claude skill: visual pass (one consistent IEEE figure style, validated palette) then editorial pass (coherence, trade-off discussion, style, layout, build checks). Includes the brief templates and `ieee_figstyle.py`. |
| `skills/blender-figures/` | Claude skill for publication figures (3D system models, icon schematics, architecture and timing diagrams). |
| `FigureLibrary/` | The library the figure skill uses: `lib/` (Blender and draw.io helpers), `templates/`, `icons_svg/`, `GUIDE.md`, `render.ps1`, style `references/`. Third-party 3D assets are not included; see `FigureLibrary/assets/README.md`. |
| `rules/research-rules.md` | Standing rules to paste into your `CLAUDE.md`. |

## Install
1. Copy `skills/paper-finalize` and `skills/blender-figures` into `~/.claude/skills/` (Windows: `%USERPROFILE%\.claude\skills\`).
2. Copy `guides/` next to your Claude config and `FigureLibrary/` where you like; the skill files refer to `S:\Research\FigureLibrary` and `S:\ClaudeData\.claude\guides`, so edit those paths to your locations.
3. Add `rules/research-rules.md` to your `CLAUDE.md`.

## Workflow
1. Read the venue's author guide and create a submission folder.
2. Run the `paper-finalize` skill: figures first, then the editorial pass, never in parallel.
3. Check the abstract limit, page limit, undefined references and overfull boxes; render and look at every page.

## Licence
MIT; see `LICENSE`. Third-party assets keep their own licences.
