"""assets3d: reusable 3D models for wireless-network scenes (built from bpy.data, headless-safe).

Every model is built in world coordinates and parented to its root object, so moving the root
moves the whole model. Styling follows published UAV-network system-model figures: detailed
quadrotors, person-shaped users, low-rise buildings with window facades, stylized trees.
"""
import math

import bpy
from mathutils import Vector

import wfig as W


def frustum(name, p0, p1, r0, r1, mat, n=24, coll=None):
    p0, p1 = Vector(p0), Vector(p1)
    q = (p1 - p0).normalized().to_track_quat("Z", "Y")
    ring = lambda r: [Vector((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
    verts = [q @ v + p0 for v in ring(r0)] + [q @ v + p1 for v in ring(r1)]
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    faces += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    return W.mesh(name, verts, faces, mat, coll)


def box(name, center, size, mat, coll=None, rot_z=0.0):
    cx, cy, cz = center
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    c, s = math.cos(rot_z), math.sin(rot_z)
    verts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                x, y = sx * hx, sy * hy
                verts.append((cx + c * x - s * y, cy + s * x + c * y, cz + sz * hz))
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return W.mesh(name, verts, faces, mat, coll)


def _parent(children, root):
    for ch in children:
        ch.parent = root


# ----------------------------------------------------------------------------- quadrotor

def quadrotor(name, p, color, coll=None, arm=0.95, prop_r=0.42, heading=0.0, scale=1.0):
    """Quadrotor centred at p (body centre). Default span ~2.7 BU; `scale` resizes about p."""
    p = Vector(p)
    root = _quadrotor_unit(name, p, color, coll, arm, prop_r, heading)
    if scale != 1.0:
        for o in [root] + list(root.children):
            for v in o.data.vertices:
                v.co = p + (v.co - p) * scale
        for md in root.modifiers:
            if md.type == "BEVEL":
                md.width *= scale
    return root


def _quadrotor_unit(name, p, color, coll, arm, prop_r, heading):
    dark = W.principled("#2b2b2b", rough=0.45)
    body_m = W.principled(color, rough=0.35)
    shell_m = W.principled(color, rough=0.25)
    root = box(name, p, (0.72, 0.72, 0.22), body_m, coll, rot_z=math.radians(45) + heading)
    bv = root.modifiers.new("round", "BEVEL")
    bv.width, bv.segments = 0.07, 3
    parts = []
    shell = W.uv_sphere(name + "_shell", (p.x, p.y, p.z + 0.1), 0.3, shell_m, seg=32, rings=16, coll=coll)
    for v in shell.data.vertices:  # flattened dome (mesh space, identity transform)
        v.co.z = p.z + 0.1 + (v.co.z - (p.z + 0.1)) * 0.5
    parts.append(shell)
    parts.append(W.cylinder(name + "_gps", (p.x, p.y, p.z + 0.24), (p.x, p.y, p.z + 0.29), 0.07, dark, n=16, coll=coll))
    blade_m = W.principled("#1e1e1e", rough=0.4)
    disc_m = W.principled("#cfd8e3", alpha=0.35, rough=0.3)
    for k in range(4):
        a = math.radians(45 + 90 * k) + heading
        d = Vector((math.cos(a), math.sin(a), 0))
        tip = p + d * arm
        parts.append(W.cylinder(f"{name}_arm_{k}", p + d * 0.3 + Vector((0, 0, 0.02)), tip + Vector((0, 0, 0.02)), 0.055,
                                dark, n=12, coll=coll))
        parts.append(W.cylinder(f"{name}_motor_{k}", tip + Vector((0, 0, -0.03)), tip + Vector((0, 0, 0.14)), 0.1, dark,
                                n=16, coll=coll))
        for b in range(2):
            ang = a * 1.7 + math.pi * b + 0.4 * k
            parts.append(box(f"{name}_blade_{k}_{b}", tip + Vector((math.cos(ang), math.sin(ang), 0)) * prop_r * 0.48
                             + Vector((0, 0, 0.17)), (prop_r * 0.95, 0.07, 0.015), blade_m, coll, rot_z=ang))
        parts.append(W.disc(f"{name}_propdisc_{k}", (tip.x, tip.y, p.z + 0.165), prop_r, disc_m, n=40, coll=coll))
    # landing gear: two skids with legs
    gear = W.principled("#444444", rough=0.5)
    side = Vector((math.cos(heading), math.sin(heading), 0))
    fwd = Vector((-side.y, side.x, 0))
    for s in (-1, 1):
        base = p + side * 0.28 * s + Vector((0, 0, -0.42))
        parts.append(W.cylinder(f"{name}_skid_{s}", base - fwd * 0.38, base + fwd * 0.38, 0.03, gear, n=10, coll=coll))
        for f in (-1, 1):
            parts.append(W.cylinder(f"{name}_leg_{s}_{f}", base + fwd * 0.2 * f, p + side * 0.2 * s + fwd * 0.16 * f
                                    + Vector((0, 0, -0.1)), 0.025, gear, n=8, coll=coll))
    _parent(parts, root)
    return root


# ----------------------------------------------------------------------------- person

def person(name, p, color, height=1.6, coll=None, legs="#3a3a3a"):
    """Standing person, feet at p. Torso/arms/head in `color`, legs dark. Returns root (torso)."""
    x, y, z = p
    h = height / 1.6
    shirt = W.principled(color, rough=0.55)
    leg_m = W.principled(legs, rough=0.6)
    head_m = W.principled(color, rough=0.5)
    root = frustum(name, (x, y, z + 0.6 * h), (x, y, z + 1.15 * h), 0.2 * h, 0.25 * h, shirt, coll=coll)
    parts = [W.uv_sphere(name + "_shoulders", (x, y, z + 1.13 * h), 0.25 * h, shirt, seg=20, rings=10, coll=coll)]
    for s in (-1, 1):
        parts.append(W.cylinder(f"{name}_leg_{s}", (x + 0.1 * h * s, y, z), (x + 0.1 * h * s, y, z + 0.64 * h), 0.095 * h,
                                leg_m, n=12, coll=coll))
        parts.append(W.cylinder(f"{name}_arm_{s}", (x + 0.3 * h * s, y, z + 1.12 * h), (x + 0.36 * h * s, y, z + 0.66 * h),
                                0.07 * h, shirt, n=10, coll=coll))
    parts.append(W.uv_sphere(name + "_head", (x, y, z + 1.42 * h), 0.19 * h, head_m, seg=24, rings=12, coll=coll))
    for o in parts:
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    _parent(parts, root)
    return root


# ----------------------------------------------------------------------------- building

_FACADES = {}


def facade_material(wall="#e4dfd6", window="#9db2c6", roof="#c9c2b6", pitch=(1.1, 0.9), mortar=0.45):
    """Wall with a window grid on vertical faces (world coords), flat roof colour on top faces."""
    key = (wall, window, roof, pitch, mortar)
    if key in _FACADES:
        return _FACADES[key]
    m = bpy.data.materials.new(f"P_facade_{wall[1:]}")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.8
    for k in ("Specular IOR Level", "Specular"):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = 0.2
            break
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Color1"].default_value = W.lin(window)
    brick.inputs["Color2"].default_value = W.lin(window)
    brick.inputs["Mortar"].default_value = W.lin(wall)
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = mortar * min(pitch)
    brick.inputs["Brick Width"].default_value = pitch[0]
    brick.inputs["Row Height"].default_value = pitch[1]
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nt.links.new(sep.outputs[0], add.inputs[0])
    nt.links.new(sep.outputs[1], add.inputs[1])
    nt.links.new(add.outputs[0], comb.inputs[0])
    nt.links.new(sep.outputs[2], comb.inputs[1])
    nt.links.new(comb.outputs[0], brick.inputs["Vector"])
    nsep = nt.nodes.new("ShaderNodeSeparateXYZ")
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    nt.links.new(geo.outputs["Normal"], nsep.inputs[0])
    nt.links.new(nsep.outputs[2], gt.inputs[0])
    mixc = nt.nodes.new("ShaderNodeMix")
    mixc.data_type = "RGBA"
    nt.links.new(gt.outputs[0], mixc.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mixc.inputs[6])
    mixc.inputs[7].default_value = W.lin(roof)
    nt.links.new(mixc.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    m.diffuse_color = W.lin(wall)
    _FACADES[key] = m
    return m


def building(name, x, y, w, d, h, wall="#e4dfd6", roof="#c9c2b6", coll=None, rot_z=0.0):
    """Flat-roof building, footprint centred at (x, y); roof parapet slab included."""
    m = facade_material(wall=wall, roof=roof)
    root = box(name, (x, y, h / 2), (w, d, h), m, coll, rot_z)
    cap = box(name + "_roof", (x, y, h + 0.06), (w * 0.92, d * 0.92, 0.12), W.principled(W.darken(roof, 0.08), rough=0.85),
              coll, rot_z)
    cap.parent = root
    return root


# ----------------------------------------------------------------------------- tree

def tree(name, p, scale=1.0, coll=None, crown="#86b36f", trunk="#7a5a3a"):
    x, y, z = p
    s = scale
    root = W.cylinder(name, (x, y, z), (x, y, z + 0.55 * s), 0.11 * s, W.principled(trunk, rough=0.8), n=10, coll=coll)
    cr = W.uv_sphere(name + "_crown", (x, y, z + 1.0 * s), 0.55 * s, W.principled(crown, rough=0.8), seg=14, rings=8,
                     coll=coll)
    cr.data.polygons.foreach_set("use_smooth", [False] * len(cr.data.polygons))
    cr.parent = root
    return root


# ----------------------------------------------------------------------------- wireless infrastructure

def base_station(name, p, height=4.0, color="#d9d9d9", panel="#f2f2f2", coll=None, sectors=3, heading=0.0):
    """Macro base-station mast at ground point p: tapered mast, platform, `sectors` panel antennas."""
    x, y, z = p
    m = W.principled(color, rough=0.5)
    dark = W.principled("#5a5a5a", rough=0.5)
    root = frustum(name, (x, y, z), (x, y, z + height), 0.22, 0.12, m, coll=coll)
    parts = [W.cylinder(name + "_platform", (x, y, z + height * 0.86), (x, y, z + height * 0.88), 0.42, dark, coll=coll)]
    pm = W.principled(panel, rough=0.4)
    for k in range(sectors):
        a = heading + 2 * math.pi * k / sectors
        c = Vector((x + 0.36 * math.cos(a), y + 0.36 * math.sin(a), z + height * 0.95))
        parts.append(box(f"{name}_sector_{k}", c, (0.1, 0.32, 0.9), pm, coll, rot_z=a))
        parts.append(W.cylinder(f"{name}_arm_{k}", (x, y, z + height * 0.95), tuple(c), 0.03, dark, n=8, coll=coll))
    _parent(parts, root)
    return root


def ris_panel(name, center, rows, cols, element=0.3, gap=0.05, facing=0.0, coll=None,
              frame="#3b3b3b", el_a="#c9a227", el_b="#d8b84a", depth=0.06):
    """Reconfigurable intelligent surface with exactly rows x cols elements on a backing frame.
    The panel is vertical; its normal points along `facing` (radians in XY)."""
    c = Vector(center)
    n = Vector((math.cos(facing), math.sin(facing), 0))
    u = Vector((-n.y, n.x, 0))
    v = Vector((0, 0, 1))
    W_, H_ = cols * (element + gap) + gap, rows * (element + gap) + gap
    vs = [c - u * W_ / 2 - v * H_ / 2, c + u * W_ / 2 - v * H_ / 2, c + u * W_ / 2 + v * H_ / 2, c - u * W_ / 2 + v * H_ / 2]
    back = [q - n * depth for q in vs]
    faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    root = W.mesh(name, vs + back, faces, W.principled(frame, rough=0.6), coll)
    verts, fa, fb = [], [], []
    for r in range(rows):
        for k in range(cols):
            cc = c + n * 0.012 + u * (-W_ / 2 + gap + element / 2 + k * (element + gap)) \
                + v * (-H_ / 2 + gap + element / 2 + r * (element + gap))
            b = len(verts)
            verts += [cc - u * element / 2 - v * element / 2, cc + u * element / 2 - v * element / 2,
                      cc + u * element / 2 + v * element / 2, cc - u * element / 2 + v * element / 2]
            (fa if (r + k) % 2 == 0 else fb).append((b, b + 1, b + 2, b + 3))
    el = W.mesh(name + "_elements", verts, fa + fb, W.principled(el_a, rough=0.35), coll)
    el.data.materials.append(W.principled(el_b, rough=0.35))
    for i, poly in enumerate(el.data.polygons):
        poly.material_index = 0 if i < len(fa) else 1
    el.parent = root
    root["ris_rows"], root["ris_cols"] = rows, cols
    return root


def antenna_array(name, center, n_x, n_y=1, spacing=0.25, facing=0.0, coll=None, color="#2b2b2b", patch=0.12):
    """ULA (n_y = 1) or UPA: exactly n_x x n_y square patches on a thin vertical board."""
    c = Vector(center)
    nrm = Vector((math.cos(facing), math.sin(facing), 0))
    u = Vector((-nrm.y, nrm.x, 0))
    v = Vector((0, 0, 1))
    Wd, Hd = n_x * spacing, max(1, n_y) * spacing
    board = box(name, c, (Wd, 0.04, Hd), W.principled("#e8e8e8", rough=0.6), coll, rot_z=facing + math.pi / 2)
    verts, faces = [], []
    for i in range(n_x):
        for j in range(n_y):
            cc = c + nrm * 0.03 + u * (-Wd / 2 + spacing * (i + 0.5)) + v * (-Hd / 2 + spacing * (j + 0.5))
            b = len(verts)
            verts += [cc - u * patch / 2 - v * patch / 2, cc + u * patch / 2 - v * patch / 2,
                      cc + u * patch / 2 + v * patch / 2, cc - u * patch / 2 + v * patch / 2]
            faces.append((b, b + 1, b + 2, b + 3))
    W.mesh(name + "_elements", verts, faces, W.principled(color, rough=0.4), coll).parent = board
    board["array"] = f"{n_x}x{n_y}"
    return board


def vehicle(name, p, color="#4a7bb7", heading=0.0, coll=None, length=1.6):
    """Simple car: body, cabin, four wheels; p is the ground centre."""
    x, y, z = p
    k = length / 1.6
    c, s = math.cos(heading), math.sin(heading)
    root = box(name, (x, y, z + 0.32 * k), (length, 0.7 * k, 0.34 * k), W.principled(color, rough=0.35), coll, rot_z=heading)
    parts = [box(name + "_cabin", (x - 0.08 * length * c, y - 0.08 * length * s, z + 0.6 * k), (0.55 * length, 0.62 * k, 0.26 * k),
                 W.principled("#cfe0ee", rough=0.2), coll, rot_z=heading)]
    wm = W.principled("#222222", rough=0.7)
    for fx in (-0.32, 0.32):
        for fy in (-1, 1):
            lx, ly = fx * length, fy * 0.36 * k
            wc = Vector((x + c * lx - s * ly, y + s * lx + c * ly, z + 0.16 * k))
            d = Vector((-s, c, 0)) * 0.06 * k
            parts.append(W.cylinder(f"{name}_wheel_{fx}_{fy}", wc - d, wc + d, 0.16 * k, wm, n=16, coll=coll))
    _parent(parts, root)
    return root
