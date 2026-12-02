"""TEMPLATE - multi-rate timeline (placeholder rates).

Rows of time axes with ticks, decision markers, frame blocks, braces and a zoom connector,
with an icon column. 1 BU = 1 mm; single column (88.9 x 40 mm).

    blender -b -t 3 --python tpl_timeline.py -- [--final] [--out DIR]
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
CW, CH = 88.9, 40.0
B7, S65 = 7 * W.PT, 6.5 * W.PT
BLUE, GREEN = LANES["blue"], LANES["green"]

# ------------------------------------------------------------------ RATES (replace)
ROWS = {"fast": ("slots", 28.0), "slow": ("frames", 12.0)}
FAST_PER_SLOW = 10
N_SLOW = 6
# ------------------------------------------------------------------

wmax = max(W.measure("{b:%s}" % r[0], B7) for r in ROWS.values())
ICON_X = 4.6
XS = ICON_X + 2.5 + 1.2 + wmax + 1.5
XE, TIP = 84.0, CW - 2.1
for key, (lab, y) in ROWS.items():
    W.arrow2d(f"axis_{key}", [(XS, y), (TIP, y)], 0.3, W.INK, head=1.6)
    W.rich_text(f"label_{key}", "{b:%s}" % lab, (XS - 1.5, y + 2.0, 0.5), B7, align="RIGHT")
IC.antenna("icon_fast", ICON_X, ROWS["fast"][1] + 2.2, 4.5, BLUE[0])
IC.drone("icon_slow", ICON_X, ROWS["slow"][1] + 2.2, 5.0, GREEN[0])

yf = ROWS["fast"][1]
xf = lambda t: XS + (XE - XS) * t / (2 * FAST_PER_SLOW)
for t in range(2 * FAST_PER_SLOW + 1):
    tall = t % FAST_PER_SLOW == 0
    W.tube(f"tick_fast_{t}", [(xf(t), yf, 0.2), (xf(t), yf + (4.0 if tall else 1.5), 0.2)], 0.2 if tall else 0.1,
           W.emission(BLUE[0] if tall else "#555555"))
W.brace2d("brace_fast", xf(0), xf(FAST_PER_SLOW), yf - 1.2, depth=1.4)
W.rich_text("brace_fast_label", "one decision every %d slots" % FAST_PER_SLOW, ((xf(0) + xf(FAST_PER_SLOW)) / 2, yf - 4.2, 0.5), S65)

ys = ROWS["slow"][1]
fw = (XE - XS) / N_SLOW
for i in range(N_SLOW):
    W.box2d(f"frame_{i}", XS + i * fw, ys, fw, 4.5, GREEN[1] if i % 2 == 0 else "#ffffff", GREEN[0], r=0, edge_w=0.25)
    W.rich_text(f"frame_idx_{i}", str(i), (XS + (i + 0.5) * fw, ys - 1.8, 0.5), S65)
zm = W.emission("#9a9a9a")
W.tube("zoom_l", [(xf(0), yf - 5.6, 0.1), (XS, ys + 4.5, 0.1)], 0.1, zm, dashed=(0.8, 0.6))
W.tube("zoom_r", [(xf(2 * FAST_PER_SLOW), yf - 5.6, 0.1), (XS + fw * 0.35, ys + 4.5, 0.1)], 0.1, zm, dashed=(0.8, 0.6))

W.ortho_top_camera(CW / 2, CH / 2, CW)
W.setup_render(2100, int(2100 * CH / CW), 100 if FINAL else 25)
W.world_color("#ffffff", 1.0)
os.makedirs(OUT, exist_ok=True)
W.save_and_render(os.path.join(OUT, "tpl_timeline.blend"), os.path.join(OUT, "tpl_timeline.png"))
