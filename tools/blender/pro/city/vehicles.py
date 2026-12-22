"""Vehicles: chunky, rounded, with see-through cabins and seats. Each one is an empty (heading +x) with separate parts:
4 wheels that spin about their own axle, front wheels that steer, wipers on pivots, lamps on the NIGHT switch.

    v = car('sedan', 0xe63946, (x, y, 0), rz); drive(v, frame, distance, steer); wipers(v, frame, phase)"""
import math, random
import bmesh
from .kit import *


def paint(c): return plain('paint_%06x' % c, c, 0.35, coat=0.55, vary=0.02)


KINDS = {   # length, width, belt height, roof height, wheel radius, axle x (rear, front), cabin x (rear bottom, rear top, front top, front bottom), hood height, tail height
    'sedan': dict(L=4.5, W=1.86, belt=0.98, roof=1.52, r=0.35, ax=(-1.38, 1.4), cab=(-1.55, -0.95, 0.35, 1.0), hood=0.92, tail=0.96),
    'hatch': dict(L=3.8, W=1.8, belt=1.0, roof=1.58, r=0.34, ax=(-1.2, 1.22), cab=(-1.72, -1.4, 0.3, 0.95), hood=0.95, tail=1.0),
    'suv': dict(L=4.6, W=1.98, belt=1.14, roof=1.86, r=0.41, ax=(-1.42, 1.42), cab=(-2.12, -1.9, 0.35, 0.98), hood=1.1, tail=1.14),
    'pickup': dict(L=5.2, W=1.98, belt=1.14, roof=1.82, r=0.42, ax=(-1.65, 1.62), cab=(-0.7, -0.55, 0.65, 1.22), hood=1.1, tail=1.06),
    'van': dict(L=4.9, W=2.0, belt=1.25, roof=2.35, r=0.37, ax=(-1.5, 1.6), cab=(-2.4, -2.36, 1.2, 1.8), hood=1.12, tail=1.25),
    'bus': dict(L=10.4, W=2.5, belt=1.35, roof=3.0, r=0.48, ax=(-3.1, 3.2), cab=(-5.12, -5.08, 4.95, 5.12), hood=1.35, tail=1.35),
}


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


def car(kind, color, loc, rz=0.0, seed=0, taxi=False, lights=True, label=None, driver=False):
    K = KINDS[kind]; rnd = random.Random(seed); L, W, belt, roof, r = K['L'], K['W'], K['belt'], K['roof'], K['r']; x0, x1 = -L / 2, L / 2; gz = 0.22 if kind != 'bus' else 0.3
    root = bpy.data.objects.new(f'{kind}_{seed}', None); put(root, 'vehicles'); root.empty_display_size = 0.3; pm = paint(color); dk = plain('v_trim', 0x1b1d20, 0.55, bump=0.1); ch = plain('v_chrome', 0xd7dbe0, 0.12, metal=1.0); gl = pane('v_glass', (0.75, 0.85, 0.9), 0.25)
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
    body = _solid('v_body', q, W, [pm], 0.07 if kind != 'bus' else 0.1, root)
    b = Batch('v_parts'); hw = W / 2; tw = hw - (0.2 if kind not in ('van', 'bus') else 0.08)     # tw: half width at the roof
    [b.cyl((ax, 0, r), 0.05, W - 0.3, dk, 8, 'y') for ax in K['ax']]
    # cabin: floor of glass, pillars, roof
    A = [(cl[0], belt), (cl[1], roof), (cl[2], roof), (cl[3], belt)]
    P = lambda i, s, ins=0.0: (A[i][0], s * ((hw - 0.07 if A[i][1] == belt else tw) - ins), A[i][1])
    b.box(((cl[1] + cl[2]) / 2, 0, roof), (cl[2] - cl[1] + 0.16, 2 * tw + 0.1, 0.09), pm, 0.04)
    for s in (-1, 1):
        for i, j in ((0, 1), (3, 2)): _pillar(b, P(i, s), P(j, s), 0.09, pm)
        n = {'sedan': (0.42,), 'hatch': (0.45,), 'suv': (0.36, 0.7), 'pickup': (), 'van': (0.72,), 'bus': tuple(k / 7 for k in range(1, 7))}[kind]
        for t in n:
            bx = cl[0] + (cl[3] - cl[0]) * t; tx = cl[1] + (cl[2] - cl[1]) * t; _pillar(b, (bx, s * (hw - 0.07), belt), (tx, s * tw, roof), 0.07, dk if kind != 'van' else pm)
        if kind == 'van':                          # closed cargo side
            bx = cl[0] + (cl[3] - cl[0]) * 0.72; tx = cl[1] + (cl[2] - cl[1]) * 0.72; q4 = [(cl[0], s * (hw - 0.05), belt - 0.05), (bx, s * (hw - 0.05), belt - 0.05), (tx, s * (tw + 0.02), roof), (cl[1], s * (tw + 0.02), roof)]; b.quad(q4 if s < 0 else q4[::-1], pm); q5 = [(bx, s * (hw - 0.07), belt), (cl[3], s * (hw - 0.07), belt), (cl[2], s * tw, roof), (tx, s * tw, roof)]; b.quad(q5 if s < 0 else q5[::-1], gl)
        else: q4 = [P(0, s), P(3, s), P(2, s), P(1, s)]; b.quad(q4 if s < 0 else q4[::-1], gl)
        b.box(((cl[0] + cl[3]) / 2, s * (hw - 0.05), belt + 0.01), (cl[3] - cl[0], 0.05, 0.04), dk)   # belt line rubber
    b.quad([P(3, -1), P(3, 1), P(2, 1), P(2, -1)], gl)
    b.quad([P(0, 1), P(0, -1), P(1, -1), P(1, 1)], pm if kind == 'van' else gl)
    # interior
    seat = plain('v_seat%d' % (seed % 3), (0x4a3b32, 0x3a4250, 0x7a5238)[seed % 3], 0.8, bump=0.3)
    b.box(((cl[0] + cl[3]) / 2, 0, belt - 0.42 if kind != 'bus' else 0.75), (cl[3] - cl[0] - 0.3, W - 0.25, 0.06), dk, 0)
    if kind == 'bus':
        for i in range(8):
            for s in (-1, 1): xs = -4.3 + i * 1.02; b.box((xs, s * 0.72, 1.2), (0.45, 0.85, 0.12), plain('bus_seat', 0x2468b0, 0.8)); b.box((xs - 0.22, s * 0.72, 1.55), (0.1, 0.85, 0.7), plain('bus_seat', 0x2468b0, 0.8))
        b.box((0, 0, roof - 0.1), (8.5, 0.25, 0.05), glow('v_cabin', 0xe9f4ff, 6, 0.2, body=(1, 1, 1)))
    else:
        rows = {'pickup': (0.1,), 'van': (0.95,)}.get(kind, (0.1, -0.85))
        for xs in rows:
            for s in (-1, 1): b.box((xs, s * 0.4, belt - 0.22), (0.5, 0.5, 0.18), seat, 0.05); b.box((xs - 0.27, s * 0.4, belt + 0.06), (0.14, 0.48, 0.62), seat, 0.05, R=roty(-0.18)); b.box((xs - 0.35, s * 0.4, belt + 0.44), (0.1, 0.26, 0.16), seat, 0.04)
        b.box((cl[3] - 0.22, 0, belt - 0.08), (0.36, W - 0.3, 0.22), dk, 0.05); xs = rows[0] + 0.5; R = roty(-1.15)
        b.lathe((xs, 0.4, belt + 0.06), [(0.17, -0.012), (0.19, 0), (0.17, 0.012)], dk, 20, caps=False, R=R); b.lathe((xs, 0.4, belt + 0.06), [(0.15, -0.012), (0.17, 0.0)], dk, 20, caps=False, R=R); b.bar((xs, 0.4, belt + 0.06), (xs + 0.22, 0.4, belt - 0.05), 0.02, dk, 6)
    # bumpers, grille, plates, lamps
    for s, xe in ((-1, x0), (1, x1)): b.box((xe - s * 0.04, 0, gz + 0.2), (0.2, W + 0.03, 0.22), dk if kind in ('suv', 'pickup', 'van', 'bus') else pm, 0.07); b.box((xe + s * 0.06, 0, gz + 0.13), (0.06, W * 0.86, 0.07), dk, 0.02); b.box((xe + s * 0.075, 0, gz + (0.32 if s > 0 else 0.38)), (0.02, 0.36, 0.14), plain('v_plate', 0xf5f3e7, 0.5), 0.004)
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
        ds = {'sedan': (0.98, 0.05, -0.85), 'hatch': (0.92, -0.35), 'suv': (0.95, 0.0, -0.92), 'pickup': (1.18, -0.05 - 0.62), 'van': (1.72, 0.8), 'bus': ()}[kind]
        for dx in ds: b.box((dx, s * (hw + 0.001), (gz + 0.16 + belt) / 2), (0.014, 0.012, belt - gz - 0.2), dk, 0)
        for dx in ds[1:]: b.box((dx + 0.2, s * (hw + 0.018), belt - 0.13), (0.2, 0.035, 0.035), ch, 0.01)
        b.box((0, s * (hw + 0.004), gz + 0.13), (K['ax'][1] - K['ax'][0] - 2 * ra - 0.02, 0.03, 0.1), dk, 0.01); mx = cl[3] - 0.22; b.box((mx, s * (hw + 0.1), belt + 0.1), (0.12, 0.2, 0.15) if kind != 'bus' else (0.12, 0.2, 0.4), pm if kind != 'bus' else dk, 0.04); b.box((mx - 0.062, s * (hw + 0.1), belt + 0.1), (0.01, 0.16, 0.11), plain('mirror', 0xdfe8ee, 0.04, metal=1.0), 0); b.bar((mx, s * (hw - 0.04), belt + 0.04), (mx, s * (hw + 0.05), belt + 0.08), 0.02, dk, 6)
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


def MATw(): return pbr('c_wood', 'wooden_planks', 0.8, tint=(1.05, 0.85, 0.65), dirt=0.15)


def _pillar(b, p, q, w, m):
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); z = d / L; x = np.array([1.0, 0, 0]) - z * z[0]; x /= np.linalg.norm(x); R = np.stack([x, np.cross(z, x), z], 1); b.box((p + q) / 2, (w, w, L + 0.04), m, 0.025, R=R)


def drive(root, dist, steer=0.0):
    """Pose the wheels for the distance travelled: one turn per circumference, no skating."""
    for w in root.children:
        if w.name.startswith('wheel'): w.rotation_euler = (0, dist / root['r'], math.radians(steer) if w['front'] else 0)


def wipers(root, phase):
    """phase 0..1: one full sweep there and back."""
    a = 3 + 82 * (0.5 - 0.5 * math.cos(2 * math.pi * phase))
    for e in root.children:
        for w in e.children:
            if w.name.startswith('wiper'): w.rotation_euler[2] = math.radians(a)
