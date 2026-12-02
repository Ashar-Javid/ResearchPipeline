"""TEMPLATE - learning architecture / block diagram (generic CTDE layout, placeholder labels).

Panels with tinted header bars, neural-network glyphs on learned blocks, agent icon on the
per-agent panel, illustrated environment, dashed training-only region, orthogonal connectors.
1 BU = 1 mm; double column (181.8 x 80 mm).

    blender -b -t 3 --python tpl_architecture.py -- [--final] [--out DIR]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import wfig as W  # noqa: E402
import icons as IC  # noqa: E402
from palettes import LANES  # noqa: E402

args = W.args()
FINAL = "--final" in args
OUT = args[args.index("--out") + 1] if "--out" in args else os.path.join(HERE, "..", "gallery")
W.reset()
CW, CH = 181.8, 80.0
B8, B7, S65 = 8 * W.PT, 7 * W.PT, 6.5 * W.PT
INK, GREY = W.INK, "#555555"


def panel(name, x0, y0, w, h, title, lane, dashed=None, icon=None):
    """Panel with a tinted header bar (title left, optional icon)."""
    edge, tint = LANES[lane]
    W.box2d(name, x0, y0, w, h, "#ffffff" if not dashed else tint, edge, r=1.5, edge_w=0.35, z=0.0, dashed=dashed)
    W.box2d(name + "_header", x0 + 0.6, y0 + h - 6.6, w - 1.2, 6.0, tint if not dashed else "#ffffff", None, r=1.1, z=0.05)
    tx = x0 + 3
    if icon:
        icon(name + "_icon", x0 + 4.5, y0 + h - 3.6)
        tx = x0 + 8.5
    W.rich_text(name + "_title", "{b:%s}" % title, (tx, y0 + h - 3.6, 0.6), B8, align="LEFT", hexc=edge)


def block(name, x0, y0, w, h, lines, lane, nn=False):
    edge, tint = LANES[lane]
    W.box2d(name, x0, y0, w, h, "#ffffff", edge, r=1.0, edge_w=0.3, z=0.1)
    tx = x0 + w / 2
    if nn:
        IC.neural_net(name + "_nn", x0 + 1.5, y0 + 1.5, 8.0, h - 3.0, edge, layers=(3, 4, 2), z=0.3)
        tx = x0 + 10 + (w - 10) / 2
    W.rich_lines(name + "_text", lines, tx, y0 + h / 2, B7)


def arrow(name, pts, label=None, at=None, dashed=None, col=INK, align="CENTER"):
    W.arrow2d(name, W.rounded_path(pts, 1.2), 0.35, col, head=1.8, dashed=dashed, z=0.4)
    if label:
        W.rich_text(name + "_label", "{i:%s}" % label, (*at, 0.6), S65, align=align)


# ------------------------------------------------------------------ LAYOUT (replace labels)
panel("agent", 2, 22, 70, 56, "Agent {i:i} (decentralized execution)", "blue",
      icon=lambda n, x, y: IC.drone(n, x, y, 5.0, LANES["blue"][0], z=0.3))
block("actor", 8, 50, 40, 14, ["Actor {i:\u03c0}{sub:{i:\u03b8}}", "local policy"], "blue", nn=True)
block("filter", 8, 28, 40, 14, ["Safety filter", "action projection"], "purple")
panel("train", 112, 22, 67.8, 56, "Training only (centralized)", "grey", dashed=(2.0, 1.2))
block("critic", 118, 50, 56, 14, ["Critic {i:V}{sub:{i:\u03d5}}({i:s})", "global state"], "grey", nn=True)
W.box2d("buffer", 118, 28, 56, 14, "#ffffff", GREY, r=1.0, edge_w=0.3, z=0.1, dashed=(1.5, 1.0))
W.rich_lines("buffer_text", ["Rollout buffer", "{i:(o, a, r, s)}"], 146, 35, B7)
W.box2d("env", 2, 2, 177.8, 15, "#efefef", INK, r=1.5, edge_w=0.35, z=0.0)
W.rich_text("env_title", "{b:Environment}", (6, 9.5, 0.6), B8, align="LEFT")
for k in range(3):
    IC.drone(f"env_uav{k}", 70 + 30 * k, 9.5, 8.0, ["#4477AA", "#EE6677", "#228833"][k], z=0.4)
    IC.signal_waves(f"env_wave{k}", 75 + 30 * k, 9.5, 6.0, GREY, z=0.4)
    for u in range(2):
        IC.person(f"env_user{k}{u}", 81 + 30 * k + 5 * u, 9.2, 6.0, ["#4477AA", "#EE6677", "#228833"][k], z=0.4)

arrow("obs", [(4.5, 17), (4.5, 57), (8, 57)], "observation {i:o}{sub:{i:i}}", (6, 46), align="LEFT")
arrow("proposal", [(28, 50), (28, 42)], "proposal", (29.5, 46), align="LEFT")
arrow("action", [(48, 35), (60, 35), (60, 17)], "action {i:a}{sub:{i:i}}", (61.5, 26), align="LEFT")
arrow("transition", [(150, 17), (150, 28)], "transition", (151.5, 19.6), align="LEFT")
arrow("value", [(146, 42), (146, 50)])
arrow("gradient", [(118, 57), (48, 57)], "policy gradient (training only)", (83, 59.9), dashed=(1.5, 1.0), col=GREY)

W.ortho_top_camera(CW / 2, CH / 2, CW)
W.setup_render(4296, int(4296 * CH / CW), 100 if FINAL else 25)
W.world_color("#ffffff", 1.0)
os.makedirs(OUT, exist_ok=True)
W.save_and_render(os.path.join(OUT, "tpl_architecture.blend"), os.path.join(OUT, "tpl_architecture.png"))
