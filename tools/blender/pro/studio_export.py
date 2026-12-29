"""The approved cast as light meshes for Brickville Studio 3D (brickville_studio_3d): one .bin + .json (rigid parts, one per bone) and one face atlas per character.
    QUAT=... python3 studio_export.py [key ...]"""
import json, math, os, re, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
from PIL import Image
import cast, faces, figure_rig as rig

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'brickville_studio_3d', 'frontend', 'public', 'elenco'))
KEYS = ('bix', 'brutus', 'diretor', 'oops', 'confeiteiro', 'pipoqueiro', 'seguranca', 'policial', 'tony', 'vo', 'cris', 'sombrio', 'ney', 'glorp', 'max', 'ferro', 'aranha', 'bruxo', 'verde', 'kaka')          # the crew, the actors on the set, the ones on the test table
BONES = [('pelvis', None), ('spine_02', 'pelvis'), ('Head', 'spine_02')] + [(f'{b}_{s}', p if p == 'spine_02' or p == 'pelvis' else f'{p}_{s}') for s in 'lr' for b, p in (('upperarm', 'spine_02'), ('lowerarm', 'upperarm'), ('hand', 'lowerarm'), ('thigh', 'pelvis'), ('calf', 'thigh'), ('foot', 'calf'))]
EMO = ('neutral', 'happy', 'angry', 'shocked', 'suspicious', 'tired', 'smug', 'panic'); COL = (('rest', 0.0), ('A', 0.0), ('E', 0.0), ('rest', 1.0)); PX = 192
NAMES = [b for b, _ in BONES]


def home(o, a):
    """The bone of BONES that carries this mesh."""
    n = o.parent_bone
    if not n: side = 'l' if o.name.split('.')[0].endswith('_l') else 'r'; n = f'hand_{side}' if 'finger' in o.name else 'pelvis'
    b = a.data.bones.get(n)
    while b and b.name not in NAMES: b = b.parent
    return b.name if b else 'pelvis'


def colour(m):
    if m is None: return (200, 200, 200), 0
    p = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None; q = re.match(r'(?:cloth|cast)_([0-9a-f]{6})', m.name); e = p.inputs['Emission Strength'].default_value if p and not p.inputs['Emission Strength'].is_linked else 0
    if q: h = int(q.group(1), 16); return (h >> 16, h >> 8 & 255, h & 255), e > .5
    c = p.inputs['Base Color'].default_value if p else (.6, .6, .6, 1); s = lambda v: int(round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055))); return tuple(max(0, min(255, s(v))) for v in c[:3]), e > .5


def export(key):
    a = cast.build(key); rig.up(); hang(a); dg = bpy.context.evaluated_depsgraph_get(); P = {}; HANG = {n: a.matrix_world @ a.pose.bones[n].matrix for n in NAMES}; piv = {n: HANG[n].translation.copy() for n in NAMES}; face = None
    for o in a.children_recursive:
        if o.type != 'MESH' or o.hide_render: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); M = e.matrix_world.copy(); R = M.to_3x3().inverted().transposed(); b = home(o, a); uv = me.uv_layers.active; mats = [colour(s.material) + (s.material.name if s.material else '',) for s in e.material_slots] or [((200, 200, 200), 0, '')]
        V = [M @ v.co - piv[b] for v in me.vertices]; N = [(R @ Vector(c.vector)).normalized() for c in me.corner_normals]
        for t in me.loop_triangles:
            c, em, nm = mats[min(t.material_index, len(mats) - 1)]; g = P.setdefault((b, bool(em)), ({}, [], []))
            for v, l in zip(t.vertices, t.loops):
                k = (*(round(x * 4000) for x in V[v]), *(round(x * 100) for x in N[l]), *c)
                if k not in g[0]: g[0][k] = len(g[1]); g[1].append((V[v], N[l], c))
                g[2].append(g[0][k])
            if nm.endswith('_face') and uv: face = face or ([], []); [(face[0].append(V[v] + N[l] * .003), face[1].append(tuple(uv.data[l].uv))) for v, l in zip(t.vertices, t.loops)]
        e.to_mesh_clear()
    y = lambda v: (v[0], v[2], -v[1]); S = 1 / 8000; buf = bytearray(); parts = []                                   # metres -> 16 bits
    for (b, em), (_, L, I) in P.items():
        vo = np.array([y(v) for v, _, _ in L]); no = np.array([y(n) for _, n, _ in L]); co = np.array([c for *_, c in L], np.uint8); d = dict(bone=b, glow=em, n=len(L), i=len(I), at=len(buf)); buf += np.clip(vo / S, -32767, 32767).round().astype('<i2').tobytes(); buf += b'\0' * (-len(buf) % 4); buf += (no * 127).round().astype('i1').tobytes(); buf += b'\0' * (-len(buf) % 4); buf += co.tobytes(); buf += b'\0' * (-len(buf) % 4); buf += np.array(I, '<u4' if len(L) > 65535 else '<u2').tobytes(); buf += b'\0' * (-len(buf) % 4); parts.append(d)
    L_, TH, TW, TD, HH = cast.CAST[key]['dims'][:5]
    json.dump(dict(key=key, name=cast.CAST[key].get('title', key), scale=S, dims=[round(x, 3) for x in cast.CAST[key]['dims']], height=round(L_ + TH + HH, 3), bones=[dict(name=n, parent=p, pivot=[round(q, 4) for q in y(piv[n])], hang=[round(q, 5) for q in HANG[n].to_quaternion()]) for n, p in BONES], parts=parts, face=dict(pos=[round(q, 4) for v in face[0] for q in y(v)], uv=[round(q, 4) for u in face[1] for q in u]) if face else None, emo=EMO, cols=len(COL)), open(f'{OUT}/{key}.json', 'w'), separators=(',', ':'))
    open(f'{OUT}/{key}.bin', 'wb').write(buf); im = Image.new('RGBA', (PX * len(COL), PX * len(EMO)))
    for r, emo in enumerate(EMO):
        for c, (vis, bl) in enumerate(COL): im.paste(faces.draw(key, emo, vis, blink=bl).resize((PX, PX), Image.LANCZOS), (PX * c, PX * r))
    im.save(f'{OUT}/{key}.webp', quality=90, method=6); print('EXPORT', key, len(parts), 'parts', sum(p['i'] for p in parts) // 3, 'tris', len(buf) // 1024, 'kB')


def hang(a):
    """Arms along the body, legs straight."""
    b = rig.prepare(a)
    for sd, sg in (('l', 1), ('r', -1)): T = a.matrix_world @ rig.frame(a, 'spine_02') @ Vector((sg * (b.TW / 2 + b.AW * .62), b.f * .15, b.top - b.AL * .93)); rig.ik(a, sd, T, (sg, .6, 0), (0, -1, 0)); rig.up()


if __name__ == '__main__':
    for k in sys.argv[1:] or KEYS: export(k)
