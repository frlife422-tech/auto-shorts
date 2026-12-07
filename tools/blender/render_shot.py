"""Render a stretch exported by export.mjs in Blender (Cycles), with a cinematic look.

  python render_shot.py EXPORT_DIR OUT_DIR [--frames 1-150] [--res 50] [--samples 16] [--outline 1] [--blend file.blend]

Our engine keeps doing the acting and the camera; Blender only does the image: golden-hour sky and sun,
soft bounce light, rounded edges, depth of field and motion blur.
"""
import argparse
import json
import math
import os
import time

import bpy
from mathutils import Matrix, Vector

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--frames", default="")
ap.add_argument("--res", type=int, default=50)
ap.add_argument("--samples", type=int, default=16)
ap.add_argument("--outline", type=int, default=1)
ap.add_argument("--sun", type=float, default=14.0, help="sun elevation (degrees)")
ap.add_argument("--blend", default="")
a = ap.parse_args()

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
anim = json.load(open(os.path.join(a.src, "anim.json")))
frames = anim["frames"]
N = len(frames)
sc.render.fps = anim["fps"]
sc.frame_start, sc.frame_end = 1, N
if a.frames:
    lo, _, hi = a.frames.partition("-")
    sc.frame_start, sc.frame_end = int(lo), int(hi or lo)

# ------------------------------------------------------------------ import + flatten
bpy.ops.import_scene.gltf(filepath=os.path.join(a.src, "scene.glb"))
for o in list(bpy.data.objects):
    if o.type in ("LIGHT", "CAMERA"):
        bpy.data.objects.remove(o)
meshes = {o.name: o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("m")}
for o in meshes.values():
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw
    o.rotation_mode = "QUATERNION"
for o in list(bpy.data.objects):
    if o.type == "EMPTY":
        bpy.data.objects.remove(o)

C = Matrix.Rotation(math.radians(90), 4, "X")      # three.js is Y-up, Blender is Z-up
Ci = C.inverted()


def m4(e):   # three.js matrices are column-major
    return Matrix([[e[c * 4 + r] for c in range(4)] for r in range(4)])


# ------------------------------------------------------------------ animation
first = {}
for name, o in meshes.items():
    seq = [f["meshes"].get(name, 0) for f in frames]
    moving = any(s != seq[0] for s in seq)
    for k, e in enumerate(seq, start=1):
        if e:
            o.matrix_world = C @ m4(e) @ Ci
        if moving or k == 1:
            o.hide_render = not e
            o.keyframe_insert("hide_render", frame=k)
            if e:
                for p in ("location", "rotation_quaternion", "scale"):
                    o.keyframe_insert(p, frame=k)
        if not moving:
            break
# constant interpolation: the engine already gives a value per frame
for o in meshes.values():
    ad = o.animation_data
    if ad and ad.action:
        for layer in getattr(ad.action, "layers", []):
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = "LINEAR"

cam_data = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
cam_data.sensor_fit = "VERTICAL"
cam_data.sensor_height = 24.0
cam_data.clip_start, cam_data.clip_end = 0.05, 200
cam_data.dof.use_dof = True
for k, f in enumerate(frames, start=1):
    cam.matrix_world = C @ m4(f["cam"])
    cam_data.lens = 12.0 / math.tan(math.radians(f["fov"]) / 2)
    cam_data.dof.focus_distance = f["focus"]
    # our engine's blur strength per shot type, mapped to an f-stop (close-ups shallow, wides deep)
    cam_data.dof.aperture_fstop = max(1.6, min(11.0, 2.2 * 0.0034 / max(f["aperture"], 1e-4)))
    cam.keyframe_insert("location", frame=k)
    cam.keyframe_insert("rotation_quaternion", frame=k)
    cam_data.keyframe_insert("lens", frame=k)
    cam_data.dof.keyframe_insert("focus_distance", frame=k)
    cam_data.dof.keyframe_insert("aperture_fstop", frame=k)

# ------------------------------------------------------------------ materials
def nodes_of(m):
    m.use_nodes = True
    return m.node_tree.nodes, m.node_tree.links


for m in bpy.data.materials:
    nodes, links = nodes_of(m)
    if m.name.startswith("outline"):
        # inverted hull in a path tracer: see-through from outside, near-black where the ray hits its inside
        nodes.clear()
        out = nodes.new("ShaderNodeOutputMaterial")
        geo = nodes.new("ShaderNodeNewGeometry")
        mix = nodes.new("ShaderNodeMixShader")
        tr = nodes.new("ShaderNodeBsdfTransparent")
        em = nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (0.012, 0.008, 0.006, 1)
        links.new(geo.outputs["Backfacing"], mix.inputs[0])
        links.new(tr.outputs[0], mix.inputs[1])
        links.new(em.outputs[0], mix.inputs[2])
        links.new(mix.outputs[0], out.inputs["Surface"])
        continue
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf:
        continue
    # soft plastic toy: a little sheen on the edges, not mirror-like
    bsdf.inputs["Roughness"].default_value = 0.55
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.35
    # rounded edges without touching the geometry (bevel shader)
    bev = nodes.new("ShaderNodeBevel")
    bev.inputs["Radius"].default_value = 0.018
    bev.samples = 4
    links.new(bev.outputs["Normal"], bsdf.inputs["Normal"])
    if m.name.startswith("face_"):
        who = m.name[5:].split(".")[0]
        tex = next((n for n in nodes if n.type == "TEX_IMAGE"), None)
        if tex:
            img = bpy.data.images.load(os.path.join(a.src, "faces", f"{who}_0001.png"))
            img.source = "SEQUENCE"
            tex.image = img
            tex.image_user.frame_duration = N
            tex.image_user.frame_start = 1
            tex.image_user.frame_offset = 0
            tex.image_user.use_auto_refresh = True
            tex.interpolation = "Closest" if False else "Linear"
# the hulls are seen by the camera only: they must not shade the boxes inside them or show in reflections
for o in meshes.values():
    if o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name.startswith("outline"):
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        o.visible_transmission = o.visible_volume_scatter = False
if not a.outline:
    for o in meshes.values():
        if o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name.startswith("outline"):
            o.hide_render = True
            if o.animation_data:
                o.animation_data_clear()
            o.hide_render = True

# ------------------------------------------------------------------ light: golden hour
world = bpy.data.worlds.new("sky")
sc.world = world
world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
wn.clear()
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
elev = math.radians(a.sun)
# low sun from the front right, grazing along the street (from behind, the 7 m shop fronts would shade everything)
az = math.radians(-37)      # angle from +x towards -y (towards the audience)
sky.sun_elevation = elev
sky.sun_disc = False     # the sun lamp below is the sun
sky.sun_rotation = math.atan2(to_sun.x, to_sun.y) if False else math.pi / 2 - az
bg = wn.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = float(os.environ.get("SKY", 0.06))
wo = wn.new("ShaderNodeOutputWorld")
wl.new(sky.outputs[0], bg.inputs[0])
wl.new(bg.outputs[0], wo.inputs[0])

sun_d = bpy.data.lights.new("sun", "SUN")
sun_d.energy = float(os.environ.get("SUN", 6.0))
sun_d.color = (1.0, 0.72, 0.45)
sun_d.angle = math.radians(3)
sun = bpy.data.objects.new("sun", sun_d)
sc.collection.objects.link(sun)
to_sun = Vector((math.cos(elev) * math.cos(az), math.cos(elev) * math.sin(az), math.sin(elev)))
sun.rotation_mode = "QUATERNION"
sun.rotation_quaternion = to_sun.to_track_quat("Z", "Y")

# cool, soft fill from the audience side so faces in the shade still read
fill_d = bpy.data.lights.new("fill", "AREA")
fill_d.shape = "RECTANGLE"
fill_d.size, fill_d.size_y = 6.0, 3.0
fill_d.energy = float(os.environ.get("FILL", 40))
fill_d.color = (0.75, 0.85, 1.0)
fill = bpy.data.objects.new("fill", fill_d)
sc.collection.objects.link(fill)
fill.location = (-2.5, -7.0, 3.0)
fill.rotation_mode = "QUATERNION"
fill.rotation_quaternion = (Vector((0, 0, 1.0)) - fill.location).to_track_quat("-Z", "Y")

# warm rim from behind: separates the characters from the street
rim_d = bpy.data.lights.new("rim", "AREA")
rim_d.size = 3.0
rim_d.energy = float(os.environ.get("RIM", 300))
rim_d.color = (1.0, 0.72, 0.45)
rim = bpy.data.objects.new("rim", rim_d)
sc.collection.objects.link(rim)
rim.location = (-2.0, 1.9, 3.2)      # between the shop fronts and the actors
rim.rotation_mode = "QUATERNION"
rim.rotation_quaternion = (Vector((0, 0, 1.2)) - rim.location).to_track_quat("-Z", "Y")

# ------------------------------------------------------------------ render settings
r = sc.render
r.engine = "CYCLES"
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, a.res
r.use_motion_blur = True
r.motion_blur_shutter = 0.5
r.image_settings.file_format = "JPEG"
r.image_settings.quality = 92
cy = sc.cycles
cy.device = "CPU"
cy.samples = a.samples
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.03
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 6, 3, 2
cy.transparent_max_bounces = 8
cy.caustics_reflective = cy.caustics_refractive = False
cy.blur_glossy = 1.0
vs = sc.view_settings
vs.view_transform = "AgX"
for look in ("AgX - Punchy", "Punchy", "AgX - Medium High Contrast"):
    try:
        vs.look = look
        break
    except TypeError:
        pass
vs.exposure = float(os.environ.get("EXPO", 0.2))
print("LOOK", vs.look)

if a.blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))

os.makedirs(a.out, exist_ok=True)
for k in range(sc.frame_start, sc.frame_end + 1):
    t0 = time.time()
    sc.frame_set(k)
    r.filepath = os.path.join(os.path.abspath(a.out), f"f_{k:04d}.jpg")
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {k} {time.time() - t0:.1f}s", flush=True)
