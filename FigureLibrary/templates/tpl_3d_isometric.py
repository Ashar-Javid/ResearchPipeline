"""TEMPLATE - 3D isometric system model (placeholder topology, not paper data).

Scene: a base station, an 8 x 8 RIS on a building facade, two UAVs, six users; direct, RIS-reflected
and interfering links with distinct colour AND line style. Orthographic true-isometric camera.

    blender -b -t 3 --python tpl_3d_isometric.py -- [--final] [--out DIR]
Copy this file next to your paper, replace the TOPOLOGY block with your system model.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import wfig as W  # noqa: E402
import assets3d as A3  # noqa: E402
from palettes import ROLE, TOL_BRIGHT  # noqa: E402

args = W.args()
FINAL = "--final" in args
OUT = args[args.index("--out") + 1] if "--out" in args else os.path.join(HERE, "..", "gallery")
W.reset()

# ------------------------------------------------------------------ TOPOLOGY (replace)
BS = (6, 6)
RIS = dict(center=(30, 26.1, 4.0), rows=8, cols=8, facing=-math.pi / 2)  # on the south facade of building B
BUILDINGS = [("A", 14, 30, 8, 7, 6.0), ("B", 30, 30, 9, 7, 7.5), ("C", 46, 28, 7, 8, 5.0)]
UAVS = [(1, (22, 14, 9.0), TOL_BRIGHT[0]), (2, (44, 12, 9.5), TOL_BRIGHT[1])]
USERS = [(1, (16, 8)), (1, (20, 5)), (1, (26, 9)), (2, (40, 6)), (2, (47, 7)), (2, (52, 11))]
TREES = [(4, 20), (8, 24), (57, 31), (36, 4)]
# ------------------------------------------------------------------

C_SCENE = W.collection("scene")
C_OUT = W.collection("outlined")
C_LINKS = W.collection("links")
C_LABELS = W.collection("labels")
W.mesh("ground", [(0, 0, 0), (60, 0, 0), (60, 40, 0), (0, 40, 0)], [(0, 1, 2, 3)],
       W.principled(ROLE["ground"], rough=0.9), C_SCENE)
grid = [[(k, 0, 0.01), (k, 40, 0.01)] for k in range(5, 60, 5)] + [[(0, k, 0.01), (60, k, 0.01)] for k in range(5, 40, 5)]
W.curve_obj("grid", grid, W.principled(ROLE["grid"], rough=0.9), r=0.03, coll=C_SCENE)

for tag, x, y, w, d, h in BUILDINGS:
    A3.building(f"building_{tag}", x, y, w, d, h, coll=C_OUT)
for k, (x, y) in enumerate(TREES):
    A3.tree(f"tree_{k}", (x, y, 0), 1.2, coll=C_OUT)
A3.base_station("BS", (*BS, 0), height=6.0, coll=C_OUT, heading=math.radians(20))
A3.ris_panel("RIS", RIS["center"], RIS["rows"], RIS["cols"], element=0.32, gap=0.05, facing=RIS["facing"], coll=C_OUT)
for i, p, c in UAVS:
    A3.quadrotor(f"UAV_{i}", p, c, coll=C_OUT)
for k, (i, (x, y)) in enumerate(USERS):
    A3.person(f"user_{k}", (x, y, 0), UAVS[i - 1][2], height=1.8, coll=C_OUT)

bs_top = (BS[0], BS[1], 5.7)
ris_c = RIS["center"]
mat_d, mat_r, mat_i = W.emission(ROLE["signal"]), W.emission(ROLE["reflected"]), W.emission(ROLE["interference"])
for k, (i, (x, y)) in enumerate(USERS):
    p = UAVS[i - 1][1]
    W.tube(f"link_direct_{k}", [p, (x, y, 1.3)], 0.07, W.emission(UAVS[i - 1][2]), coll=C_LINKS)
W.tube("link_bs_ris", [bs_top, ris_c], 0.07, mat_r, dashed=(0.9, 0.35), coll=C_LINKS)
W.tube("link_ris_user", [ris_c, (26, 9, 1.3)], 0.07, mat_r, dashed=(0.9, 0.35), coll=C_LINKS)
W.tube("link_interference", [UAVS[1][1], (26, 9, 1.3)], 0.06, mat_i, dashed=(0.5, 0.4), coll=C_LINKS)

cam = W.iso_camera((30, 20, 3), 60)
W.setup_render(4296, 2600, 100 if FINAL else 25)
W.fit_ortho(cam, [(0, 0, 0), (60, 0, 0), (60, 40, 0), (0, 40, 0), (30, 30, 8), (22, 14, 10.5)], margin=0.05)

def label(name, text, loc, size=1.4, align="CENTER", hexc=W.INK):
    # ortho camera: sliding a label toward the camera keeps its screen position but draws it in front
    W.billboard(W.rich_text(name, text, W.toward_camera(loc, cam, 40.0), size, align=align, hexc=hexc, coll=C_LABELS), cam)

for i, p, c in UAVS:
    label(f"label_UAV_{i}", "{b:UAV %d}" % i, (p[0], p[1], p[2] + 1.6), hexc=c)
label("label_BS", "{b:BS}", (BS[0], BS[1], 7.4))
label("label_RIS", "{b:RIS} (8×8)", (ris_c[0], ris_c[1] - 0.5, ris_c[2] + 2.6))

W.sun(2.1)
W.world_color("#ffffff", 0.5)
W.outlines(C_OUT)
os.makedirs(OUT, exist_ok=True)
W.save_and_render(os.path.join(OUT, "tpl_3d_isometric.blend"), os.path.join(OUT, "tpl_3d_isometric.png"))
