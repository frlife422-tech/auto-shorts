"""Blender render benchmark: a blocky street scene like Bix & Brutus, golden-hour light, rim light, fog, bevels, DOF.
usage: python bench.py ENGINE SAMPLES OUTDIR [frames] [res_scale]"""
import bpy, sys, time, math, os
eng, samples, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
nfr = int(sys.argv[4]) if len(sys.argv) > 4 else 3
scale = int(sys.argv[5]) if len(sys.argv) > 5 else 100
bpy.ops.wm.read_factory_settings(use_empty=True)
try:
    import addon_utils; addon_utils.enable("cycles", default_set=True)
except Exception as e: print("cycles addon:", e)
sc = bpy.context.scene

def mat(name, col, emit=0.0, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def box(sx, sy, sz, loc, m, bevel=0.03, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new("b", "BEVEL"); bv.width = bevel; bv.segments = 3
        bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o

# street: ground, sidewalk, buildings with lit windows, lamp
box(30, 30, 0.1, (0, 0, -0.05), mat("ground", (0.55, 0.55, 0.52)), 0)
box(14, 2.2, 0.15, (0, 2.0, 0.07), mat("walk", (0.8, 0.78, 0.72)), 0.02)
cols = [(0.55, 0.62, 0.8), (0.62, 0.5, 0.75), (0.85, 0.7, 0.55), (0.5, 0.7, 0.85), (0.8, 0.45, 0.4)]
win = mat("win", (1.0, 0.82, 0.45), emit=3.0)
for i, x in enumerate(range(-7, 8, 3)):
    h = 6 + (i % 3) * 2
    box(2.9, 2.5, h, (x, 4.6, h / 2), mat(f"b{i}", cols[i % 5]), 0.05)
    for r in range(int(h // 1.4) - 1):
        for k in (-0.8, 0, 0.8):
            box(0.5, 0.06, 0.7, (x + k, 3.33, 1.4 + r * 1.4), win, 0.01)
sign = box(2.2, 0.2, 0.6, (-1, 3.25, 3.2), mat("sign", (0.9, 0.1, 0.1), emit=1.5), 0.04)
box(0.15, 0.15, 3.4, (2.2, 1.6, 1.7), mat("pole", (0.15, 0.15, 0.17)), 0.02)
box(0.5, 0.3, 0.25, (2.2, 1.6, 3.4), mat("lamp", (1, 0.9, 0.6), emit=8), 0.03)

# two blocky characters (Bix yellow hoodie, Brutus red tank), bevelled
skin = mat("skin", (0.85, 0.62, 0.45), rough=0.5)
def character(x, top, w, hs, legc):
    root = bpy.data.objects.new("root", None); bpy.context.collection.objects.link(root); root.location = (x, 0, 0)
    box(w * 0.35, 0.35, 0.8, (x - w * 0.2, 0, 0.4), mat("leg", legc), 0.04, root)
    box(w * 0.35, 0.35, 0.8, (x + w * 0.2, 0, 0.4), mat("leg2", legc), 0.04, root)
    box(w, 0.5, 0.9, (x, 0, 1.25), top, 0.05, root)
    box(0.28, 0.3, 0.8, (x - w / 2 - 0.16, 0, 1.25), top, 0.04, root)
    box(0.28, 0.3, 0.8, (x + w / 2 + 0.16, 0, 1.25), top, 0.04, root)
    box(hs, hs, hs, (x, 0, 1.7 + hs / 2 + 0.05), skin, 0.05, root)
    eye = mat("eye", (0.05, 0.05, 0.05))
    for ex in (-hs * 0.2, hs * 0.2): box(0.07, 0.02, 0.1, (x + ex, -hs / 2 - 0.01, 1.75 + hs * 0.55), eye, 0.0, root)
    return root
character(-0.8, mat("hoodie", (0.95, 0.68, 0.12)), 0.78, 0.62, (0.45, 0.45, 0.5))
character(0.9, mat("tank", (0.85, 0.1, 0.08)), 1.18, 0.55, (0.1, 0.1, 0.12))

# golden hour: low warm sun, cool sky, rim light from behind, volumetric haze
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.55, 0.85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
vol = w.node_tree.nodes.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = float(os.environ.get("FOG", "0.004"))
if os.environ.get("FOG") == "0": w.node_tree.links.remove(w.node_tree.links[-1]) if False else None
w.node_tree.links.new(vol.outputs[0], w.node_tree.nodes["World Output"].inputs["Volume"])
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(78), 0, math.radians(-50))); s = bpy.context.object.data; s.energy = 5; s.color = (1, 0.62, 0.32); s.angle = 0.05
bpy.ops.object.light_add(type="AREA", location=(0, 3, 3)); r = bpy.context.object; r.data.energy = 600; r.data.color = (1, 0.8, 0.6); r.data.size = 3
r.rotation_euler = (math.radians(-60), 0, 0)
bpy.ops.object.light_add(type="AREA", location=(0, -5, 2)); f = bpy.context.object; f.data.energy = 150; f.data.color = (0.7, 0.8, 1); f.data.size = 4
f.rotation_euler = (math.radians(80), 0, 0)

# camera: 9:16, slow push-in, shallow depth of field on the faces
bpy.ops.object.camera_add(location=(0.1, -8.5, 1.9), rotation=(math.radians(87), 0, 0)); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 32; cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 8.5; cam.data.dof.aperture_fstop = 2.8
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, scale
sc.render.image_settings.file_format = "JPEG"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
if eng == "CYCLES":
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 4; sc.cycles.volume_bounces = 0
else:
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = samples
    try: sc.eevee.use_shadows = True; sc.eevee.use_raytracing = True
    except Exception: pass
sc.render.film_transparent = False
os.makedirs(out, exist_ok=True)
times = []
for k in range(nfr):
    cam.location.y = -8.5 + 0.15 * k
    sc.render.filepath = f"{out}/{eng}_{samples}_{k}.jpg"
    t0 = time.time(); bpy.ops.render.render(write_still=True); times.append(time.time() - t0)
    print(f"frame {k}: {times[-1]:.2f}s", flush=True)
print("RESULT", eng, samples, scale, "first", round(times[0], 2), "rest_avg", round(sum(times[1:]) / max(len(times) - 1, 1), 2))
