"""Vehicles: chunky, rounded, with see-through cabins and seats. Each one is an empty (heading +x) with separate parts:
4 wheels that spin about their own axle, front wheels that steer, wipers on pivots, lamps on the NIGHT switch.

    v = car('sedan', 0xe63946, (x, y, 0), rz); drive(v, frame, distance, steer); wipers(v, frame, phase)"""
import math, random
import bmesh
from mathutils import Vector
from .kit import *


def paint(c): return plain('paint_%06x' % c, c, 0.35, coat=0.55, vary=0.02)


KINDS = {   # length, width, belt height, roof height, wheel radius, axle x (rear, front), cabin x (rear bottom, rear top, front top, front bottom), hood height, tail height,
    # seat = cushion top above the road, rows = x of the seats, door = x (rear, front) of the front door. Cabins are as tall as the people are when they sit (city/scale.py)
    'sedan': dict(L=4.5, W=2.30, belt=1.10, roof=1.97, r=0.35, ax=(-1.38, 1.4), cab=(-1.6, -1.1, 0.42, 1.0), hood=0.98, tail=1.02, seat=0.46, rows=(-0.03, -0.97), door=(-0.27, 0.92), y=0.47),
    'hatch': dict(L=3.8, W=2.22, belt=1.10, roof=1.94, r=0.34, ax=(-1.2, 1.22), cab=(-1.76, -1.52, 0.36, 0.95), hood=1.0, tail=1.1, seat=0.46, rows=(-0.09, -1.02), door=(-0.36, 0.76), y=0.46),
    'suv': dict(L=4.6, W=2.40, belt=1.24, roof=2.2, r=0.41, ax=(-1.42, 1.42), cab=(-2.12, -1.94, 0.42, 0.98), hood=1.16, tail=1.24, seat=0.56, rows=(-0.03, -1.05), door=(-0.27, 0.9), y=0.50),
    'pickup': dict(L=5.2, W=2.62, belt=1.36, roof=2.48, r=0.42, ax=(-1.65, 1.62), cab=(-0.86, -0.74, 0.62, 1.22), hood=1.24, tail=1.1, seat=0.56, rows=(-0.04,), door=(-0.52, 1.1), y=0.50),
    'van': dict(L=4.9, W=2.40, belt=1.32, roof=2.66, r=0.37, ax=(-1.5, 1.96), cab=(-2.4, -2.36, 1.2, 1.8), hood=1.2, tail=1.32, seat=0.74, rows=(0.50,), door=(0.06, 1.18), y=0.50),
    'bus': dict(L=10.4, W=2.5, belt=1.45, roof=3.45, r=0.48, ax=(-3.1, 3.2), cab=(-5.12, -5.08, 4.95, 5.12), hood=1.45, tail=1.45, seat=1.26, rows=(), door=(), y=0.72),
}


def _box(x0, x1, y0, y1, z0, z1):
    V = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; me = bpy.data.meshes.new('cut'); me.from_pydata(V, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = bpy.data.objects.new('cut', me); bpy.context.scene.collection.objects.link(o); return o


def _carve(me, ops):
    """Mesh after boolean cuts [('DIFFERENCE' | 'INTERSECT', box)], baked."""
    o = bpy.data.objects.new('carve', me); bpy.context.scene.collection.objects.link(o); C = []
    for op, b in ops: c = _box(*b); C.append(c); md = o.modifiers.new('b', 'BOOLEAN'); md.operation = op; md.object = c; md.solver = 'EXACT'
    bpy.context.view_layer.update(); r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for q in [o] + C: bpy.data.objects.remove(q, do_unlink=True)
    r.materials.clear(); [setattr(p, 'material_index', 0) for p in r.polygons]; r.shade_smooth(); return r


def _part(name, me, mat, bev, parent):
    """A shared body mesh with its own paint (material on the object, not on the mesh)."""
    if not me.materials: me.materials.append(None)
    o = bpy.data.objects.new(name, me); put(o, 'vehicles'); o.parent = parent; o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat
    md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 4; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(28); md.harden_normals = True; return o


BODY = {}


def _body(kind, prof, K, gz):
    """(shell, front door) meshes of a kind: hollow cabin, foot well between the wheel arches, door holes on both sides."""
    if kind in BODY and all(m.name in bpy.data.meshes for m in BODY[kind][2]): return BODY[kind]
    W, hw, belt, cl, ra = K['W'], K['W'] / 2, K['belt'], K['cab'], K['r'] + 0.07; o = _solid('v_raw', prof, W, [], 0, None); me = o.data; bpy.data.objects.remove(o); wall = 0.12; x0 = cl[0] + (0.12 if kind != 'van' else 0.1); x1 = cl[3] - 0.05; f0, f1 = K['ax'][0] + ra + 0.05, K['ax'][1] - ra - 0.05; shelf = K['r'] + ra + 0.05
    if kind == 'van': x0 = 0.02                                                 # the load space behind the seats is closed
    if kind == 'pickup': x0 = cl[0] + 0.1
    cab = [(x0, x1, -hw + wall, hw - wall, max(shelf, gz + 0.12) if kind != 'bus' else 0.72, belt + 0.4)]
    if kind != 'bus': cab.append((max(x0 + 0.004, f0), min(x1 - 0.004, f1), -hw + wall + 0.003, hw - wall - 0.003, gz + 0.09, belt + 0.38))
    shell = _carve(me, [('DIFFERENCE', c) for c in cab]); doors = []
    if K['door']:
        a, c = K['door']; raw = shell; box = lambda s, g: (a + g, c - g, *sorted((s * (hw - wall - 0.02), s * (hw + 0.1))), gz + 0.13 + g, belt + 0.2); cut = _carve(raw, [('DIFFERENCE', box(s, 0.0)) for s in (-1, 1)])
        doors = [_carve(raw, [('INTERSECT', box(s, 0.007))]) for s in (-1, 1)]; shell = cut
    BODY[kind] = (shell, doors, [shell] + doors); return BODY[kind]


def _solid(name, prof, W, mats, bev, parent, arch=None):
    """Side profile extruded across the width, wheel arches cut in, all edges rounded."""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, -W / 2, z)) for x, z in prof]); r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in r['geom']:
        if isinstance(v, bmesh.types.BMVert): v.co.y += W
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth()
    o = bpy.data.objects.new(name, me); put(o, 'vehicles'); [me.materials.append(m) for m in mats]; o.parent = parent
    md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 4; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(28); md.harden_normals = True
    return o


def wheel_src(r, w=0.24, style=0):
    k = f'wheel_{r:.2f}_{style}'
    if k in SRC: return SRC[k]
    b = Batch(k); ty = plain('v_tyre', 0x17181a, 0.85, bump=0.4, bscale=40); al = plain('v_alloy', 0xc9ced4, 0.25, metal=0.9); dk = plain('v_dark', 0x101114, 0.5); R = rotx(-math.pi / 2)
    b.lathe((0, 0, 0), [(r * 0.62, -w / 2), (r * 0.94, -w / 2), (r, -w * 0.33), (r, w * 0.33), (r * 0.94, w / 2), (r * 0.62, w / 2)], ty, 32, caps=False, R=R)
    for i in range(28): a = 2 * math.pi * i / 28; b.box((math.cos(a) * r, 0, math.sin(a) * r), (0.012, w * 0.6, 0.022), dk, 0, R=roty(-a))
    b.lathe((0, 0, 0), [(r * 0.66, -w * 0.44), (r * 0.66, w * 0.44)], dk, 24, R=R)
    for s in (-1, 1):
        b.lathe((0, s * w * 0.45, 0), [(r * 0.66, -0.012), (r * 0.6, 0.014), (r * 0.56, -0.01)] if s > 0 else [(r * 0.56, 0.01), (r * 0.6, -0.014), (r * 0.66, 0.012)], al, 28, caps=False, R=R)
        b.cyl((0, s * w * 0.46, 0), r * 0.17, 0.03, al, 16, 'y'); n = (5, 8, 6)[style % 3]
        for i in range(n): a = 2 * math.pi * i / n; b.box((math.cos(a) * r * 0.36, s * w * 0.455, math.sin(a) * r * 0.36), (r * 0.5, 0.02, r * (0.13, 0.07, 0.2)[style % 3]), al, 0.006, R=roty(-a))
    SRC[k] = b.done(link=False); return SRC[k]


SRC = {}


def _ys(K, who):
    """Side offset of the driver's place: built for `who` (key of the cast) it moves in far enough for the arm to clear the door."""
    if not who or not K['rows']: return K['y']
    import cast; d = cast.CAST[who]['dims']; return max(0.0, min(K['y'], K['W'] / 2 - 0.22 - d[2] / 2 - d[6] * 1.22))


def _xs(K, who):
    """Front seat pushed back on its rails for deep bodies (belly, broad chest)."""
    if not who or not K['rows']: return K['rows']
    import cast; q = cast.CAST[who]; s = max(0.0, min(0.18, q['dims'][3] + (0.12 if q.get('belly') else 0.0) - 0.52)); s -= max(0.0, min(0.16, (0.56 - q['dims'][5]) * 1.2)); return (K['rows'][0] - s, *K['rows'][1:])


def car(kind, color, loc, rz=0.0, seed=0, taxi=False, lights=True, label=None, driver=False, who=None):
    K = dict(KINDS[kind]); K['y'] = _ys(K, who); K['rows'] = _xs(K, who); rnd = random.Random(seed); L, W, belt, roof, r = K['L'], K['W'], K['belt'], K['roof'], K['r']; x0, x1 = -L / 2, L / 2; gz = 0.22 if kind != 'bus' else 0.3
    root = bpy.data.objects.new(f'{kind}_{seed}', None); root['ys'] = float(K['y']); root['xs'] = float((K['rows'] or (0,))[0]); put(root, 'vehicles'); root.empty_display_size = 0.3; pm = paint(color); dk = plain('v_trim', 0x1b1d20, 0.55, bump=0.1); ch = plain('v_chrome', 0xd7dbe0, 0.12, metal=1.0); gl = pane('v_glass', (0.86, 0.93, 0.96), 0.10)
    # lower body with wheel arches
    ra = r + 0.07; a0 = math.asin((gz - r) / ra); pf = [(x0 + 0.02, gz + 0.12)]
    for ax in K['ax']: pf += [(ax - ra * math.cos(a), r + ra * math.sin(a)) for a in [a0 + (math.pi - 2 * a0) * i / 12 for i in range(13)]]
    cl = K['cab']; hx = cl[3]; pf += [(x1 - 0.02, gz + 0.14), (x1, belt * 0.72), (x1 - 0.12, K['hood'] - 0.05), (x1 - 0.4, K['hood'])]
    if kind not in ('bus',): pf += [(hx + 0.02, belt + 0.01)]
    if kind == 'bus': pf[-2:] = [(x1, belt)]
    pf += [(cl[0], belt)] if kind in ('hatch', 'suv', 'van', 'bus') else [(cl[0], belt), (x0 + 0.1, K['tail'])]
    pf += [(x0, belt * 0.7)] if kind != 'bus' else []
    q = []
    for p in pf:
        if not q or math.hypot(p[0] - q[-1][0], p[1] - q[-1][1]) > 0.012: q.append(p)
    bm_ = _body(kind, q, K, gz); body = _part('v_body', bm_[0], pm, 0.05 if kind != 'bus' else 0.08, root)
    b = Batch('v_parts'); hw = W / 2; tw = hw - (0.2 if kind not in ('van', 'bus') else 0.08)     # tw: half width at the roof
    [b.cyl((ax, 0, r), 0.05, W - 0.3, dk, 8, 'y') for ax in K['ax']]
    # cabin: floor of glass, pillars, roof
    A = [(cl[0], belt), (cl[1], roof), (cl[2], roof), (cl[3], belt)]
    P = lambda i, s, ins=0.0: (A[i][0], s * ((hw - 0.07 if A[i][1] == belt else tw) - ins), A[i][1])
    b.box(((cl[1] + cl[2]) / 2, 0, roof), (cl[2] - cl[1] + 0.16, 2 * tw + 0.1, 0.09), pm, 0.04)
    for s in (-1, 1):
        for i, j in ((0, 1), (3, 2)): _pillar(b, P(i, s), P(j, s), 0.09, pm)
        tb = (K['door'][0] - cl[0]) / (cl[3] - cl[0]) if K['door'] else 0; n = {'suv': (tb * 0.42, tb), 'bus': tuple(k / 7 for k in range(1, 7))}.get(kind, (tb,))
        for t in n:
            bx = cl[0] + (cl[3] - cl[0]) * t; tx = cl[1] + (cl[2] - cl[1]) * t; _pillar(b, (bx, s * (hw - 0.07), belt), (tx, s * tw, roof), 0.07, dk if kind != 'van' else pm)
        if kind == 'van':                          # closed cargo side
            bx = cl[0] + (cl[3] - cl[0]) * tb; tx = cl[1] + (cl[2] - cl[1]) * tb; q4 = [(cl[0], s * (hw - 0.05), belt - 0.05), (bx, s * (hw - 0.05), belt - 0.05), (tx, s * (tw + 0.02), roof), (cl[1], s * (tw + 0.02), roof)]; b.quad(q4 if s < 0 else q4[::-1], pm)
        elif kind == 'bus': q4 = [P(0, s), P(3, s), P(2, s), P(1, s)]; b.quad(q4 if s < 0 else q4[::-1], gl)
        else: bx = K['door'][0]; tx = cl[1] + (cl[2] - cl[1]) * tb; q4 = [P(0, s), (bx, s * (hw - 0.07), belt), (tx, s * tw, roof), P(1, s)]; b.quad(q4 if s < 0 else q4[::-1], gl)
        xr = K['door'][0] if K['door'] else cl[3]; xr > cl[0] and b.box(((cl[0] + xr) / 2, s * (hw - 0.05), belt + 0.01), (xr - cl[0], 0.05, 0.04), dk)   # belt line rubber
    b.quad([P(3, -1), P(3, 1), P(2, 1), P(2, -1)], gl)
    b.quad([P(0, 1), P(0, -1), P(1, -1), P(1, 1)], pm if kind == 'van' else gl)
    # interior
    seat = plain('v_seat%d' % (seed % 3), (0x4a3b32, 0x3a4250, 0x7a5238)[seed % 3], 0.8, bump=0.3); pip = plain('v_pipe%d' % (seed % 3), (0xd9a441, 0xc9ced4, 0xf0e2c8)[seed % 3], 0.7); liner = plain('v_liner', 0xd9d3c6, 0.95, bump=0.4, bscale=300); mat_ = plain('v_mat', 0x24262b, 0.95, bump=0.6, bscale=260); st = K['seat']; fl = gz + 0.09; wall = 0.12; iw = W - 2 * wall
    b.box(((cl[1] + cl[2]) / 2, 0, roof - 0.06), (cl[2] - cl[1] - 0.02, 2 * tw - 0.06, 0.03), liner, 0.01)
    if kind == 'bus':
        blue = plain('bus_seat', 0x2468b0, 0.8); b.box((0, 0, 0.735), (L - 0.5, W - 0.26, 0.03), mat_, 0)
        for i in range(8):
            for s in (-1, 1): xs = -4.3 + i * 1.02; b.box((xs, s * 0.72, 1.2), (0.45, 0.85, 0.12), blue); b.box((xs - 0.22, s * 0.72, 1.55), (0.1, 0.85, 0.7), blue); b.bar((xs - 0.22, s * 0.32, 1.92), (xs - 0.22, s * 1.1, 1.92), 0.018, pip, 8); b.box((xs, s * 0.72, 0.95), (0.08, 0.6, 0.4), dk, 0.01)
        for s in (-1, 1): b.bar((-4.6, s * 0.42, roof - 0.42), (3.6, s * 0.42, roof - 0.42), 0.016, ch, 8); [b.bar((x, s * 0.42, roof - 0.42), (x, s * 0.42, roof - 0.06), 0.012, ch, 6) for x in (-4, -1.5, 1, 3.4)]; [b.pipe([(x, s * 0.42, roof - 0.43), (x - 0.05, s * 0.42, roof - 0.6), (x + 0.05, s * 0.42, roof - 0.6), (x, s * 0.42, roof - 0.43)], 0.009, pip, 6) for x in (-3.4, -2.4, -0.4, 0.4, 2.0, 2.9)]
        [b.bar((x, y, 0.75), (x, y, roof - 0.06), 0.018, pip, 8) for x, y in ((3.3, 0.42), (-0.05, -0.42), (-3.0, 0.42))]; b.box((0, 0, roof - 0.1), (8.5, 0.25, 0.05), glow('v_cabin', 0xe9f4ff, 6, 0.2, body=(1, 1, 1)))
        b.box((4.72, 0, 1.2), (0.5, W - 0.3, 0.75), dk, 0.06); b.box((3.95, 0.62, 1.2), (0.46, 0.5, 0.12), seat, 0.05); b.box((3.68, 0.62, 1.6), (0.12, 0.5, 0.76), seat, 0.05); b.box((3.5, 0.68, 1.35), (0.04, 0.9, 1.2), dk, 0.01); steer_at = (4.36, 0.62, 1.62)
    else:
        b.box(((max(cl[0], K['ax'][0] + ra) + min(cl[3], K['ax'][1] - ra)) / 2, 0, fl + 0.008), (min(cl[3], K['ax'][1] - ra) - max(cl[0], K['ax'][0] + ra) - 0.14, iw - 0.02, 0.016), mat_, 0); ys = K['y']; hb = min(0.86, roof - st - 0.42)
        b0 = b; b = bs = Batch('v_seats')
        for r_, xs in enumerate(K['rows']):
            bench = kind == 'pickup' or r_ > 0; Y = [(0, iw - 0.1)] if bench or ys < .36 else [(s * ys, min(0.62, iw / 2 - 0.12)) for s in (-1, 1)]
            for y, w_ in Y:
                b.box((xs, y, (st + fl) / 2 + 0.02), (0.5, w_, st - fl - 0.05), seat, 0.05); b.box((xs + 0.02, y, st - 0.045), (0.54, w_ + 0.01, 0.09), seat, 0.04); R = roty(-0.16); b.box((xs - 0.31, y, st + hb / 2 - 0.03), (0.15, w_, hb), seat, 0.05, R=R)
                for q in ([-0.28, 0.28] if bench else [0]): b.box((xs - 0.39 - hb * 0.02, y + (q * iw * 0.8 if bench else 0), st + hb + 0.09), (0.1, 0.27, 0.17), seat, 0.04); [b.bar((xs - 0.385, y + (q * iw * 0.8 if bench else 0) + e, st + hb - 0.04), (xs - 0.392, y + (q * iw * 0.8 if bench else 0) + e, st + hb + 0.05), 0.008, ch, 6) for e in (-0.06, 0.06)]
                [b.box((xs + 0.02, y + e * w_ * 0.32, st + 0.0015), (0.46, 0.008, 0.004), pip, 0) for e in (-1, 1)]
        b = b0
        if len(K['rows']) > 1: b.box((K['rows'][1] - 0.52, 0, belt - 0.03), (abs(K['rows'][1] - 0.4 - cl[0]) * 0.9, iw - 0.04, 0.03), dk, 0)          # parcel shelf
        if kind == 'van': b.box((0.035, 0, (fl + roof) / 2), (0.03, iw, roof - fl - 0.16), liner, 0)
        b = bd = Batch('v_dash')
        dx = cl[3] - 0.24; dz = belt - 0.06; b.box((dx + 0.02, 0, dz - 0.13), (0.36, iw - 0.02, 0.26), dk, 0.05); b.box((dx - 0.02, 0, dz + 0.012), (0.42, iw - 0.02, 0.05), mat_, 0.02); b.box((dx - 0.165, 0, dz - 0.13), (0.012, iw - 0.12, 0.05), pip, 0.004)          # dashboard with a trim strip
        b.box((dx - 0.1, ys, dz + 0.06), (0.2, 0.42, 0.14), dk, 0.04); [b.box((dx - 0.185, y, dz - 0.05), (0.02, 0.16, 0.07), ch, 0.004) for y in (-ys - 0.12, -0.14, 0.14)]; [b.box((dx - 0.198, y, dz - 0.05 + 0.02 * k), (0.006, 0.145, 0.006), dk, 0) for y in (-ys - 0.12, -0.14, 0.14) for k in (-1, 0, 1)]; b.box((dx - 0.17, -max(ys, .55), dz - 0.2), (0.008, 0.34, 0.1), mat_, 0.002); b.box((dx - 0.177, -max(ys, .55), dz - 0.165), (0.012, 0.08, 0.016), ch, 0.003)
        my = 0 if ys > .36 else ys - .46; b.box((dx - 0.19, my, dz + 0.04), (0.03, 0.27, 0.18), dk, 0.012); con = K['rows'][0] + 0.22
        if kind != 'pickup' and ys > .36: b.box((K['rows'][0] - 0.06, 0, (fl + st) / 2), (0.46, 0.10, st - fl), dk, 0.03); b.box((K['rows'][0] - 0.12, 0, st + 0.04), (0.3, 0.10, 0.1), seat, 0.03); [b.lathe((con - 0.12 + 0.0 * k, 0, st - 0.002), [(0.042, 0), (0.042, 0.012), (0.034, 0.012), (0.034, -0.004)], ch, 16, caps=False) for k in (0,)]
        gy = 0 if ys > .36 else -ys - .2; b.bar((dx - 0.12, gy, dz - 0.24), (dx - 0.26, gy, dz - 0.16), 0.009, ch, 8); b.ball((dx - 0.27, gy, dz - 0.155), 0.028, dk, 12, 8); [b.box((cl[3] - 0.18 + (0.09 if kind == 'suv' else 0), ys + e, fl + 0.12), (0.02, w_, 0.1), ch, 0.006, R=roty(-0.5)) for e, w_ in ((-0.1, 0.06), (0.04, 0.1))]
        b = b0
        b.box((cl[2] - 0.0, 0, roof - 0.17), (0.03, 0.22, 0.075), dk, 0.02); b.box((cl[2] - 0.017, 0, roof - 0.17), (0.004, 0.2, 0.058), plain('mirror', 0xdfe8ee, 0.04, metal=1.0), 0); [b.box((cl[2] - 0.12, s * ys, roof - 0.088), (0.2, 0.32, 0.018), liner, 0.006) for s in (-1, 1)]
        steer_at = (dx - 0.37 if kind != 'van' else K['rows'][0] + 0.44, ys, dz + 0.02)                 # never further than an arm from the seat (the dashboard of the van lies deep under the windscreen)
        for img, y, z_, w_, h_ in (('dash_cluster', ys, dz + 0.062, 0.34, 0.115), ('dash_map', my, dz + 0.04, 0.235, 0.15)): _screen(root, img, (dx - (0.2015 if img == 'dash_cluster' else 0.2065), y, z_), w_, h_)
    if K['rows'] or kind == 'bus':                                                 # steering wheel on its column: turns with the front wheels
        steer_far = dx - 0.37 if K['rows'] else steer_at[0]; w_ = Batch('v_steer'); w_.torus((0, 0, 0), 0.165 if kind != 'bus' else 0.23, 0.017, dk); w_.cyl((0, 0, -0.012), 0.055, 0.035, dk, 18); [w_.box((0.085 * math.cos(a), 0.085 * math.sin(a), -0.008), (0.17, 0.03, 0.012), dk, 0.004, rz=math.degrees(a)) for a in (0, math.pi, -math.pi / 2)]; w_.cyl((0, 0, 0.007), 0.022, 0.004, ch, 14)
        e = bpy.data.objects.new('steer_base', None); put(e, 'vehicles'); e.parent = root; e.location = steer_at; e.empty_display_size = 0.1; e.rotation_euler = (0, math.radians(-62 if kind != 'bus' else -35), 0); o = w_.done(coll='vehicles'); o.name = 'steering'; o.parent = e; L_ = max(0.30, steer_far - steer_at[0] + 0.30); b.bar(steer_at, (steer_at[0] + L_, steer_at[1], steer_at[2] - 0.15 * min(L_ / 0.30, 1.5)), 0.022, dk, 8)
    # bumpers, grille, plates, lamps
    for s, xe in ((-1, x0), (1, x1)): b.box((xe - s * 0.04, 0, gz + 0.2), (0.2, W + 0.03, 0.22), dk if kind in ('suv', 'pickup', 'van', 'bus') else pm, 0.07); b.box((xe + s * 0.06, 0, gz + 0.13), (0.06, W * 0.86, 0.07), dk, 0.02); b.box((xe + s * 0.075, 0, gz + (0.32 if s > 0 else 0.38)), (0.02, 0.36, 0.14), plain('v_plate', 0xf5f3e7, 0.5), 0.004); _plate(root, xe + s * 0.0858, s, gz + (0.32 if s > 0 else 0.38), seed)
    hl = glow('v_head', 0xfff3d6, 30, 0.6, body=(0.95, 0.97, 1)); tl = glow('v_tail', 0xff1d12, 9, 0.5, body=(0.5, 0.01, 0.01)); am = glow('v_amber', 0xff9a1f, 3, 0.15, body=(0.8, 0.3, 0.02))
    zl = belt * 0.7 if kind != 'bus' else 0.85
    b.box((x1 + 0.005, 0, zl), (0.05, W * 0.44, 0.2), dk, 0.02); [b.box((x1 + 0.03, 0, zl - 0.07 + 0.045 * i), (0.02, W * 0.4, 0.016), ch, 0) for i in range(4)]; b.cyl((x1 + 0.045, 0, zl + 0.02), 0.06, 0.02, ch, 14, 'x')
    for s in (-1, 1):
        ys = s * (hw - 0.27)
        if seed % 2 and kind not in ('van', 'bus'): b.cyl((x1 - 0.0, ys, zl), 0.145, 0.09, ch, 22, 'x'); b.cyl((x1 + 0.04, ys, zl), 0.12, 0.05, hl, 22, 'x')
        else: b.box((x1 - 0.005, ys, zl), (0.1, 0.4, 0.2), ch, 0.04); b.box((x1 + 0.03, ys, zl), (0.06, 0.34, 0.145), hl, 0.03)
        b.box((x1 + 0.0, s * (hw - 0.05), zl - 0.02), (0.1, 0.08, 0.13), am, 0.02)
        zt = (belt if kind != 'pickup' else belt - 0.05) * 0.8; b.box((x0 + 0.01, s * (hw - 0.2), zt), (0.08, 0.34, 0.16) if kind not in ('suv', 'van', 'bus', 'pickup') else (0.08, 0.16, 0.36), tl, 0.03); b.box((x0 + 0.01, s * (hw - 0.2), zt - 0.13 if kind not in ('suv', 'van', 'bus', 'pickup') else zt - 0.23), (0.07, 0.2, 0.05), am, 0.01)
        # doors: seams, handles, mirrors
        ds = {'sedan': (-1.02,), 'suv': (-1.0,)}.get(kind, ())
        for dx in ds: b.box((dx, s * (hw + 0.001), (gz + 0.16 + belt) / 2 + 0.1), (0.014, 0.012, belt - gz - 0.4), dk, 0); b.box((K['door'][0] - 0.24, s * (hw + 0.018), belt - 0.16), (0.2, 0.035, 0.035), ch, 0.01)
        b.box((0, s * (hw + 0.004), gz + 0.10), (K['ax'][1] - K['ax'][0] - 2 * ra - 0.02, 0.03, 0.05), dk, 0.01)
        if kind == 'bus': mx = cl[3] - 0.22; b.box((mx, s * (hw + 0.1), belt + 0.1), (0.12, 0.2, 0.4), dk, 0.04); b.box((mx - 0.062, s * (hw + 0.1), belt + 0.1), (0.01, 0.16, 0.34), plain('mirror', 0xdfe8ee, 0.04, metal=1.0), 0); b.bar((mx, s * (hw - 0.04), belt), (mx, s * (hw + 0.1), belt + 0.05), 0.015, dk, 6)
        else: _door(root, kind, K, s, bm_[1][s > 0], pm, dk, ch, gl, seat, pip, tw, gz, wall, tb)
    if kind != 'bus':                                                            # hood and boot gaps, exhaust, fuel cap, washer jets, number plate lamp
        b.box((x1 - 0.2, 0, belt * 0.72 + 0.16), (0.012, W - 0.3, 0.006), dk, 0) if kind == 'van' else [b.box(((x1 - 0.36 + hx) / 2 + 0.02, s * (hw - 0.17), (K['hood'] + belt) / 2 + 0.004), (x1 - 0.4 - hx, 0.01, 0.006), dk, 0, R=roty(math.atan2(belt - K['hood'], x1 - 0.4 - hx))) for s in (-1, 1)]
        b.cyl((x0 - 0.02, -hw + 0.42, gz + 0.02), 0.035, 0.18, ch, 14, 'x'); b.cyl((x0 - 0.112, -hw + 0.42, gz + 0.02), 0.027, 0.006, plain('v_soot', 0x08080a, 0.9), 14, 'x'); b.cyl((K['ax'][0] - 0.02, hw + 0.002, belt - 0.14), 0.075, 0.01, pm, 22, 'y'); b.cyl((K['ax'][0] - 0.02, hw + 0.001, belt - 0.14), 0.081, 0.008, dk, 22, 'y')
    if kind == 'pickup':
        bx0, bx1 = x0 + 0.12, cl[0] - 0.1; b.box(((bx0 + bx1) / 2, 0, belt - 0.02), (bx1 - bx0, W - 0.26, 0.05), dk, 0); [b.box(((bx0 + bx1) / 2, s * (hw - 0.07), belt + 0.13), (bx1 - bx0 + 0.1, 0.12, 0.34), pm, 0.03) for s in (-1, 1)]; b.box((x0 + 0.1, 0, belt + 0.12), (0.12, W - 0.04, 0.34), pm, 0.03); wd = MATw(); [b.box((bx0 + 0.45 + 0.62 * i, 0.3 * (-1) ** i, belt + 0.24), (0.5, 0.5, 0.45), wd, 0.02) for i in range(2)]
    if kind == 'bus':
        for s in (-1, 1): b.box((0, s * (hw + 0.006), belt - 0.25), (L - 0.5, 0.012, 0.16), plain('bus_stripe', 0xffc21a, 0.4), 0)
        for dx in (3.95, -0.6): b.box((dx, -(hw + 0.01), 1.6), (1.1, 0.03, 2.3), dk, 0.01); [b.quad([(dx + t - 0.24, -(hw + 0.03), 0.65), (dx + t + 0.24, -(hw + 0.03), 0.65), (dx + t + 0.24, -(hw + 0.03), 2.55), (dx + t - 0.24, -(hw + 0.03), 2.55)], gl) for t in (-0.27, 0.27)]
        b.box((x1 + 0.0, 0, roof - 0.22), (0.12, 1.7, 0.3), dk, 0.03)
        t = text('12  PLAZA', (x1 + 0.07, 0, roof - 0.22), 0.22, glow('bus_led', 0xffb000, 8, 4), 90, 0.004, c='vehicles'); t.parent = root
        b.box((-1.5, 0, roof + 0.14), (2.4, 1.6, 0.24), plain('c_white', 0xf4f1ea, 0.6), 0.06)
    if taxi:
        b.box((-0.25, 0, roof + 0.13), (0.24, 0.62, 0.18), glow('v_taxi', 0xffe9a8, 7, 0.6, body=(1, 0.95, 0.8)), 0.04); ck = plain('v_check', 0x111111, 0.4)
        for s in (-1, 1):
            for i in range(24):
                for j in range(2):
                    if (i + j) % 2 == 0: b.box((-1.1 + 0.09 * i, s * (hw + 0.004), belt - 0.3 + 0.075 * j), (0.09, 0.008, 0.075), ck, 0)
            t = text('TAXI', (0, 0, 0), 0.13, ck, 90 * s, 0.003, c='vehicles'); t.location = (-0.25 + s * 0.123, 0, roof + 0.13); t.parent = root
    if label:
        for s in (-1, 1): t = text(label[0], (-0.8, s * (hw - 0.02), 1.75), 0.32, plain('lbl_%06x' % label[1], label[1], 0.5), 0 if s < 0 else 180, 0.004, c='vehicles'); t.parent = root; t.rotation_euler[0] = math.radians(90 - 3.2)
    if seed % 3 == 0 and kind in ('sedan', 'suv', 'hatch'): b.bar((cl[1] + 0.15, 0.3, roof + 0.03), (cl[1] - 0.2, 0.3, roof + 0.55), 0.008, dk, 5)
    if kind == 'suv': [b.bar((cl[1] + 0.2, s * (tw - 0.12), roof + 0.11), (cl[2] - 0.2, s * (tw - 0.12), roof + 0.11), 0.022, ch, 8) for s in (-1, 1)]
    o = b.done(coll='vehicles'); o.parent = root
    if kind != 'bus':
        for q in (bs, bd): o = q.done(coll='vehicles'); o.parent = root
    # wheels + wipers as separate parts
    root['r'] = r; ws = wheel_src(r, 0.24 if kind != 'bus' else 0.3, seed)
    for ax in K['ax']:
        for s in (-1, 1): w = inst(ws, (ax, s * (hw - 0.13), r), 0, 1, 'vehicles'); w.name = 'wheel'; w['front'] = int(ax > 0); w.parent = root; w.rotation_mode = 'ZYX'
    sl = math.atan2(roof - belt, cl[3] - cl[2]); wb = Batch('v_wiper'); ln = 0.52 if kind != 'bus' else 0.9
    wb.bar((0, 0, 0.012), (0, ln * 0.7, 0.02), 0.009, dk, 5); wb.box((0, ln * 0.62, 0.012), (0.016, ln, 0.018), dk, 0)
    for k, y in enumerate((-0.62, 0.05)):
        e = bpy.data.objects.new('wiper_base', None); put(e, 'vehicles'); e.parent = root; e.location = (cl[3] + 0.012, y, belt + 0.035); e.rotation_euler = (0, sl, 0); e.empty_display_size = 0.1
        w = wb.done(coll='vehicles') if k == 0 else inst(w0, (0, 0, 0), 0, 1, 'vehicles'); w0 = w; w.name = 'wiper'; w.parent = e; w['k'] = k; w.rotation_euler[2] = math.radians(3)
    if lights:
        for s in (-1, 1):
            l = lamp('SPOT', 'headlamp', (0, 0, 0), 260, 0xfff0d0, 0.06, 62, c='vehicles'); l.parent = root; l.location = (x1 + 0.12, s * (hw - 0.27), zl); l.rotation_euler = (math.radians(90), 0, math.radians(-90)); l.rotation_euler[0] = math.radians(83)
        l = lamp('POINT', 'taillamp', (0, 0, 0), 5, 0xff2010, 0.1, c='vehicles'); l.parent = root; l.location = (x0 - 0.25, 0, zl)
    root.location = loc; root.rotation_euler[2] = math.radians(rz); return root


def _image(name, glow_=0.0, rough=0.45):
    from .inside import imgmat
    return imgmat(name, glow_, rough)


def _card(root, me_name, mat, loc, w, h, rot, name):
    """Printed or lit rectangle on a vehicle; its picture runs from corner to corner."""
    me = bpy.data.meshes.get(me_name)
    if me is None:
        me = bpy.data.meshes.new(me_name); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(None)
    o = put(bpy.data.objects.new(name, me), 'vehicles'); o.parent = root; o.location = loc; o.rotation_euler = rot; o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat; return o


def _screen(root, img, loc, w, h): return _card(root, f'v_scr_{img}', _image(img, 1.6), loc, w, h, (math.radians(90), 0, math.radians(-90)), 'screen_' + img)          # looks back at the driver


def _plate(root, x, s, z, seed): return _card(root, 'v_platecard', _image('plate_%d' % (seed % 12), 0, 0.4), (x, 0, z), 0.345, 0.128, (math.radians(90), 0, math.radians(90 * s)), 'plate')


def _door(root, kind, K, s, me, pm, dk, ch, gl, seat, pip, tw, gz, wall, tb):
    """Front door on its hinge: painted shell, frame, glass that winds down, lining with arm rest, handle, pocket and mirror. set_door(root, 'l', degrees)."""
    hw, belt, roof, cl = K['W'] / 2, K['belt'], K['roof'], K['cab']; a, c = K['door']; e = bpy.data.objects.new('door_' + 'rl'[s > 0], None); put(e, 'vehicles'); e.empty_display_size = 0.1; e.parent = root; e.location = (c, s * hw, 0); e['side'] = s; off = (-c, -s * hw, 0)
    p = _part('door_shell', me, pm, 0.012, e); p.location = off; b = Batch('v_door'); b.at(off); g = 0.05; yi = s * (hw - wall); xt = cl[1] + (cl[2] - cl[1]) * tb
    A0, A1, B0, B1 = [Vector(q) for q in ((cl[3] - 0.1, s * (hw - 0.07), belt), (cl[2] - 0.02, s * (tw + 0.01), roof - 0.06), (a + g + 0.02, s * (hw - 0.07), belt), (xt + g + 0.03, s * (tw + 0.01), roof - 0.06))]
    for q, r_ in ((A0, A1), (B0, B1), (B1, A1)): _pillar(b, q, r_, 0.035, dk)
    b.box(((a + c) / 2, s * (hw - 0.05), belt + 0.012), (c - a - 0.02, 0.06, 0.04), dk, 0.01); h = belt - gz - 0.24; zc = gz + 0.17 + h / 2; b.box(((a + c) / 2, yi - s * 0.008, zc), (c - a - 0.06, 0.02, h), seat, 0.008); b.box(((a + c) / 2 - 0.05, yi - s * 0.04, belt - 0.27), (0.42, 0.07, 0.05), seat, 0.02); b.box(((a + c) / 2, yi - s * 0.02, belt - 0.10), (c - a - 0.1, 0.012, 0.02), pip, 0.003)
    b.bar((c - 0.28, yi - s * 0.035, belt - 0.17), (c - 0.16, yi - s * 0.035, belt - 0.17), 0.01, ch, 8); b.box(((a + c) / 2 + 0.06, yi - s * 0.03, gz + 0.27), (0.5, 0.045, 0.13), dk, 0.012); b.cyl((c - 0.2, yi - s * 0.02, gz + 0.30), 0.075, 0.012, dk, 22, 'y'); [b.cyl((c - 0.2, yi - s * 0.0275, gz + 0.30), r_, 0.003, ch if k == 0 else dk, 22, 'y') for k, r_ in enumerate((0.05, 0.045))]
    b.box((a + 0.2, s * (hw + 0.018), belt - 0.16), (0.2, 0.035, 0.035), ch, 0.01); b.box((a + 0.2, s * (hw + 0.003), belt - 0.16), (0.16, 0.008, 0.075), dk, 0.003); mx = min(c - 0.12, cl[3] - 0.24)
    big = 1.25 if kind in ('van', 'pickup', 'suv') else 1.0; b.box((mx, s * (hw + 0.11), belt + 0.13), (0.11, 0.19 * big, 0.15 * big), pm, 0.04); b.box((mx - 0.056, s * (hw + 0.11), belt + 0.13), (0.008, 0.15 * big, 0.11 * big), plain('mirror', 0xdfe8ee, 0.04, metal=1.0), 0); b.bar((mx, s * (hw - 0.05), belt + 0.03), (mx, s * (hw + 0.06), belt + 0.08), 0.018, dk, 6)
    o = b.done(coll='vehicles'); o.name = 'door_trim'; o.parent = e; w = Batch('v_win'); w.at(off); q4 = [tuple(v) for v in (B0, A0, A1, B1)]; w.quad(q4 if s < 0 else q4[::-1], gl); o = w.done(coll='vehicles'); o.name = 'window_' + 'rl'[s > 0]; o.parent = e; n = (A1 - A0); o['down'] = [0.0, s * (tw + 0.08 - hw) * -1 / (roof - belt), -1.0]; o['travel'] = float(roof - belt - 0.05); return e


def set_door(root, side, deg):
    """side 'l' | 'r' (as the driver sees it), 0 = shut, 68 = wide open."""
    for e in root.children:
        if e.name.startswith('door_' + side): e.rotation_euler[2] = math.radians(-e['side'] * deg)


def set_window(root, side, t):
    """Side glass of the front door wound down by the share t (it disappears inside the door)."""
    for e in root.children:
        for o in e.children:
            if o.name.startswith('window_' + side): d = o['down']; o.location = [k * o['travel'] * t for k in d]; o.hide_render = t > 0.98


def driver_seat(root, kind, row=0, side=1, who=None):
    """World (back x, y), yaw, seat height, depth and floor for figure_rig.sit_still in this vehicle. who = key of the cast: wide bodies sit further in, so that the arm clears the door."""
    K = KINDS[kind]; x = K['rows'][row] - 0.215; y = side * K['y']
    y = side * root['ys'] if 'ys' in root else y; x = root['xs'] - 0.215 if 'xs' in root and row == 0 else x
   
    a = root.rotation_euler[2]; o = root.location; gz = 0.22; up_ = 0.0
    if who:                                                                        # somebody too short to look over the dashboard sits on telephone books
        import cast; d = cast.CAST[who]['dims']; up_ = max(0.0, K['belt'] + 0.20 - (K['seat'] + d[1] + d[4] * 0.6)); up_ = up_ if up_ > 0.04 else 0.0
        if up_:
            b = Batch('phonebooks'); n = max(1, round(up_ / 0.08)); h = up_ / n; col = [plain('book%d' % i, c, 0.6) for i, c in enumerate((0xf2c21a, 0x3a7bd5, 0xe4572e))]; pg = plain('pages', 0xf3ecdb, 0.9)
            for i in range(n): b.push((x + 0.30, y, K['seat'] + h * i), (4, -5, 3)[i % 3]); b.bz(-0.17, 0.17, -0.19, 0.19, 0.004, h - 0.004, pg, 0.002); [b.bz(-0.175, 0.175, -0.195, 0.195, *z, col[i % 3], 0.002) for z in ((0, 0.005), (h - 0.005, h))]; b.bz(-0.178, -0.172, -0.195, 0.195, 0, h, col[i % 3], 0.002); b.pop()
            q = b.done(coll='vehicles'); q.name = 'v_seats_books'; q.parent = root
    return dict(rest=None, back=(o.x + x * math.cos(a) - y * math.sin(a), o.y + x * math.sin(a) + y * math.cos(a)), rz=math.degrees(a) + 90, seat=o.z + K['seat'] + up_, depth=0.5, floor=o.z + gz + 0.107)


def hold_wheel(arm, root, shape=None, spread=58, hands_='lr', pole=None):
    """Hands of a seated driver on the steering wheel at ten to two. Call after sit_still (left=None, right=None) and again on every frame the wheel turns, with the shapes returned before."""
    import hands
    o = next(c.children[0] for c in root.children if c.name.startswith('steer_base')); M = o.matrix_world; R = M.to_3x3(); r = 0.165 if o.dimensions.x < .4 else 0.23; out = {}
    import figure_rig as rig
    for lean in range(9):                                                          # short arms: the back leaves the seat until the hands arrive
        for sd in hands_:
            q = math.radians(spread * (1 if sd == 'l' else -1)); c, s = math.cos(q), math.sin(q); k = 1 if sd == 'l' else -1; z = Vector((0, 0, 1)); t = Vector((s, -c, 0)) * k; inw = Vector((-c, -s, 0))
            out[sd] = hands.seize(arm, sd, o, M @ Vector((r * c, r * s, 0)), R @ t, R @ (inw * .62 - z * .78), 'post', pole=pole or (.12 * k, .25, -1), shape=(shape or {}).get(sd))
        if shape or max(m for _, m in out.values()) < .0012: break
        rig.turn(arm, 'spine_02', 3); rig.turn(arm, 'Head', -3); rig.up()
    return out


def cabin_check(arm, root, slack=0.004):
    """Parts of an actor that go through the car around them (doors shut or as they stand), as {(actor part, car part): mm across the overlap}. The seat may give way under the body."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); bad = {}

    def tree(o): e = o.evaluated_get(dg); m = e.to_mesh(); M = o.matrix_world; V = [M @ q.co for q in m.vertices]; F = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return V, F, BVHTree.FromPolygons(V, F)
    kids = [o for c in [root] + list(root.children_recursive) for o in [c] if o.type == 'MESH' and not o.hide_render and not o.name.startswith(('wheel', 'steering', 'v_seats'))]; C = [(o.name.split('.')[0], *tree(o)) for o in kids]
    for o in arm.children:
        if o.type != 'MESH' or o.hide_render or o.get('flap') or o.name.split('.')[0].endswith(('_hips', '_seat')): continue
        V, F, t = tree(o)
        for n, W, G, u in C:
            H = t.overlap(u)
            if H: P = np.array([V[i] for a, _ in H for i in F[a]]); Q = np.array([W[i] for _, b in H for i in G[b]]); w = np.minimum(P.max(0), Q.max(0)) - np.maximum(P.min(0), Q.min(0)); d = float(w.min()) * 1000; L = root.matrix_world.inverted() @ Vector((np.maximum(P.min(0), Q.min(0)) + np.minimum(P.max(0), Q.max(0))) / 2); bad[(o.name.split('.')[0].split('_', 1)[-1], n)] = (round(d), *(round(x, 2) for x in L)) if d > slack * 1000 else 0
    return {k: v for k, v in bad.items() if v}


def MATw(): return pbr('c_wood', 'wooden_planks', 0.8, tint=(1.05, 0.85, 0.65), dirt=0.15)


def _pillar(b, p, q, w, m):
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); z = d / L; x = np.array([1.0, 0, 0]) - z * z[0]; x /= np.linalg.norm(x); R = np.stack([x, np.cross(z, x), z], 1); b.box((p + q) / 2, (w, w, L + 0.04), m, 0.025, R=R)


def drive(root, dist, steer=0.0):
    """Pose the wheels for the distance travelled: one turn per circumference, no skating."""
    for w in root.children:
        if w.name.startswith('wheel'): w.rotation_euler = (0, dist / root['r'], math.radians(steer) if w['front'] else 0)
        elif w.name.startswith('steer_base'): w.children[0].rotation_euler[2] = math.radians(steer * 9)


def wipers(root, phase):
    """phase 0..1: one full sweep there and back."""
    a = 3 + 82 * (0.5 - 0.5 * math.cos(2 * math.pi * phase))
    for e in root.children:
        for w in e.children:
            if w.name.startswith('wiper'): w.rotation_euler[2] = math.radians(a)
