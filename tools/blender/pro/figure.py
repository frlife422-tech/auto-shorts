"""Builder of the cast: one unique blocky body per character on the shared Quaternius skeleton (every mocap clip, pose and
face works on it), with layered clothes, patterned fabric, hair, hats and things to wear.

Soft pieces (apron skirts, coat tails, skirts, capes, long hair, ribbons, scarves) are skinned to chains of extra bones that
figure_rig.py swings and keeps off the legs. Rest pose: arms along +-X, facing -Y, +Z up; the character's left is +X.
Looks live in cast.py."""
import math, random
import bpy, numpy as np
from mathutils import Vector, Matrix
import blocky, chars, faces, hands
from city import kit

lin, K, SH = blocky.lin, blocky.K, blocky.SHOE_H
MAT = {}


def rgb(h): return ((h >> 16) & 255, (h >> 8) & 255, h & 255)


def shade(h, f): return sum(min(255, int(c * f)) << s for c, s in zip(rgb(h), (16, 8, 0)))


# ------------------------------------------------------------------ materials
def surf(col, rough=0.5, metal=0.0, coat=0.0, emit=0.0, alpha=1.0, trans=0.0):
    """Plain solid surface (plastic, metal, leather, glass); shared by colour, never by world position (nothing swims on a mover)."""
    k = ('s', col, rough, metal, coat, emit, alpha, trans)
    if k in MAT and MAT[k].name in bpy.data.materials: return MAT[k]
    m = bpy.data.materials.new('cast_%06x_%d' % (col, len(MAT))); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; I = p.inputs
    I['Base Color'].default_value = (*lin(col), 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Alpha'].default_value = alpha; I['Transmission Weight'].default_value = trans
    if emit: I['Emission Color'].default_value = (*lin(col), 1); I['Emission Strength'].default_value = emit
    m.diffuse_color = (*lin(col), 1); MAT[k] = m; return m


def cloth(spec, along=False, soft=False, rough=0.86, sheen=0.3):
    """Fabric with weave, soft folds and an optional pattern. spec = colour | (colour, pattern, c2, c3, size in metres).
    Patterns: v h pin plaid check dots flower argyle camo denim knit quilt multi(c2 = list). along: sleeve (runs along X)."""
    spec = spec if isinstance(spec, tuple) else (spec,); spec = spec + (None,) * (5 - len(spec)); c1, pat, c2, c3, size = spec; size = size or 0.06
    k = ('c', c1, pat, tuple(c2) if isinstance(c2, list) else c2, c3, size, along, soft, rough)
    if pat == 'metal': return surf(c1, .42, .50, coat=.35)                          # car paint of the armours
    if pat == 'gloss': return surf(c1, .17, .15, coat=1.0)
    if k in MAT and MAT[k].name in bpy.data.materials: return MAT[k]
    m = bpy.data.materials.new('cloth_%06x_%d' % (c1, len(MAT))); m.use_nodes = True; nt = m.node_tree; N, Ln = nt.nodes, nt.links; p = N['Principled BSDF']; I = p.inputs
    I['Roughness'].default_value = rough; I['Sheen Weight'].default_value = sheen; I['Sheen Roughness'].default_value = 0.5; I['Specular IOR Level'].default_value = 0.3; m.diffuse_color = (*lin(c1), 1); MAT[k] = m
    if soft: tc = N.new('ShaderNodeAttribute'); tc.attribute_name = 'rest'; P = tc.outputs['Vector']
    else: P = N.new('ShaderNodeTexCoord').outputs['Object']
    x = N.new('ShaderNodeSeparateXYZ'); Ln.new(P, x.inputs[0]); M = lambda op, a, b=0.0, c=None: kit._math(nt, op, a, b, c)
    if along: u, v = M('ADD', x.outputs[1], x.outputs[2]), x.outputs[0]
    else: u, v = M('ADD', x.outputs[0], x.outputs[1]), x.outputs[2]
    fr = lambda a, s, o=0.0: M('FRACT', M('ADD', M('DIVIDE', a, s), 100.0 + o)); lt = lambda a, b: M('LESS_THAN', a, b); C = lambda c: (*lin(c), 1); mix = lambda f, a, b: kit._mix(nt, f, a if not isinstance(a, int) else C(a), b if not isinstance(b, int) else C(b))
    col = None; fine = 0.0
    if pat in ('v', 'pin'): col = mix(lt(fr(u, size), 0.5 if pat == 'v' else 0.13), c1, c2)
    elif pat == 'h': col = mix(lt(fr(v, size), 0.5), c1, c2)
    elif pat == 'multi':
        n = len(c2); a = fr(u, size * n); col = c2[0]
        for i in range(1, n): col = mix(M('GREATER_THAN', a, i / n), col, c2[i])
    elif pat == 'plaid':
        a, b = fr(u, size), fr(v, size); f = M('MULTIPLY', M('ADD', lt(a, 0.5), lt(b, 0.5)), 0.5); col = mix(f, c1, c2)
        col = mix(M('MULTIPLY', M('MAXIMUM', lt(M('ABSOLUTE', M('SUBTRACT', a, 0.25)), 0.035), lt(M('ABSOLUTE', M('SUBTRACT', b, 0.25)), 0.035)), 0.85), col, c3 or 0xffffff)
    elif pat == 'check': col = mix(M('ABSOLUTE', M('SUBTRACT', lt(fr(u, size), 0.5), lt(fr(v, size), 0.5))), c1, c2)
    elif pat in ('dots', 'flower'):
        row = M('FLOOR', M('ADD', M('DIVIDE', v, size), 100.0)); a = M('SUBTRACT', M('FRACT', M('ADD', M('ADD', M('DIVIDE', u, size), 100.0), M('MULTIPLY', M('FLOORED_MODULO', row, 2.0), 0.5))), 0.5); b = M('SUBTRACT', fr(v, size), 0.5); d = M('SQRT', M('ADD', M('MULTIPLY', a, a), M('MULTIPLY', b, b)))
        if pat == 'dots': col = mix(lt(d, 0.24), c1, c2)
        else: r = M('ADD', 0.29, M('MULTIPLY', M('COSINE', M('MULTIPLY', M('ARCTAN2', b, a), 5.0)), 0.09)); col = mix(lt(d, 0.11), mix(M('LESS_THAN', d, r), c1, c2), c3 or 0xffd23f)
    elif pat == 'argyle':
        a, b = M('ABSOLUTE', M('SUBTRACT', fr(u, size), 0.5)), M('ABSOLUTE', M('SUBTRACT', fr(v, size * 1.5), 0.5)); col = mix(lt(M('ADD', a, b), 0.5), c1, c2); col = mix(lt(M('ABSOLUTE', M('SUBTRACT', M('ADD', M('ABSOLUTE', M('SUBTRACT', fr(u, size, 0.5), 0.5)), M('ABSOLUTE', M('SUBTRACT', fr(v, size * 1.5, 0.5), 0.5))), 0.5)), 0.035), col, c3 or 0xffffff)
    elif pat == 'camo': n1, n2 = kit._noise(nt, 0.9 / size, 2, 0.4, P), kit._noise(nt, 0.6 / size, 2, 0.4, kit._mix(nt, 0.5, P, (3.1, 1.7, 5.2, 1), 'ADD')); col = mix(M('GREATER_THAN', n1, 0.55), mix(M('GREATER_THAN', n2, 0.56), c1, c2), c3)
    elif pat == 'denim': col = mix(M('MULTIPLY', M('GREATER_THAN', kit._noise(nt, 420, 2, 0.7, P), 0.52), 0.45), c1, c2 or shade(c1, 1.5)); fine = 0.0008
    elif pat in ('knit', 'quilt'): col = None
    elif pat == 'web':                                                              # vertical threads and sagging cross threads
        a = M('ABSOLUTE', M('SUBTRACT', fr(u, size, .5), .5)); sag = M('MULTIPLY', M('SINE', M('MULTIPLY', M('FRACT', M('ADD', M('DIVIDE', u, size), 100.5)), math.pi)), -.30); b = M('FRACT', M('ADD', M('SUBTRACT', M('DIVIDE', v, size), sag), 100.0)); col = mix(M('MAXIMUM', lt(a, .030), lt(b, .060)), c1, c2)
    big = kit._noise(nt, 6.0, 3, 0.5, P); val = M('ADD', M('MULTIPLY', big, 0.34), 0.83); cb = N.new('ShaderNodeCombineColor'); [Ln.new(val, cb.inputs[i]) for i in range(3)]
    Ln.new(kit._mix(nt, 1.0, col if col is not None else C(c1), cb.outputs[0], 'MULTIPLY'), I['Base Color'])
    h = M('ADD', M('MULTIPLY', kit._noise(nt, 650, 2, 0.6, P), 0.0007 + fine), M('MULTIPLY', kit._noise(nt, 9.0, 2, 0.45, P), 0.014))
    if pat == 'knit': h = M('ADD', h, M('MULTIPLY', M('ADD', M('ABSOLUTE', M('SINE', M('MULTIPLY', u, 190.0))), M('MULTIPLY', M('SINE', M('ADD', M('MULTIPLY', v, 420.0), M('MULTIPLY', M('ABSOLUTE', M('SINE', M('MULTIPLY', u, 95.0))), 3.0))), 0.5)), 0.0035))
    if pat == 'quilt': h = M('ADD', h, M('MULTIPLY', M('SQRT', M('ABSOLUTE', M('SINE', M('DIVIDE', M('MULTIPLY', v, math.pi), size)))), 0.02))
    if pat == 'rib': h = M('ADD', h, M('MULTIPLY', M('SINE', M('MULTIPLY', v if along else u, 330.0)), 0.0022))
    b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 1.0; b.inputs['Distance'].default_value = 1.0; Ln.new(h, b.inputs['Height']); Ln.new(b.outputs[0], I['Normal']); return m


def hairmat(c): return cloth((c, 'hair'), rough=0.6, sheen=0.25)


# ------------------------------------------------------------------ the figure
HATS = {'cap', 'beanie', 'toque', 'garrison', 'boater', 'tophat', 'police', 'helmet', 'hardhat', 'sunhat', 'bucket', 'newsboy', 'beret', 'turban', 'hijab'}


class Fig:
    """dims = (leg, torso height, torso width, torso depth, head, arm length, arm width, leg width) in metres."""

    def __init__(s, name, look):
        s.name, s.look = name, look; leg, th, tw, td, hd, al, aw, lw = look['dims']; s.skinhex = look['skin']; s.rnd = random.Random(name); gap = look.get('gap', 0.012)
        blocky.SPEC[name] = dict(legLen=leg / K, torsoH=th / K, torsoW=(tw + 2 * gap) / K, torsoD=td / K, head=hd / K, armLen=al / K, armW=aw / K, legW=lw / K, skin=s.skinhex, hair=look['hair'][1], shirt=0xffffff, pants=0, shoes=0)
        f = dict(eye_r=0.10, eye_x=0.30, eye_y=0.44, pupil=(60, 38, 24), lid_rest=0.2, lid_col=tuple(int(c * 0.88) for c in rgb(s.skinhex)), brow=tuple(int(c * 0.75) for c in rgb(look['hair'][1])), brow_w=0.16, brow_h=0.042, brow_y=0.262, blush=0.0, mouth_y=0.775, mouth_w=0.19); f.update(look.get('face', {})); f['eye_r'] *= look.get('eyes', 1.18); f['eye_x'] = min(f['eye_x'], 0.485 - f['eye_r']) if len(f.get('eyes', (1, 1))) < 3 else f['eye_x']; faces.LOOK[name] = dict(faces.LOOK[look['key']]) if look.get('lead') else f
        objs = chars.import_gltf(chars.BODY); s.arm = arm = next(o for o in objs if o.type == 'ARMATURE')
        for o in objs:
            if o is not arm: bpy.data.objects.remove(o, do_unlink=True)
        arm.name = name; arm.rotation_mode = 'XYZ'; arm.data.display_type = 'STICK'; g = blocky.relayout(arm, blocky.SPEC[name]); arm['blocky'] = True; arm['extra'] = True; arm['cast'] = True
        s.L, s.TH, s.AL, s.AW, s.LW, s.HS, s.top, s.lx, s.ax, s.az, s.knee = (g[k] for k in ('L', 'TH', 'AL', 'AW', 'LW', 'HS', 'top', 'lx', 'ax', 'az', 'knee')); s.TW, s.TD, s.gap = tw, td, gap
        hx, hy, hz = look.get('head', (1, 1, 1)); s.HW, s.HD, s.HH = hd * hx, hd * hy, hd * hz; s.chin = s.top + 0.04; s.crown = s.chin + s.HH; s.front = -td / 2; s.chains = []; s.skin = cloth(look['skinmat']) if look.get('skinmat') else blocky.skin_mat(name, s.skinhex); s.hair = hairmat(look['hair'][1]); s.vars = {}
        s.HA = hands.size(s.AW); s.fbones = []; s.grips = []; s.arm['ha'] = s.HA; s.body(); s.legs(); s.arms(); s.headblock(); s.haircut(*look['hair'][:1])
        for a in look.get('acc', []): (getattr(s, 'x_' + a) if isinstance(a, str) else lambda: getattr(s, 'x_' + a[0])(**a[1]))()
        s.finish()

    # -- helpers
    def B(s, bone, nm, size, c, m, **k):
        tp = k.pop('taper', None); o = blocky.block(s.arm, bone, f'{s.name}_{nm}', size, c, m, **k)
        if tp:                                                                   # (bottom x, bottom y, top x, top y) scale
            for v in o.data.vertices: i = 0 if v.co.z < 0 else 2; v.co.x *= tp[i]; v.co.y *= tp[i + 1]
        return o

    def new(s, nm): return kit.Batch(f'{s.name}_{nm}')

    def put(s, b, bone, prop=False, M=None):
        o = b.done(coll='cast'); blocky.parent(o, s.arm, bone, M or Matrix())
        if prop: o['prop'] = 1
        return o

    def text(s, body, size, m, loc, bone, back=False, ex=0.002):
        """Small lettering laid on the front (or back) of the body."""
        o = kit.text(body, (0, 0, 0), size, m, extrude=ex, c='cast'); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.rotation_euler.to_matrix().to_4x4()); cu = o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
        o = bpy.data.objects.new(f'{s.name}_txt', me); kit.put(o, 'cast'); blocky.parent(o, s.arm, bone, Matrix.Translation(loc) @ Matrix.Rotation(math.pi if back else 0, 4, 'Z')); return o

    def flap(s, nm, bone, outline, z, ln, mat, kind='free', n=2, flare=1.0, legs='lr', stiff=0.6, wall=0.018, thin=1.0, w0=2.2):
        """Soft hanging piece: a horizontal outline [(x, y), ...] (counter-clockwise) swept down `ln` metres from height z and
        skinned to n bones. kind: front | back (kept off the legs) | hang | free. stiff: 0 = follows the body, 1 = plain cloth."""
        rows = 4 * n + 1; P = np.array(outline, float); P = P if np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) >= 0 else P[::-1]; c = P.mean(0); k = len(P); V = []; F = []
        for i in range(rows): t = i / (rows - 1); f = 1 + (flare - 1) * t; q = c + (P - c) * np.array([f, 1 + (f - 1) * 0.6]) * (1 if thin == 1 else np.array([1 + (thin - 1) * t, 1 + (thin - 1) * t])); V += [(x, y, z - ln * t) for x, y in q]
        for i in range(rows - 1): F += [(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for j in range(k)]
        F += [tuple(range(k)), tuple((rows - 1) * k + j for j in reversed(range(k)))]
        me = bpy.data.meshes.new(f'{s.name}_flap_{nm}'); me.from_pydata(V, [], F); me.materials.append(mat); at = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.array(V, np.float32).ravel())
        for p in me.polygons[:-2]: p.use_smooth = True
        o = bpy.data.objects.new(me.name, me); kit.put(o, 'cast'); o.parent = s.arm; bones = [f'x_{nm}_{i}' for i in range(n)]
        md = o.modifiers.new('bevel', 'BEVEL'); md.width = 0.006; md.segments = 2; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(50); md.harden_normals = True
        for i, b in enumerate(bones):
            vg = o.vertex_groups.new(name=b)
            for j in range(rows):
                t = j / (rows - 1) * n; w = max(0.0, min(1.0, t - i + 0.5) if i else 1.0) * max(0.0, min(1.0, i + 1.5 - t) if i < n - 1 else 1.0)
                if w > 0: vg.add(list(range(j * k, j * k + k)), w, 'REPLACE')
        md = o.modifiers.new('arm', 'ARMATURE'); md.object = s.arm; o.modifiers.move(1, 0); o['flap'] = 1
        s.chains.append(dict(name=nm, bone=bone, bones=bones, hinge=(float(c[0]), float(c[1]), z), len=ln, kind=kind, legs=legs, stiff=stiff, w0=w0, off=float(c[1] - P[:, 1].min() - wall) if kind == 'front' else float(P[:, 1].max() - wall - c[1]), obj=o.name)); return o

    def finish(s):
        bpy.context.view_layer.objects.active = s.arm; bpy.ops.object.mode_set(mode='EDIT'); eb = s.arm.data.edit_bones
        for c in s.chains:
            par = eb[c['bone']]; h = Vector(c['hinge']); sl = c['len'] / len(c['bones'])
            for i, b in enumerate(c['bones']): e = eb.new(b); e.head = h - Vector((0, 0, sl * i)); e.tail = e.head - Vector((0, 0, sl)); e.align_roll(Vector((0, 1, 0))); e.parent = par; e.use_connect = False; par = e
        hands.bones(s); bpy.ops.object.mode_set(mode='OBJECT'); s.arm['chains'] = [dict(c) for c in s.chains]
        for b in s.arm.pose.bones: b.rotation_mode = 'QUATERNION'
        [hands.pose(s.arm, d, 'relax') for d in 'lr']; [hands.pose(s.arm, d, hands.grip(s.arm, d, o, **k)) for d, o, k in s.grips]

    # -- body
    def body(s):
        T = s.look['top']; m = T['m']; tp = s.look.get('taper'); D = s.TD; f = s.front; ph = s.TH - 0.045
        under = s.skin if T.get('skin') else cloth(T['under']) if T.get('under') is not None and T.get('k') != 'gi' else cloth(m); s.B('spine_02', 'torso', (s.TW, D, ph), (0, 0, s.L + 0.045 + ph / 2), under, taper=tp)
        if s.look.get('belly'):                                                  # round stomach pushed out of the front
            bw, bd, bh, bz = s.look['belly']; s.B('spine_02', 'torso_belly', (s.TW * bw, bd * 2, s.TH * bh), (0, f + 0.01, s.L + s.TH * bz), under, bevel=min(bd * 0.95, 0.12), seg=5); s.front = f + 0.01 - bd
        bot = s.look['legs']; hip = cloth(bot['m']) if bot.get('m') is not None else under; wx = tp[0] if tp else 1
        s.B('pelvis', 'hips', (s.TW * 0.985 * wx, D * 0.985 * (tp[1] if tp else 1), 0.125), (0, 0, s.L + 0.028), hip, bevel=0.03); s.B('neck_01', 'neck', (s.HS * 0.42, s.HS * 0.42, 0.09), (0, 0, s.top + 0.02), cloth(s.look['neckmat']) if s.look.get('neckmat') else s.skin)
        getattr(s, 't_' + T.get('k', 'tee'))(T, m)

    def width(s, z):
        tp = s.look.get('taper')
        if not tp: return s.TW
        t = max(0.0, min(1.0, (z - s.L - 0.045) / (s.TH - 0.045))); return s.TW * (tp[0] + (tp[2] - tp[0]) * t)

    def fy(s, z):
        """Front surface of the torso at height z (belly included)."""
        tp = s.look.get('taper'); t = max(0.0, min(1.0, (z - s.L - 0.045) / (s.TH - 0.045))); y = -s.TD / 2 * ((tp[1] + (tp[3] - tp[1]) * t) if tp else 1)
        if s.look.get('belly'):
            bw, bd, bh, bz = s.look['belly']; d = abs(z - s.L - s.TH * bz) / (s.TH * bh / 2)
            if d < 1: y = min(y, -s.TD / 2 + 0.01 - bd * min(1.0, 1.75 * (1 - d) ** 0.5))
        return y

    def neckring(s, m, h=0.035, w=0.60):
        b = s.new('collar'); r = s.HS * w / 2; [b.box((x, y, s.top + h * 0.25), d, m, 0.008) for x, y, d in ((0, -r, (2 * r + 0.03, 0.03, h)), (0, r, (2 * r + 0.03, 0.03, h)), (-r, 0, (0.03, 2 * r, h)), (r, 0, (0.03, 2 * r, h)))]; s.put(b, 'spine_02')

    def shirtcollar(s, m, tie=None, open_=0.0):
        b = s.new('collar'); r = s.HS * 0.29; y = -r - 0.012; b.box((0, r, s.top + 0.02), (2 * r + 0.05, 0.03, 0.06), m, 0.008); [b.box((sg * r, 0, s.top + 0.02), (0.03, 2 * r, 0.06), m, 0.008) for sg in (-1, 1)]
        ff = -s.TD / 2 * ((s.look.get('taper') or (1, 1, 1, 1))[3])
        for sg in (-1, 1): b.box((sg * (r * 0.62 + open_ * 0.5), y, s.top + 0.022), (r * 0.95, 0.032, 0.05), m, 0.008); b.prism([(0, 0), (sg * 0.1, 0.014), (sg * 0.03, -0.075)][::sg], 0, 0.016, m, R=kit.rotx(math.pi / 2), off=(sg * (0.014 + open_), ff, s.top - 0.006))
        s.put(b, 'spine_02')
        if tie is not None: s.tie(tie)

    def tie(s, spec, ln=0.6):
        m = cloth(spec); b = s.new('tie'); z = s.top - 0.03; b.box((0, s.fy(z) - 0.02, z), (0.055, 0.03, 0.05), m, 0.01); n = 6; h = s.TH * ln / n
        for i in range(n): zz = z - 0.03 - h * (i + 0.5); w = 0.045 + 0.05 * (i + 1) / n; dz = s.fy(zz - h / 2) - s.fy(zz + h / 2); b.box((0, s.fy(zz) - 0.012, zz), (w, 0.014, math.hypot(h, dz) + 0.004), m, 0.003, R=kit.rotx(math.atan2(dz, h) * -1))
        s.put(b, 'spine_02')

    def buttons(s, zs, m, x=0.0, r=0.012):
        b = s.new('buttons')
        for z in zs: b.cyl((x, s.fy(z) - 0.006, z), r, 0.012, m, 12, 'y')
        s.put(b, 'spine_02')

    def zat(s, t): return s.L + s.TH * t

    def shell(s, spec, z0=0.0, z1=1.0, open_=0.18, t=0.016, lapel=None, vneck=0.0, sides=True, nm='jacket'):
        """Open garment over the shirt: back, sides, two front panels that follow the belly, shoulders and optional lapels."""
        m = cloth(spec); b = s.new(nm); a, c = s.zat(z0), s.zat(z1) - 0.004; n = 7; hw = lambda z: s.width(z) / 2; by = s.TD / 2; inner = s.HS * 0.30
        for i in range(n):
            u0, u1 = a + (c - a) * i / n, a + (c - a) * (i + 1) / n; z = (u0 + u1) / 2; h = u1 - u0 + 0.004; w = hw(z); k = (z - a) / (c - a); xi = open_ * s.TW / 2 + max(0.0, k - 0.35) * vneck * s.TW * 0.32; f0, f1 = s.fy(u0 + 0.004), s.fy(u1 - 0.004); ang = math.atan2(f1 - f0, h); y = (f0 + f1) / 2 - t * 0.45 - min(0.022, abs(f1 - f0) * 0.45)
            for sg in (-1, 1): b.box((sg * (xi + w + t) / 2, y, z), (w + t - xi, t, math.hypot(h, f1 - f0) + 0.003), m, 0.003, R=kit.rotx(-ang))
            b.box((0, by + t * 0.45, z), (2 * w + 2 * t, t, h), m, 0.003)
            if sides and z < s.az - s.AW * 0.5 - 0.01: d0 = min(y, -s.TD / 2); [b.box((sg * (w + t * 0.4), (d0 + by) / 2, z), (t * 0.8, by - d0 + t, h), m, 0.003) for sg in (-1, 1)]
            elif sides and nm == 'jacket': d0 = min(y, -s.TD / 2); [b.box((sg * (w + 0.0015), (d0 + by) / 2, z), (0.005, by - d0 + t, h), m, 0.0) for sg in (-1, 1)]          # thin under the sleeve: no shirt shows when the arm swings
        for sg in (-1, 1): b.box((sg * (inner + hw(c)) / 2, 0, s.top + t * 0.35), (hw(c) - inner + t, s.TD + 2 * t, t), m, 0.004)
        if lapel is not None:
            ml = cloth(lapel)
            for sg in (-1, 1):
                x = open_ * s.TW / 2; w = s.TW * 0.15; zt, zb = s.top - 0.01, s.zat(max(0.38, z0 + 0.1)); P = [(sg * (x + 0.32 * vneck * s.TW * 0.65), zt), (sg * (x + w + 0.32 * vneck * s.TW * 0.5), zt - 0.04), (sg * (x + w * 0.9), zt - 0.14), (sg * x, zb)]
                R = kit.rotx(math.pi / 2); y = min(s.fy(zz) for zz in (zt, zt - 0.14, (zt + zb) / 2)) - t - 0.002; b.prism([(px, pz) for px, pz in (P if sg < 0 else P[::-1])], 0, 0.012, ml, R=R, off=(0, y, 0))
            b.box((0, inner + 0.03, s.top + 0.03), (inner * 2 + 0.08, 0.03, 0.07), ml, 0.01); [b.box((sg * (inner + 0.022), 0.02, s.top + 0.028), (0.03, inner * 2, 0.06), ml, 0.01) for sg in (-1, 1)]
        s.put(b, 'spine_02'); return m

    def tails(s, spec, ln, z=0.06, split=True, flare=1.12, nm='coat', t=0.018, open_=0.12, kind=('front', 'back'), stiff=0.6, out=0.0):
        """Lower part of a coat, robe or skirt: a front piece per leg and one or two back pieces, wrapping round the sides."""
        m = cloth(spec, soft=True); hw = max(s.width(s.L) / 2 + 0.012, s.lx + s.LW / 2 + 0.05) + out; by = s.TD / 2 + 0.012 + out; f = min(s.fy(s.zat(z)), -s.TD / 2) - 0.012 - out; zz = s.zat(z); xi = open_ * s.TW / 2; g = 0.012
        for sg, d in ((1, 'l'), (-1, 'r')):
            o = [(sg * xi, f), (sg * xi, f - t), (sg * (hw + t), f - t), (sg * (hw + t), -0.02), (sg * hw, -0.02), (sg * hw, f)]; s.flap(f'{nm}_f{d}', 'pelvis', o if sg > 0 else o[::-1], zz, ln, m, 'front', legs=d if xi > 0.002 else 'lr', stiff=stiff, flare=flare)
            o = [(sg * hw, 0.0 - g), (sg * (hw + t + 0.004), 0.0 - g), (sg * (hw + t + 0.004), by + t), (sg * 0.003, by + t), (sg * 0.003, by), (sg * hw, by)]
            if split: s.flap(f'{nm}_b{d}', 'pelvis', o if sg > 0 else o[::-1], zz, ln, m, 'back', legs=d, stiff=stiff, flare=flare)
        if not split: o = [(hw, -g), (hw + t + 0.004, -g), (hw + t + 0.004, by + t), (-hw - t - 0.004, by + t), (-hw - t - 0.004, -g), (-hw, -g), (-hw, by), (hw, by)]; s.flap(f'{nm}_b', 'pelvis', o, zz, ln, m, 'back', stiff=stiff, flare=flare)

    # -- tops
    def t_tee(s, T, m): s.neckring(cloth((T.get('trim', shade(m[0] if isinstance(m, tuple) else m, 0.85)), 'rib')))

    def t_sweater(s, T, m):
        tr = cloth((T.get('trim', shade(m[0] if isinstance(m, tuple) else m, 0.85)), 'rib')); s.neckring(tr, 0.06 if T.get('turtle') else 0.045, 0.56); z = s.L + 0.075; w = s.width(z); s.B('spine_02', 'hem', (w * 1.02, s.TD * 1.02 * (s.look.get('taper') or (1, 1))[1], 0.075), (0, 0, z), tr, bevel=0.02)

    def t_shirt(s, T, m):
        mm = cloth(T.get('collar', m)); s.shirtcollar(mm, T.get('tie'), T.get('open', 0.0)); b = s.new('placket'); n = 8
        for i in range(n): u0, u1 = s.zat(0.09 + 0.85 * i / n), s.zat(0.09 + 0.85 * (i + 1) / n); f0, f1 = s.fy(u0), s.fy(u1); h = u1 - u0; b.box((0, (f0 + f1) / 2 - 0.004, (u0 + u1) / 2), (0.05, 0.012, math.hypot(h, f1 - f0) + 0.003), mm, 0.002, R=kit.rotx(-math.atan2(f1 - f0, h)))
        s.put(b, 'spine_02'); bm = surf(T.get('btn', 0xf4efe4), 0.35)
        if T.get('tie') is None: s.buttons([s.zat(0.16 + 0.145 * i) for i in range(6)], bm)
        for sg in T.get('pockets', (1,)): s.pocket(sg * s.TW * 0.24, s.zat(0.70), mm, 0.11, 0.12)

    def pocket(s, x, z, m, w=0.12, h=0.13, flapm=None, bone='spine_02'):
        b = s.new('pocket'); y = s.fy(z); b.box((x, y - 0.006, z), (w, 0.018, h), m, 0.006); b.box((x, y - 0.011, z + h / 2 - 0.014), (w + 0.006, 0.02, 0.028), flapm or m, 0.005); s.put(b, bone)

    def t_polo(s, T, m):
        tr = cloth(T.get('trim', m)); s.shirtcollar(tr); b = s.new('placket'); [b.box((0, s.fy(s.zat(z)) - 0.005, s.zat(z)), (0.06, 0.014, s.TH * 0.09), tr, 0.003) for z in (0.94, 0.86, 0.78)]; s.put(b, 'spine_02'); s.buttons([s.zat(0.9), s.zat(0.8)], surf(0xf4efe4, 0.35), r=0.009)

    def t_hoodie(s, T, m):
        base = m[0] if isinstance(m, tuple) else m; tr = cloth((T.get('trim', shade(base, 0.82)), 'rib')); z = s.L + 0.075; s.B('spine_02', 'hem', (s.TW * 1.02, s.TD * 1.02, 0.075), (0, 0, z), tr, bevel=0.02); s.B('spine_02', 'hoodpiece', (s.HS * 0.98, s.TD * 0.5, 0.17), (0, s.TD * 0.32, s.top + 0.02), cloth(m), bevel=0.05); s.neckring(tr, 0.07, 0.62)
        b = s.new('kangaroo'); w = s.TW * 0.58; h = s.TH * 0.27; b.prism([(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.45), (w * 0.34, h), (-w * 0.34, h), (-w / 2, h * 0.45)], 0, 0.02, tr, R=kit.rotx(math.pi / 2), off=(0, s.fy(s.zat(0.25)) + 0.002, s.zat(0.13)))
        if T.get('zip'): [b.box((0, s.fy(s.zat(t)) - 0.022 if t < 0.42 else s.fy(s.zat(t)) - 0.003, s.zat(t)), (0.018, 0.012, s.TH * 0.1), surf(0xb8bcc4, 0.3, 1.0), 0.002) for t in [0.12 + 0.095 * i for i in range(9)]]
        s.put(b, 'spine_02'); st = surf(T.get('string', 0xf6f2ea), 0.7); [s.string(f'str{i}', sg * 0.06, s.top - 0.02, 0.17 + 0.02 * i, st) for i, sg in enumerate((-1, 1))]

    def string(s, nm, x, z, ln, m, w=0.014): y = s.fy(z - ln / 2) - 0.012; s.flap(nm, 'spine_02', [(x - w / 2, y - w / 2), (x + w / 2, y - w / 2), (x + w / 2, y + w / 2), (x - w / 2, y + w / 2)], z, ln, m, 'chest', n=1, stiff=0.8, w0=2.8)

    def t_tank(s, T, m):
        b = s.new('skinpanels'); z = s.top - s.TH * 0.09; b.box((0, s.fy(z) + 0.004, z), (s.TW * 0.36, 0.028, s.TH * 0.2), s.skin, 0.012); [b.box((sg * (s.TW / 2 - 0.004), 0, s.top - s.TH * 0.17), (0.026, s.TD * 0.62, s.TH * 0.34), s.skin, 0.012) for sg in (-1, 1)]; [b.box((sg * s.TW * 0.40, 0, s.top + 0.002), (s.TW * 0.2, s.TD * 0.9, 0.024), s.skin, 0.01) for sg in (-1, 1)]; s.put(b, 'spine_02')
        if T.get('crease') is not None: s.B('spine_02', 'crease', (s.TW * .42, .02, .025), (0, s.fy(s.zat(.6)) - .004, s.zat(.6)), cloth(T['crease']), bevel=.008)
        if T.get('logo'): s.text(T['logo'], T.get('ls', 0.09), surf(T.get('lc', 0xffffff), 0.5), (0, s.fy(s.zat(0.55)) - 0.003, s.zat(0.55)), 'spine_02')

    def t_vest(s, T, m):                                                             # shirt under a waistcoat
        s.shirtcollar(cloth(T['under']), T.get('tie')); s.shell(m, 0.05, 1.0, T.get('open', 0.02), vneck=T.get('v', 0.55), nm='vest')
        if T.get('btn') is not None: s.buttons([s.zat(0.12 + 0.12 * i) for i in range(4)], surf(T['btn'], 0.3, 0.8), r=0.014, x=0.0)

    def t_jacket(s, T, m):
        if T.get('collar') != 'none': s.shirtcollar(cloth(T.get('shirtcol', T['under'])), T.get('tie'))
        s.shell(m, 0.02 if T.get('long') else 0.06, 1.0, T.get('open', 0.16), vneck=T.get('v', 0.3), lapel=T.get('lapel', m)); [s.pocket(sg * s.TW * 0.31, s.zat(0.22), cloth(m), 0.13, 0.035) for sg in (-1, 1) if not T.get('nopocket')]
        if T.get('long'): s.tails(m, T['long'], open_=T.get('open', 0.16), flare=T.get('flare', 1.1))

    def t_dress(s, T, m):
        s.neckring(cloth(T.get('trim', m)), 0.03); w = s.width(s.zat(0.1)); s.B('spine_02', 'sash', (w * 1.03, s.TD * 1.03, 0.07), (0, 0, s.zat(0.14)), cloth(T.get('sash', T.get('trim', m))), bevel=0.015); s.tails(m, T['long'], z=0.10, split=False, open_=0.0, flare=T.get('flare', 1.14), nm='skirt', stiff=0.5)

    def t_scrubs(s, T, m):
        b = s.new('vneck'); tr = cloth(T.get('trim', shade(m, 0.8))); y = s.fy(s.zat(0.9)) - 0.004; [b.box((sg * s.HS * 0.13, y, s.top - 0.07), (0.03, 0.014, 0.19), tr, 0.003, R=kit.roty(-sg * 0.55)) for sg in (-1, 1)]; b.prism([(-0.085, 0), (0, -0.14), (0.085, 0)], 0, 0.006, s.skin, R=kit.rotx(math.pi / 2), off=(0, y + 0.004, s.top)); s.put(b, 'spine_02'); s.pocket(s.TW * 0.24, s.zat(0.62), cloth(m), 0.13, 0.13); [s.pocket(sg * s.TW * 0.27, s.zat(0.22), cloth(m), 0.15, 0.15) for sg in (-1, 1)]

    # -- arms and legs
    def arms(s):
        T = s.look['top']; sl = T.get('sleeve', 'long'); spec = T.get('sm', T['m']); m = cloth(spec, along=True); A, W, ax, az = s.AL, s.AW, s.ax, s.az; tr = T.get('cuff', T.get('trim')); glove = s.look.get('glove')
        for d, sg in (('l', 1), ('r', -1)):
            up = s.skin if sl == 'none' else m; fo = m if sl == 'long' else s.skin
            s.B(f'upperarm_{d}', 'shoulder', (W + 0.012 + s.gap,) * 3, (sg * ax, 0, az), up, bevel=W * 0.3, seg=4); s.B(f'upperarm_{d}', 'upperarm', (A * 0.5, W, W), (sg * (ax + A * 0.25), 0, az), s.skin if sl in ('short', 'none') else up)
            if sl == 'short': s.B(f'upperarm_{d}', 'sleeve', (A * 0.30, W * 1.13, W * 1.13), (sg * (ax + A * 0.17), 0, az), m, bevel=0.02); s.B(f'upperarm_{d}', 'sleevehem', (0.028, W * 1.16, W * 1.16), (sg * (ax + A * 0.32), 0, az), cloth((tr, 'rib') if isinstance(tr, int) else spec, along=True), bevel=0.008)
            if sl == 'roll': s.B(f'upperarm_{d}', 'rolled', (0.07, W * 1.14, W * 1.14), (sg * (ax + A * 0.45), 0, az), m, bevel=0.018)
            s.B(f'lowerarm_{d}', 'elbow', (W * 0.985,) * 3, (sg * (ax + A * 0.5), 0, az), m if sl == 'long' else s.skin, bevel=W * 0.3, seg=4); s.forearm(d, sg, fo) if sl != 'long' and W > .30 else s.B(f'lowerarm_{d}', 'forearm', (A * 0.5, W * 0.95, W * 0.95), (sg * (ax + A * 0.75), 0, az), fo)
            if sl == 'long': s.B(f'lowerarm_{d}', 'cuff', (0.055, W * 1.03, W * 1.03), (sg * (ax + A - 0.028), 0, az), cloth((tr, 'rib') if isinstance(tr, int) else tr or spec, along=True), bevel=0.012)
            hm = surf(glove, 0.6) if isinstance(glove, int) else s.skin; hands.build(s, d, hm, None if isinstance(glove, int) else surf(s.look.get('nail', shade(s.skinhex, 1.12)), 0.3, coat=0.4))

    def forearm(s, d, sg, m):
        """Forearm of a broad arm: it narrows from the wristband to the wrist, otherwise the bent hand shows a square end that reads as a box."""
        import bmesh
        W, A, ax, az = s.AW * .95, s.AL, s.ax, s.az; o = s.B(f'lowerarm_{d}', 'forearm', (A * .5, W, W), (sg * (ax + A * .75), 0, az), m); me = o.data; b = bmesh.new(); b.from_mesh(me); X = A * .25; cut = A * .11
        bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(sg * (X - cut), 0, 0), plane_no=(1, 0, 0))
        for v in b.verts:
            if v.co.x * sg > X - .001: v.co.y *= s.HA * .92 / W; v.co.z *= s.HA * .74 / W
        b.normal_update(); b.to_mesh(me); b.free(); return o

    def legs(s):
        G = s.look['legs']; k = G.get('k', 'pants'); W, L, kn, lx = s.LW, s.L, s.knee, s.lx; bare = cloth(G['tights']) if G.get('tights') is not None else s.skin; m = cloth(G['m']) if G.get('m') is not None else bare
        for d, sg in (('l', 1), ('r', -1)):
            x = sg * lx; up, lo = (m, m) if k == 'pants' else (bare, bare); long = k == 'shorts' and G.get('len', 0) > .98; up = m if long else up; s.B(f'thigh_{d}', 'thigh', (W, W, L - kn + 0.03), (x, 0, (L + kn) / 2), up); s.B(f'calf_{d}', 'kneecap', (W * 0.98,) * 3 if kn - SH > W * 0.5 else (W * 0.98, W * 0.98, W * (.32 if long else .7)), (x, 0, kn + (W * .09 if long else 0)), m if long else lo, bevel=W * 0.26, seg=4); s.B(f'calf_{d}', 'calf', (W * 0.94, W * 0.94, kn - SH + 0.02), (x, 0, (kn + SH) / 2 + 0.01), lo)
            if k == 'pants' and not G.get('nocuff'): s.B(f'calf_{d}', 'pant_cuff', (W * (1.02 + G.get('flare', 0)), W * (1.02 + G.get('flare', 0)), 0.05), (x, 0, SH + 0.035), cloth(G.get('cuff', G['m'])), bevel=0.014)
            if k == 'shorts':
                h = (L - kn) * G.get('len', 0.78); s.B(f'thigh_{d}', 'shorts', (W + 0.045, W + 0.045, h), (x, 0, L - h / 2 + 0.01), m)
                if not G.get('nocuff'): s.B(f'thigh_{d}', 'shortshem', (W + 0.052, W + 0.052, 0.025), (x, 0, L - h + 0.03), cloth(G.get('cuff', G['m'])), bevel=0.008)
            if G.get('sock') is not None:
                h = min(G.get('sockh', 0.12), kn - SH - 0.03); sk = G['sock'][0 if sg > 0 else -1] if isinstance(G['sock'], list) else G['sock']; s.B(f'calf_{d}', 'sock', (W * 0.985, W * 0.985, h), (x, 0, SH + h / 2), cloth(sk), bevel=0.012); s.B(f'calf_{d}', 'socktop', (W * 1.0, W * 1.0, 0.025), (x, 0, SH + h), cloth((sk if isinstance(sk, int) else sk[0], 'rib')), bevel=0.008)
            if G.get('side') is not None: b = s.new('stripe'); [b.box((sg * (lx + W / 2 + 0.001) , dy, (L + kn) / 2 - 0.02), (0.008, 0.018, L - kn - 0.06), cloth(G['side']), 0.002) for dy in (-0.016, 0.016)]; s.put(b, f'thigh_{d}'); b = s.new('stripe2'); [b.box((sg * (lx + W * 0.47 + 0.001), dy, (kn + SH) / 2 + 0.01), (0.008, 0.018, kn - SH - 0.07), cloth(G['side']), 0.002) for dy in (-0.016, 0.016)]; s.put(b, f'calf_{d}')
            if G.get('cargo'): s.put(s.new('cargo'), f'thigh_{d}') if False else s.cargo(d, sg, cloth(G['m']))
            if G.get('patch') is not None and sg == G.get('ps', 1): b = s.new('patch'); b.box((x, -W * 0.49, kn + 0.02), (W * 0.6, 0.012, W * 0.6), cloth(G['patch']), 0.003); s.put(b, f'calf_{d}')
            if k == 'pants' and not G.get('plain'): b = s.new('jeanpocket'); b.box((x, W / 2 + 0.001, L - 0.1), (W * 0.5, 0.012, 0.09), m, 0.004); s.put(b, f'thigh_{d}')
            sk = G.get('sock'); s.B(f'foot_{d}', 'ankle', (W * .9, W * .9, min(W * .8, 2 * SH - .02)), (x, 0, SH), cloth((sk[0 if sg > 0 else -1] if isinstance(sk, list) else sk)) if sk is not None else s.shaftmat(sg) or lo, bevel=min(W, SH) * .24, seg=4); s.shoe(d, sg)      # closes the ankle when the foot points; inside a boot it has the boot's colour
        if G.get('belt') is not None:
            z = s.L + 0.075; w = s.width(z); f = min(s.fy(z), -s.TD / 2 * (s.look.get('taper') or (1, 1))[1]); by = s.TD / 2 * (s.look.get('taper') or (1, 1))[1]; b = s.new('beltline'); mb = surf(G['belt'], 0.45, coat=0.2); s.around(b, z, 0.011, 0.045, mb); b.box((0, f - 0.014, z), (0.07, 0.014, 0.055), surf(G.get('buckle', 0xd9b24c), 0.25, 1.0), 0.004); b.box((0, f - 0.020, z), (0.04, 0.008, 0.028), mb, 0.002); s.put(b, 'pelvis')

    def around(s, b, z, t, h, m):
        """Band round the waist that follows the belly instead of boxing it in."""
        tp = s.look.get('taper') or (1, 1, 1, 1); w = s.width(z); d = s.TD * tp[1]; f = s.fy(z); b.box((0, 0, z), (w + 2 * t, d + 2 * t, h), m, 0.006)
        if f < -d / 2 - 0.005: bw = s.TW * s.look['belly'][0]; b.box((0, (f - d / 2) / 2, z), (bw + 2 * t, -d / 2 - f + 2 * t, h), m, 0.006)

    def cargo(s, d, sg, m): b = s.new('cargo'); z = (s.L + s.knee) / 2 - 0.02; b.box((sg * (s.lx + s.LW / 2 + 0.008), 0, z), (0.035, s.LW * 0.66, 0.14), m, 0.008); b.box((sg * (s.lx + s.LW / 2 + 0.013), 0, z + 0.06), (0.036, s.LW * 0.7, 0.035), m, 0.006); s.put(b, f'thigh_{d}')

    def shaftmat(s, sg):
        S = s.look.get('shoe_l', s.look['shoes']) if sg > 0 else s.look['shoes']; c = S[1]
        if S[0] == 'web': return cloth((0xd8232f, 'web', 0x5c0a12, None, .075), rough=.6)
        if S[0] == 'plate': return cloth((c, 'metal'))
        return (surf(c, 0.5, coat=0.15) if not isinstance(c, tuple) else cloth(c)) if S[0] == 'boot' else None

    def shoe(s, d, sg):
        S = s.look.get('shoe_l', s.look['shoes']) if sg > 0 else s.look['shoes']; k, c = S[0], S[1]; c2 = S[2] if len(S) > 2 else 0xf2efe8; W = s.LW; x = sg * s.lx; f = -W / 2 - 0.09; bk = W / 2 + 0.012; w = W + 0.03; m = surf(c, 0.5, coat=0.15) if not isinstance(c, tuple) else cloth(c); m2 = surf(c2, 0.6); b = s.new('sole_' + d); bz = b.bz
        if k == 'sneaker':
            bz(x - w / 2 - 0.006, x + w / 2 + 0.006, f - 0.008, bk + 0.006, 0, 0.032, m2, 0.01); bz(x - w / 2, x + w / 2, f, bk, 0.024, 0.088, m, 0.02); bz(x - w * 0.36, x + w * 0.36, f - 0.004, f + 0.055, 0.026, 0.066, m2, 0.014); [b.box((x, f + 0.085 + 0.032 * i, 0.09), (w * 0.44, 0.011, 0.012), m2, 0.003) for i in range(3)]; bz(x - w * 0.2, x + w * 0.2, bk - 0.006, bk + 0.004, 0.05, 0.1, m2, 0.003); [b.box((x + q * (w / 2 + 0.001), -0.01, 0.058), (0.006, 0.075, 0.018), m2, 0.002, R=kit.rotx(0.45)) for q in (-1, 1)]
        elif k == 'boot':
            bz(x - w / 2 - 0.008, x + w / 2 + 0.008, f - 0.01, bk + 0.008, 0, 0.04, m2, 0.008); bz(x - w / 2, x + w / 2, f, bk, 0.034, 0.1, m, 0.02); bz(x - w * 0.42, x + w * 0.42, f - 0.006, f + 0.05, 0.036, 0.078, surf(shade(c, 0.75), 0.4), 0.014); [b.box((x + (i - 2) * w / 4.6, f - 0.012, 0.018), (0.018, 0.01, 0.03), m2, 0.002) for i in range(5)]
            t = s.new('shaft'); hh = 0.11; t.box((x, 0, SH + hh / 2 - 0.01), (W * 1.03, W * 1.03, hh), m, 0.014); t.box((x, 0, SH + hh - 0.012), (W * 1.06, W * 1.06, 0.022), surf(shade(c, 1.35), 0.6), 0.006); [t.box((x, -W * 0.52, SH + 0.012 + 0.024 * i), (W * 0.42, 0.012, 0.009), m2, 0.002) for i in range(4)]; s.put(t, f'calf_{d}')
        elif k == 'formal': bz(x - w / 2, x + w / 2, f - 0.006, bk, 0, 0.018, surf(0x1a1410, 0.6), 0.004); bz(x - w / 2 + 0.004, x + w / 2 - 0.004, f, bk - 0.004, 0.014, 0.084, surf(c, 0.22, coat=0.6), 0.026); bz(x - w / 2, x + w / 2, 0.02, bk, 0, 0.03, surf(0x1a1410, 0.6), 0.004); b.box((x, f + 0.075, 0.08), (w * 0.8, 0.012, 0.014), surf(shade(c, 0.6), 0.3), 0.003); [b.box((x, f + 0.10 + 0.022 * i, 0.086), (w * 0.3, 0.008, 0.008), m2, 0.002) for i in range(2)]
        elif k == 'slipper':
            bz(x - w / 2, x + w / 2, f, bk, 0, 0.026, m2, 0.01); bz(x - w / 2, x + w / 2, f, 0.01, 0.022, 0.092, cloth(c if isinstance(c, tuple) else (c, 'knit')), 0.024); fb = s.new('sockfoot'); fb.bz(x - W * 0.44, x + W * 0.44, -0.02, W / 2 - 0.006, 0.02, 0.098, s.skin if s.look['legs'].get('tights') is None else cloth(s.look['legs']['tights']), 0.016); s.put(fb, f'foot_{d}')
            if len(S) > 3 and S[3] == 'bunny': pk = surf(0xf7a8b8, 0.8); [b.box((x + q * w * 0.2, f + 0.03, 0.135), (0.032, 0.022, 0.1), cloth(c if isinstance(c, tuple) else (c, 'knit')), 0.008, R=kit.rotx(-0.35)) for q in (-1, 1)]; [b.box((x + q * w * 0.2, f + 0.0195, 0.133), (0.015, 0.012, 0.07), pk, 0.003, R=kit.rotx(-0.35)) for q in (-1, 1)]; [b.ball((x + q * w * 0.2, f - 0.002, 0.062), 0.011, surf(0x161616, 0.2), 8, 6) for q in (-1, 1)]; b.ball((x, f - 0.004, 0.045), 0.013, pk, 8, 6)
        elif k == 'sandal':
            fb = s.new('foot'); fb.bz(x - w / 2 + 0.012, x + w / 2 - 0.012, f + 0.014, bk - 0.006, 0.024, 0.084, cloth(s.look['legs']['sock'] if isinstance(s.look['legs'].get('sock'), (int, tuple)) else 0xffffff) if s.look['legs'].get('sock') is not None else s.skin, 0.02); s.put(fb, f'foot_{d}'); bz(x - w / 2, x + w / 2, f, bk, 0, 0.03, m2, 0.008); [b.bz(x - w / 2, x + w / 2, f + y, f + y + 0.034, 0.03, 0.09, m, 0.008) for y in (0.045, 0.125)]
        elif k == 'flat': bz(x - w / 2 + 0.004, x + w / 2 - 0.004, f, bk - 0.004, 0, 0.016, m2, 0.004); bz(x - w / 2 + 0.008, x + w / 2 - 0.008, f + 0.004, f + 0.1, 0.012, 0.07, m, 0.02); bz(x - w / 2 + 0.008, x + w / 2 - 0.008, f + 0.08, bk - 0.008, 0.012, 0.06, m, 0.012); b.box((x, f + 0.03, 0.072), (0.05, 0.03, 0.014), surf(c2, 0.4), 0.005); fb = s.new('foot'); fb.bz(x - W * 0.42, x + W * 0.42, f + 0.05, bk - 0.02, 0.02, 0.092, s.skin if s.look['legs'].get('tights') is None else cloth(s.look['legs']['tights']), 0.018); s.put(fb, f'foot_{d}')
        elif k == 'claw':
            bz(x - w * 0.62, x + w * 0.62, f - 0.05, bk + 0.01, 0, 0.1, m, 0.035); [b.box((x + (i - 1) * w * 0.4, f - 0.06, 0.03), (0.055, 0.07, 0.055), surf(c2, 0.3), 0.016) for i in range(3)]
        elif hasattr(s, 'sh_' + k): getattr(s, 'sh_' + k)(b, S, d, x, w, f, bk, m, m2)          # stars.py
        s.put(b, f'foot_{d}')

    # -- head
    def headblock(s):
        img = bpy.data.images.new(s.name + '_face', 8, 8, alpha=True); img.pixels[:] = [0.0] * 256; fm = blocky.face_mat(s.name, s.skin, img, dict(plate=2.4, gloom=1.9, cowl=.35).get(s.look.get('face', {}).get('helm'), 0)); s.arm['face_node'] = fm.name; HW, HD, HH = s.HW, s.HD, s.HH
        s.B('Head', 'head', (HW, HD, HH), (0, 0, s.chin + HH / 2), s.skin, front_mat=fm, bevel=min(HW, HH) * 0.09, seg=4); e = s.look.get('ears', 1.0)
        if e: inner = surf(shade(s.skinhex, 0.8), 0.6); b = s.new('ears'); [(b.box((sg * (HW / 2 + 0.018), 0.02, s.chin + HH * 0.47), (0.055, 0.1 * e, 0.12 * e), s.skin, 0.018), b.box((sg * (HW / 2 + 0.040), 0.012, s.chin + HH * 0.475), (0.014, 0.05 * e, 0.065 * e), inner, 0.005)) for sg in (-1, 1)]; s.put(b, 'Head')
        n = s.look.get('nose')
        if n: w, d, h, z = n; s.B('Head', 'nose', (HW * w, d, HH * h), (0, -HD / 2 - d * 0.42, s.chin + HH * z), blocky.skin_mat(s.name + '_n', shade(s.skinhex, 0.95)), bevel=min(HW * w, d, HH * h) * 0.34, seg=4); faces.LOOK[s.name]['nose'] = 'none'

    def hb(s, b, x0, x1, y0, y1, z0, z1, m=None, ch=0.018, R=None):
        """Hair box in head units: x, y from -1 to 1 across the head (y -1 = face), z 0 at the chin and 1 at the crown."""
        u, v = s.HW / 2, s.HD / 2; b.box(((x0 + x1) / 2 * u, (y0 + y1) / 2 * v, s.chin + (z0 + z1) / 2 * s.HH), (abs(x1 - x0) * u, abs(y1 - y0) * v, abs(z1 - z0) * s.HH), m or s.hair, ch, R=R)

    def cap_(s, b, top=1.12, side=0.55, back=0.35, front=0.86, sd=0.12):
        h = s.hb; h(b, -1.07, 1.07, -1.05, 1.08, 0.95, top); h(b, -1.07, 1.07, 0.96, 1.16, back, 1.02); [h(b, sg * 0.98, sg * (1 + sd), -0.30, 1.1, side, 1.02) for sg in (-1, 1)]
        if front: h(b, -1.06, 1.06, -1.14, -0.9, front, 1.05)

    def curls(s, b, n, r, zone, m=None):
        """Loose cubes scattered over a zone (x0, x1, y0, y1, z0, z1) of the hair."""
        for _ in range(n): p = [s.rnd.uniform(zone[i], zone[i + 1]) for i in (0, 2, 4)]; q = r * s.rnd.uniform(0.75, 1.25); a = s.rnd.uniform(-0.5, 0.5); c = np.array([p[0] * s.HW / 2, p[1] * s.HD / 2, s.chin + p[2] * s.HH]); b.box(c, (q, q, q), m or s.hair, q * 0.2, R=kit.rotz(a) @ kit.rotx(s.rnd.uniform(-0.5, 0.5)))

    def haircut(s, k):
        b = s.new('hair'); h = lambda *a, **q: s.hb(b, *a, **q); C = s.cap_
        if k == 'short': C(b); [h(x, x + 0.44, -1.2, -0.75, 0.84 + 0.05 * (i % 2), 1.14 + 0.03 * i) for i, x in enumerate((-1.05, -0.62, -0.2, 0.22, 0.62))]
        elif k == 'part': C(b, front=0); h(-1.08, 0.35, -1.2, -0.7, 0.86, 1.2); h(0.35, 1.08, -1.14, -0.8, 0.94, 1.12); h(-1.06, 0.3, -0.8, 0.9, 1.05, 1.19)
        elif k == 'quiff': C(b, front=0, side=0.5); [h(x, x + 0.5, -1.22 + 0.05 * i, -0.2, 1.0, 1.42 - 0.05 * i, R=kit.rotx(-0.22)) for i, x in enumerate((-1.0, -0.52, -0.04, 0.46))]; h(-0.95, 0.95, -0.3, 0.9, 1.05, 1.22)
        elif k == 'fade': C(b, top=1.04, front=0, side=0.62, sd=0.045, back=0.45); h(-1.0, 1.0, -1.0, 0.95, 1.0, 1.52, ch=0.03); s.curls(b, 26, 0.05, (-0.9, 0.9, -0.95, 0.9, 1.5, 1.54))
        elif k == 'buzz': C(b, top=1.035, front=0.92, side=0.6, sd=0.035, back=0.42)
        elif k == 'bald': h(-1.04, 1.04, 0.92, 1.12, 0.34, 0.74); [h(sg * 0.98, sg * 1.12, -0.1, 1.08, 0.5, 0.74) for sg in (-1, 1)]
        elif k == 'comb': h(-1.04, 1.04, 0.92, 1.12, 0.34, 0.8); [h(sg * 0.98, sg * 1.12, -0.1, 1.08, 0.5, 0.8) for sg in (-1, 1)]; [h(-0.98, 0.98, -0.55 + 0.32 * i, -0.38 + 0.32 * i, 1.0, 1.035, ch=0.004) for i in range(4)]
        elif k == 'afro': C(b, top=1.35, side=0.42, sd=0.36, back=0.25, front=0.9); s.curls(b, 120, 0.095, (-1.32, 1.32, -0.75, 1.35, 1.0, 1.52)); s.curls(b, 46, 0.09, (-1.38, -1.18, -0.3, 1.3, 0.4, 1.3)); s.curls(b, 46, 0.09, (1.18, 1.38, -0.3, 1.3, 0.4, 1.3)); s.curls(b, 50, 0.09, (-1.3, 1.3, 1.15, 1.42, 0.3, 1.3)); s.curls(b, 26, 0.08, (-1.15, 1.15, -1.12, -0.95, 0.98, 1.3))
        elif k == 'curly': C(b, top=1.14, front=0.9, side=0.45); s.curls(b, 85, 0.075, (-1.1, 1.1, -1.05, 1.15, 1.08, 1.24)); s.curls(b, 26, 0.07, (-1.18, -1.02, -0.4, 1.1, 0.42, 1.1)); s.curls(b, 26, 0.07, (1.02, 1.18, -0.4, 1.1, 0.42, 1.1)); s.curls(b, 26, 0.07, (-1.05, 1.05, 1.02, 1.2, 0.35, 1.05))
        elif k == 'bob': C(b, side=0.06, back=0.06, front=0.78, sd=0.2, top=1.15); [h(sg * 0.86, sg * 1.2, -1.02, -0.2, 0.1, 1.0) for sg in (-1, 1)]; [h(sg * 1.02, sg * 1.3, -1.0, 1.1, 0.02, 0.2) for sg in (-1, 1)]; h(-1.2, 1.2, 1.0, 1.28, 0.02, 0.2)
        elif k == 'long': C(b, side=0.02, back=-0.05, front=0, sd=0.17, top=1.13); h(-1.07, -0.25, -1.16, -0.85, 0.8, 1.1, R=kit.roty(0.12)); h(-0.2, 1.07, -1.16, -0.85, 0.84, 1.1, R=kit.roty(-0.1)); s.locks('lock', 0.95, 1.18, 0.10, 0.34)
        elif k == 'pony': C(b, side=0.5, back=0.4, front=0.88); h(-0.3, 0.3, 1.05, 1.4, 0.78, 1.0, m=surf(s.look['hair'][2] if len(s.look['hair']) > 2 else 0xe63946, 0.6)); s.tail('pony', 0, 1.42, 0.95, 0.34, 0.16)
        elif k == 'pigtails': C(b, side=0.45, back=0.3, front=0.8); [(h(sg * 1.1, sg * 1.32, 0.05, 0.4, 0.60, 0.80, m=surf(s.look['hair'][2] if len(s.look['hair']) > 2 else 0xe63946, 0.6)), s.tail('pig' + 'lr'[sg < 0], sg * 1.42, 0.22, 0.74, 0.25, 0.12)) for sg in (-1, 1)]
        elif k == 'bun': C(b, side=0.42, back=0.3, front=0.88); b.ball((0, s.HD * 0.32, s.crown + s.HS * 0.26), s.HS * 0.25, s.hair, 14, 9, 0.92); s.curls(b, 24, 0.05, (-0.42, 0.42, 0.35, 0.95, 1.28, 1.44)); h(-0.42, 0.42, 0.25, 0.95, 1.1, 1.17, m=surf(s.look['hair'][2] if len(s.look['hair']) > 2 else 0x5b3a8e, 0.6))
        elif k == 'lowbun': C(b, side=0.42, back=0.3, front=0); h(-1.06, 0.2, -1.12, -0.8, 0.9, 1.12); h(0.2, 1.06, -1.12, -0.8, 0.94, 1.12); h(-0.4, 0.4, 1.1, 1.55, 0.32, 0.66, ch=0.04)
        elif k == 'space': C(b, side=0.3, back=0.2, front=0.82); [(b.ball((sg * s.HW * 0.36, s.HD * 0.08, s.crown + s.HS * 0.22), s.HS * 0.2, s.hair, 12, 8), h(sg * 0.72 - 0.26, sg * 0.72 + 0.26, -0.1, 0.42, 1.08, 1.14, m=surf(0x2ec4b6, 0.6))) for sg in (-1, 1)]; [h(sg * 0.98, sg * 1.16, -0.95, -0.55, -0.05, 0.95) for sg in (-1, 1)]
        elif k == 'mohawk': C(b, top=1.02, front=0, side=0.62, sd=0.03, back=0.45); hot = hairmat(s.look['hair'][2]); [h(-0.17, 0.17, -1.05 + 0.33 * i, -0.75 + 0.33 * i, 0.98, 1.62 - 0.045 * abs(i - 2) ** 1.5, m=hot, R=kit.rotx(0.12 * (i - 2) * -1)) for i in range(7)]; [h(-0.15, 0.15, 1.0, 1.32 - 0.05 * i, 0.72 - 0.17 * i, 0.92 - 0.17 * i, m=hot) for i in range(3)]
        elif k == 'dreads': C(b, side=0.5, back=0.4, front=0.9, top=1.14); s.dreads()
        elif k == 'spiky':
            C(b, side=0.5, back=0.4, front=0); rn = s.rnd
            for i in range(30):
                a = rn.uniform(0, 2 * math.pi); e = rn.uniform(0.05, 1.35); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); ln = s.HS * rn.uniform(0.36, 0.6)
                if d.y < -0.35 and e < 0.75: continue
                p = Vector((d.x * s.HW * 0.5, d.y * s.HD * 0.5, s.crown - s.HH * 0.12 + d.z * 0.08)); b.bar(p, p + d * ln, s.HS * 0.13, s.hair, 4, r2=0.006)
        elif k == 'mullet': C(b, side=0.5, back=-0.1, front=0.92, top=1.2); h(-0.9, 0.9, -1.1, 0.9, 1.1, 1.32); s.locks('mul', 0.7, 1.15, 0.12, 0.16, sides=False)
        elif k == 'pompadour': C(b, front=0, side=0.5, sd=0.08); h(-0.98, 0.98, -1.3, 0.2, 1.02, 1.42, ch=0.05); h(-0.9, 0.9, -1.18, -0.1, 1.38, 1.6, ch=0.05); h(-0.95, 0.95, 0.1, 1.05, 1.04, 1.3, ch=0.03)
        elif k == 'bowl': C(b, side=0.5, back=0.4, front=0.76, sd=0.16, top=1.16); h(-1.16, 1.16, -1.2, 1.2, 0.74, 0.92)
        elif k == 'swoop': C(b, side=0.36, back=0.25, front=0); [h(-1.12 + 0.36 * i, -0.62 + 0.36 * i, -1.26 + 0.03 * i, -0.8, 0.56 + 0.075 * i, 1.16, R=kit.roty(0.16)) for i in range(5)]
        elif k == 'cornrows': C(b, top=1.03, front=0, side=0.55, sd=0.03, back=0.4); [h(-0.93 + 0.31 * i, -0.75 + 0.31 * i, -1.03, 1.05, 1.02, 1.09, ch=0.012) for i in range(7)]; [s.tail(f'cr{i}', x, 1.12, 0.5, 0.26, 0.045) for i, x in enumerate((-0.6, -0.2, 0.2, 0.6))]
        elif k == 'curlers':
            C(b, side=0.42, back=0.3, front=0.9, top=1.1); cm = [surf(c, 0.45) for c in (0xff5d8f, 0x4cc9f0, 0xffd166)]; u, v = s.HW / 2, s.HD / 2
            for i in range(4):
                for j in range(3): x = (-0.7 + 0.7 * j) * u; y = (-0.95 + 0.6 * i) * v; z = s.crown + 0.075; b.cyl((x, y, z), 0.044, u * 0.62, s.hair, 12, 'x'); [b.cyl((x + e * u * 0.31, y, z), 0.05, 0.02, cm[(i + j) % 3], 12, 'x') for e in (-1, 1)]; b.box((x, y, z + 0.044), (u * 0.5, 0.012, 0.008), cm[(i + j + 1) % 3], 0.002)
            [(b.cyl((sg * (u + 0.07), -0.02 + 0.13 * i, s.chin + s.HH * 0.78), 0.04, 0.12, s.hair, 12, 'y'), b.cyl((sg * (u + 0.07), -0.085 + 0.13 * i, s.chin + s.HH * 0.78), 0.047, 0.018, cm[i % 3], 12, 'y')) for sg in (-1, 1) for i in range(2)]
        elif k == 'mop':                                                         # Bix: thick fringe and a tuft that never lies flat
            C(b, top=1.17, side=0.42, back=0.18, front=0.86, sd=0.16); rn = s.rnd
            for i, (x, y, ln, ax_, ay) in enumerate([(-.62, -.55, .26, -.25, .35), (.05, -.62, .32, -.35, .05), (.62, -.5, .24, -.2, -.35), (-.35, .15, .28, .1, .3), (.42, .2, .30, .15, -.25), (0, .62, .24, .4, .1), (-.72, .5, .2, .3, .4), (.75, .62, .2, .3, -.4)]): h(x - .27, x + .27, y - .27, y + .27, 1.10, 1.12 + ln, ch=.022, R=kit.rotx(ax_) @ kit.roty(ay))
            [h(x, x + .47, -1.24 + .04 * (i % 2), -.9, .80 + .05 * ((i * 2) % 3), 1.12, ch=.018, R=kit.roty((-.1, .08, -.05, .1, .0)[i])) for i, x in enumerate((-1.1, -.68, -.24, .2, .62))]
        elif k == 'flattop': C(b, top=1.05, front=0, side=0.66, sd=0.05, back=0.5); h(-1.05, 1.05, -1.05, 1.05, 1.0, 1.22, ch=0.02); [h(-1.02 + .34 * i, -.72 + .34 * i, -1.06, 1.04, 1.215, 1.24 + .012 * (i % 2), ch=.006) for i in range(6)]
        elif k == 'none': pass
        elif hasattr(s, 'hc_' + k): getattr(s, 'hc_' + k)(b, h, C)                                # stars.py
        hats = {a if isinstance(a, str) else a[0] for a in s.look.get('acc', [])} & HATS
        if hats and b.v:                                                         # hair is pressed flat under a hat instead of poking through it
            for v in b.v:
                hi = v[:, 2] > s.crown - 0.17 * s.HH; v[hi, 0] = np.clip(v[hi, 0], -s.HW * 0.525, s.HW * 0.525); v[hi, 1] = np.clip(v[hi, 1], -s.HD * 0.528, s.HD * 0.535); np.minimum(v[:, 2], s.crown + 0.008 + 0.004 * (v[:, 0] / s.HW) ** 2, out=v[:, 2])
        if b.v: s.put(b, 'Head')

    def tail(s, nm, x, y, z, ln, w):
        """Hanging hair (ponytail, braid) from a point given in head units; swings."""
        cx, cy, h = x * s.HW / 2, y * s.HD / 2, w / 2; q = h * 0.55; o = [(cx - h, cy - q), (cx - q, cy - h), (cx + q, cy - h), (cx + h, cy - q), (cx + h, cy + q), (cx + q, cy + h), (cx - q, cy + h), (cx - h, cy + q)]; m = cloth((s.look['hair'][1], 'hair'), soft=True, rough=0.6, sheen=0.25); return s.flap(nm, 'Head', o, s.chin + z * s.HH, ln, m, 'hair', n=2 if ln > 0.2 else 1, flare=0.7 if w > 0.06 else 0.85, stiff=0.75, w0=2.4)

    def locks(s, nm, x1, y, t, ln, sides=True):
        m = cloth((s.look['hair'][1], 'hair'), soft=True, rough=0.6, sheen=0.25); u, v = s.HW / 2, s.HD / 2; a = x1 * u; y0 = y * v - 0.03; s.flap(nm + 'b', 'Head', [(-a, y0), (a, y0), (a, y0 + 0.055), (-a, y0 + 0.055)], s.chin + 0.03 * s.HH, ln, m, 'hair', n=2, flare=0.92, stiff=0.55)
        if sides: [s.flap(f'{nm}{d}', 'Head', ([(sg * u * 0.94, -0.1 * v), (sg * (u * 1.17), -0.1 * v), (sg * (u * 1.17), 0.8 * v), (sg * u * 0.94, 0.8 * v)])[::sg], s.chin + 0.06 * s.HH, ln * 0.32, m, 'hair', n=1, flare=0.9, stiff=0.3) for d, sg in (('l', 1), ('r', -1))]

    def dreads(s):
        n = 0
        for x, y in [(-1.12, -0.2 + 0.36 * i) for i in range(4)] + [(1.12, -0.2 + 0.36 * i) for i in range(4)] + [(-0.8 + 0.4 * i, 1.16) for i in range(5)]: s.tail(f'dr{n}', x, y, 0.82, 0.24 + 0.05 * (n % 3) + (0.1 if y > 1 else 0), 0.052); n += 1
