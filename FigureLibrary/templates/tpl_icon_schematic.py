"""TEMPLATE - flat vector-style icon schematic (placeholder topology, not paper data).

Top-down 2D layout made only of library icons, with a legend built from the same icons.
1 BU = 1 mm; single column (88.9 x 60 mm).

    blender -b -t 3 --python tpl_icon_schematic.py -- [--final] [--out DIR]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import wfig as W  # noqa: E402
import icons as IC  # noqa: E402
from palettes import ROLE, TOL_BRIGHT  # noqa: E402

args = W.args()
FINAL = "--final" in args
OUT = args[args.index("--out") + 1] if "--out" in args else os.path.join(HERE, "..", "gallery")
W.reset()
CW, CH = 88.9, 60.0
S65, S7 = 6.5 * W.PT, 7 * W.PT

# ------------------------------------------------------------------ TOPOLOGY (replace)
BS = (10, 40)
SERVER = (10, 52)
RIS = (44, 50)
UAVS = [(1, (30, 36), TOL_BRIGHT[0]), (2, (62, 36), TOL_BRIGHT[1])]
USERS = [(1, (22, 22)), (1, (31, 18)), (1, (40, 23)), (2, (56, 20)), (2, (66, 17)), (2, (75, 23))]
# ------------------------------------------------------------------

W.collection("background")
W.box2d("service_area", 3, 12, 82.9, 46, "#f7f6f3", "#bdbdbd", r=2.0, edge_w=0.3, z=0.0, dashed=(1.5, 1.0))
W.collection("links")


def link(name, a, b, hexc, dashed=None, w=0.35, head=True):
    if head:
        W.arrow2d(name, [a, b], w, hexc, head=1.6, dashed=dashed, z=0.2)
    else:
        W.tube(name, [(*a, 0.2), (*b, 0.2)], w / 2, W.emission(hexc), dashed=dashed)


link("backhaul_bs_server", (BS[0], BS[1] + 4), (SERVER[0], SERVER[1] - 3.5), ROLE["backhaul"], (1.2, 0.8), head=False)
for i, p, c in UAVS:
    link(f"backhaul_bs_uav{i}", (BS[0] + 3, BS[1]), (p[0] - 4, p[1] + 0.5), ROLE["backhaul"], (1.2, 0.8), head=False)
for k, (i, u) in enumerate(USERS):
    p = UAVS[i - 1][1]
    link(f"downlink_{k}", (p[0], p[1] - 3), (u[0], u[1] + 3.2), UAVS[i - 1][2])
link("interference", (UAVS[1][1][0] - 3, UAVS[1][1][1] - 2.5), (USERS[2][1][0] + 1.5, USERS[2][1][1] + 3), ROLE["interference"],
     (0.8, 0.6), w=0.3)
link("ris_incident", (UAVS[0][1][0] + 2.5, UAVS[0][1][1] + 2.5), (RIS[0] - 3.5, RIS[1] - 1.5), ROLE["reflected"], (1.5, 0.5))
link("ris_reflected", (RIS[0] + 3.5, RIS[1] - 1.5), (USERS[3][1][0] - 1, USERS[3][1][1] + 3.4), ROLE["reflected"], (1.5, 0.5))

W.collection("icons")
IC.base_station("BS", *BS, 8.0, "#444444")
IC.server("edge_server", *SERVER, 6.0)
IC.ris("RIS", *RIS, 7.0, rows=4, cols=4)
for i, p, c in UAVS:
    IC.drone(f"UAV_{i}", *p, 8.0, c)
for k, (i, u) in enumerate(USERS):
    IC.person(f"user_{k}", *u, 5.0, UAVS[i - 1][2])

W.collection("labels")
W.rich_text("lbl_BS", "BS", (BS[0], BS[1] - 6.5, 0.6), S7)
W.rich_text("lbl_server", "edge server", (SERVER[0] + 5, SERVER[1], 0.6), S7, align="LEFT")
W.rich_text("lbl_RIS", "RIS", (RIS[0], RIS[1] + 5.0, 0.6), S7)
for i, p, c in UAVS:
    W.rich_text(f"lbl_UAV_{i}", "{b:UAV %d}" % i, (p[0], p[1] + 6.0, 0.6), S7, hexc=c)

# legend from the same icons / line styles
W.collection("legend")
items = [("solid", TOL_BRIGHT[0], None, "serving link"), ("dash", ROLE["interference"], (0.8, 0.6), "interference"),
         ("dash", ROLE["reflected"], (1.5, 0.5), "RIS-reflected"), ("dash", ROLE["backhaul"], (1.2, 0.8), "backhaul")]
for k, (_, c, d, txt) in enumerate(items):
    x = 6 + k * 21.0
    W.tube(f"leg_line_{k}", [(x, 6, 0.2), (x + 5, 6, 0.2)], 0.2, W.emission(c), dashed=d)
    W.rich_text(f"leg_text_{k}", txt, (x + 6.2, 6, 0.6), S65, align="LEFT")

W.ortho_top_camera(CW / 2, CH / 2, CW)
W.setup_render(2100, int(2100 * CH / CW), 100 if FINAL else 25)
W.world_color("#ffffff", 1.0)
os.makedirs(OUT, exist_ok=True)
W.save_and_render(os.path.join(OUT, "tpl_icon_schematic.blend"), os.path.join(OUT, "tpl_icon_schematic.png"))
