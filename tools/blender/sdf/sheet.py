"""Mesh an SDF character and render a model sheet (front / three-quarter / side) with Cycles.
usage: python3 sheet.py <module: brutus|bix> <out.png> [vox=0.005] [samples=48]"""
import sys, time, importlib, math
import numpy as np
import bpy

mod_name, out = sys.argv[1], sys.argv[2]
vox = float(sys.argv[3]) if len(sys.argv) > 3 else 0.005
samples = int(sys.argv[4]) if len(sys.argv) > 4 else 48
mod = importlib.import_module(mod_name)

t = time.time()
parts, eyes = mod.build(vox)
print('sdf', round(time.time() - t, 1), 's')

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1,)


def material(name, col, rough=0.55, sss=0.0, sheen=0.0, spec=0.4):
    mt = bpy.data.materials.new(name); mt.use_nodes = True
    b = mt.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col)
    b.inputs['Roughness'].default_value = rough
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (0.9, 0.35, 0.2)
        b.inputs['Subsurface Scale'].default_value = 0.03
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Specular IOR Level'].default_value = spec
    return mt


ROUGH = dict(skin=(0.5, 0.12, 0, 0.45), top=(0.85, 0, 0.6, 0.3), shorts=(0.8, 0, 0.5, 0.3), hoodie=(0.9, 0, 0.7, 0.25),
             pants=(0.85, 0, 0.4, 0.3), string=(0.7, 0, 0.3, 0.3), hair=(0.6, 0, 0.3, 0.4))
for name, (g, field) in parts.items():
    t = time.time()
    v, f = g.mesh(field)
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    r, sss, sheen, spec = ROUGH.get(name, (0.5, 0, 0, 0.5))
    ob.data.materials.append(material(name, mod.COLORS[name], r, sss, sheen, spec))
    sm = ob.modifiers.new('smooth', 'CORRECTIVE_SMOOTH'); sm.iterations = 4; sm.smooth_type = 'LENGTH_WEIGHTED'; sm.use_only_smooth = True
    print(name, len(v), 'verts', round(time.time() - t, 1), 's')

# eyes: white ball, iris, pupil, catchlight comes from the lights
for e in eyes:
    c, r = np.array(e['c']), e['r']
    fwd = np.array(e.get('fwd', (0, -1, 0)), float); fwd /= np.linalg.norm(fwd)
    for nm, rr, off, col, rough in (('eye', r, 0, (0.97, 0.97, 0.95), 0.15), ('iris', r * 0.6, r * 0.76, e.get('iris', (0.25, 0.45, 0.75)), 0.2),
                                    ('pupil', r * 0.33, r * 0.9, (0.02, 0.02, 0.03), 0.1)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rr, location=tuple(c + fwd * off), segments=48, ring_count=24)
        ob = bpy.context.object; bpy.ops.object.shade_smooth()
        if nm != 'eye': ob.scale = (1, 0.45, 1); ob.rotation_euler = (0, 0, math.atan2(fwd[0], -fwd[1]))
        ob.data.materials.append(material(nm, col, rough, spec=0.8))
    if e.get('lid'):   # upper eyelid: skin shell over the top of the ball, gives attitude and hides the 'goggle' look
        import bmesh
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 1.03, location=tuple(c), segments=48, ring_count=24)
        ob = bpy.context.object; bpy.ops.object.shade_smooth()
        bm = bmesh.new(); bm.from_mesh(ob.data)
        cut = 1 - 2 * e['lid']
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, r * 1.03 * cut), plane_no=(0, -0.15, 1), clear_inner=True)
        bm.to_mesh(ob.data); bm.free()
        sol = ob.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = r * 0.05
        ob.data.materials.append(bpy.data.materials['skin'])

# ground + backdrop
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
bpy.context.object.data.materials.append(material('floor', (0.55, 0.57, 0.62), 0.7))
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 4, 0), rotation=(math.pi / 2, 0, 0))
bpy.context.object.data.materials.append(material('wall', (0.42, 0.46, 0.55), 0.9))

# lights: warm key, cool rim, soft fill
def area(name, loc, energy, size, col, target=(0, 0, 1.1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = col
    ob = bpy.data.objects.new(name, ld); ob.location = loc; sc.collection.objects.link(ob)
    d = np.array(target) - np.array(loc); ob.rotation_euler = (0, 0, 0)
    ob.rotation_mode = 'QUATERNION'
    from mathutils import Vector
    ob.rotation_quaternion = Vector(d).to_track_quat('-Z', 'Y')
area('key', (-2.2, -3.0, 3.2), 650, 2.5, (1.0, 0.93, 0.85))
area('rim', (2.5, 2.2, 2.6), 700, 1.5, (0.7, 0.8, 1.0))
area('fill', (2.8, -2.5, 1.2), 250, 3.0, (0.95, 0.95, 1.0))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']
import os
hdri = os.environ.get('HDRI')
if hdri:   # CC0 Poly Haven HDRI as image-based light: soft realistic reflections and bounce
    env = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(hdri)
    w.node_tree.links.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = float(os.environ.get('HDRI_STRENGTH', '0.8'))
    for nm in ('key', 'fill'): bpy.data.objects[nm].data.energy *= 0.55
else:
    bg.inputs['Color'].default_value = (0.25, 0.27, 0.32, 1); bg.inputs['Strength'].default_value = 0.6

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 600, 1000
sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = -0.2
sc.render.film_transparent = False

cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 70
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
from mathutils import Vector
h = getattr(mod, 'SHEET_TARGET', (0, 0, 1.0)); dist = getattr(mod, 'SHEET_DIST', 6.2)
tiles = []
for i, ang in enumerate((0, 35, 90)):
    a = math.radians(ang)
    cam.location = (math.sin(a) * dist, -math.cos(a) * dist, h[2] + 0.15)
    cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (Vector(h) - cam.location).to_track_quat('-Z', 'Y')
    p = out.replace('.png', f'_{i}.png'); sc.render.filepath = p
    t = time.time(); bpy.ops.render.render(write_still=True); print('render', i, round(time.time() - t, 1), 's')
    tiles.append(p)
# face close-up (3/4)
fc = getattr(mod, 'FACE_TARGET', None)
if fc:
    cam_d.lens = 85
    a = math.radians(25); fd = getattr(mod, 'FACE_DIST', 1.6)
    cam.location = (fc[0] + math.sin(a) * fd, fc[1] - math.cos(a) * fd, fc[2] + 0.05)
    cam.rotation_quaternion = (Vector(fc) - cam.location).to_track_quat('-Z', 'Y')
    p = out.replace('.png', '_face.png'); sc.render.filepath = p; bpy.ops.render.render(write_still=True); tiles.append(p)
print('TILES', ' '.join(tiles))
