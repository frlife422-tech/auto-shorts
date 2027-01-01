"""The approved buildings, cars and street furniture of Brickville as light meshes for Brickville Studio 3D.
Same code that builds the city of the episodes, with sharp boxes (4x fewer faces). One .bin + .json per thing, flat shaded: position + colour, grouped by finish.
    QUAT=... python3 studio_city.py"""
import json, math, os, re, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
from PIL import Image
from city import kit
_box = kit.Batch.box
kit.Batch.box = lambda s, c, d, m, ch=None, R=None, rz=0.0: _box(s, c, d, m, 0, R, rz)
from city import buildings as B, civic as CV, furniture as F, landmarks as LM, nature as NA, places as PL, rooms, streets as ST, town as T, vehicles as V

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'brickville_studio_3d', 'frontend', 'public', 'cidade'))
# name: (region x0, x1, y0, y1 in the city), origin (middle of the front, pavement line), turn
PLACES = dict(tony=((-13, 3, 7.9, 25), (-5, 10), 0), apartamento=((-54, -40, 7.9, 24.6), (-47, 10), 0), academia=((-42, -30, 7.9, 29), (-36, 10), 0), hospital=((-99, -79, 6.9, 24), (-89, 10), 0), padaria=((1.4, 11.6, 7.9, 24), (6.5, 10), 0), banco=((38, 54, 7.9, 24), (46, 10), 0),
              cinema=((-100, -71, -41, -7), (-85.5, -10), 180), shopping=((71, 116, -49, -7), (93.5, -10), 180), escola=((-68, -46, -82, -62), (-57, -65), 180), estadio=((-138, -89, 25, 103), (-113.5, 101), 180),
              predio1=((16, 31, -76, -60), (23.5, -62), 180), predio2=((-72, -57, -24, -8), (-64.5, -10), 180), predio3=((33, 49, -48, -34), None, 0))
JUNK = re.compile(r'(SRC_|stadium_fans|weed|grass|binblue|bush|rack|bike|news|door_shell|door_trim|window_|wheel|meter|sign_\d\d$|signpost|signplate|pic_st|pic_fly|dumpster|lamp_|treepit|bollard|busstop|stadium_(blades|net|press|floors|ceil|frame|cubby|jersey|emblem|physio|icebath|table|tactics|pens|kit|ballbag|bagball|clock|shower|stall|sinks|towels|wet|stage|plants|camera|kiosk|popper|till|grill|tickets|roller|ball|fourth|stool|cup|bottle|mop|fan_|snack))')
BRICK = re.compile(r'(c_brick|cin_brick)'); GLASS = re.compile(r'(glass$|^glass|i_glassc|v_glass|mirror)'); METAL = re.compile(r'(galv|chrome|steel|alloy|brass|c_metal|star_g)')
srgb = lambda v: int(round(255 * max(0, min(1, 12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055))))


def finish(m, o):
    """(group, colour) of one material: wall, brick, glass, metal, window (lit at night), neon (sign, lamp)."""
    if m is None: return 'solido', (200, 200, 200)
    obj = m.node_tree and any(n.type == 'OBJECT_INFO' for n in m.node_tree.nodes); c = tuple(srgb(x) for x in (o.color if obj else m.diffuse_color)[:3]); n = m.name
    if 'NIGHT' in (m.node_tree.nodes if m.node_tree else ()): return ('janela' if n.startswith('room_') else 'neon'), c
    return ('vidro' if GLASS.search(n) else 'tijolo' if BRICK.search(n) else 'metal' if METAL.search(n) else 'solido'), c


def parts(me):
    """Component of every polygon (one box, one lathe...)."""
    p = list(range(len(me.vertices)))
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for q in me.polygons:
        r = f(q.vertices[0])
        for v in q.vertices[1:]: p[f(v)] = r
    return [f(q.vertices[0]) for q in me.polygons]


def gather(objs, W, small=.10):
    """Meshes -> {finish: (points, colours, indexes)}, pictures apart. W: world -> local."""
    G, pics = {}, []; dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type == 'FONT': o.data.bevel_depth = 0; o.data.resolution_u = 3
        for md in o.modifiers:
            if md.type in ('BEVEL', 'SUBSURF'): md.show_viewport = False
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); M = W @ o.matrix_world; V3 = [M @ v.co for v in me.vertices]; mats = [s.material for s in e.material_slots] or [None]
        im = [next((n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.name.endswith('.png')), None) if m and m.node_tree else None for m in mats]; fin = [finish(m, o) for m in mats]; uv = me.uv_layers.active
        cp = parts(me); box = {}
        for q, c in zip(me.polygons, cp):
            b = box.setdefault(c, [Vector((1e9,) * 3), Vector((-1e9,) * 3)])
            for v in q.vertices: b[0] = Vector(map(min, b[0], V3[v])); b[1] = Vector(map(max, b[1], V3[v]))
        big = {c: max(b[1] - b[0]) for c, b in box.items()}
        for t in me.loop_triangles:
            k = min(t.material_index, len(mats) - 1)
            if im[k] and uv and len(me.polygons) < 8:
                pics.append((im[k], [V3[v] for v in t.vertices], [tuple(uv.data[l].uv) for l in t.loops], fin[k][0] == 'neon')); continue
            g, c = fin[k]
            if g in ('solido', 'metal', 'tijolo') and big[cp[t.polygon_index]] < small and o.type != 'FONT': continue
            D, P, C, I = G.setdefault(g, ({}, [], [], []))
            for v in t.vertices:
                p = V3[v]; key = (round(p.x * 500), round(p.y * 500), round(p.z * 500), c)
                if key not in D: D[key] = len(P); P.append((p.x, p.z, -p.y)); C.append(c)
                I.append(D[key])
        e.to_mesh_clear()
    return G, pics


def write(name, G, pics, extra=None):
    allp = np.concatenate([np.array(P) for _, P, _, _ in G.values()]); S = float(np.abs(allp).max()) / 32700; buf = bytearray(); L = []; pad = lambda: buf.extend(b'\0' * (-len(buf) % 4))
    for g, (_, P, C, I) in G.items():
        d = dict(acabamento=g, n=len(P), i=len(I), at=len(buf)); buf += np.round(np.array(P) / S).astype('<i2').tobytes(); pad(); buf += np.array(C, np.uint8).tobytes(); pad(); buf += np.array(I, '<u4' if len(P) > 65535 else '<u2').tobytes(); pad(); L.append(d)
    Q = {}
    for im, p, uv, lit in pics:
        q = Q.setdefault(im.name, dict(img=im.name.replace('.png', '.webp'), luz=lit, pos=[], uv=[])); q['pos'] += [round(x, 3) for v in p for x in (v.x, v.z, -v.y)]; q['uv'] += [round(x, 4) for u in uv for x in u]
        f = f'{OUT}/{q["img"]}'
        if not os.path.exists(f): a = Image.open(bpy.path.abspath(im.filepath)).convert('RGB'); a.thumbnail((420, 420), Image.LANCZOS); a.save(f, quality=84, method=6)
    lo, hi = allp.min(0), allp.max(0); json.dump(dict(nome=name, escala=S, partes=L, fotos=list(Q.values()), caixa=[[round(float(x), 2) for x in lo], [round(float(x), 2) for x in hi]], **(extra or {})), open(f'{OUT}/{name}.json', 'w'), separators=(',', ':')); open(f'{OUT}/{name}.bin', 'wb').write(buf)
    print('EXPORT', name, sum(d['i'] for d in L) // 3, 'tris', len(buf) // 1024, 'kB', [round(float(x), 1) for x in lo], [round(float(x), 1) for x in hi], {d['acabamento']: d['i'] // 3 for d in L}, flush=True)


def frame(org, rz): return (Matrix.Translation(Vector((*org, 0))) @ Matrix.Rotation(math.radians(rz), 4, 'Z')).inverted()


def limits(o): b = [o.matrix_world @ Vector(c) for c in o.bound_box]; return [f(v[i] for v in b) for i in (0, 1) for f in (min, max)]


def places():
    bpy.context.view_layer.update(); A = [(o, limits(o)) for o in bpy.context.scene.objects if o.type in ('MESH', 'FONT', 'CURVE') and not o.hide_render and not JUNK.search(o.name)]
    for n, ((x0, x1, y0, y1), org, rz) in PLACES.items():
        if os.environ.get('SO') and n not in os.environ['SO']: continue
        if org is None: org, rz = (34.8, -41.2), -90
        L = [o for o, (a, c, d, e) in A if a >= x0 - .3 and c <= x1 + .3 and d >= y0 - .3 and e <= y1 + .3 and (o.type != 'FONT' or len(o.data.body.strip()))]; W = frame(org, rz); small = dict(estadio=.5, shopping=.3, padaria=.17, escola=.16).get(n, .22 if n.startswith('predio') else .13)
        if n == 'estadio' and os.environ.get('CONTA'): [print('   ', o.name, len(o.data.polygons)) for o in sorted(L, key=lambda o: -len(o.data.polygons) if o.type == 'MESH' else 0)[:25]]
        write(n, *gather(L, W, small))


def cars():
    for n, kd, col, kw in (('taxi', 'sedan', 0xffc21a, dict(taxi=True)), ('hatch', 'hatch', 0xe63946, {}), ('suv', 'suv', 0x2a9d8f, {}), ('pickup', 'pickup', 0x3a86c8, {}), ('onibus', 'bus', 0xe4572e, {}), ('van', 'van', 0xf4f1ea, {})):
        r = V.car(kd, col, (0, 0, 0), 0, seed=70, lights=False, **kw); bpy.context.view_layer.update(); K = [o for o in r.children_recursive if o.type in ('MESH', 'FONT') and not o.hide_render]; W = Matrix.Rotation(math.radians(-90), 4, 'Z')                                    # +x ahead -> towards the camera (+z)
        R = [o for o in K if o.name.startswith('wheel')]; C = [W @ o.matrix_world.translation for o in R]; G, pics = gather([o for o in K if o not in R], W, .06); w, _ = gather(R[:1], Matrix.Translation(-C[0]) @ W, .02)
        write(n, G, [], dict(rodas=[[round(c.x, 3), round(c.z, 3), round(-c.y, 3)] for c in C], raio=round(float(C[0].z), 3))); write(n + '_roda', w, [])


def street():
    at = (0, 0, 0)
    def one(n, f):
        k = set(bpy.data.objects); f(); bpy.context.view_layer.update(); L = [o for o in bpy.data.objects if o not in k and o.type in ('MESH', 'FONT') and not o.name.startswith('SRC')]; write(n, *gather(L, Matrix(), .05)); [setattr(o, 'hide_render', True) for o in L]
    one('poste', lambda: F.lamp_avenue(at, 0)); one('semaforo', lambda: F.traffic(at, 0)); one('banco_rua', lambda: F.bench(at, 0)); one('ponto', lambda: F.busstop(at, 0)); one('floreira', lambda: F.planter(at, 0, 'yellow')); one('carrinho', lambda: F.foodcart(at, 0)); one('coreto', lambda: F.gazebo(at)); one('fonte', lambda: F.fountain(at)); one('mesa', lambda: F.cafe(at, 0))
    one('balancos', lambda: PL.swings(0, 0)); one('lixeira', lambda: F.bin_(at, 0)); one('correio', lambda: F.mailbox(at, 0))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
    for m in (F.SRC, V.SRC, NA.SRC, kit.COL): m.clear()
    which = sys.argv[1:] or ['places', 'cars', 'street']
    if 'places' in which:
        for f in (T.ground, T.shops, CV.build, PL.build, lambda: rooms.raise_('stadium')): f()
        places()
    else: T.ground()
    if 'street' in which: street()
    if 'cars' in which: cars()
