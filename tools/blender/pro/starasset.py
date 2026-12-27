"""One star as a Blender library file: QUAT=... python3 starasset.py <star> <out.blend>      (asset_library.py runs it for all ten)
In the Asset Browser: the character (collection STAR_<key>), its 12 faces as materials (drop one on the front of the head: FACE_<key>_<emotion>), and four actions
(ACT_<key>_andar, _gesto, _sentar, _cena: the walk, the signature gesture, the seat pose, the whole signature scene). Every asset carries its own preview picture."""
import sys, os, math, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import castshow as cs, cast, faces, figure_rig as rig, starclip

key, out = sys.argv[1:3]; tmp = tempfile.mkdtemp(); s = starclip.Shot(key, os.path.join(tmp, 'faces')); a, sc = s.a, s.sc; L = cast.CAST[key]; cs.setup(256, 1, 12); sc.render.use_persistent_data = True; P = []
SHOW = [o.name for o in bpy.data.objects if o is a or o.parent is a]; [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.type == 'MESH' and (o.name in s.sc.collection.all_objects) and any(c.name == 'fx' for c in o.users_collection)]; [setattr(o, 'hide_render', True) for w in s.who[1:] for o in w.children]


def shoot(name, body):
    """Preview: the whole body or the head."""
    H = a.matrix_world @ rig.frame(a, 'Head'); b = rig.prepare(a); t = H.translation.copy(); d = b.top + b.HH if body else b.HH * 2.0; c = a.location.copy(); c.z += (b.top + b.HH) * .5
    if not body: c = H @ __import__('mathutils').Vector((0, 0, (b.chin + b.crown) / 2))
    q = math.radians(-18) + a.rotation_euler.z; r = d * 2.6; sc.camera = cs.cam((c.x + math.sin(q) * r, c.y - math.cos(q) * r, c.z + d * .12), tuple(c), 50); sc.render.filepath = os.path.join(tmp, name + '.png'); bpy.ops.render.render(write_still=True); return sc.render.filepath


def asset(q, text, tag, pic):
    q.asset_mark(); q.asset_data.description = text; q.asset_data.tags.new('estrela'); q.asset_data.tags.new(tag); q.asset_data.tags.new(key); q.use_fake_user = True
    with bpy.context.temp_override(id=q): bpy.ops.ed.lib_id_load_custom_preview(filepath=pic)
    P.append(q.name)


def act(name, text, f): ac = a.animation_data.action; ac.name = f'ACT_{key}_{name}'; sc.frame_set(f); asset(ac, text, 'acao', shoot(name, True)); return ac


face0 = bpy.data.materials[a['face_node']]; fn = face0.node_tree.nodes['FACE']; keep = fn.image
act('cena', 'cena de assinatura completa', int(s.n * .55)); s.sc.frame_set(0)
rig.perform(a, s.clips, 1, 64, base=L.get('clip', 'Walk_Loop')); act('andar', f"andar proprio ({L.get('clip', 'Walk_Loop')})", 9)
rig.perform(a, s.clips, 1, 110, base='Idle_Loop', tic=L['tic']); gesture = act('gesto', f"gesto de assinatura ({L['tic']})", 52)
before = set(o.name for o in bpy.data.objects); rig.sit_still(a, s.clips, (0, 0), 0, .45, .45); a.animation_data_create(); a.animation_data.action = bpy.data.actions.new('sit')
for p in a.pose.bones: [p.keyframe_insert(c, frame=1) for c in ('rotation_quaternion', 'location', 'scale')]
[a.keyframe_insert(c, frame=1) for c in ('location', 'rotation_euler')]; act('sentar', 'pose sentada, assento a 45 cm', 1); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.name not in before]
a.animation_data.action = None; rig.pose_still(a, s.clips, 'Idle_Loop', 8)
if a.animation_data: a.animation_data.action = None
for e in ('neutral',) + faces.CORE:                                                # twelve faces: a copy of the face material with its own packed picture
    rig.face(a, e); m = face0.copy(); m.name = f'FACE_{key}_{e}'; asset(m, f'expressao {e}: soltar na frente da cabeca', 'expressao', shoot('face_' + e, False))
rig.face(a, 'neutral'); col = bpy.data.collections.new(f'STAR_{key}'); sc.collection.children.link(col)
for o in [bpy.data.objects[n] for n in SHOW if n in bpy.data.objects]:
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)
for o in [o for o in bpy.data.objects if o.name not in col.objects]: bpy.data.objects.remove(o, do_unlink=True)
asset(col, f"{key}: {cast.height(key):.2f} m, gesto {L['tic']}, andar {L.get('clip', 'Walk_Loop')}", 'personagem', os.path.join(tmp, 'gesto.png'))
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('STAR', key, len(P), 'assets', round(os.path.getsize(out) / 1e6, 1), 'MB', flush=True)
