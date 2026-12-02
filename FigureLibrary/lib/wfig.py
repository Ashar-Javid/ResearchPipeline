"""wfig: reusable Blender (bpy) helpers for publication figures.

Shared by every build script in docs/figures/blender/. Implements the "Common setup" of
BLENDER_DIAGRAM_SPEC.md: sRGB->linear colours, emission / principled materials, collections,
editable rich text (bold/italic runs, sub/superscripts), tubes, dashed lines, rounded boxes,
2D and 3D arrows, braces, stars, render presets.

Units are Blender units (BU). Flat 2D figures use 1 BU = 1 mm of the printed figure.
All objects are created through bpy.data (no operators), so scripts run headless:
    blender -b --python build_figX.py -- [--final]
"""
import bpy
import math
import os
import sys
from mathutils import Vector

FONT_DIR = r"C:\Windows\Fonts"
FONT_FILES = {"r": "times.ttf", "b": "timesbd.ttf", "i": "timesi.ttf", "bi": "timesbi.ttf"}
INK = "#111111"
PT = 0.3528  # 1 pt in mm

# ----------------------------------------------------------------------------- scene


def reset():
    """Start from an empty scene (no default cube/light/camera)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    _MEASURE.clear()
    global _ACTIVE
    _ACTIVE = None


def args():
    """Arguments after '--' on the Blender command line."""
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


_ACTIVE = None


def collection(name, parent=None):
    """Create/get a collection and make it the target for new objects."""
    global _ACTIVE
    scn = bpy.context.scene
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    par = parent or scn.collection
    if c.name not in par.children:
        par.children.link(c)
    _ACTIVE = c
    return c


def link(obj, coll=None):
    coll = coll or _ACTIVE or bpy.context.scene.collection
    coll.objects.link(obj)
    return obj


def empty(name, loc=(0, 0, 0), coll=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    o.empty_display_size = 0.5
    return link(o, coll)


# ----------------------------------------------------------------------------- colour/materials


def lin(hexstr, alpha=1.0):
    """sRGB hex -> linear RGBA."""
    c = [int(hexstr[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (*map(f, c), alpha)


def darken(hexstr, frac):
    c = [int(hexstr[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(round(v * (1 - frac))):02x}" for v in c)


_MATS = {}


def _blended(m):
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    else:
        m.blend_method = "BLEND"


def emission(hexstr, alpha=1.0, name=None):
    key = ("E", hexstr, round(alpha, 3))
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name or f"E_{hexstr[1:]}" + (f"_a{int(alpha*100)}" if alpha < 1 else ""))
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lin(hexstr)
    em.inputs["Strength"].default_value = 1.0
    if alpha < 1:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        _blended(m)
    else:
        nt.links.new(em.outputs[0], out.inputs[0])
    m.diffuse_color = lin(hexstr, alpha)  # viewport colour
    _MATS[key] = m
    return m


def principled(hexstr, alpha=1.0, rough=0.5, name=None):
    key = ("P", hexstr, round(alpha, 3), rough)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name or f"P_{hexstr[1:]}" + (f"_a{int(alpha*100)}" if alpha < 1 else ""))
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = lin(hexstr)
    b.inputs["Roughness"].default_value = rough
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.25
            break
    b.inputs["Alpha"].default_value = alpha
    nt.links.new(b.outputs[0], out.inputs[0])
    if alpha < 1:
        _blended(m)
        if hasattr(m, "use_transparency_overlap"):
            m.use_transparency_overlap = True
    m.diffuse_color = lin(hexstr, alpha)
    _MATS[key] = m
    return m


def gradient_emission(hex0, hex1, name="E_gradient"):
    """Left-to-right (object generated X) emission gradient."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = lin(hex0)
    ramp.color_ramp.elements[1].color = lin(hex1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


# ----------------------------------------------------------------------------- geometry


def mesh(name, verts, faces, mat, coll=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    return link(o, coll)


def curve_obj(name, splines, mat, r=0.0, closed=False, fill2d=False, z=0.0, coll=None, res=3):
    """POLY curve object. splines: list of point lists [(x,y) or (x,y,z)].
    r>0 -> round tube (bevel); fill2d -> flat filled 2D shape at height z."""
    cu = bpy.data.curves.new(name, "CURVE")
    if fill2d:
        cu.dimensions = "2D"
        cu.fill_mode = "BOTH"
    else:
        cu.dimensions = "3D"
        cu.bevel_depth = r
        cu.bevel_resolution = res
        cu.use_fill_caps = True
    for pts in splines:
        if len(pts) < 2:
            continue
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            p = tuple(p) + ((0.0,) if len(p) == 2 else ())
            sp.points[i].co = (p[0], p[1], p[2], 1.0)
        sp.use_cyclic_u = closed
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    o.location.z = z
    return link(o, coll)


def dash(pts, dash_len, gap, closed=False):
    """Split a polyline into dash sub-polylines by arc length."""
    pts = [Vector(tuple(p) + ((0.0,) if len(p) == 2 else ())) for p in pts]
    if closed:
        pts = pts + [pts[0]]
    out, cur, on, left = [], [pts[0]], True, dash_len
    for a, b in zip(pts[:-1], pts[1:]):
        seg = (b - a).length
        pos = 0.0
        while seg - pos > 1e-9:
            step = min(left, seg - pos)
            pos += step
            left -= step
            p = a + (b - a) * (pos / seg)
            if on:
                cur.append(p)
            if left <= 1e-9:
                if on:
                    out.append(cur)
                on = not on
                left = dash_len if on else gap
                cur = [p]
            elif not on:
                cur = [p]
    if on and len(cur) > 1:
        out.append(cur)
    return [[tuple(v) for v in s] for s in out]


def tube(name, pts, r, mat, dashed=None, closed=False, coll=None):
    """Solid or dashed (dashed=(dash, gap)) tube along a polyline."""
    splines = dash(pts, *dashed, closed=closed) if dashed else [pts]
    return curve_obj(name, splines, mat, r=r, closed=closed and not dashed, coll=coll)


def circle_pts(cx, cy, r, n=64, z=None):
    pts = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    return [(x, y, z) for x, y in pts] if z is not None else pts


def rrect_pts(x0, y0, w, h, r, seg=8):
    r = max(0.0, min(r, w / 2, h / 2))
    if r == 0:
        return [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    pts = []
    for cx, cy, a0 in ((x0 + w - r, y0 + r, -90), (x0 + w - r, y0 + h - r, 0),
                       (x0 + r, y0 + h - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def fill2d(name, pts, hexc, z=0.0, alpha=1.0, coll=None):
    return curve_obj(name, [pts], emission(hexc, alpha), closed=True, fill2d=True, z=z, coll=coll)


def outline2d(name, pts, hexc, w=0.35, z=0.0, dashed=None, coll=None):
    pts3 = [(x, y, z) for x, y in pts]
    return tube(name, pts3, w / 2, emission(hexc), dashed=dashed, closed=True, coll=coll)


def box2d(name, x0, y0, w, h, fill, edge, r=1.5, edge_w=0.35, z=0.0, dashed=None, fill_alpha=1.0, coll=None):
    """Rounded box: filled plane + outline (separate objects, parented to the fill)."""
    pts = rrect_pts(x0, y0, w, h, r)
    f = fill2d(name, pts, fill, z=z, alpha=fill_alpha, coll=coll) if fill else None
    e = outline2d(name + "_edge", pts, edge, edge_w, z + 0.02, dashed, coll) if edge else None
    return f, e


def circle2d(name, cx, cy, r, fill, edge, edge_w=0.35, z=0.0, coll=None):
    pts = circle_pts(cx, cy, r, 48)
    f = fill2d(name, pts, fill, z=z, coll=coll) if fill else None
    e = outline2d(name + "_edge", pts, edge, edge_w, z + 0.02, coll=coll) if edge else None
    return f, e


def star_pts(cx, cy, r_out, r_in=None, n=5, rot=90):
    r_in = r_in or r_out * 0.45
    return [(cx + (r_out if k % 2 == 0 else r_in) * math.cos(math.radians(rot + 180 * k / n)),
             cy + (r_out if k % 2 == 0 else r_in) * math.sin(math.radians(rot + 180 * k / n))) for k in range(2 * n)]


def arrow2d(name, pts, width, hexc, head=1.8, head_w=None, dashed=None, z=0.3, coll=None):
    """Flat arrow along a polyline; triangular head (length `head`) at the last point."""
    head_w = head_w or head * 0.72
    P = [Vector((p[0], p[1])) for p in pts]
    d = (P[-1] - P[-2]).normalized()
    n = Vector((-d.y, d.x))
    base = P[-1] - d * head
    shaft = [tuple(p) for p in P[:-1]] + [tuple(base + d * 0.15)]
    s = tube(name, [(x, y, z) for x, y in shaft], width / 2, emission(hexc), dashed=dashed, coll=coll)
    tri = [P[-1], base + n * head_w / 2, base - n * head_w / 2]
    h = mesh(name + "_head", [(v.x, v.y, z) for v in tri], [(0, 1, 2)], emission(hexc), coll)
    h.parent = s
    return s


def rounded_path(pts, r=1.5, seg=6):
    """Polyline with rounded corners (for orthogonal connector routing)."""
    P = [Vector((p[0], p[1])) for p in pts]
    out = [tuple(P[0])]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        d1, d2 = (b - a), (c - b)
        rr = min(r, d1.length / 2, d2.length / 2)
        d1n, d2n = d1.normalized(), d2.normalized()
        p0, p2 = b - d1n * rr, b + d2n * rr
        for k in range(seg + 1):  # quadratic bezier b-corner
            t = k / seg
            q = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t ** 2 * p2
            out.append(tuple(q))
    out.append(tuple(P[-1]))
    return out


def brace_pts(x0, x1, y, depth=1.6, direction=-1, seg=8):
    """Horizontal curly brace from x0 to x1 at baseline y; tip points in `direction` (+1 up / -1 down)."""
    r = depth / 2
    xm = (x0 + x1) / 2
    s = direction
    pts = []

    def arc(cx, cy, a0, a1):
        for k in range(seg + 1):
            a = math.radians(a0 + (a1 - a0) * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    if s < 0:
        arc(x0 + r, y, 180, 270)
        arc(xm - r, y - 2 * r, 90, 0)
        arc(xm + r, y - 2 * r, 180, 90)
        arc(x1 - r, y, 270, 360)
    else:
        arc(x0 + r, y, 180, 90)
        arc(xm - r, y + 2 * r, 270, 360)
        arc(xm + r, y + 2 * r, 180, 270)
        arc(x1 - r, y, 90, 0)
    return pts


def brace2d(name, x0, x1, y, hexc=INK, w=0.25, depth=1.6, direction=-1, z=0.3, coll=None):
    pts = brace_pts(x0, x1, y, depth, direction)
    return tube(name, [(x, y_, z) for x, y_ in pts], w / 2, emission(hexc), coll=coll)


def cone(name, base, tip, radius, mat, n=24, coll=None):
    base, tip = Vector(base), Vector(tip)
    d = tip - base
    q = d.normalized().to_track_quat("Z", "Y")
    verts = [Vector((radius * math.cos(2 * math.pi * k / n), radius * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
    verts = [q @ v + base for v in verts] + [tip, base]
    faces = [(k, (k + 1) % n, n) for k in range(n)] + [((k + 1) % n, k, n + 1) for k in range(n)]
    return mesh(name, verts, faces, mat, coll)


def arrow3d(name, p0, p1, r, head_len, head_r, mat, coll=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    base = p1 - d * head_len
    s = tube(name, [tuple(p0), tuple(base + d * 0.05)], r, mat, coll=coll)
    c = cone(name + "_head", base, p1, head_r, mat, coll=coll)
    c.parent = s
    return s


def uv_sphere(name, center, radius, mat, seg=48, rings=24, coll=None):
    cx, cy, cz = center
    verts = [(cx, cy, cz + radius)]
    for i in range(1, rings):
        th = math.pi * i / rings
        for j in range(seg):
            ph = 2 * math.pi * j / seg
            verts.append((cx + radius * math.sin(th) * math.cos(ph), cy + radius * math.sin(th) * math.sin(ph),
                          cz + radius * math.cos(th)))
    verts.append((cx, cy, cz - radius))
    faces = [(0, 1 + (j + 1) % seg, 1 + j) for j in range(seg)]
    for i in range(rings - 2):
        a, b = 1 + i * seg, 1 + (i + 1) * seg
        faces += [(a + j, a + (j + 1) % seg, b + (j + 1) % seg, b + j) for j in range(seg)]
    last = len(verts) - 1
    a = 1 + (rings - 2) * seg
    faces += [(a + j, a + (j + 1) % seg, last) for j in range(seg)]
    return mesh(name, verts, faces, mat, coll, smooth=True)


def cylinder(name, p0, p1, r, mat, n=24, coll=None, caps=True):
    p0, p1 = Vector(p0), Vector(p1)
    q = (p1 - p0).normalized().to_track_quat("Z", "Y")
    ring = [Vector((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
    verts = [q @ v + p0 for v in ring] + [q @ v + p1 for v in ring]
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    if caps:
        faces += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    return mesh(name, verts, faces, mat, coll, smooth=False)


def torus(name, center, R, r, mat, n=64, m=12, coll=None):
    cx, cy, cz = center
    verts = []
    for i in range(n):
        u = 2 * math.pi * i / n
        for j in range(m):
            v = 2 * math.pi * j / m
            verts.append((cx + (R + r * math.cos(v)) * math.cos(u), cy + (R + r * math.cos(v)) * math.sin(u),
                          cz + r * math.sin(v)))
    faces = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j)
             for i in range(n) for j in range(m)]
    return mesh(name, verts, faces, mat, coll, smooth=True)


def disc(name, center, radius, mat, n=96, coll=None):
    cx, cy, cz = center
    verts = [(cx, cy, cz)] + [(cx + radius * math.cos(2 * math.pi * k / n), cy + radius * math.sin(2 * math.pi * k / n), cz)
                              for k in range(n)]
    faces = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    return mesh(name, verts, faces, mat, coll)


# ----------------------------------------------------------------------------- text

_FONTS = {}


def font(style):
    style = {"ib": "bi"}.get(style, style)
    if style not in _FONTS or _FONTS[style].name not in bpy.data.fonts:
        _FONTS[style] = bpy.data.fonts.load(os.path.join(FONT_DIR, FONT_FILES[style]), check_existing=True)
    return _FONTS[style]


def parse_markup(s, styles=frozenset(), level=0, out=None):
    """Markup: {i:..} italic, {b:..} bold, {sub:..} subscript, {sup:..} superscript (nestable).
    Returns [(char, styles, level)]."""
    out = [] if out is None else out
    i = 0
    while i < len(s):
        if s[i] == "{" and ":" in s[i:i + 5]:
            j = s.index(":", i)
            tag = s[i + 1:j]
            depth, k = 1, j + 1
            while depth:
                depth += {"{": 1, "}": -1}.get(s[k], 0)
                k += 1
            inner = s[j + 1:k - 1]
            if tag in ("i", "b"):
                parse_markup(inner, styles | {tag}, level, out)
            elif tag == "sub":
                parse_markup(inner, styles, -1, out)
            elif tag == "sup":
                parse_markup(inner, styles, 1, out)
            i = k
        else:
            out.append((s[i], styles, level))
            i += 1
    return out


def _text_obj(name, body, size, styles_per_char, hexc, coll):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "LEFT"
    cu.align_y = "BOTTOM_BASELINE" if "BOTTOM_BASELINE" in [e.identifier for e in cu.bl_rna.properties["align_y"].enum_items] else "BOTTOM"
    cu.font, cu.font_bold, cu.font_italic, cu.font_bold_italic = font("r"), font("b"), font("i"), font("bi")
    for ch_fmt, st in zip(cu.body_format, styles_per_char):
        ch_fmt.use_bold = "b" in st
        ch_fmt.use_italic = "i" in st
    cu.materials.append(emission(hexc))
    o = bpy.data.objects.new(name, cu)
    return link(o, coll)


_MEASURE = {}


def _advance(body, size, styles):
    """Horizontal advance of a run (glyph bbox + leading/trailing spaces)."""
    key = (body, round(size, 4), tuple(tuple(sorted(s)) for s in styles))
    if key in _MEASURE:
        return _MEASURE[key]
    core = body.strip(" ")
    w = 0.0
    if core:
        tmp = _text_obj("_measure", body, size, styles, INK, bpy.context.scene.collection)
        bpy.context.view_layer.update()
        w = tmp.dimensions.x
        bpy.data.objects.remove(tmp, do_unlink=True)
    nsp = (len(body) - len(body.lstrip(" "))) + (len(body) - len(body.rstrip(" ")))
    w += nsp * 0.25 * size
    _MEASURE[key] = w
    return w


def measure(markup, size):
    return sum(_advance(b, size * (0.7 if lv else 1), st) for b, st, lv in _runs(markup))


def _runs(markup):
    chars = parse_markup(markup)
    runs = []
    for ch, st, lv in chars:
        if runs and runs[-1][2] == lv:
            runs[-1][0].append(ch)
            runs[-1][1].append(st)
        else:
            runs.append(([ch], [st], lv))
    return [("".join(c), s, lv) for c, s, lv in runs]


def rich_text(name, markup, loc, size, align="CENTER", hexc=INK, coll=None, valign="CENTER", rot=None):
    """Editable rich text: one Text object per baseline run, parented to an Empty at `loc`.
    The Empty's local XY plane holds the text (rotate the Empty to orient it).
    valign: CENTER (vertically centred on cap height) or BASELINE."""
    runs = _runs(markup)
    widths = [_advance(b, size * (0.7 if lv else 1), st) for b, st, lv in runs]
    total = sum(widths)
    x = {"LEFT": 0.0, "CENTER": -total / 2, "RIGHT": -total}[align]
    y0 = -0.33 * size if valign == "CENTER" else 0.0
    grp = empty(name, loc, coll)
    if rot is not None:
        grp.rotation_euler = rot
    for k, ((b, st, lv), w) in enumerate(zip(runs, widths)):
        s = size * (0.7 if lv else 1)
        dy = {0: 0.0, -1: -0.22 * size, 1: 0.38 * size}[lv]
        nlead = len(b) - len(b.lstrip(" "))
        core = b.strip(" ")
        if not core:
            x += w
            continue
        lead = nlead * 0.25 * s
        t = _text_obj(f"{name}_t{k}", core, s, st[nlead:nlead + len(core)], hexc, coll)
        t.parent = grp
        t.location = (x + lead, y0 + dy, 0.0)
        x += w
    return grp


def rich_lines(name, lines, x, y, size, align="CENTER", hexc=INK, spacing=1.18, coll=None, rot=None):
    """Several lines centred vertically on y."""
    n = len(lines)
    grp = empty(name, (x, y, 0.5), coll)
    for k, ln in enumerate(lines):
        dy = ((n - 1) / 2 - k) * spacing * size
        t = rich_text(f"{name}_l{k}", ln, (0, dy, 0), size, align, hexc, coll)
        t.parent = grp
    if rot is not None:
        grp.rotation_euler = rot
    return grp


def wrap(markup, size, max_w, style=None):
    """Greedy word wrap; `style` ('b' or 'i') is applied to every output line.
    Inline markup may not span a line break (it is kept together)."""
    if style:
        return ["{%s:%s}" % (style, ln) for ln in wrap(markup, size * (1.04 if style == "b" else 1.0), max_w)]
    words = markup.split(" ")
    lines, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if cur and (cand.count("{") != cand.count("}") or measure(cand, size) <= max_w):
            cur = cand
        elif not cur:
            cur = w
        else:
            if cur.count("{") == cur.count("}"):
                lines.append(cur)
                cur = w
            else:
                cur = cand
    if cur:
        lines.append(cur)
    return lines


def fit_lines(lines, size, max_w, max_h, min_size, spacing=1.18, style=None):
    """Wrap given lines to max_w; shrink down to min_size until the block fits max_h."""
    s = size
    while True:
        out = []
        for ln in lines:
            out += wrap(ln, s, max_w, style)
        if len(out) * spacing * s <= max_h or s <= min_size + 1e-6:
            return out, s
        s = max(min_size, s - 0.05)


# ----------------------------------------------------------------------------- render


def setup_render(res_x, res_y, percent=100, engine="BLENDER_EEVEE", transparent=True, samples=64):
    scn = bpy.context.scene
    r = scn.render
    r.engine = engine
    r.resolution_x, r.resolution_y, r.resolution_percentage = res_x, res_y, percent
    r.film_transparent = transparent
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    r.image_settings.color_depth = "16"
    r.dither_intensity = 0.0
    scn.display_settings.display_device = "sRGB"
    vs = scn.view_settings
    vs.view_transform = "Standard"
    vs.look = "None"
    vs.exposure = 0.0
    vs.gamma = 1.0
    if engine == "BLENDER_EEVEE" and hasattr(scn, "eevee"):
        scn.eevee.taa_render_samples = samples
    scn.unit_settings.system = "METRIC"
    scn.unit_settings.scale_length = 1.0
    if scn.world is None:
        scn.world = bpy.data.worlds.new("World")
    return scn


def world_color(hexc="#ffffff", strength=1.0):
    w = bpy.context.scene.world
    nt = w.node_tree
    bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
    if not bg.outputs[0].links:
        out = nt.nodes.get("World Output") or nt.nodes.new("ShaderNodeOutputWorld")
        nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = lin(hexc)
    bg.inputs[1].default_value = strength


def ortho_top_camera(cx, cy, width, z=100.0, name="Camera"):
    cam = bpy.data.cameras.new(name)
    cam.type = "ORTHO"
    cam.ortho_scale = width
    cam.sensor_fit = "HORIZONTAL"
    cam.clip_end = 1000
    o = bpy.data.objects.new(name, cam)
    o.location = (cx, cy, z)
    link(o, bpy.context.scene.collection)
    bpy.context.scene.camera = o
    return o


def save_and_render(blend_path, png_path):
    os.makedirs(os.path.dirname(png_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, check_existing=False, compress=True)
    bpy.context.scene.render.filepath = png_path
    bpy.ops.render.render(write_still=True)
    print("WROTE", png_path)


# ----------------------------------------------------------------------------- cameras / outlines (3D)

ISO_ELEVATION = math.degrees(math.atan(1 / math.sqrt(2)))  # 35.264 deg: true isometric


def iso_camera(target, ortho_scale, azimuth=45.0, elevation=ISO_ELEVATION, distance=200.0, name="Camera"):
    """Orthographic camera looking at `target` from azimuth/elevation (degrees).
    azimuth 45 / elevation 35.264 gives a true isometric view; 30/30 a dimetric 'technical' view."""
    t = Vector(target)
    az, el = math.radians(azimuth), math.radians(elevation)
    d = Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam = bpy.data.cameras.new(name)
    cam.type, cam.ortho_scale, cam.sensor_fit = "ORTHO", ortho_scale, "HORIZONTAL"
    cam.clip_start, cam.clip_end = 0.1, distance * 4
    o = bpy.data.objects.new(name, cam)
    o.location = t + d * distance
    o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    link(o, bpy.context.scene.collection)
    bpy.context.scene.camera = o
    return o


def persp_camera(location, target, lens=40, sensor=36, name="Camera"):
    cam = bpy.data.cameras.new(name)
    cam.lens, cam.sensor_width, cam.sensor_fit = lens, sensor, "HORIZONTAL"
    cam.clip_start, cam.clip_end = 0.1, 2000
    o = bpy.data.objects.new(name, cam)
    o.location = location
    o.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    link(o, bpy.context.scene.collection)
    bpy.context.scene.camera = o
    return o


def fit_ortho(cam_obj, points, margin=0.04):
    """Set ortho_scale and shift so all world `points` fit the frame with `margin` (fraction)."""
    from bpy_extras.object_utils import world_to_camera_view
    scn = bpy.context.scene
    cam = cam_obj.data
    cam.shift_x = cam.shift_y = 0.0
    bpy.context.view_layer.update()
    for _ in range(3):
        pr = [world_to_camera_view(scn, cam_obj, Vector(p)) for p in points]
        xs, ys = [q.x for q in pr], [q.y for q in pr]
        aspect = scn.render.resolution_y / scn.render.resolution_x
        span = max((max(xs) - min(xs)), (max(ys) - min(ys)) / 1.0)
        need = max((max(xs) - min(xs)) / (1 - 2 * margin), (max(ys) - min(ys)) / (1 - 2 * margin))
        cam.ortho_scale *= need
        bpy.context.view_layer.update()
        pr = [world_to_camera_view(scn, cam_obj, Vector(p)) for p in points]
        xs, ys = [q.x for q in pr], [q.y for q in pr]
        cam.shift_x += ((min(xs) + max(xs)) / 2 - 0.5)
        cam.shift_y += ((min(ys) + max(ys)) / 2 - 0.5) * aspect
        bpy.context.view_layer.update()
    return cam


def outlines(collection_obj, hexc="#2a2a2a", thickness_px_at_600dpi=2.5, name=None):
    """Freestyle silhouette/border lines for one collection (child collections included).
    Thickness scales with the render percentage, so previews match the final print weight."""
    scn = bpy.context.scene
    r = scn.render
    r.use_freestyle = True
    r.line_thickness_mode = "ABSOLUTE"
    r.line_thickness = max(0.6, thickness_px_at_600dpi * r.resolution_percentage / 100)
    fs = scn.view_layers[0].freestyle_settings
    if name is None:
        for ls in list(fs.linesets):
            if ls.name.startswith("LineSet"):
                fs.linesets.remove(ls)
    ls = fs.linesets.new(name or f"outline_{collection_obj.name}")
    ls.select_by_visibility, ls.select_by_edge_types, ls.select_by_collection = True, True, True
    ls.collection, ls.collection_negation = collection_obj, "INCLUSIVE"
    ls.select_silhouette, ls.select_border, ls.select_crease = True, True, False
    ls.linestyle.color = lin(hexc)[:3]
    return ls


def sun(strength=2.1, angle_deg=8.0, rotation_deg=(50, 0, 35), name="Sun"):
    d = bpy.data.lights.new(name, "SUN")
    d.energy, d.angle = strength, math.radians(angle_deg)
    o = bpy.data.objects.new(name, d)
    o.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    bpy.context.scene.collection.objects.link(o)
    return o


def billboard(obj, cam_obj):
    """Keep a text/icon group facing the camera (copy the camera rotation)."""
    c = obj.constraints.new("COPY_ROTATION")
    c.target = cam_obj
    return obj


def toward_camera(loc, cam_obj, dist):
    """Move a point `dist` toward the camera along its view axis. With an orthographic camera
    the screen position is unchanged, so labels/icons draw in front of scene geometry."""
    bpy.context.view_layer.update()
    back = cam_obj.matrix_world.to_quaternion() @ Vector((0, 0, 1))
    return tuple(Vector(loc) + back * dist)
