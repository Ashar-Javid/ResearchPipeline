"""kenney: place CC0 Kenney models (S:\\Research\\FigureLibrary\\assets\\kenney) in Blender scenes.

Kits available: city-kit-commercial, city-kit-suburban, city-kit-roads, mini-characters, car-kit
(all CC0 1.0, kenney.nl). Units: one road tile = 1 BU; buildings ~1-3 BU tall.

    import kenney as K
    K.place("city-kit-roads", "road-straight", (x, y, 0), rot_deg=90)
    K.place("city-kit-commercial", "building-skyscraper-a", (x, y, 0), scale=1.0)

Each model is imported once (hidden library collection) and instanced by linked copies, so
repeated placements stay light and the .blend stays editable.
"""
import math
import os

import bpy
from mathutils import Matrix, Vector

ROOT = os.environ.get("KENNEY_ROOT", r"S:\Research\FigureLibrary\assets\kenney")
_CACHE = {}
_LIB = None


def _lib_collection():
    global _LIB
    if _LIB is None or _LIB.name not in bpy.data.collections:
        _LIB = bpy.data.collections.new("_kenney_library")
        bpy.context.scene.collection.children.link(_LIB)
        _LIB.hide_render = True
        _LIB.hide_viewport = True
    return _LIB


def _load(kit, name):
    key = (kit, name)
    if key in _CACHE:
        return _CACHE[key]
    path = os.path.join(ROOT, kit, "Models", "GLB format", name + ".glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    lib = _lib_collection()
    meshes = []
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        lib.objects.link(o)
        if o.type == "MESH":
            meshes.append((o, o.matrix_world.copy()))
    _CACHE[key] = meshes
    return meshes


def bbox(kit, name):
    """(min, max) corners of the model in its own frame."""
    pts = [mw @ Vector(c) for o, mw in _load(kit, name) for c in o.bound_box]
    return (Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)]))


def place(kit, name, loc, rot_deg=0.0, scale=1.0, coll=None, label=None, height=None, ground=True):
    """Instance a Kenney model. `height` (BU) overrides `scale` to fit the model's height;
    `ground` puts the model's lowest point at loc.z."""
    meshes = _load(kit, name)
    mn, mx = bbox(kit, name)
    if height is not None:
        scale = height / max(1e-6, mx.z - mn.z)
    root = bpy.data.objects.new(label or f"{name}", None)
    loc = Vector(loc)
    if ground:
        loc = loc + Vector((0, 0, -mn.z * scale))
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_deg))
    root.scale = (scale, scale, scale)
    root.empty_display_size = 0.3
    target = coll or bpy.context.scene.collection
    target.objects.link(root)
    for o, mw in meshes:
        c = o.copy()                     # linked mesh data
        for m in list(c.modifiers):      # drop armature deformers (static pose)
            c.modifiers.remove(m)
        c.parent = None
        c.matrix_world = mw
        target.objects.link(c)
        c.parent = root
        c.matrix_parent_inverse = Matrix.Identity(4)
        c.matrix_basis = mw
    return root


# ----------------------------------------------------------------------------- any GLB (Poly Pizza etc.)
POLYPIZZA = os.environ.get("POLYPIZZA_ROOT", r"S:\Research\FigureLibrary\assets\polypizza")


def import_live(path, loc, rot_deg=0.0, height=None, scale=1.0, coll=None, label=None, frame=None):
    """Import a GLB as-is (keeps armatures/animation, e.g. posed characters) under a root empty.
    `frame` sets the scene frame used to pose animated rigs. Returns the root empty."""
    before = set(bpy.data.objects)
    before_actions = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    # bone display shapes (icospheres etc.) must not render
    shapes = {pb.custom_shape for o in new if o.type == "ARMATURE" for pb in o.pose.bones if pb.custom_shape}
    for o in new:
        if o in shapes or (o.type == "MESH" and o.parent is None and not o.data.materials and o.name.lower().startswith("ico")):
            o.hide_render = True
            o.hide_viewport = True
    # pose rigs with an idle-like animation when available
    acts = [a for a in bpy.data.actions if a not in before_actions]
    idle = next((a for a in acts if any(k in a.name.lower() for k in ("idle", "stand"))), None)
    for o in new:
        if o.type == "ARMATURE":
            o.animation_data_create()
            if idle is not None:
                o.animation_data.action = idle
                if hasattr(o.animation_data, "action_slot") and idle.slots:
                    o.animation_data.action_slot = idle.slots[0]
    bpy.context.scene.frame_set(frame if frame is not None else 1)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" and not o.hide_render for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    if height is not None:
        scale = height / max(1e-6, mx.z - mn.z)
    root = bpy.data.objects.new(label or os.path.splitext(os.path.basename(path))[0], None)
    target = coll or bpy.context.scene.collection
    target.objects.link(root)
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        target.objects.link(o)
        if o.parent is None:
            o.parent = root
    centre = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    for o in new:
        if o.parent is root:
            o.location -= centre
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_deg))
    root.scale = (scale, scale, scale)
    return root


def polypizza(name, loc, **kw):
    """Place a downloaded Poly Pizza model by short name (see assets/polypizza/CREDITS.md)."""
    return import_live(os.path.join(POLYPIZZA, name + ".glb"), loc, **kw)


def fade(collection, saturation=0.35, value=1.12):
    """Desaturate/lighten every material used in `collection` (context objects recede,
    the subject of the figure keeps full colour)."""
    mats = set()
    for o in collection.all_objects:
        if o.type == "MESH":
            mats.update(s.material for s in o.material_slots if s.material)
    for m in mats:
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None or any(n.type == "HUE_SAT" for n in nt.nodes):
            continue
        inp = bsdf.inputs["Base Color"]
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = saturation
        hsv.inputs["Value"].default_value = value
        if inp.links:
            nt.links.new(inp.links[0].from_socket, hsv.inputs["Color"])
        else:
            hsv.inputs["Color"].default_value = inp.default_value
        nt.links.new(hsv.outputs[0], inp)


def recolor(root, hexc, min_lum=0.7):
    """Recolour the light (body) materials of an imported model; darker parts keep their colour."""
    import wfig as _W
    done = set()
    objs = [root] + list(root.children_recursive)
    for o in objs:
        if o.type != "MESH":
            continue
        for s in o.material_slots:
            m = s.material
            if m is None or m.name in done:
                continue
            done.add(m.name)
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b is None or b.inputs["Base Color"].links:
                continue
            r, g, bl, _ = b.inputs["Base Color"].default_value
            if 0.2126 * r + 0.7152 * g + 0.0722 * bl >= min_lum:
                b.inputs["Base Color"].default_value = _W.lin(hexc)
