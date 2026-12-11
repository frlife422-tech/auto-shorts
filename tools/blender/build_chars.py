"""Build the stylized Bix & Brutus bodies in Blender (bpy) and export rigged GLBs for the three.js engine.

Bodies are made with a Skin modifier over a joint skeleton (organic tubes with elliptical sections) plus
subdivision, then bound to an armature with automatic weights. Heads, hands, shoes and hair are separate
smooth meshes weighted 100% to one bone. The painted face is added in three.js (it changes every frame).

Run: python3 tools/blender/build_chars.py  ->  engine3d/cine/assets/{bix,brutus}.glb
Blender axes: Z up, character faces -Y (exports to glTF +Z forward, Y up).
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "engine3d", "cine", "assets")
os.makedirs(OUT, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, rgb, rough=0.7):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    lin = [((c / 255 + 0.055) / 1.055) ** 2.4 if c / 255 > 0.04045 else c / 255 / 12.92 for c in rgb]   # sRGB hex -> linear
    b.inputs["Base Color"].default_value = (*lin, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def hexrgb(h):
    return ((h >> 16) & 255, (h >> 8) & 255, h & 255)


SPECS = {
    "bix": dict(
        colors=dict(skin=0xF2C6A2, top=0xE0A23A, topdark=0xB97D22, bottom=0x6F7480, shoe=0x5B8FD6, hair=0x3D2517, sole=0xF2F2F2),
        # joint: (position, (radius_x, radius_y))
        joints=dict(
            pelvis=((0, 0, 0.5), (0.19, 0.15)), belly=((0, 0, 0.7), (0.27, 0.2)), chest=((0, 0, 0.9), (0.28, 0.2)),
            neck=((0, 0, 1.04), (0.075, 0.075)), headbase=((0, 0, 1.08), (0.07, 0.07)),
            sh_L=((0.27, 0, 0.95), (0.09, 0.09)), el_L=((0.33, 0.0, 0.73), (0.08, 0.08)), wr_L=((0.35, -0.02, 0.53), (0.065, 0.065)),
            sh_R=((-0.27, 0, 0.95), (0.09, 0.09)), el_R=((-0.33, 0.0, 0.73), (0.08, 0.08)), wr_R=((-0.35, -0.02, 0.53), (0.065, 0.065)),
            hip_L=((0.12, 0, 0.46), (0.1, 0.1)), kn_L=((0.13, -0.01, 0.27), (0.085, 0.085)), an_L=((0.13, 0, 0.09), (0.07, 0.07)),
            hip_R=((-0.12, 0, 0.46), (0.1, 0.1)), kn_R=((-0.13, -0.01, 0.27), (0.085, 0.085)), an_R=((-0.13, 0, 0.09), (0.07, 0.07)),
        ),
        head=dict(r=0.3, scale=(1.0, 0.95, 0.93), z=1.36),
        hand_r=0.07, shoe=(0.2, 0.32, 0.1),
        region=lambda p: "bottom" if p.z < 0.52 else ("skin" if p.z > 1.0 else "top"),
        cuts=[((0, 0, 0.52), (0, 0, 1)), ((0, 0, 1.0), (0, 0, 1))],
    ),
    "brutus": dict(
        colors=dict(skin=0xC98A5E, top=0xD8342C, topdark=0xA82520, bottom=0x23252B, shoe=0xF4F4F2, hair=0x2A1B12, sole=0xDC3B33),
        joints=dict(
            pelvis=((0, 0, 0.62), (0.24, 0.18)), belly=((0, 0, 0.8), (0.27, 0.19)), chest=((0, -0.02, 1.08), (0.46, 0.29)),
            upchest=((0, 0, 1.27), (0.4, 0.25)), neck=((0, 0, 1.42), (0.12, 0.11)), headbase=((0, 0, 1.47), (0.1, 0.1)),
            sh_L=((0.5, 0, 1.3), (0.17, 0.17)), el_L=((0.62, 0.02, 1.0), (0.14, 0.14)), wr_L=((0.66, -0.02, 0.72), (0.09, 0.09)),
            sh_R=((-0.5, 0, 1.3), (0.17, 0.17)), el_R=((-0.62, 0.02, 1.0), (0.14, 0.14)), wr_R=((-0.66, -0.02, 0.72), (0.09, 0.09)),
            hip_L=((0.14, 0, 0.58), (0.11, 0.11)), kn_L=((0.15, -0.01, 0.34), (0.065, 0.065)), an_L=((0.15, 0, 0.1), (0.055, 0.055)),
            hip_R=((-0.14, 0, 0.58), (0.11, 0.11)), kn_R=((-0.15, -0.01, 0.34), (0.065, 0.065)), an_R=((-0.15, 0, 0.1), (0.055, 0.055)),
        ),
        head=dict(r=0.215, scale=(1.08, 1.0, 1.02), z=1.66),
        hand_r=0.095, shoe=(0.24, 0.36, 0.11),
        # tank top on the trunk, skin on shoulders/arms/neck, shorts on the upper legs
        region=lambda p: ("bottom" if p.z < 0.66 and p.z > 0.4 and abs(p.x) < 0.3 else
                          "skin" if (p.z < 0.42 or abs(p.x) > 0.36 or p.z > 1.36 or (p.y < -0.05 and p.z > 1.1 + 1.3 * abs(p.x))) else "top"),
        cuts=[((0, 0, 0.66), (0, 0, 1)), ((0, 0, 0.42), (0, 0, 1)), ((0, 0, 1.36), (0, 0, 1)), ((0, 0, 1.18), (0, 0, 1)),
              ((0.36, 0, 0), (1, 0, 0)), ((-0.36, 0, 0), (1, 0, 0)), ((0.3, 0, 0), (1, 0, 0)), ((-0.3, 0, 0), (1, 0, 0)),
              ((0, 0, 1.1), (-1.3, 0, 1)), ((0, 0, 1.1), (1.3, 0, 1)), ((0, -0.05, 0), (0, 1, 0))],
    ),
}

EDGES = [("pelvis", "belly"), ("belly", "chest"), ("chest", "neck"), ("neck", "headbase"),
         ("chest", "sh_L"), ("sh_L", "el_L"), ("el_L", "wr_L"), ("chest", "sh_R"), ("sh_R", "el_R"), ("el_R", "wr_R"),
         ("pelvis", "hip_L"), ("hip_L", "kn_L"), ("kn_L", "an_L"), ("pelvis", "hip_R"), ("hip_R", "kn_R"), ("kn_R", "an_R")]

# bones: name, head joint, tail joint, parent
BONES = [("hips", "pelvis", "belly", None), ("spine", "belly", "chest", "hips"), ("chest", "chest", "neck", "spine"),
         ("neck", "neck", "headbase", "chest"), ("head", "headbase", None, "neck"),
         ("upperarm.L", "sh_L", "el_L", "chest"), ("forearm.L", "el_L", "wr_L", "upperarm.L"), ("hand.L", "wr_L", None, "forearm.L"),
         ("upperarm.R", "sh_R", "el_R", "chest"), ("forearm.R", "el_R", "wr_R", "upperarm.R"), ("hand.R", "wr_R", None, "forearm.R"),
         ("thigh.L", "hip_L", "kn_L", "hips"), ("shin.L", "kn_L", "an_L", "thigh.L"), ("foot.L", "an_L", None, "shin.L"),
         ("thigh.R", "hip_R", "kn_R", "hips"), ("shin.R", "kn_R", "an_R", "thigh.R"), ("foot.R", "an_R", None, "shin.R")]


def skin_body(name, spec, mats):
    J = spec["joints"]
    names = list(J)
    me = bpy.data.meshes.new(name + "_body")
    me.from_pydata([J[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in EDGES], [])
    ob = bpy.data.objects.new(name + "_body", me)
    bpy.context.collection.objects.link(ob)
    sk = ob.modifiers.new("skin", "SKIN")
    sk.branch_smoothing = 0.6
    sk.use_smooth_shade = True
    for i, n in enumerate(names):
        me.skin_vertices[0].data[i].radius = J[n][1]
    me.skin_vertices[0].data[names.index("pelvis")].use_root = True
    sub = ob.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 2
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier="skin")
    bpy.ops.object.modifier_apply(modifier="sub")
    # straight seams between clothes and skin: cut edge loops on the region planes before assigning materials
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for co, no in spec.get("cuts", []):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no)
    bm.to_mesh(ob.data); bm.free()
    bpy.ops.object.shade_smooth()
    for key in ("skin", "top", "bottom"):
        ob.data.materials.append(mats[key])
    order = {"skin": 0, "top": 1, "bottom": 2}
    for poly in ob.data.polygons:
        poly.material_index = order[spec["region"](poly.center)]
    ob.select_set(False)
    return ob


def uv_sphere(name, r, loc, scale=(1, 1, 1), seg=40, rings=24, mat=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.shade_smooth()
    if mat:
        ob.data.materials.append(mat)
    return ob


def rounded_box(name, size, loc, mat, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width = bevel
    bv.segments = 4
    bpy.ops.object.modifier_apply(modifier="bevel")
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(mat)
    return ob


def bind_rigid(ob, arm, bone):
    """Parent a mesh to the armature with 100% weight on one bone."""
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    ob.parent = arm
    mod = ob.modifiers.new("arm", "ARMATURE")
    mod.object = arm


def build(name):
    reset()
    spec = SPECS[name]
    C = spec["colors"]
    mats = {k: material(f"{name}_{k}", hexrgb(v), 0.55 if k == "skin" else 0.85) for k, v in C.items()}
    J = {k: Vector(v[0]) for k, v in spec["joints"].items()}
    body = skin_body(name, spec, mats)

    # armature: every bone gets roll so its local X axis is world X (pitch = rotate about X)
    bpy.ops.object.armature_add(location=(0, 0, 0))
    arm = bpy.context.active_object
    arm.name = name + "_rig"
    arm.data.name = name + "_rig"
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    eb.remove(eb[0])
    H = spec["head"]
    for bname, a, b, parent in BONES:
        bone = eb.new(bname)
        bone.head = J[a]
        if b:
            bone.tail = J[b]
        elif bname == "head":
            bone.tail = Vector((0, 0, H["z"] + H["r"]))
        elif bname.startswith("hand"):
            bone.tail = J[a] + Vector((0, -0.01, -0.12))
        else:  # feet point forward
            bone.tail = J[a] + Vector((0, -0.18, -0.05))
        bone.align_roll(Vector((1, 0, 0)) if abs((bone.tail - bone.head).normalized().x) < 0.9 else Vector((0, 0, 1)))
        if parent:
            bone.parent = eb[parent]
            bone.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")

    # automatic weights for the skinned body
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")

    # head, ears, nose, hair
    head = uv_sphere(name + "_head", H["r"], (0, 0, H["z"]), H["scale"], 48, 32, mats["skin"])
    bind_rigid(head, arm, "head")
    hr = H["r"]
    for side in (-1, 1):
        ear = uv_sphere(f"{name}_ear{side}", hr * 0.2, (side * hr * H["scale"][0] * 0.98, 0, H["z"] - 0.01), (0.5, 0.8, 1.0), 20, 12, mats["skin"])
        bind_rigid(ear, arm, "head")
    if name == "bix":
        clumps = [(0, 0.04, 0.2, 0.2), (-0.15, -0.02, 0.17, 0.13), (0.15, 0, 0.18, 0.14), (0.02, -0.12, 0.22, 0.12), (-0.1, 0.18, 0.12, 0.14),
                  (0.12, 0.18, 0.12, 0.14), (-0.23, 0.05, 0.05, 0.1), (0.23, 0.05, 0.06, 0.1), (0.06, 0.1, 0.25, 0.12), (-0.06, -0.16, 0.2, 0.1),
                  (0.0, 0.22, 0.0, 0.14), (-0.2, 0.14, -0.04, 0.1), (0.2, 0.14, -0.04, 0.1)]
        for i, (x, y, z, r) in enumerate(clumps):
            h = uv_sphere(f"bix_hair{i}", r, (x, y, H["z"] + z), (1, 1, 0.8), 24, 16, mats["hair"])
            bind_rigid(h, arm, "head")
        for i, (x, y, rot) in enumerate([(-0.05, -0.05, -0.5), (0.08, 0.02, 0.4), (0.0, 0.12, 0.1)]):
            bpy.ops.mesh.primitive_cone_add(radius1=0.05, depth=0.16, location=(x, y, H["z"] + 0.33), rotation=(0, rot, 0))
            t = bpy.context.active_object
            bpy.ops.object.shade_smooth()
            t.data.materials.append(mats["hair"])
            bind_rigid(t, arm, "head")
        # hood bunched behind the neck
        bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.075, location=(0, 0.06, 1.02), rotation=(math.radians(-75), 0, 0))
        hood = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        hood.data.materials.append(mats["top"])
        bind_rigid(hood, arm, "chest")
        pocket = rounded_box("bix_pocket", (0.4, 0.06, 0.15), (0, -0.25, 0.66), mats["topdark"], 0.025)
        bind_rigid(pocket, arm, "spine")
        for x in (-0.07, 0.07):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.15, location=(x, -0.27, 0.9))
            s = bpy.context.active_object
            s.data.materials.append(mats["sole"])
            bind_rigid(s, arm, "chest")
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=hr * 1.04, location=(0, 0.01, H["z"] + 0.01))
        cap = bpy.context.active_object
        bm = bmesh.new(); bm.from_mesh(cap.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < hr * 0.42], context="VERTS")
        bm.to_mesh(cap.data); bm.free()
        cap.scale = (1.08, 0.99, 1.0)
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.object.shade_smooth()
        cap.data.materials.append(mats["hair"])
        bind_rigid(cap, arm, "head")
        bpy.ops.mesh.primitive_torus_add(major_radius=hr * 0.83, minor_radius=0.03, location=(0, 0, H["z"] + 0.13))
        band = bpy.context.active_object
        band.scale = (1.08, 1.0, 1.0)
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.object.shade_smooth()
        band.data.materials.append(material("band", (242, 242, 240), 0.7))
        bind_rigid(band, arm, "head")
        for side in (-1, 1):   # wristbands
            w = J["wr_L"] * Vector((side, 1, 1)) + Vector((0, 0, 0.06))
            bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.025, location=w)
            wb = bpy.context.active_object
            bpy.ops.object.shade_smooth()
            wb.data.materials.append(mats["sole"])
            bind_rigid(wb, arm, "forearm." + ("L" if side > 0 else "R"))
    # hands: palm + thumb
    for side, tag in ((1, "L"), (-1, "R")):
        w = J["wr_" + tag]
        hand = uv_sphere(f"{name}_hand{tag}", spec["hand_r"], w + Vector((0, -0.005, -0.06)), (0.9, 0.8, 1.1), 24, 16, mats["skin"])
        bind_rigid(hand, arm, "hand." + tag)
        th = uv_sphere(f"{name}_thumb{tag}", spec["hand_r"] * 0.42, w + Vector((-side * 0.04, -0.05, -0.04)), (1, 1, 1.5), 16, 10, mats["skin"])
        bind_rigid(th, arm, "hand." + tag)
        a = J["an_" + tag]
        sx, sy, sz = spec["shoe"]
        shoe = rounded_box(f"{name}_shoe{tag}", (sx, sy, sz), a + Vector((0, -0.06, -0.04)), mats["shoe"], 0.045)
        bind_rigid(shoe, arm, "foot." + tag)
        sole = rounded_box(f"{name}_sole{tag}", (sx + 0.01, sy + 0.01, 0.035), a + Vector((0, -0.06, -0.085)), mats["sole"], 0.012)
        bind_rigid(sole, arm, "foot." + tag)
    path = os.path.abspath(os.path.join(OUT, name + ".glb"))
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True, export_skins=True, export_yup=True, export_animations=False)
    tri = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("exported", path, "faces", tri)


if __name__ == "__main__":
    for n in (sys.argv[1:] or ["bix", "brutus"]):
        build(n)
