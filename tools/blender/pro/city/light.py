"""Day, dusk, night and rain for the whole city, with sky, haze, bloom and a vivid grade."""
import math, random
import bpy
from .kit import *
from .kit import _math, _mix, _noise, _smooth

MOODS = {   # sky zenith, sky horizon, sky strength, sun (watts, colour, height, azimuth, softness), clouds, stars, NIGHT, exposure, haze colour, haze amount
    'day': dict(top=0x2f7fe0, hor=0xc4e6ff, k=0.95, sun=(4.6, 0xffe9c4, 47, -148, 0.9), cloud=0.85, stars=0, night=0.0, exp=0.1, haze=0xa9d4ff, hz=0.3, sat=1.2, warm=1.0),
    'dusk': dict(top=0x3b4fa8, hor=0xff9d6c, k=0.75, sun=(2.6, 0xff9a55, 9, -112, 1.6), cloud=0.7, stars=0, night=0.55, exp=0.25, haze=0xffb08a, hz=0.4, sat=1.15, warm=1.0),
    'night': dict(top=0x0b1c52, hor=0x3557a8, k=1.25, sun=(1.5, 0x8fb4ff, 50, -128, 1.5), cloud=0.25, stars=1, night=2.0, exp=0.55, haze=0x2b4a96, hz=0.38, sat=1.14, warm=1.0),
    'rain': dict(top=0x1b2b52, hor=0x4a638f, k=1.0, sun=(0.8, 0x9dbcff, 60, -128, 8.0), cloud=0.0, stars=0, night=2.0, exp=0.55, haze=0x47659f, hz=0.62, sat=1.12, warm=1.0),
}


def sky(m):
    sc = bpy.context.scene; w = bpy.data.worlds.get('citysky') or bpy.data.worlds.new('citysky'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links
    out = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); L.new(bg.outputs[0], out.inputs[0]); d = N.new('ShaderNodeTexCoord').outputs['Generated']; s = N.new('ShaderNodeSeparateXYZ'); L.new(d, s.inputs[0]); z = s.outputs[2]
    f = _math(nt, 'POWER', _math(nt, 'MAXIMUM', z, 0.0), 0.55); c = _mix(nt, f, lin(m['hor']), lin(m['top']))
    if m['cloud']:                                                            # soft cumulus, projected on a flat layer
        zz = _math(nt, 'ADD', _math(nt, 'MAXIMUM', z, 0.0), 0.12); v = N.new('ShaderNodeCombineXYZ'); L.new(_math(nt, 'DIVIDE', s.outputs[0], zz), v.inputs[0]); L.new(_math(nt, 'DIVIDE', s.outputs[1], zz), v.inputs[1]); n = _noise(nt, 1.15, 7, 0.55, v.outputs[0]); a = _smooth(nt, n, 0.52, 0.68); a = _math(nt, 'MULTIPLY', a, _smooth(nt, z, 0.02, 0.22)); sh = _smooth(nt, _noise(nt, 1.15, 3, 0.5, v.outputs[0]), 0.45, 0.75)
        hi = tuple(min(1.6, 1.5 * x + 0.35 * m['cloud']) for x in lin(m['hor'])); lo = tuple(0.62 * x + 0.1 * m['cloud'] for x in lin(m['hor'])); c = _mix(nt, _math(nt, 'MULTIPLY', a, m['cloud'] if m['cloud'] > 0.5 else 0.5), c, _mix(nt, sh, hi, lo))
    if m['stars']:
        vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 170; L.new(d, vo.inputs['Vector']); st = _math(nt, 'MULTIPLY', _math(nt, 'LESS_THAN', vo.outputs['Distance'], 0.055), _smooth(nt, z, 0.05, 0.35)); c = _mix(nt, st, c, (2.2, 2.3, 2.6))
    L.new(c, bg.inputs[0]); bg.inputs[1].default_value = m['k']


def rain(cam, n=2600, seed=1):
    """Falling streaks in front of the camera and splash rings on the ground."""
    from mathutils import Vector
    o = bpy.data.objects.get('rain')
    if o: bpy.data.objects.remove(o)
    rng = np.random.default_rng(seed); b = Batch('rain'); m = plain('raindrop', (0.75, 0.86, 1.0), 0.1, vary=0); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Alpha'].default_value = 0.2; p.inputs['Emission Color'].default_value = (0.65, 0.8, 1, 1); p.inputs['Emission Strength'].default_value = 0.35
    M = cam.matrix_world; q = cam.data; hh = 12.0 / q.lens; hw = hh * bpy.context.scene.render.resolution_x / bpy.context.scene.render.resolution_y; d = 2.0 + 26 * rng.random(n) ** 0.7; u = rng.uniform(-1.1, 1.1, n) * hw * d; v = rng.uniform(-1.1, 1.1, n) * hh * d; R = np.array(M.to_3x3()); T = np.array(M.translation); P = np.stack([u, v, -d], 1) @ R.T + T; sl = np.array([0.07, 0.02, -1.0]); L = rng.uniform(0.22, 0.5, n)
    side = np.cross(sl, R[:, 2]); side /= np.linalg.norm(side); w = (0.0011 + 0.00024 * d)[:, None] * side; V = np.stack([P - w, P + w, P + w + sl * L[:, None], P - w + sl * L[:, None]], 1).reshape(-1, 3); keep = np.repeat(P[:, 2] + sl[2] * L > 0.1, 4); V = V[keep]; b._add(V, np.tile(R[:, 2], (len(V), 1)), np.arange(len(V)).reshape(-1, 4), [], m)
    ring = plain('splash', (0.8, 0.9, 1), 0.1, vary=0); ring.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.3
    a = np.arctan2(-R[1, 2], -R[0, 2])
    for _ in range(420):
        r = 3 + 24 * rng.random(); t = a + rng.uniform(-0.75, 0.75) * 0.8; x, y = T[0] + r * math.cos(t), T[1] + r * math.sin(t); s = rng.uniform(0.02, 0.07); zz = 0.012 if abs(y) < 5.9 else 0.17; b.lathe((x, y, zz), [(s, 0), (s * 0.86, 0.002)], ring, 12, caps=False); b.lathe((x, y, zz), [(s * 0.5, 0), (s * 0.4, 0.002)], ring, 10, caps=False); [b.ball((x + rng.uniform(-1, 1) * s * 0.7, y + rng.uniform(-1, 1) * s * 0.7, zz + rng.uniform(0.01, 0.06)), rng.uniform(0.003, 0.007), ring, 5, 3) for _k in range(4)]
    b.done(coll='fx').name = 'rain'


def apply(mood, haze=1.0, az=None, glow=1.0, out=1.0):
    """out: strength of sun and sky. Seen from a lamp-lit room the street needs more than on the street itself, or a sunny day looks like dusk."""
    m = dict(MOODS[mood]); m['k'] *= out; m['sun'] = (m['sun'][0] * out, *m['sun'][1:]); m['hz'] *= haze; m['glow'] = glow; sc = bpy.context.scene; switch('NIGHT', min(1.0, m['night'])); switch('WET', 1.0 if mood == 'rain' else 0.0); sky(m)
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and 'w' in o:
            on = (not o['night']) or m['night'] > 0; o.hide_render = not on; o.data.energy = o['w'] * (m['night'] if o['night'] else (0.5 + 0.5 * min(1.0, m['night'])))
    s = bpy.data.objects.get('citysun')
    if s is None: s = bpy.data.objects.new('citysun', bpy.data.lights.new('citysun', 'SUN')); put(s, 'lights')
    e, c, h, az0, ang = m['sun']; az = az0 if az is None else az; s.data.energy = e; s.data.color = lin(c); s.data.angle = math.radians(ang); s.rotation_euler = (math.radians(90 - h), 0, math.radians(az + 90 + 180))
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = m['exp']; grade(m, mood)
    if mood != 'rain' and bpy.data.objects.get('rain'): bpy.data.objects.remove(bpy.data.objects['rain'])
    for r in bpy.data.objects:
        if r.name.startswith('wiper') and r.parent and r.type == 'MESH' and mood != 'rain': r.rotation_euler[2] = math.radians(3)


def grade(m, mood):
    """Compositor: distance haze, bloom around lamps, saturation."""
    sc = bpy.context.scene; vl = sc.view_layers[0]; vl.use_pass_z = True; vl.use_pass_mist = False
    g = bpy.data.node_groups.get('citygrade')
    if g: bpy.data.node_groups.remove(g)
    g = bpy.data.node_groups.new('citygrade', 'CompositorNodeTree'); sc.compositing_node_group = g; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); N = g.nodes; L = g.links; sc.render.use_compositing = True
    rl = N.new('CompositorNodeRLayers'); out = N.new('NodeGroupOutput'); z = rl.outputs['Depth']
    f = _math(g, 'SUBTRACT', 1.0, _math(g, 'EXPONENT', _math(g, 'MULTIPLY', _math(g, 'MAXIMUM', _math(g, 'SUBTRACT', z, 25.0), 0.0), -1 / 130.0)))          # by depth, not the mist pass: that one is noisy behind glass
    a = _math(g, 'MULTIPLY', _math(g, 'MULTIPLY', f, m['hz']), _math(g, 'LESS_THAN', z, 5000.0))
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(a, mx.inputs[0]); L.new(rl.outputs['Image'], mx.inputs[6]); mx.inputs[7].default_value = (*[x * (1.0 if mood == 'day' else 0.75) for x in lin(m['haze'])], 1); im = mx.outputs[2]
    gl = N.new('CompositorNodeGlare'); L.new(im, gl.inputs['Image'])
    for k, v in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', 1.6 if m['night'] else 3.0), ('Strength', 0.32 * m['glow'] if m['night'] else 0.08), ('Size', 0.55), ('Saturation', 1.0)):
        if k in gl.inputs:
            try: gl.inputs[k].default_value = v
            except Exception as e: print('glare', k, e)
    hs = N.new('CompositorNodeHueSat'); L.new(gl.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = m['sat']; L.new(hs.outputs[0], out.inputs[0])
