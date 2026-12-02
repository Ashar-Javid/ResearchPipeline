"""icons: flat 2D vector-style icons (emission materials) for diagrams and legends.

Each function builds the icon in the XY plane at height z, centred on (cx, cy) with overall size
`s` (mm in the 2D figures), and returns the list of created objects (callers may parent them).
"""
import math

import wfig as W


def drone(name, cx, cy, s, color, z=0.3, coll=None, rotor_fill="#d9dee5"):
    """Top-view quadrotor: X arms, four rotor rings, rounded body."""
    objs = []
    a = 0.33 * s  # rotor centre offset (each axis)
    rr = 0.19 * s
    arm_m = W.emission("#333333")
    for k, (dx, dy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        objs.append(W.tube(f"{name}_arm{k}", [(cx, cy, z), (cx + dx * a, cy + dy * a, z)], 0.045 * s, arm_m, coll=coll))
        pts = W.circle_pts(cx + dx * a, cy + dy * a, rr, 32)
        objs.append(W.fill2d(f"{name}_rotor{k}", pts, rotor_fill, z=z + 0.01, coll=coll))
        objs.append(W.outline2d(f"{name}_rotor{k}_edge", pts, "#333333", 0.05 * s, z=z + 0.02, coll=coll))
    objs.append(W.fill2d(f"{name}_body", W.rrect_pts(cx - 0.15 * s, cy - 0.15 * s, 0.3 * s, 0.3 * s, 0.07 * s), color,
                         z=z + 0.03, coll=coll))
    return objs


def person(name, cx, cy, h, color, z=0.3, coll=None):
    """Person glyph of height h: round head over rounded shoulders."""
    objs = [W.fill2d(f"{name}_head", W.circle_pts(cx, cy + 0.3 * h, 0.19 * h, 32), color, z=z, coll=coll)]
    objs.append(W.fill2d(f"{name}_body", W.rrect_pts(cx - 0.3 * h, cy - 0.5 * h, 0.6 * h, 0.55 * h, 0.24 * h), color,
                         z=z, coll=coll))
    return objs


def neural_net(name, x0, y0, w, h, color, layers=(3, 4, 2), z=0.3, coll=None, node_fill="#ffffff", lw=None):
    """Small fully connected network glyph inside the box (x0, y0, w, h)."""
    objs = []
    lw = lw or 0.035 * min(w, h)
    r = 0.11 * min(w / len(layers), h / max(layers)) * 2.0
    cols = [x0 + r + (w - 2 * r) * k / (len(layers) - 1) for k in range(len(layers))]
    pos = [[(cx, y0 + h / 2 + (j - (n - 1) / 2) * (h - 2 * r) / max(1, max(layers) - 1)) for j in range(n)]
           for cx, n in zip(cols, layers)]
    edges = [[(*a, z), (*b, z)] for L0, L1 in zip(pos[:-1], pos[1:]) for a in L0 for b in L1]
    objs.append(W.curve_obj(f"{name}_edges", edges, W.emission(color), r=lw / 2, coll=coll))
    for k, L in enumerate(pos):
        for j, (x, y) in enumerate(L):
            pts = W.circle_pts(x, y, r, 20)
            objs.append(W.fill2d(f"{name}_n{k}{j}", pts, node_fill, z=z + 0.02, coll=coll))
            objs.append(W.outline2d(f"{name}_n{k}{j}_edge", pts, color, lw * 1.4, z=z + 0.03, coll=coll))
    return objs


def graph(name, cx, cy, s, color, z=0.3, coll=None):
    """Network-graph glyph: five nodes, sparse edges."""
    P = [(-0.38, 0.2), (0.0, 0.38), (0.38, 0.15), (0.2, -0.32), (-0.25, -0.3)]
    P = [(cx + x * s, cy + y * s) for x, y in P]
    E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (1, 3)]
    objs = [W.curve_obj(f"{name}_edges", [[(*P[a], z), (*P[b], z)] for a, b in E], W.emission(color), r=0.04 * s,
                        coll=coll)]
    for k, (x, y) in enumerate(P):
        objs.append(W.fill2d(f"{name}_n{k}", W.circle_pts(x, y, 0.11 * s, 20), color, z=z + 0.02, coll=coll))
    return objs


def antenna(name, cx, cy, s, color, z=0.3, coll=None):
    """Antenna mast with two radiating arcs on each side (radio / slot timing)."""
    m = W.emission(color)
    objs = [W.tube(f"{name}_mast", [(cx, cy - 0.45 * s, z), (cx, cy + 0.1 * s, z)], 0.05 * s, m, coll=coll),
            W.fill2d(f"{name}_tip", W.circle_pts(cx, cy + 0.12 * s, 0.09 * s, 20), color, z=z, coll=coll)]
    for k, r in enumerate((0.22, 0.4)):
        for side in (-1, 1):
            a0, a1 = (-40, 40) if side > 0 else (140, 220)
            pts = [(cx + r * s * math.cos(math.radians(a)), cy + 0.12 * s + r * s * math.sin(math.radians(a)), z)
                   for a in [a0 + (a1 - a0) * t / 12 for t in range(13)]]
            objs.append(W.tube(f"{name}_arc{k}{side}", pts, 0.04 * s, m, coll=coll))
    return objs


def building(name, cx, cy, w, h, color, z=0.3, coll=None, window="#ffffff"):
    """Flat building glyph with a window grid."""
    objs = [W.fill2d(f"{name}_wall", W.rrect_pts(cx - w / 2, cy - h / 2, w, h, 0.04 * w), color, z=z, coll=coll)]
    nx, ny = 2, max(2, int(round(h / w * 2.5)))
    ww, wh = w * 0.22, h / ny * 0.45
    for i in range(nx):
        for j in range(ny):
            x = cx - w / 2 + w * (i + 0.5) / nx - ww / 2
            y = cy - h / 2 + h * 0.08 + (h * 0.84) * (j + 0.5) / ny - wh / 2
            objs.append(W.fill2d(f"{name}_win{i}{j}", W.rrect_pts(x, y, ww, wh, 0), window, z=z + 0.01, coll=coll))
    return objs


def signal_waves(name, cx, cy, s, color, z=0.3, coll=None, direction=0.0):
    """Three concentric arcs radiating in `direction` (radians)."""
    m = W.emission(color)
    objs = []
    for k, r in enumerate((0.18, 0.32, 0.46)):
        pts = []
        for t in range(13):
            a = direction + math.radians(-35 + 70 * t / 12)
            pts.append((cx + r * s * math.cos(a), cy + r * s * math.sin(a), z))
        objs.append(W.tube(f"{name}_arc{k}", pts, 0.045 * s, m, coll=coll))
    return objs


def _arcs(name, cx, cy, s, color, radii, z, coll, width=0.035):
    m = W.emission(color)
    objs = []
    for k, r in enumerate(radii):
        for side in (-1, 1):
            a0, a1 = (-40, 40) if side > 0 else (140, 220)
            pts = [(cx + r * s * math.cos(math.radians(a)), cy + r * s * math.sin(math.radians(a)), z)
                   for a in [a0 + (a1 - a0) * t / 12 for t in range(13)]]
            objs.append(W.tube(f"{name}_arc{k}{side}", pts, width * s, m, coll=coll))
    return objs


def base_station(name, cx, cy, s, color, z=0.3, coll=None):
    """Lattice tower with radiating arcs."""
    m = W.emission(color)
    top = (cx, cy + 0.32 * s)
    objs = [W.tube(f"{name}_legL", [(cx - 0.22 * s, cy - 0.48 * s, z), (*top, z)], 0.04 * s, m, coll=coll),
            W.tube(f"{name}_legR", [(cx + 0.22 * s, cy - 0.48 * s, z), (*top, z)], 0.04 * s, m, coll=coll)]
    for k, f in enumerate((0.25, 0.55)):
        yy = cy - 0.48 * s + f * 0.8 * s
        half = 0.22 * s * (1 - f)
        objs.append(W.tube(f"{name}_rung{k}", [(cx - half, yy, z), (cx + half, yy, z)], 0.03 * s, m, coll=coll))
    objs.append(W.fill2d(f"{name}_tip", W.circle_pts(cx, cy + 0.34 * s, 0.07 * s, 16), color, z=z, coll=coll))
    return objs + _arcs(name, cx, cy + 0.34 * s, s, color, (0.16, 0.3), z, coll)


def ris(name, cx, cy, s, rows=4, cols=4, color="#c9a227", frame="#3b3b3b", z=0.3, coll=None):
    """RIS glyph with exactly rows x cols elements (s = width)."""
    h = s * rows / cols
    objs = [W.fill2d(f"{name}_frame", W.rrect_pts(cx - s / 2, cy - h / 2, s, h, 0.03 * s), frame, z=z, coll=coll)]
    g = 0.24 * s / max(rows, cols)
    e = (s - g * (cols + 1)) / cols
    for r in range(rows):
        for k in range(cols):
            x, y = cx - s / 2 + g + k * (e + g), cy - h / 2 + g + r * (e + g)
            objs.append(W.fill2d(f"{name}_el{r}_{k}", W.rrect_pts(x, y, e, e, 0), color, z=z + 0.01, coll=coll))
    return objs


def server(name, cx, cy, s, color="#555555", z=0.3, coll=None):
    """Edge server: three stacked units with status dots."""
    objs = []
    for k in range(3):
        y0 = cy - 0.45 * s + k * 0.31 * s
        objs.append(W.fill2d(f"{name}_u{k}", W.rrect_pts(cx - 0.4 * s, y0, 0.8 * s, 0.26 * s, 0.04 * s), color, z=z, coll=coll))
        objs.append(W.fill2d(f"{name}_led{k}", W.circle_pts(cx + 0.27 * s, y0 + 0.13 * s, 0.04 * s, 12), "#7fd18b",
                             z=z + 0.01, coll=coll))
    return objs


def phone(name, cx, cy, s, color="#333333", z=0.3, coll=None):
    return [W.fill2d(f"{name}_body", W.rrect_pts(cx - 0.27 * s, cy - 0.5 * s, 0.54 * s, s, 0.08 * s), color, z=z, coll=coll),
            W.fill2d(f"{name}_screen", W.rrect_pts(cx - 0.21 * s, cy - 0.36 * s, 0.42 * s, 0.76 * s, 0.03 * s), "#dfe8f2",
                     z=z + 0.01, coll=coll)]


def satellite(name, cx, cy, s, color="#555555", panel="#3d6fb4", z=0.3, coll=None):
    objs = [W.fill2d(f"{name}_bus", W.rrect_pts(cx - 0.14 * s, cy - 0.14 * s, 0.28 * s, 0.28 * s, 0.03 * s), color, z=z, coll=coll)]
    for side in (-1, 1):
        x0 = cx + 0.18 * s if side > 0 else cx - 0.5 * s
        objs.append(W.fill2d(f"{name}_panel{side}", W.rrect_pts(x0, cy - 0.1 * s, 0.32 * s, 0.2 * s, 0), panel, z=z, coll=coll))
    return objs


def car(name, cx, cy, s, color="#4a7bb7", z=0.3, coll=None):
    objs = [W.fill2d(f"{name}_body", W.rrect_pts(cx - 0.5 * s, cy - 0.12 * s, s, 0.3 * s, 0.08 * s), color, z=z, coll=coll),
            W.fill2d(f"{name}_cabin", W.rrect_pts(cx - 0.28 * s, cy + 0.12 * s, 0.5 * s, 0.22 * s, 0.08 * s), color, z=z, coll=coll)]
    for k, dx in enumerate((-0.28, 0.28)):
        objs.append(W.fill2d(f"{name}_wheel{k}", W.circle_pts(cx + dx * s, cy - 0.14 * s, 0.11 * s, 16), "#222222",
                             z=z + 0.01, coll=coll))
    return objs


def cloud(name, cx, cy, s, color="#9fb7d6", z=0.3, coll=None):
    objs = [W.fill2d(f"{name}_puff{k}", W.circle_pts(cx + dx * s, cy + dy * s, r * s, 28), color, z=z, coll=coll)
            for k, (dx, dy, r) in enumerate(((-0.25, -0.05, 0.2), (0.0, 0.08, 0.26), (0.26, -0.04, 0.19)))]
    objs.append(W.fill2d(f"{name}_base", W.rrect_pts(cx - 0.45 * s, cy - 0.24 * s, 0.9 * s, 0.2 * s, 0.1 * s), color, z=z,
                         coll=coll))
    return objs
