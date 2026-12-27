"""Things the cast wears and carries. x_<name>() methods are listed in a look's 'acc'; hand props are held(...) objects."""
import math
from mathutils import Matrix, Vector
import bpy, numpy as np
import blocky, faces, hands
from city import kit
from figure import Fig, surf, cloth, shade, SH
from stars import StarWear

FIST = {'r': Matrix(((0, 1, 0), (0, 0, -1), (-1, 0, 0))), 'l': Matrix(((0, -1, 0), (0, 0, -1), (1, 0, 0)))}   # prop axes (x, front, up) -> fist: up = thumb, front = fingers


class Actor(StarWear, Fig):
    # ---------------------------------------------------------------- hats
    def x_cap(s, c=0xe63946, back=False, tilt=0.0, logo=None, brim=None):
        b = s.new('cap'); m = cloth(c) if isinstance(c, tuple) else cloth((c,)); mb = cloth(brim) if brim is not None else m; h = s.hb; h(b, -1.12, 1.12, -1.1, 1.14, 0.9, 1.1, m, 0.03); h(b, -1.02, 1.02, -1.0, 1.04, 1.06, 1.24, m, 0.05); b.ball((0, 0, s.crown + s.HH * 0.245), 0.016, mb, 8, 6)
        sg = 1 if back else -1; h(b, -0.82, 0.82, sg * 1.1, sg * 1.75, 0.9, 0.955, mb, 0.01); s.put(b, 'Head', M=s.tilt(tilt))
        if logo: s.text(logo, 0.06, surf(0xffffff, 0.5), (0, -s.HD / 2 * 1.1 - 0.004, s.crown + 0.02), 'Head')

    def tilt(s, deg, ax='Y'): p = Vector((0, 0, s.crown)); return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-p)

    def x_beanie(s, c=0x2a9d8f, pom=None, c2=None):
        b = s.new('beanie'); h = s.hb; m = cloth((c, 'knit')); h(b, -1.1, 1.1, -1.1, 1.14, 0.96, 1.30, m, 0.055); h(b, -0.8, 0.8, -0.8, 0.84, 1.26, 1.38, m, 0.04); h(b, -1.17, 1.17, -1.17, 1.2, 0.86, 1.04, cloth((c2 or shade(c, 0.8), 'rib')), 0.02); s.put(b, 'Head')
        if pom is not None: b = s.new('pom'); [b.box((s.rnd.uniform(-0.03, 0.03), s.rnd.uniform(-0.03, 0.03), s.crown + s.HH * 0.44 + s.rnd.uniform(-0.025, 0.03)), (0.055,) * 3, cloth(pom), 0.012, R=kit.rotz(i) @ kit.rotx(i * 1.7)) for i in range(12)]; s.put(b, 'Head')

    def x_toque(s, h_=0.42):
        b = s.new('toque'); w = cloth((0xfbfaf6,), rough=0.75); r = s.HW * 0.55; z = s.crown - 0.05; b.lathe((0, 0, z), [(r, 0), (r + 0.004, 0.10), (r - 0.004, 0.105)], w, 28); n = 14
        for i in range(n): a = 2 * math.pi * i / n; p = (math.cos(a) * r * 0.90, math.sin(a) * r * 0.90); q = (math.cos(a) * r * 1.18, math.sin(a) * r * 1.18); b.bar((*p, z + 0.09), (*q, z + h_ * 0.82), 0.042, w, 8, r2=0.062); b.ball((*q, z + h_ * 0.82), 0.066, w, 10, 7)
        b.smooth_lathe((0, 0, z + h_ * 0.80), [(r * 1.18, 0.0), (r * 1.12, 0.06), (r * 0.8, 0.09), (0.001, 0.10)], w, 24); b.lathe((0, 0, z + 0.08), [(r * 0.9, 0), (r * 1.1, h_ * 0.74)], w, 24, caps=False); s.put(b, 'Head')

    def x_garrison(s, c=0xfbfaf6, c2=0xc62828):
        b = s.new('garrison'); m = cloth(c); m2 = cloth(c2); W, D = s.HW * 0.46, s.HD * 0.66; z = s.crown - 0.022; P = [(-D, 0), (D, 0), (D * 0.92, 0.10), (0, 0.155), (-D * 0.92, 0.10)]
        for sg in (-1, 1): b.prism([(x, y) for x, y in P], 0, 0.02, m, R=kit.rotz(math.pi / 2) @ kit.rotx(math.pi / 2) , off=(sg * 0.05 - 0.01, 0, z)); b.box((sg * 0.075, 0, z + 0.035), (0.022, D * 2.02, 0.07), m, 0.006); b.box((sg * 0.0765, 0, z + 0.06), (0.022, D * 2.03, 0.014), m2, 0.003)
        b.box((0, 0, z + 0.006), (0.18, D * 1.98, 0.02), m, 0.006); s.put(b, 'Head', M=s.tilt(6))

    def x_boater(s, band=0xd62828):
        b = s.new('boater'); m = cloth((0xecd9a0, 'check', 0xdfc684, None, 0.022), rough=0.7); r = s.HW * 0.58; z = s.crown - 0.03; b.lathe((0, 0, z), [(r * 1.62, 0), (r * 1.62, 0.018), (r, 0.02)], m, 32); b.lathe((0, 0, z), [(r, 0.0), (r, 0.125), (r - 0.012, 0.135)], m, 32); b.lathe((0, 0, z + 0.022), [(r + 0.005, 0), (r + 0.005, 0.055)], cloth((band, 'h', 0xffffff, None, 0.036)), 32, caps=False); b.box((r + 0.008, 0, z + 0.05), (0.02, 0.09, 0.05), cloth(band), 0.006); s.put(b, 'Head', M=s.tilt(-8))

    def x_tophat(s, c=0x1b1524, band=0x9d1f45, h_=0.33):
        b = s.new('tophat'); m = surf(c, 0.32, coat=0.35); r = s.HW * 0.52; z = s.crown - 0.02; b.smooth_lathe((0, 0, z), [(r * 0.9, 0.012), (r * 1.4, 0.0), (r * 1.52, 0.012), (r * 1.54, 0.028), (r * 1.4, 0.026), (r, 0.022)], m, 32); b.smooth_lathe((0, 0, z), [(r, 0.015), (r * 0.94, h_ * 0.45), (r * 1.08, h_ * 0.97), (r * 1.06, h_)], m, 32); b.lathe((0, 0, z + h_ - 0.004), [(r * 1.06, 0), (r * 0.2, 0.004)], m, 32); b.lathe((0, 0, z + 0.024), [(r * 1.012, 0), (r * 0.99, 0.055)], cloth(band), 32, caps=False); s.put(b, 'Head', M=s.tilt(7))

    def x_police(s, c=0x16213e):
        b = s.new('policecap'); m = cloth(c); bl = surf(0x0b0d14, 0.12, coat=0.8); r = s.HW * 0.56; z = s.crown - 0.045; b.lathe((0, 0, z), [(r, 0), (r, 0.075)], cloth(shade(c, 0.7)), 28); b.smooth_lathe((0, 0.01, z + 0.07), [(r, 0), (r * 1.28, 0.055), (r * 1.3, 0.085), (r * 1.05, 0.12), (0.001, 0.13)], m, 28, ); b.lathe((0, 0, z + 0.012), [(r + 0.004, 0), (r + 0.004, 0.018)], surf(0xd9b24c, 0.3, 1.0), 28, caps=False)
        b.box((0, -r * 1.12, z + 0.0), (r * 1.55, r * 0.72, 0.016), bl, 0.007, R=kit.rotx(0.32)); s.star(b, (0, -r * 1.2, z + 0.115), 0.045, surf(0xe6c35c, 0.22, 1.0), -0.35); s.put(b, 'Head')

    def star(s, b, c, r, m, rx=0.0, n=5):
        P = [((r if i % 2 == 0 else r * 0.45) * math.sin(math.pi * i / n), (r if i % 2 == 0 else r * 0.45) * math.cos(math.pi * i / n)) for i in range(2 * n)]; b.prism(P[::-1], 0, 0.012, m, R=kit.rotx(math.pi / 2 + rx), off=c)

    def x_helmet(s, c=0xc6e600, c2=0x1c1c1c):
        b = s.new('helmet'); m = surf(c, 0.25, coat=0.7); k = surf(c2, 0.6); h = s.hb; h(b, -1.16, 1.16, -1.2, 1.24, 0.88, 1.18, m, 0.045); h(b, -0.98, 0.98, -1.0, 1.1, 1.14, 1.36, m, 0.055); [h(b, x - 0.09, x + 0.09, -1.02, 1.0, 1.32, 1.375, k, 0.008) for x in (-0.55, 0, 0.55)]; h(b, -1.18, 1.18, -1.22, 1.26, 0.86, 0.92, k, 0.012); h(b, -0.8, 0.8, -1.42, -1.1, 0.9, 0.95, k, 0.01)
        [h(b, sg * 1.02, sg * 1.09, -0.42, -0.24, -0.02, 0.9, k, 0.003) for sg in (-1, 1)]; h(b, -1.08, 1.08, -0.42, -0.24, -0.045, -0.01, k, 0.003); h(b, -0.16, 0.16, -0.48, -0.18, -0.07, 0.0, k, 0.006); s.put(b, 'Head')

    def x_hardhat(s, c=0xffb703):
        b = s.new('hardhat'); m = surf(c, 0.28, coat=0.6); r = s.HW * 0.60; z = s.crown - 0.055; b.smooth_lathe((0, 0, z), [(r, 0), (r * 0.99, 0.06), (r * 0.8, 0.135), (r * 0.42, 0.175), (0.001, 0.18)], m, 28); b.lathe((0, 0, z), [(r * 1.12, 0), (r * 1.12, 0.012), (r, 0.018)], m, 28); b.box((0, -r * 1.15, z + 0.006), (r * 1.3, r * 0.5, 0.014), m, 0.006); [b.box((x, 0.0, z + 0.152), (0.028, r * 1.2, 0.03), m, 0.01) for x in (-0.07, 0, 0.07)]; s.put(b, 'Head')

    def x_sunhat(s, c=0xe6cf96, band=0x5a8f3c, w=1.95):
        b = s.new('sunhat'); m = cloth((c, 'check', shade(c, 0.9), None, 0.02), rough=0.75); r = s.HW * 0.57; z = s.crown - 0.05; b.smooth_lathe((0, 0, z), [(r * 0.95, 0.025), (r * 1.4, 0.012), (r * w, -0.028), (r * w * 0.995, -0.016), (r * 1.4, 0.028), (r, 0.045)], m, 32); b.smooth_lathe((0, 0, z), [(r, 0.02), (r * 0.96, 0.09), (r * 0.72, 0.155), (0.001, 0.165)], m, 28); b.lathe((0, 0, z + 0.034), [(r * 1.006, 0), (r * 0.99, 0.04)], cloth(band), 28, caps=False); s.put(b, 'Head')

    def x_bucket(s, c=0x90be6d): b = s.new('bucket'); m = cloth(c); r = s.HW * 0.6; z = s.crown - 0.075; b.lathe((0, 0, z), [(r, 0.04), (r * 0.86, 0.17), (r * 0.8, 0.18)], m, 24); b.smooth_lathe((0, 0, z), [(r * 0.98, 0.05), (r * 1.42, -0.03), (r * 1.42, -0.018), (r, 0.07)], m, 24); s.put(b, 'Head')

    def x_newsboy(s, c=(0x6b6256, 'plaid', 0x4a4238, 0xa89a80, 0.05)): b = s.new('newsboy'); m = cloth(c); h = s.hb; h(b, -1.24, 1.24, -1.2, 1.28, 1.0, 1.17, m, 0.05); h(b, -1.08, 1.08, -1.08, 1.1, 0.92, 1.03, m, 0.02); h(b, -0.75, 0.75, -1.5, -1.0, 0.95, 1.0, m, 0.012, R=kit.rotx(0.2)); b.ball((0, 0, s.crown + s.HH * 0.18), 0.02, m, 8, 6); s.put(b, 'Head')

    def x_beret(s, c=0xb3202c): b = s.new('beret'); m = cloth((c, 'knit')); r = s.HW * 0.56; b.smooth_lathe((0.05, 0.02, s.crown + 0.01), [(r * 0.86, 0), (r * 1.3, 0.04), (r * 1.28, 0.085), (r * 0.8, 0.12), (0.001, 0.125)], m, 26); b.lathe((0, 0, s.crown - 0.02), [(r * 0.94, 0), (r * 0.94, 0.04)], cloth(shade(c, 0.75)), 26); b.cyl((0.05, 0.02, s.crown + 0.15), 0.008, 0.04, m, 8); s.put(b, 'Head', M=s.tilt(12))

    def x_visor(s, c=0xffffff): b = s.new('visor'); m = cloth(c); h = s.hb; h(b, -1.14, 1.14, -1.14, 1.2, 0.9, 1.0, m, 0.012); h(b, -0.95, 0.95, -1.85, -1.05, 0.9, 0.945, surf(0x3fc1c9, 0.15, coat=0.7), 0.01); s.put(b, 'Head')

    def x_turban(s, c=0xe07a1f):
        b = s.new('turban'); m = cloth(c); m2 = cloth(shade(c, 0.88)); u, v = s.HW / 2, s.HD / 2; b.smooth_lathe((0, 0.01, s.crown - 0.06), [(u * 1.2, 0), (u * 1.38, 0.07), (u * 1.36, 0.15), (u * 1.05, 0.225), (u * 0.5, 0.262), (0.001, 0.27)], m, 28)
        for i in range(6):                                                       # layered folds that cross over the forehead
            for sg in (-1, 1): f = 1.17 + 0.10 * min(i, 2) - 0.07 * max(0, i - 2); s.hb(b, -f, f, -f * 1.04, f, 0.86 + 0.085 * i, 0.985 + 0.085 * i, m if (i + sg) % 2 else m2, 0.022, R=kit.roty(sg * (0.13 - 0.012 * i)))
        s.hb(b, -0.16, 0.16, -1.36, -1.1, 0.96, 1.36, m, 0.02); s.put(b, 'Head')

    def x_hijab(s, c=0x3a7ca5):
        b = s.new('hijab'); m = cloth(c); h = s.hb; h(b, -1.14, 1.14, -1.14, 1.2, 0.95, 1.13, m, 0.05); h(b, -1.12, 1.12, 0.9, 1.24, -0.12, 1.0, m, 0.04); [h(b, sg * 0.96, sg * 1.17, -1.1, 1.1, -0.12, 1.02, m, 0.03) for sg in (-1, 1)]; h(b, -1.1, 1.1, -1.12, 1.1, -0.17, -0.005, m, 0.03); [h(b, sg * 0.78, sg * 1.04, -1.15, -0.95, 0.02, 1.0, m, 0.02) for sg in (-1, 1)]; s.put(b, 'Head')
        w = s.HW * 0.62; y = s.fy(s.top - 0.05); ms = cloth(c, soft=True); s.flap('scarf_f', 'spine_02', [(-w, y - 0.028), (w, y - 0.028), (w, y - 0.006), (-w, y - 0.006)], s.top + 0.05, 0.27, ms, 'chest', n=2, flare=0.72, stiff=0.35); b = s.new('wrap'); b.box((0, 0, s.top + 0.02), (s.HW * 1.12, s.HD * 1.14, 0.075), m, 0.025); s.put(b, 'spine_02')

    def x_headband(s, c=0xd62828, c2=0xffffff, tails=False, z=0.90):
        b = s.new('band'); h = s.hb; h(b, -1.15, 1.15, -1.17, 1.22, z - 0.07, z + 0.07, cloth(c), 0.012); h(b, -1.156, 1.156, -1.178, 1.226, z - 0.017, z + 0.017, cloth(c2), 0.004); 
        if tails: h(b, -0.16, 0.16, 1.18, 1.36, z - 0.08, z + 0.08, cloth(c), 0.015)
        s.put(b, 'Head')
        if tails: m = cloth(c, soft=True); y = s.HD / 2 * 1.32; [s.flap(f'bt{i}', 'Head', [(x - 0.028, y), (x + 0.028, y), (x + 0.028, y + 0.014), (x - 0.028, y + 0.014)], s.chin + z * s.HH, 0.3 + 0.06 * i, m, 'hair', n=2, stiff=1.0, w0=1.8) for i, x in enumerate((-0.035, 0.035))]

    def x_hairband(s, c=0xffd166): b = s.new('hairband'); h = s.hb; h(b, -1.12, 1.12, -0.62, -0.36, 1.08, 1.2, surf(c, 0.4), 0.012); [h(b, sg * 1.06, sg * 1.26, -0.62, -0.36, 0.42, 1.2, surf(c, 0.4), 0.012) for sg in (-1, 1)]; s.put(b, 'Head')

    # ---------------------------------------------------------------- face pieces
    def eye(s, sg=1): L = faces.LOOK[s.name]; return sg * (0.5 - L['eye_x']) * s.HW, s.chin + (1 - L['eye_y']) * s.HH, L['eye_r'] * s.HW

    def x_glasses(s, c=0x1a1a1a, k='round', size=1.35, chain=None, lens=None, z=0.0, on='eyes'):
        """Frames you can see the eyes through; `dark` lenses hide them. The piece slides down the nose with rig.slide()."""
        b = s.new('glasses'); m = surf(c, 0.3, coat=0.4) if not isinstance(c, tuple) else surf(c[0], 0.22, 1.0); x, ez, r = s.eye(); r *= size; y = -s.HD / 2 - 0.022; n = 20; t = 0.0095; ez += z; x = max(x, r + 0.012)
        if on == 'head': ez = s.crown + r * 0.35; y -= 0.02
        gl = surf(lens, 0.08, coat=1.0) if lens is not None else None
        for sg in (-1, 1):
            if k == 'round': [b.bar((sg * x + r * math.cos(a), y, ez + r * math.sin(a)), (sg * x + r * math.cos(a + 2 * math.pi / n), y, ez + r * math.sin(a + 2 * math.pi / n)), t, m, 6) for a in [2 * math.pi * i / n for i in range(n)]]
            elif k == 'square': w, h = r * 1.02, r * 0.86; [b.box((sg * x + dx, y, ez + dz), d, m, 0.004) for dx, dz, d in ((0, h, (2 * w + 0.02, 0.016, 0.02)), (0, -h, (2 * w + 0.02, 0.016, 0.02)), (-w, 0, (0.02, 0.016, 2 * h)), (w, 0, (0.02, 0.016, 2 * h)))]
            elif k == 'cat': w, h = r * 1.02, r * 0.76; P = [(-w, h * 0.9), (w, h * 1.0), (w * 1.38, h * 1.5), (w * 0.95, -h * 0.55), (w * 0.4, -h), (-w * 0.6, -h), (-w, -h * 0.4)]; Q = [(sg * x + sg * p, y, ez + q) for p, q in P]; [b.bar(Q[i], Q[(i + 1) % len(Q)], 0.0115, m, 6) for i in range(len(Q))]
            elif k == 'shield': w, h = r * 1.22, r * 0.92; b.prism([(sg * x + p * w, q * h) for p, q in ((-0.95, -0.75), (-0.6, -1), (0.6, -1), (0.95, -0.7), (1, 0.85), (-1, 0.85))], 0, 0.02, gl, R=kit.rotx(math.pi / 2), off=(0, y + 0.006, ez)); b.box((sg * x, y - 0.004, ez + h * 0.86), (2 * w + 0.012, 0.024, 0.02), m, 0.005)
            if gl and k != 'shield': b.cyl((sg * x, y, ez), r * 0.98, 0.006, gl, 20, 'y')
            b.box((sg * (s.HW / 2 + 0.03), -0.01 - s.HD * 0.13, ez + r * 0.5), (0.012, s.HD * 0.74, 0.018), m, 0.004); b.box((sg * (x + r * 0.95 + s.HW / 2 + 0.03) / 2, y, ez + r * 0.5), (max(0.01, s.HW / 2 + 0.036 - x - r * 0.95), 0.014, 0.018), m, 0.004)
        b.box((0, y, ez + r * 0.18), (max(0.02, 2 * (x - r)), 0.016, 0.016), m, 0.004); o = s.put(b, 'Head'); o['slide'] = 1
        if chain is not None: b = s.new('chain'); mc = surf(chain, 0.25, 0.6); [b.ball((sg * (s.HW / 2 + 0.042 + 0.012 * math.sin(math.pi * i / 13)), -0.10 + 0.022 * i, ez + r * 0.4 - 0.23 * math.sin(math.pi * i / 13)), 0.0095, mc, 8, 5) for sg in (-1, 1) for i in range(14)]; s.put(b, 'Head')

    def x_shades(s, c=0x0c0c10, on='eyes', lens=0x0a0b10): s.x_glasses(c, 'shield', 1.42, lens=lens, on=on)

    def x_goggles(s, c=0x3b3b3b, lens=0x7ef29a):
        b = s.new('goggles'); x, _, r = s.eye(); r *= 1.25; z = s.chin + s.HH * 0.93; y = -s.HD / 2 - 0.05; [(b.cyl((sg * x, y, z), r, 0.07, surf(0xb87333, 0.3, 1.0), 20, 'y'), b.cyl((sg * x, y - 0.036, z), r * 0.8, 0.008, surf(lens, 0.08, coat=1.0, emit=0.25), 20, 'y'), b.cyl((sg * x, y + 0.03, z), r * 1.1, 0.03, surf(0x2a2a2a, 0.7), 20, 'y')) for sg in (-1, 1)]; b.box((0, y + 0.01, z), (0.05, 0.03, 0.03), surf(0xb87333, 0.3, 1.0), 0.006); s.hb(b, -1.13, 1.13, -1.08, 1.18, 0.87, 0.97, surf(c, 0.7), 0.01); s.put(b, 'Head')

    def x_mustache(s, k='walrus', c=None):
        b = s.new('mustache'); m = kit_hair(c) if c is not None else s.hair; W = s.HW; y = -s.HD / 2 - 0.02; z = s.chin + s.HH * (1 - faces.LOOK[s.name]['mouth_y']) + s.HH * 0.095
        if k == 'walrus': [(b.box((sg * W * 0.12, y, z), (W * 0.27, 0.05, s.HH * 0.115), m, 0.016, R=kit.roty(sg * 0.26)), b.box((sg * W * 0.265, y + 0.004, z - s.HH * 0.045), (W * 0.11, 0.045, s.HH * 0.1), m, 0.014, R=kit.roty(sg * 0.6))) for sg in (-1, 1)]
        elif k == 'waxed':
            for sg in (-1, 1): P = [(0.0, 0.0, 0.017), (0.10, -0.012, 0.019), (0.20, 0.0, 0.015), (0.27, 0.04, 0.011), (0.29, 0.09, 0.008), (0.26, 0.125, 0.005)]; [b.bar((sg * P[i][0] * W, y, z + P[i][1] * W), (sg * P[i + 1][0] * W, y, z + P[i + 1][1] * W), P[i][2], m, 8, r2=P[i + 1][2]) for i in range(len(P) - 1)]
        elif k == 'pencil': [b.box((sg * W * 0.09, y + 0.008, z - 0.01), (W * 0.17, 0.022, 0.018), m, 0.006, R=kit.roty(sg * 0.18)) for sg in (-1, 1)]
        elif k == 'dad': b.box((0, y, z), (W * 0.42, 0.04, s.HH * 0.085), m, 0.014)
        s.put(b, 'Head')

    def x_beard(s, k='full', c=None):
        b = s.new('beard'); m = kit_hair(c) if c is not None else s.hair; h = s.hb
        if k == 'full': h(b, -1.05, 1.05, -1.12, -0.2, -0.16, 0.10, m, 0.03); [h(b, sg * 0.78, sg * 1.06, -1.12, 0.0, 0.0, 0.56, m, 0.02) for sg in (-1, 1)]
        elif k == 'lumber': h(b, -1.06, 1.06, -1.2, -0.2, -0.36, 0.10, m, 0.04); h(b, -0.7, 0.7, -1.22, -0.3, -0.5, -0.3, m, 0.04); [h(b, sg * 0.72, sg * 1.07, -1.14, 0.0, 0.0, 0.58, m, 0.02) for sg in (-1, 1)]; [h(b, sg * 0.04, sg * 0.62, -1.15, -0.96, 0.29, 0.38, m, 0.014) for sg in (-1, 1)]
        elif k == 'sculpt': h(b, -1.03, 1.03, -1.06, -0.4, -0.04, 0.07, m, 0.012); [h(b, sg * 0.9, sg * 1.04, -1.05, -0.1, 0.0, 0.6, m, 0.01) for sg in (-1, 1)]; [h(b, sg * 0.52, sg * 0.6, -1.06, -0.98, 0.05, 0.36, m, 0.006) for sg in (-1, 1)]; h(b, -0.58, 0.58, -1.07, -0.98, 0.315, 0.365, m, 0.006)
        elif k == 'goatee': h(b, -0.26, 0.26, -1.14, -0.9, -0.12, 0.085, m, 0.02); h(b, -0.13, 0.13, -1.13, -0.95, -0.27, -0.08, m, 0.02)
        elif k == 'chin': h(b, -0.3, 0.3, -1.1, -0.92, -0.07, 0.075, m, 0.016)
        elif k == 'burns': [h(b, sg * 0.86, sg * 1.09, -1.05, -0.3, 0.16, 0.9, m, 0.016) for sg in (-1, 1)]
        s.put(b, 'Head')

    def x_earrings(s, c=0xe6b84c, k='hoop'):
        b = s.new('earrings'); m = surf(c, 0.2, 1.0) if k == 'hoop' else surf(c, 0.25, coat=0.6); z = s.chin + s.HH * 0.36
        for sg in (-1, 1):
            x = sg * (s.HW / 2 + 0.045)
            if k == 'hoop': r = 0.04; [b.bar((x, r * math.cos(a), z - r + r * math.sin(a)), (x, r * math.cos(a + 0.5236), z - r + r * math.sin(a + 0.5236)), 0.006, m, 6) for a in [i * 0.5236 for i in range(12)]]
            else: b.ball((x, 0.0, z), 0.017, m, 10, 7)
        s.put(b, 'Head')

    def x_headphones(s, c=0xe63946, neck=False):
        b = s.new('headphones'); m = surf(c, 0.35, coat=0.4); k = surf(0x1c1c22, 0.7); u = s.HW / 2 + 0.075
        if neck:
            r = s.HS * 0.36; z = s.top + 0.045; P = [(r * math.cos(a), r * math.sin(a) * 0.95 + 0.02) for a in [math.pi * (-0.12 + 1.24 * i / 14) for i in range(15)]]; [b.bar((*P[i], z), (*P[i + 1], z), 0.016, m, 8) for i in range(14)]; [(b.cyl((sg * r * 0.8, -s.TD / 2 * 0.62 - 0.02, z - 0.005), 0.06, 0.05, m, 18, 'y'), b.cyl((sg * r * 0.8, -s.TD / 2 * 0.62 + 0.015, z - 0.005), 0.055, 0.03, k, 18, 'y')) for sg in (-1, 1)]; s.put(b, 'spine_02'); return
        z = s.chin + s.HH * 0.47; H = s.crown + 0.09 - z; P = [(u * math.cos(a), H * math.sin(a) ** 0.7 if math.sin(a) > 0 else 0) for a in [math.pi * i / 16 for i in range(17)]]; [b.bar((P[i][0], 0.02, z + P[i][1]), (P[i + 1][0], 0.02, z + P[i + 1][1]), 0.015, m, 8) for i in range(16)]; [(b.cyl((sg * (u + 0.012), 0.02, z), 0.085, 0.05, m, 22, 'x'), b.cyl((sg * (u - 0.022), 0.02, z), 0.078, 0.04, k, 22, 'x'), b.cyl((sg * (u + 0.04), 0.02, z), 0.045, 0.012, surf(0xffffff, 0.3), 18, 'x')) for sg in (-1, 1)]; s.put(b, 'Head')

    def x_headset(s): b = s.new('headset'); k = surf(0x22242c, 0.5); u = s.HW / 2 + 0.06; z = s.chin + s.HH * 0.47; b.cyl((u, 0.0, z), 0.05, 0.04, k, 18, 'x'); P = [(u, -0.02, z - 0.03), (u + 0.01, -s.HD * 0.4, z - 0.09), (s.HW * 0.36, -s.HD / 2 - 0.05, z - 0.13)]; b.pipe(P, 0.0075, k); b.ball(P[-1], 0.021, surf(0x111111, 0.95), 10, 7); s.put(b, 'Head')

    def x_earpiece(s): s.hang('coil', [(s.HW / 2 + 0.05, 0.035, s.chin + s.HH * 0.45), (s.HW / 2 + 0.06, 0.09, s.chin + s.HH * 0.2), (s.HW * 0.42, s.TD * 0.36, s.top + 0.03)], 0xe8e8e8)

    def hang(s, nm, P, c, r=0.008, coil=True, bone='Head'):
        b = s.new(nm); P = [Vector(p) for p in P]; m = surf(c, 0.4); pts = []
        for i in range(len(P) - 1):
            d = P[i + 1] - P[i]; n = max(2, int(d.length / 0.012)); a = d.normalized(); u = a.orthogonal().normalized(); v = a.cross(u); pts += [P[i] + d * j / n + ((u * math.cos(j * 1.6) + v * math.sin(j * 1.6)) * r * 1.3 if coil else Vector()) for j in range(n)]
        b.pipe(pts, r * 0.55, m, 5); s.put(b, bone)

    def x_plaster(s): b = s.new('plaster'); m = surf(0xe9b98f, 0.8); y = -s.HD / 2 - 0.004; [b.box((s.HW * 0.31, y, s.chin + s.HH * 0.30), (0.09, 0.01, 0.028), m, 0.003, R=kit.roty(a)) for a in (0.5, -0.4)]; s.put(b, 'Head')

    def x_gum(s): b = s.new('gum'); b.ball((0, 0, 0), 0.075, surf(0xff7eb6, 0.18, coat=0.7), 20, 14); z = s.chin + s.HH * (1 - faces.LOOK[s.name]['mouth_y']); o = s.put(b, 'Head', prop=True, M=Matrix.Translation((0, -s.HD / 2 - 0.03, z))); o['gum'] = 1; o['keep'] = 1

    def x_pencil(s, c=0xf4b400): b = s.new('pencil'); x = s.HW / 2 + 0.055; z = s.chin + s.HH * 0.60; b.bar((x, -0.14, z + 0.012), (x, 0.09, z - 0.01), 0.009, surf(c, 0.4), 6); b.bar((x, -0.165, z + 0.0145), (x, -0.14, z + 0.012), 0.002, surf(0xe8c9a0, 0.7), 6, r2=0.009); b.cyl((x, 0.098, z - 0.011), 0.0095, 0.018, surf(0xf28b9b, 0.7), 8, 'y'); s.put(b, 'Head')

    # ---------------------------------------------------------------- on the body
    def x_apron(s, c=0xf3ead6, trim=None, bib=True, ln=0.42, stains=0, w=0.78, pocket=True):
        m = cloth(c); tm = cloth(trim) if trim is not None else m; b = s.new('apronbib'); W = s.TW * w; n = 8; zb = s.zat(0.10)
        if bib:
            for i in range(n):
                u0, u1 = s.zat(0.10 + 0.72 * i / n), s.zat(0.10 + 0.72 * (i + 1) / n); f0, f1 = s.fy(u0), s.fy(u1); h = u1 - u0; ww = W * (1 if i < n * 0.5 else 0.74); b.box((0, (f0 + f1) / 2 - 0.021, (u0 + u1) / 2), (ww, 0.014, math.hypot(h, f1 - f0) + 0.004), m, 0.002, R=kit.rotx(-math.atan2(f1 - f0, h)))
            zt = s.zat(0.82); [b.bar((sg * W * 0.32, s.fy(zt) - 0.02, zt - 0.01), (sg * s.HS * 0.33, s.fy(s.top - 0.01) * 0.55, s.top + 0.02), 0.011, tm, 6) for sg in (-1, 1)]; b.box((0, s.fy(zt - 0.01) - 0.025, zt - 0.006), (W * 0.75, 0.02, 0.026), tm, 0.004)
        by = s.TD / 2; z = s.zat(0.12); wd = s.width(z) / 2; s.around(b, z, 0.012, 0.035, tm); [b.box((sg * 0.045, by + 0.024, z - 0.045), (0.032, 0.012, 0.12), tm, 0.004, R=kit.roty(sg * -0.4)) for sg in (-1, 1)]; [b.box((sg * 0.05, by + 0.028, z + 0.006), (0.09, 0.02, 0.05), tm, 0.012, R=kit.roty(sg * 0.3)) for sg in (-1, 1)]
        s.put(b, 'spine_02'); f = min(s.fy(zb), s.fy(s.zat(0.02)), -s.TD / 2) - 0.012; x = W / 2; s.flap('apron', 'pelvis', [(-x, f - 0.016), (x, f - 0.016), (x, f), (-x, f)], s.zat(0.13), ln + s.TH * 0.13, cloth(c, soft=True), 'front', n=3, flare=1.05, stiff=0.55)
        if stains: b = s.new('stain'); [b.ball((s.rnd.uniform(-0.3, 0.3) * W, s.fy(zz) - 0.028, zz), r, surf(q, 0.35, coat=0.3), 9, 5, 1) for zz, r, q in [(s.zat(s.rnd.uniform(0.2, 0.7)), s.rnd.uniform(0.006, 0.013), s.rnd.choice((0xb3231a, 0xc53a1e, 0x6c8f2a))) for _ in range(stains)]]; s.put(b, 'spine_02')

    def x_neckerchief(s, c=0xc62828):
        b = s.new('kerchief'); m = cloth(c); r = s.HS * 0.34; b.lathe((0, 0, s.top + 0.0), [(r * 1.06, 0), (r * 1.12, 0.025), (r, 0.055)], m, 20); y = s.fy(s.top - 0.06) - 0.012; b.box((0, y - 0.004, s.top - 0.012), (0.06, 0.04, 0.05), m, 0.014); [b.prism([(0, 0), (sg * 0.10, -0.075), (sg * 0.03, -0.12)][::-sg], 0, 0.014, m, R=kit.rotx(math.pi / 2), off=(sg * 0.01, y + 0.004, s.top - 0.02)) for sg in (-1, 1)]; s.put(b, 'spine_02')

    def x_scarf(s, c=(0xb23a48, 'h', 0xf3e1c0, None, 0.09), ln=0.42, thick=0.075):
        b = s.new('scarf'); m = cloth(c); r = s.HS * 0.40; b.smooth_lathe((0, 0, s.top + 0.0), [(r * 0.9, -0.005), (r * 1.22, 0.01), (r * 1.25, thick * 0.6), (r * 1.0, thick)], m, 22); s.put(b, 'spine_02'); y = s.fy(s.zat(0.7)) - 0.018; ms = cloth(c, soft=True); [s.flap(f'scarf{i}', 'spine_02', [(x - 0.05, y - 0.024), (x + 0.05, y - 0.024), (x + 0.05, y - 0.004), (x - 0.05, y - 0.004)], s.top + 0.03, ln * f, ms, 'chest', n=2, stiff=0.7) for i, (x, f) in enumerate(((-0.10, 1.0), (0.09, 0.78)))]

    def x_shawl(s, c=(0xb8a1d9, 'knit'), c2=0xe9def7):
        m = cloth(c); b = s.new('shawl'); w = s.TW / 2 + 0.028; f = -s.TD / 2 - 0.02; bk = s.TD / 2 + 0.02; b.box((0, (0.03 + bk) / 2 + 0.02, s.top + 0.012), (2 * w, bk - 0.02, 0.05), m, 0.02); [b.box((sg * (w + s.HS * 0.28) / 2, 0, s.top + 0.012), (w - s.HS * 0.28, bk - f, 0.05), m, 0.02) for sg in (-1, 1)]; b.box((0, f - 0.004, s.top - 0.12), (0.05, 0.03, 0.05), surf(0xd9b24c, 0.25, 1.0), 0.014); s.put(b, 'spine_02'); ms = cloth(c, soft=True); cl = cloth(c2, soft=True)
        for sg, d in ((1, 'l'), (-1, 'r')): o = [(sg * 0.03, f - 0.022), (sg * w, f - 0.022), (sg * w, f), (sg * 0.03, f)]; s.flap('shw_' + d, 'spine_02', o[::sg], s.top + 0.02, 0.26, ms, 'chest', n=1, flare=0.62, stiff=0.3)
        s.flap('shwb', 'spine_02', [(-w, bk), (w, bk), (w, bk + 0.022), (-w, bk + 0.022)], s.top + 0.02, 0.42, ms, 'rear', n=2, flare=0.55, stiff=0.4); [s.flap(f'fr{i}', 'spine_02', [(x - 0.007, bk + 0.024), (x + 0.007, bk + 0.024), (x + 0.007, bk + 0.034), (x - 0.007, bk + 0.034)], s.top - 0.30 + abs(x) * 0.2, 0.17, cl, 'rear', n=1, stiff=0.6) for i, x in enumerate([(-0.21 + 0.07 * j) for j in range(7)])]

    def x_bowtie(s, c=0xd62828, big=1.0):
        b = s.new('bowtie'); m = cloth(c); y = s.fy(s.top - 0.04) - 0.025; z = s.top - 0.012; k = big; [b.prism([(0, -0.02 * k), (sg * 0.10 * k, -0.055 * k), (sg * 0.10 * k, 0.055 * k), (0, 0.02 * k)][::sg], 0, 0.03, m, R=kit.rotx(math.pi / 2), off=(0, y + 0.008, z)) for sg in (-1, 1)]; b.box((0, y - 0.012, z), (0.042 * k, 0.045, 0.05 * k), m, 0.01); s.put(b, 'spine_02')

    def x_suspenders(s, c=0x7a1f2b):
        b = s.new('suspenders'); m = cloth(c); cl = surf(0xd9b24c, 0.3, 1.0); n = 9
        for sg in (-1, 1):
            x = sg * s.TW * 0.27
            for i in range(n): u0, u1 = s.zat(0.10 + 0.9 * i / n), s.zat(0.10 + 0.9 * (i + 1) / n) - (0.004 if i == n - 1 else 0); f0, f1 = s.fy(u0), s.fy(u1); b.box((x, (f0 + f1) / 2 - 0.007, (u0 + u1) / 2), (0.042, 0.012, math.hypot(u1 - u0, f1 - f0) + 0.004), m, 0.002, R=kit.rotx(-math.atan2(f1 - f0, u1 - u0)))
            b.box((x, 0, s.top + 0.003), (0.042, s.TD + 0.02, 0.012), m, 0.002); b.box((x, s.TD / 2 + 0.006, s.zat(0.53)), (0.042, 0.012, s.TH * 0.9), m, 0.002); b.box((x, s.fy(s.zat(0.13)) - 0.012, s.zat(0.15)), (0.034, 0.014, 0.045), cl, 0.004)
        s.put(b, 'spine_02')

    def x_backpack(s, c=0x3066be, c2=0xffb703, size=1.0, box=False, logo=None):
        y = s.TD / 2; b = s.new('backpack'); m = cloth(c); m2 = cloth(c2); k = surf(0x2a2c33, 0.6)
        if box:                                                                  # courier's thermal cube
            w = 0.46 * size; z = s.zat(0.62); b.box((0, y + 0.03 + w / 2, z), (w, w * 0.92, w), m, 0.018); [b.box((x, y + 0.03 + w / 2 + yy, z + zz), d, m2, 0.004) for x, yy, zz, d in ((0, 0, w / 2 - 0.02, (w + 0.012, w * 0.94, 0.03)), (0, 0, -w / 2 + 0.02, (w + 0.012, w * 0.94, 0.03)))]; b.box((0, y + 0.03 + w * 0.96 + 0.004, z - w * 0.16), (w * 0.84, 0.008, 0.045), surf(0xdfe6ea, 0.2, 0.7), 0.002); b.box((0, y + 0.03 + w / 2, z + w / 2 + 0.012), (0.16, 0.03, 0.025), k, 0.008)
            if logo: s.text(logo, 0.105, surf(0xffffff, 0.5), (0, y + 0.03 + w * 0.96 + 0.004, z + w * 0.12), 'spine_02', back=True, ex=0.004)
        else: w = s.TW * 0.72 * size; h = s.TH * 0.78 * size; z = s.zat(0.56); b.box((0, y + 0.105, z), (w, 0.2, h), m, 0.05); b.box((0, y + 0.215, z - h * 0.18), (w * 0.8, 0.07, h * 0.46), m2, 0.025); b.box((0, y + 0.253, z + h * 0.0), (w * 0.72, 0.012, 0.014), k, 0.003); [b.box((sg * (w / 2 + 0.018), y + 0.1, z - h * 0.24), (0.05, 0.13, h * 0.36), m2, 0.018) for sg in (-1, 1)]; b.bar((-0.05, y + 0.06, z + h / 2 + 0.012), (0.05, y + 0.06, z + h / 2 + 0.012), 0.012, k); b.cyl((w / 2 + 0.05, y + 0.1, z - h * 0.1), 0.034, 0.2, surf(0x4cc9f0, 0.12, coat=0.6, trans=0.4), 14)
        for sg in (-1, 1):
            x = sg * s.TW * 0.30; b.box((x, 0.01, s.top + 0.012), (0.06, s.TD + 0.05, 0.022), k, 0.007); [b.box((x, s.fy(s.zat(t)) - 0.012, s.zat(t)), (0.058, 0.02, s.TH * 0.115), k, 0.006) for t in (0.94, 0.84, 0.74, 0.64, 0.54)]; b.box((sg * (s.TW / 2 - 0.05), s.fy(s.zat(0.48)) * 0.98 - 0.006, s.zat(0.48)), (0.12, 0.016, 0.035), k, 0.004)
        s.put(b, 'spine_02')['bag'] = 1

    def strap(s, b, m, sg=1, w=0.045, z0=0.16):
        """Diagonal strap from the right/left shoulder to the opposite hip, front and back."""
        n = 10
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; p = [(sg * s.TW * (0.30 - 0.76 * t), s.zat(1.0 - (1 - z0) * t)) for t in (t0, t1)]; f = [s.fy(q[1]) - 0.012 for q in p]; d = Vector((p[1][0] - p[0][0], f[1] - f[0], p[1][1] - p[0][1])); c = ((p[0][0] + p[1][0]) / 2, (f[0] + f[1]) / 2, (p[0][1] + p[1][1]) / 2)
            if abs(c[0]) < s.width(c[2]) / 2 + 0.01: a = math.atan2(d.x, -d.z); b.box(c, (w, 0.014, d.length + 0.006), m, 0.002, R=kit.roty(-a))
            c = (c[0], s.TD / 2 + 0.012, c[2]); b.box(c, (w, 0.014, d.length + 0.006), m, 0.002, R=kit.roty(-math.atan2(d.x, -d.z)))
        b.box((sg * s.TW * 0.30, 0, s.top + 0.008), (w, s.TD + 0.036, 0.014), m, 0.003)

    def x_satchel(s, c=0x7a4f2a, sg=1, w=0.30, h=0.24, letters=False, flapc=None, k=0.42):
        """Shoulder bag resting on the hip opposite to its strap."""
        b = s.new('satchel'); m = surf(c, 0.55, coat=0.15) if isinstance(c, int) else cloth(c); s.strap(b, m, sg); s.put(b, 'spine_02'); b = s.new('bag'); x = -sg * (s.TW * k); z = s.L - 0.02; y = min(s.fy(z), -s.TD / 2) - 0.075; b.box((x * 0.72, y, z), (w, 0.11, h), m, 0.02); b.box((x * 0.72, y - 0.058, z + h * 0.16), (w * 1.02, 0.02, h * 0.66), surf(flapc, 0.55, coat=0.15) if flapc else m, 0.012); b.box((x * 0.72, y - 0.072, z - h * 0.13), (0.045, 0.014, 0.05), surf(0xd9b24c, 0.3, 1.0), 0.004)
        if letters: [b.box((x * 0.72 - 0.08 + 0.05 * i, y + 0.01, z + h / 2 + 0.012), (0.012, 0.07, 0.09), surf((0xfdfdf8, 0xf6e7c1, 0xdde9f5)[i % 3], 0.8), 0.001, R=kit.roty(0.08 * (i - 1.5))) for i in range(4)]
        s.put(b, 'pelvis')['bag'] = 1

    def x_radio(s):
        x = s.TW * 0.33; z = s.zat(0.88); y = s.fy(z) - 0.03; b = s.new('radio'); k = surf(0x15171c, 0.5); b.box((x, y, z), (0.075, 0.045, 0.12), k, 0.012); [b.box((x, y - 0.024, z - 0.02 + 0.014 * i), (0.05, 0.004, 0.005), surf(0x3a3d46, 0.4), 0.0) for i in range(4)]; b.cyl((x + 0.02, y, z + 0.075), 0.008, 0.05, k, 10); b.ball((x - 0.02, y - 0.022, z + 0.045), 0.006, surf(0xff3b30, 0.3, emit=2.0), 8, 6); s.put(b, 'spine_02'); s.hang('radiocord', [(x, y, z - 0.06), (x + 0.02, y - 0.03, z - 0.17), (s.TW * 0.46, y + 0.02, s.zat(0.32)), (s.TW * 0.47, -s.TD * 0.44, s.zat(0.16))], 0x15171c, 0.009, bone='spine_02')

    def x_badge(s, k='star'):
        b = s.new('badge'); z = s.zat(0.76); x = s.TW * 0.24; y = s.fy(z) - 0.002; g = surf(0xe6c35c, 0.22, 1.0)
        if k == 'star': s.star(b, (x, y, z), 0.052, g); b.cyl((x, y - 0.014, z), 0.018, 0.008, surf(0x1d3f8a, 0.3), 14, 'y')
        else: b.box((x, y - 0.006, z), (0.12, 0.012, 0.046), surf(0xffffff, 0.4), 0.003); b.box((x, y - 0.0115, z + 0.016), (0.12, 0.006, 0.014), surf(k if isinstance(k, int) else 0xd62828, 0.4), 0.001); [b.box((x - 0.008, y - 0.0125, z - 0.004 - 0.012 * i), (0.08 - 0.03 * i, 0.003, 0.005), surf(0x222222, 0.5), 0.0) for i in range(2)]
        s.put(b, 'spine_02')

    def x_dutybelt(s, tac=False):
        z = s.L + 0.078; b = s.new('dutybelt'); k = surf(0x101218, 0.45, coat=0.25); w = s.width(z); tp = s.look.get('taper') or (1, 1, 1, 1); d = s.TD * tp[1]; f = min(s.fy(z), -d / 2); s.around(b, z, 0.013, 0.062, k); b.box((0, f - 0.018, z), (0.085, 0.016, 0.066), surf(0xc8ccd4, 0.25, 1.0), 0.006); xs = w * 0.36
        b.box((xs, f - 0.035, z - 0.01), (0.075, 0.05, 0.095), k, 0.012); b.box((-xs, f - 0.035, z - 0.01), (0.065, 0.05, 0.085), k, 0.012); [b.lathe((-xs + 0.0, d / 2 + 0.035, z - 0.05), [(0.036, 0), (0.04, 0.004), (0.036, 0.008)], surf(0xc8ccd4, 0.22, 1.0), 16, R=kit.rotx(math.pi / 2)) for _ in (0,)]; b.cyl((xs * 0.55, d / 2 + 0.036, z - 0.05), 0.019, 0.17, surf(0x20232b, 0.35, 0.6), 12); b.cyl((xs * 0.55, d / 2 + 0.036, z + 0.04), 0.026, 0.035, surf(0x20232b, 0.35, 0.6), 12); s.put(b, 'pelvis')

    def x_keys(s, sg=-1):
        b = s.new('keys'); z = s.L + 0.05; x = sg * s.width(z) * 0.36; y = min(s.fy(z), -s.TD / 2) - 0.03; g = surf(0xe0b84e, 0.28, 1.0); st = surf(0xc3c8d0, 0.28, 1.0); n = 14; r = 0.045; [b.bar((x + r * math.cos(a), y, z - 0.05 + r * math.sin(a)), (x + r * math.cos(a + 6.2832 / n), y, z - 0.05 + r * math.sin(a + 6.2832 / n)), 0.005, st, 6) for a in [6.2832 * i / n for i in range(n)]]
        for i in range(6): a = -2.4 + 0.33 * i; p = Vector((x + r * math.cos(a), y - 0.008 * (i % 2), z - 0.05 + r * math.sin(a))); d = Vector((math.cos(a) * 0.5, 0, -1)).normalized(); m = (g, st)[i % 2]; b.cyl(p + d * 0.015, 0.016, 0.006, m, 10, 'y'); b.bar(p + d * 0.02, p + d * 0.085, 0.0055, m, 6)
        s.put(b, 'pelvis')

    def x_stethoscope(s): m = surf(0x1f6f8b, 0.35); b = s.new('steth'); r = s.HS * 0.37; P = [(r * math.cos(a), r * math.sin(a) * 0.95 + 0.02, s.top + 0.02) for a in [math.pi * (-0.16 + 1.32 * i / 12) for i in range(13)]]; b.pipe(P, 0.011, m, 7); z = s.zat(0.6); e = (0.03, s.fy(z) - 0.018, z); b.pipe([P[0], (r * 0.6, s.fy(s.zat(0.86)) - 0.016, s.zat(0.86)), e], 0.010, m, 7); b.pipe([P[-1], (-r * 0.6, s.fy(s.zat(0.86)) - 0.016, s.zat(0.86)), e], 0.010, m, 7); z2 = s.zat(0.36); b.pipe([e, (0.05, s.fy(z2) - 0.02, z2)], 0.010, m, 7); b.cyl((0.05, s.fy(z2) - 0.022, z2 - 0.03), 0.034, 0.018, surf(0xd5dae0, 0.2, 1.0), 18, 'y'); s.put(b, 'spine_02')

    def x_necklace(s, c=0xe6b84c, k='chain', big=1.0):
        b = s.new('necklace'); m = surf(c, 0.2, 1.0) if k == 'chain' else surf(c, 0.25, coat=0.7); n = 16; r = s.HS * 0.34; dz = 0.10 * big
        for i in range(n + 1): t = i / n * 2 - 1; x = r * 1.05 * t; z = s.top - 0.012 - dz * (1 - t * t); y = s.fy(z) - 0.012; b.ball((x, y, z), (0.0135 if k == 'chain' else 0.017) * big, m, 8, 6)
        if k == 'chain' and big > 1: b.cyl((0, s.fy(s.top - dz - 0.05) - 0.016, s.top - dz - 0.045), 0.036, 0.012, m, 18, 'y')
        s.put(b, 'spine_02')

    def x_towel(s, c=(0xffffff, 'h', 0x3a86ff, None, 0.16), sg=-1): m = cloth(c); b = s.new('towel'); x = sg * s.TW * 0.31; b.box((x, 0, s.top + 0.012), (0.15, s.TD + 0.05, 0.026), m, 0.01); s.put(b, 'spine_02')['bag'] = 1; ms = cloth(c, soft=True); f = s.fy(s.zat(0.8)) - 0.012; s.flap('towf', 'spine_02', [(x - 0.075, f - 0.024), (x + 0.075, f - 0.024), (x + 0.075, f - 0.002), (x - 0.075, f - 0.002)], s.top + 0.02, 0.32, ms, 'chest', n=2, stiff=0.5); y = s.TD / 2 + 0.004; s.flap('towb', 'spine_02', [(x - 0.075, y), (x + 0.075, y), (x + 0.075, y + 0.022), (x - 0.075, y + 0.022)], s.top + 0.02, 0.24, ms, 'rear', n=1, stiff=0.5)

    def x_watch(s, sg=1, c=0xd9b24c): d = 'l' if sg > 0 else 'r'; x = sg * (s.ax + s.AL * 0.9); W = s.AW * 1.0 + 0.012; b = s.new('watch'); b.box((x, 0, s.az), (0.032, W, W), surf(0x5a3a22, 0.5), 0.006); b.cyl((x, 0, s.az + W / 2 + 0.006), 0.034, 0.016, surf(c, 0.2, 1.0), 18); b.cyl((x, 0, s.az + W / 2 + 0.0145), 0.027, 0.004, surf(0xffffff, 0.3), 18); s.put(b, f'lowerarm_{d}')

    def x_cufflinks(s): pass

    def x_combs(s):
        z = s.zat(0.72); x = s.TW * 0.24; y = s.fy(z) - 0.02; b = s.new('combs'); st = surf(0xcfd5dd, 0.2, 1.0); b.box((x - 0.03, y, z + 0.085), (0.026, 0.008, 0.12), surf(0x101010, 0.3), 0.002); [b.box((x - 0.045, y, z + 0.04 + 0.009 * i), (0.012, 0.005, 0.0035), surf(0x101010, 0.3), 0.0) for i in range(11)]; [b.lathe((x + 0.03 + sg * 0.018, y, z + 0.115), [(0.015, 0), (0.02, 0.004), (0.015, 0.008)], surf(0xd62828, 0.3), 14, R=kit.rotx(math.pi / 2)) for sg in (-1, 1)]; b.box((x + 0.03, y, z + 0.075), (0.012, 0.006, 0.06), st, 0.001); s.put(b, 'spine_02')

    def x_vials(s):
        z = s.zat(0.70); b = s.new('vials'); gl = surf(0xe8fbff, 0.05, trans=0.9, alpha=0.35); y = s.fy(z) - 0.036
        for i, c in enumerate((0x4dff88, 0xff4fd8, 0x3ec5ff)): x = s.TW * 0.24 - 0.04 + 0.04 * i; b.cyl((x, y, z + 0.065), 0.0155, 0.10, gl, 12); b.cyl((x, y, z + 0.05), 0.0125, 0.075, surf(c, 0.3, emit=2.2), 12); b.cyl((x, y, z + 0.12), 0.014, 0.018, surf(0x9c6b3c, 0.8), 10)
        s.put(b, 'spine_02')

    def x_burns(s):
        b = s.new('burns'); r = s.rnd
        for i in range(9): x = r.uniform(-0.42, 0.42) * s.TW; z = s.zat(r.uniform(0.15, 0.92)); q = r.uniform(0.012, 0.03); c = r.choice((0x3b322b, 0x5d8f3a, 0xb255a0, 0x2f6db0, 0x4d3a2a)); b.cyl((x, s.fy(z) - 0.019, z), q, 0.006, surf(c, 0.7), 9, 'y'); b.cyl((x + q * 0.9, s.fy(z) - 0.0185, z - q * 0.8), q * 0.5, 0.006, surf(c, 0.7), 8, 'y')
        s.put(b, 'spine_02')

    def x_bandolier(s):
        b = s.new('bandolier'); m = surf(0x5b3b21, 0.5, coat=0.2); s.strap(b, m, -1, 0.07); cs = (0xe63946, 0xf4a261, 0x2a9d8f, 0xffd166)             # a lunch-break hero: chocolate bars instead of cartridges
        for i in range(7): t = 0.10 + 0.125 * i; x = -s.TW * (0.30 - 0.76 * t); z = s.zat(1.0 - 0.84 * t); a = math.atan2(-0.76 * s.TW * -1, 0.84 * s.TH); b.box((x, s.fy(z) - 0.034, z), (0.115, 0.03, 0.036), surf(cs[i % 4], 0.35, coat=0.4), 0.007, R=kit.roty(-a)); b.box((x, s.fy(z) - 0.0355, z), (0.035, 0.032, 0.038), surf(0xe9edf2, 0.2, 0.8), 0.004, R=kit.roty(-a))
        s.put(b, 'spine_02')

    def x_epaulettes(s, c=0xe6b84c):
        b = s.new('epaulettes'); m = surf(c, 0.3, 0.8); z = s.top + 0.024
        for sg in (-1, 1): x = sg * (s.TW * 0.5 - 0.05); b.box((x, 0, z), (0.15, s.TD * 0.62, 0.026), cloth(c), 0.01); [b.bar((x + sg * 0.075, -s.TD * 0.29 + s.TD * 0.58 * i / 11, z), (x + sg * 0.088, -s.TD * 0.29 + s.TD * 0.58 * i / 11, z - 0.075), 0.008, m, 6) for i in range(12)]
        s.put(b, 'spine_02')

    def x_goldtrim(s, c=0xe6b84c): b = s.new('goldtrim'); m = surf(c, 0.25, 1.0); [b.cyl((sg * s.TW * 0.115, s.fy(s.zat(t)) - 0.026, s.zat(t)), 0.017, 0.012, m, 14, 'y') for sg in (-1, 1) for t in (0.14, 0.28, 0.42)]; s.put(b, 'spine_02')

    def x_dolma(s):
        b = s.new('dolma'); m = cloth((0xfcfbf8,), rough=0.75); bt = surf(0x1f3a5f, 0.3, coat=0.5); n = 9
        for i in range(n): u0, u1 = s.zat(0.08 + 0.88 * i / n), s.zat(0.08 + 0.88 * (i + 1) / n); f0, f1 = s.fy(u0), s.fy(u1 - 0.002); b.box((0.012, (f0 + f1) / 2 - 0.008, (u0 + u1) / 2), (s.TW * 0.56, 0.022, u1 - u0 + 0.003), m, 0.003)
        [b.cyl((sg * s.TW * 0.19 + 0.012, s.fy(s.zat(t)) - 0.022, s.zat(t)), 0.0155, 0.014, bt, 12, 'y') for sg in (-1, 1) for t in (0.2, 0.36, 0.52, 0.68, 0.84)]; r = s.HS * 0.31; [b.box(c, d, m, 0.008) for c, d in (((0, -r, s.top + 0.03), (2 * r + 0.03, 0.03, 0.075)), ((0, r, s.top + 0.03), (2 * r + 0.03, 0.03, 0.075)), ((-r, 0, s.top + 0.03), (0.03, 2 * r, 0.075)), ((r, 0, s.top + 0.03), (0.03, 2 * r, 0.075)))]; s.put(b, 'spine_02')

    def x_reflect(s, c=0xf2f55c):
        """Reflective work vest laid over the shirt."""
        s.shell((c,), 0.04, 1.0, 0.10, t=0.014, vneck=0.25, nm='hivis'); b = s.new('tape'); m = surf(0xdfe6ea, 0.2, 0.75); [b.box((sg * s.TW * 0.31, s.fy(s.zat(0.32)) - 0.018, s.zat(0.32)), (s.TW * 0.40, 0.008, 0.045), m, 0.001) for sg in (-1, 1)]; b.box((0, s.TD / 2 + 0.018, s.zat(0.32)), (s.TW * 1.02, 0.008, 0.045), m, 0.001); [b.box((sg * s.TW * 0.30, y, s.zat(0.66)), (0.045, 0.008, s.TH * 0.6), m, 0.001) for sg in (-1, 1) for y in (s.fy(s.zat(0.66)) - 0.018, s.TD / 2 + 0.019)]; s.put(b, 'spine_02')

    def x_carrier(s):
        """Baby in a front carrier, with its own face."""
        z = s.zat(0.50); y = s.fy(z); b = s.new('carrier'); m = cloth((0x51718f,)); sk = blocky.skin_mat(s.name + '_baby', shade(s.skinhex, 1.05)); b.box((0, y - 0.09, z), (0.25, 0.17, 0.26), m, 0.04); [b.box((sg * s.TW * 0.28, s.fy(s.zat(0.86)) - 0.012, s.zat(0.86)), (0.06, 0.02, s.TH * 0.32), m, 0.006) for sg in (-1, 1)]; [b.box((sg * s.TW * 0.28, 0, s.top + 0.01), (0.06, s.TD + 0.04, 0.02), m, 0.006) for sg in (-1, 1)]
        [b.box((sg * 0.145, y - 0.10, z - 0.13), (0.07, 0.07, 0.13), cloth(0xf6d365), 0.02) for sg in (-1, 1)]; [b.box((sg * 0.145, y - 0.12, z - 0.205), (0.066, 0.09, 0.05), cloth(0xffffff), 0.016) for sg in (-1, 1)]; [b.box((sg * 0.16, y - 0.12, z + 0.05), (0.06, 0.13, 0.06), cloth(0xf6d365), 0.018, R=kit.rotx(0.5)) for sg in (-1, 1)]
        hz = z + 0.235; b.box((0, y - 0.10, hz), (0.21, 0.19, 0.20), sk, 0.03); b.box((0, y - 0.095, hz + 0.09), (0.23, 0.21, 0.07), cloth((0xf6d365, 'knit')), 0.03); b.ball((0, y - 0.095, hz + 0.145), 0.028, cloth((0xffffff, 'knit')), 10, 7); f = y - 0.196; k = surf(0x17110f, 0.15); [b.ball((sg * 0.045, f, hz + 0.0), 0.0125, k, 10, 7) for sg in (-1, 1)]; [b.ball((sg * 0.045 + 0.004, f - 0.011, hz + 0.005), 0.0035, surf(0xffffff, 0.2), 6, 5) for sg in (-1, 1)]; b.cyl((0, f - 0.004, hz - 0.045), 0.021, 0.018, surf(0x4cc9f0, 0.35), 14, 'y'); b.cyl((0, f - 0.016, hz - 0.045), 0.011, 0.02, surf(0xffd166, 0.35), 12, 'y'); s.put(b, 'spine_02')

    def x_camera(s): z = s.zat(0.50); y = s.fy(z) - 0.05; b = s.new('camera'); k = surf(0x191a1e, 0.5); b.box((0, y, z), (0.17, 0.075, 0.105), k, 0.012); b.box((0, y, z + 0.06), (0.06, 0.06, 0.03), k, 0.008); b.cyl((0, y - 0.06, z), 0.042, 0.07, k, 18, 'y'); b.cyl((0, y - 0.097, z), 0.034, 0.005, surf(0x223a66, 0.04, coat=1.0), 18, 'y'); b.box((0, y - 0.002, z + 0.034), (0.172, 0.076, 0.016), surf(0xb8bcc4, 0.3, 0.8), 0.004); [b.bar((sg * 0.09, y + 0.02, z + 0.03), (sg * s.HS * 0.34, s.fy(s.top - 0.02) - 0.004, s.top - 0.005), 0.009, surf(0xc1121f, 0.6), 6) for sg in (-1, 1)]; s.put(b, 'spine_02')

    def x_cape(s, c=0x7b1e3a, c2=0x2a0f1c, ln=1.15, collar=True):
        w = s.TW / 2 + 0.03; y = s.TD / 2 + 0.022; m = cloth(c, soft=True); s.flap('cape', 'spine_02', [(-w, y), (-w * 0.5, y + 0.01), (0, y), (w * 0.5, y + 0.01), (w, y), (w, y + 0.022), (w * 0.5, y + 0.034), (0, y + 0.024), (-w * 0.5, y + 0.034), (-w, y + 0.022)], s.top + 0.005, min(ln, s.top - 0.10), m, 'rear', n=4, flare=1.3, stiff=0.9, w0=1.8); b = s.new('capetop'); mc = cloth(c); [b.box((sg * (w + s.HS * 0.30) / 2, 0.01, s.top + 0.012), (w - s.HS * 0.30, s.TD + 0.07, 0.026), mc, 0.01) for sg in (-1, 1)]
        if collar: [b.prism([(sg * 0.04, 0), (sg * s.HW * 0.62, 0), (sg * s.HW * 0.86, 0.34), (sg * 0.24, 0.12)][::sg], 0, 0.022, cloth(c2), R=kit.rotx(math.pi / 2 + 0.18), off=(0, s.TD / 2 - 0.01, s.top + 0.0)) for sg in (-1, 1)]; b.ball((0, s.fy(s.top - 0.04) - 0.01, s.top - 0.035), 0.036, surf(0xe6b84c, 0.2, 1.0), 14, 9)
        s.put(b, 'spine_02')

    def x_overalls(s, c=(0x3b6ea5, 'denim'), btn=0xd9b24c):
        b = s.new('overalls'); m = cloth(c); w = s.TW * 0.62; n = 6
        for i in range(n): u0, u1 = s.zat(0.10 + 0.56 * i / n), s.zat(0.10 + 0.56 * (i + 1) / n); b.box((0, (s.fy(u0) + s.fy(u1)) / 2 - 0.012, (u0 + u1) / 2), (w, 0.022, u1 - u0 + 0.004), m, 0.004)
        wz = s.width(s.zat(0.14)); b.box((0, 0, s.zat(0.13)), (wz + 0.026, s.TD + 0.026, s.TH * 0.14), m, 0.012); b.box((0, s.TD / 2 + 0.012, s.zat(0.36)), (w * 0.9, 0.02, s.TH * 0.4), m, 0.004)
        for sg in (-1, 1): x = sg * w * 0.36; [b.box((x, s.fy(s.zat(t)) - 0.013, s.zat(t)), (0.055, 0.016, s.TH * 0.12), m, 0.003) for t in (0.72, 0.82, 0.92)]; b.box((x, 0, s.top + 0.006), (0.055, s.TD + 0.036, 0.016), m, 0.004); b.box((x, s.TD / 2 + 0.013, s.zat(0.77)), (0.055, 0.016, s.TH * 0.46), m, 0.003); b.cyl((x, s.fy(s.zat(0.65)) - 0.028, s.zat(0.65)), 0.018, 0.012, surf(btn, 0.25, 1.0), 14, 'y')
        z = s.zat(0.44); b.box((0, s.fy(z) - 0.026, z), (w * 0.5, 0.014, s.TH * 0.2), m, 0.005); s.put(b, 'spine_02')

    def x_kneepads(s, c=0x22252b): [s.put(b, f'calf_{d}') for d, sg in (('l', 1), ('r', -1)) for b in [s.pad(sg, c)]]

    def pad(s, sg, c): b = s.new('kneepad'); b.box((sg * s.lx, -s.LW * 0.5 - 0.004, s.knee), (s.LW * 0.8, 0.05, s.LW * 0.8), surf(c, 0.5), 0.018); b.box((sg * s.lx, 0, s.knee), (s.LW + 0.014, s.LW + 0.008, 0.035), surf(c, 0.7), 0.004); return b

    def x_wristbands(s, c=0xffffff): [s.B(f'lowerarm_{d}', 'wristband', (0.075, s.AW * 1.05, s.AW * 1.05), (sg * (s.ax + s.AL * (0.86 if s.AW > .30 and s.look['top'].get('sleeve', 'long') != 'long' else 0.92)), 0, s.az), cloth((c, 'rib'), along=True), bevel=0.018) for d, sg in (('l', 1), ('r', -1))]

    def x_garters(s, c=0xd62828): [s.B(f'upperarm_{d}', 'garter', (0.035, s.AW * 1.07, s.AW * 1.07), (sg * (s.ax + s.AL * 0.36), 0, s.az), cloth(c), bevel=0.008) for d, sg in (('l', 1), ('r', -1))]

    def x_tattoo(s, d='l', c=0x24556b): sg = 1 if d == 'l' else -1; b = s.new('tattoo'); m = surf(c, 0.6); x = sg * (s.ax + s.AL * 0.72); [b.box((x + sg * 0.035 * i, -s.AW * 0.476, s.az + 0.03 * math.sin(i * 1.7)), (0.02, 0.004, s.AW * 0.4), m, 0.0, R=kit.roty(0.5 * (-1) ** i)) for i in (-2, -1, 0, 1, 2)]; s.put(b, f'lowerarm_{d}')

    def x_back(s, text='SECURITY', size=0.12, c=0xffffff, panel=None):
        if panel is not None: b = s.new('panel'); b.box((0, s.TD / 2 + 0.004, s.zat(0.76)), (s.TW * 0.72, 0.012, size * 1.5), cloth(panel), 0.004); s.put(b, 'spine_02')
        s.text(text, size, surf(c, 0.5), (0, s.TD / 2 + 0.011, s.zat(0.76)), 'spine_02', back=True)

    def x_front(s, text, size=0.07, c=0xffffff, z=0.62): s.text(text, size, surf(c, 0.5), (0, s.fy(s.zat(z)) - 0.003, s.zat(z)), 'spine_02')

    def x_monster(s):
        """Glorp: crest, horns, belly patch, spots and a tail; the three eyes and the fangs are painted by faces.py."""
        b = s.new('horns'); h = surf(0xf3e3b3, 0.4); hot = cloth(0xc6f23c); u, v = s.HW / 2, s.HD / 2
        for sg in (-1, 1): P = [Vector((sg * u * 0.62, 0, s.crown - 0.02)), Vector((sg * u * 0.86, -0.01, s.crown + 0.10)), Vector((sg * u * 0.92, -0.04, s.crown + 0.21)), Vector((sg * u * 0.80, -0.06, s.crown + 0.29))]; [b.bar(P[i], P[i + 1], (0.06, 0.045, 0.028)[i], h, 10, r2=(0.045, 0.028, 0.004)[i]) for i in range(3)]
        [b.box((0, -v * 0.7 + 0.36 * v * i, s.crown + 0.02), (0.05, 0.11, 0.16 - 0.018 * abs(i - 2)), hot, 0.014, R=kit.rotx(-0.4)) for i in range(5)]; dk = cloth(shade(s.skinhex, 0.7)); [b.cyl((sg * u * 1.0, s.rnd.uniform(-0.7, 0.8) * v, s.chin + s.HH * s.rnd.uniform(0.15, 0.85)), s.rnd.uniform(0.02, 0.045), 0.012, dk, 10, 'x') for sg in (-1, 1) for _ in range(6)]; [b.cyl((s.rnd.uniform(-0.8, 0.8) * u, v, s.chin + s.HH * s.rnd.uniform(0.15, 0.85)), s.rnd.uniform(0.02, 0.05), 0.012, dk, 10, 'y') for _ in range(9)]; s.put(b, 'Head')
        b = s.new('belly'); z = s.zat(0.45); b.box((0, s.fy(z) - 0.004, z), (s.TW * 0.6, 0.03, s.TH * 0.7), cloth(0xc9b1ea), 0.014); [b.box((0, s.fy(z) - 0.02, z + 0.06 * i), (s.TW * 0.5, 0.008, 0.012), cloth(0xa98bd6), 0.002) for i in (-1, 0, 1)]; s.put(b, 'spine_02')

    # ---------------------------------------------------------------- hand props (own axes: +Z up, -Y front, origin at the grip)
    BIG = {'coffee': 1.32, 'boba': 1.32, 'shaker': 1.32, 'phone': 1.3, 'comb': 1.35, 'scissors': 1.45, 'magnifier': 1.25, 'tweezers': 1.3, 'flask': 1.15, 'popcorn': 1.25, 'dumbbell': 1.35, 'scripts': 1.1, 'map': 1.15}       # hand things are drawn a third larger than life, like the hands
    GRIP = {'phone': 'plate', 'clipboard': 'plate', 'map': 'plate', 'bag': 'handle', 'case': 'handle', 'can': 'handle', 'board': 'plate', 'ball': 'ball', 'rag': 'under', 'tweezers': 'pinch', 'comb': 'post', 'scissors': 'post'}

    def lib(s, side, key, nm, mode='up', **k):
        """An object of the library (objects.py) in the hand of a cast member: built for the size of the hand and held the way its own grip test passed."""
        import objects
        q = objects.OB[key]; z = max(1.0, s.HA / .19); o = objects.make(key, f'{s.name}_{nm}', z, **k); o.name = f'{s.name}_{nm}'; [c.objects.unlink(o) for c in list(o.users_collection)]; kit.coll('cast').objects.link(o)
        o['held'] = side; o['mode'] = mode; o['kind'] = nm; o['ob'] = key; s.grips.append((side, o, dict(kind=q['grip'], out=q.get('out', 0) * s.HA, drop=q.get('drop', 0) * s.HA, turn=Matrix.Rotation(math.radians(q.get('spin', 0) * (1 if side == 'l' else -1)), 3, q.get('axis', 'Z'))))); return o

    def held(s, side, b, mode='fist', out=0.0, nm=None, drop=0.0, grip=None, turn=None, **k):
        """An object in the hand. Its axes: x right, y towards the actor, z up. mode 'fist': goes with the hand; 'up' (cup, bag) and 'side' (case): the wrist
        keeps it upright; 'aim': points where the tic says; 'hug': lies on the chest. The fingers are closed on it by hands.grip() once the bones exist."""
        o = b.done(coll='cast') if hasattr(b, 'done') else b; q = k.pop('scale', None) or s.BIG.get(nm or b.name.split('_')[-1], 1.0) * max(1.0, s.HA / .19); q != 1 and o.data.transform(Matrix.Diagonal((q, q, q, 1))); kind = nm or (b.name.split('_')[-1] if hasattr(b, 'done') else o.name); o['prop'] = 1; o['held'] = side; o['mode'] = mode; o['kind'] = kind
        if mode == 'hug': o.parent = s.arm; o.matrix_parent_inverse = Matrix(); o['shape'] = [x for f in hands.SHAPES['cup'] for x in f]
        else: s.grips.append((side, o, dict(kind=grip or s.GRIP.get(kind, 'post'), out=out if grip else 0.0, drop=drop, turn=turn, **k)))
        return o

    def x_coffee(s, side='r', c=0xffffff, sleeve=0x9a6b43, logo=None): b = s.new('coffee'); m = surf(c, 0.6); b.lathe((0, 0, 0), [(0.034, -0.075), (0.046, 0.075)], m, 20); b.lathe((0, 0, 0), [(0.0405, -0.035), (0.0465, 0.035)], surf(sleeve, 0.9), 20, caps=False); b.lathe((0, 0, 0.075), [(0.05, 0), (0.05, 0.012), (0.042, 0.022), (0.04, 0.03)], surf(0x2a211c, 0.4), 20); b.box((0, -0.028, 0.107), (0.018, 0.008, 0.004), surf(0x0e0a08, 0.4), 0.0); s.held(side, b, 'up', 0.045)

    def x_phone(s, side='r', c=0x16181d, scr=0x7cc6ff): b = s.new('phone'); b.box((0, 0, 0.03), (0.078, 0.012, 0.155), surf(c, 0.25, coat=0.5), 0.005); b.box((0, 0.0066, 0.03), (0.068, 0.002, 0.140), surf(scr, 0.1, emit=0.9), 0.0); [b.box((0, 0.0085, 0.075 - 0.034 * i), (0.054, 0.001, 0.022), surf((0xffffff, 0xffd166, 0xff6b9d, 0xffffff)[i], 0.3, emit=0.9), 0.0) for i in range(4)]; b.cyl((-0.02, -0.0075, 0.085), 0.009, 0.004, surf(0x050608, 0.1), 12, 'y'); s.held(side, b, 'fist', 0.028, 'phone')

    def x_clipboard(s, side='l'): b = s.new('clipboard'); b.box((0, 0, 0.10), (0.24, 0.012, 0.32), surf(0x8a5a34, 0.6), 0.005); b.box((0, 0.0075, 0.09), (0.205, 0.004, 0.27), surf(0xfbfaf4, 0.8), 0.0); b.box((0, 0.012, 0.245), (0.09, 0.02, 0.028), surf(0xc3c8d0, 0.25, 1.0), 0.005); b.box((0, 0.0102, 0.195), (0.15, 0.002, 0.022), surf(0xc1121f, 0.7), 0.0); [b.box((-0.02 * (i % 2), 0.0102, 0.15 - 0.024 * i), (0.16 - 0.04 * (i % 2), 0.002, 0.006), surf(0x3a3f4a, 0.8), 0.0) for i in range(7)]; s.held(side, b, 'fist', 0.035, 'clipboard')

    def x_broom(s, side='r', ln=1.25): b = s.new('broom'); b.cyl((0, 0, 0.12), 0.014, ln, surf(0xc98d4e, 0.55), 10); z = 0.12 - ln / 2; b.box((0, 0, z), (0.10, 0.05, 0.07), surf(0xc1121f, 0.4), 0.012); [b.bar((x, y, z - 0.02), (x * 2.1, y * 1.6, z - 0.24), 0.0085, surf(0xe2b552, 0.8), 5) for x in (-0.075, -0.05, -0.025, 0, 0.025, 0.05, 0.075) for y in (-0.018, 0, 0.018)]; s.held(side, b, 'up', 0.0)

    def x_megaphone(s, side='r'): b = s.new('megaphone'); m = surf(0xf8f4ea, 0.35, coat=0.4); r = surf(0xd62828, 0.35, coat=0.4); R = kit.rotx(math.pi / 2); b.lathe((0, 0, 0.11), [(0.038, -0.13), (0.045, 0.02), (0.075, 0.12), (0.125, 0.2), (0.13, 0.205)], m, 26, caps=False, R=R); b.lathe((0, 0, 0.11), [(0.036, -0.13), (0.043, 0.02), (0.07, 0.12), (0.12, 0.2)], surf(0x5a1010, 0.6), 26, caps=False, R=R); b.lathe((0, 0, 0.11), [(0.127, 0.19), (0.136, 0.2), (0.136, 0.212), (0.124, 0.212)], r, 26, caps=False, R=R); b.lathe((0, 0, 0.11), [(0.03, -0.165), (0.046, -0.13), (0.046, -0.1)], r, 22, R=R); b.box((0, 0.01, 0.03), (0.034, 0.05, 0.15), r, 0.01); s.held(side, b, 'aim', 0.0, 'megaphone')

    def x_magnifier(s, side='r'): b = s.new('magnifier'); g = surf(0xd9b24c, 0.22, 1.0); b.cyl((0, 0, 0.02), 0.013, 0.13, surf(0x3b2417, 0.35, coat=0.6), 12); n = 24; r = 0.075; z = 0.16; [b.bar((r * math.cos(a), 0, z + r * math.sin(a)), (r * math.cos(a + 6.2832 / n), 0, z + r * math.sin(a + 6.2832 / n)), 0.0085, g, 6) for a in [6.2832 * i / n for i in range(n)]]; b.cyl((0, 0, z), r, 0.006, surf(0xe9f7ff, 0.02, trans=1.0, alpha=0.3), 24, 'y'); s.held(side, b, 'fist', 0.0)

    def x_tweezers(s, side='l'): b = s.new('tweezers'); m = surf(0xcfd5dd, 0.18, 1.0); [b.bar((sg * 0.002, 0, -0.05), (sg * 0.012, 0, 0.04), 0.004, m, 5) for sg in (-1, 1)]; [b.bar((sg * 0.012, 0, 0.04), (sg * 0.005, 0, 0.14), 0.004, m, 5, r2=0.002) for sg in (-1, 1)]; b.ball((0, 0, 0.152), 0.017, surf(0xd6123a, 0.2, coat=0.8), 12, 8); b.bar((0, 0, 0.166), (0.008, 0, 0.19), 0.002, surf(0x4d7c2a, 0.6), 5); s.held(side, b, 'fist', 0.012)

    def x_cane(s, side='r', c=0x5a3a22, gold=False, curved=True):
        ln = s.az - s.AL - s.AW * 0.4 + 0.035; b = s.new('cane'); m = surf(c, 0.3, coat=0.5); b.cyl((0, 0, -ln / 2 + 0.02), 0.013, ln, m, 12); b.cyl((0, 0, -ln + 0.035), 0.017, 0.035, surf(0x1a1a1a, 0.8), 12)
        if gold: b.ball((0, 0, 0.045), 0.032, surf(0xe6b84c, 0.2, 1.0), 14, 10); b.cyl((0, 0, 0.018), 0.017, 0.02, surf(0xe6b84c, 0.2, 1.0), 12)
        elif curved: [b.bar((0, 0.045 - 0.045 * math.cos(a), 0.025 + 0.045 * math.sin(a)), (0, 0.045 - 0.045 * math.cos(a + 0.349), 0.025 + 0.045 * math.sin(a + 0.349)), 0.013, m, 8) for a in [0.349 * i for i in range(9)]]
        s.held(side, b, 'up', 0.0)

    def x_flask(s, side='r', c=0x49ff7a):
        b = s.new('flask'); gl = surf(0xe8fbff, 0.03, trans=0.95, alpha=0.32); b.smooth_lathe((0, 0, 0.05), [(0.001, -0.06), (0.06, -0.058), (0.072, -0.045), (0.03, 0.04), (0.022, 0.06), (0.022, 0.10), (0.028, 0.105)], gl, 24); b.smooth_lathe((0, 0, 0.05), [(0.001, -0.054), (0.054, -0.052), (0.064, -0.042), (0.040, 0.012), (0.001, 0.013)], surf(c, 0.25, emit=3.0), 24); [b.ball((s.rnd.uniform(-0.03, 0.03), s.rnd.uniform(-0.03, 0.03), 0.07 + 0.035 * i), 0.006 + 0.003 * (i % 3), surf(c, 0.2, emit=2.0), 8, 6) for i in range(6)]; s.held(side, b, 'up', 0.03)

    def x_umbrella(s, side='r', c=(0xd62828, None), n=8, c2=None):
        b = s.new('umbrella'); m = [cloth(c), cloth(c2 if c2 is not None else c)]; r = 0.56; z = 0.86; b.cyl((0, 0, 0.40), 0.009, 1.0, surf(0x9aa0a8, 0.3, 1.0), 10); b.bar((0, 0, z + 0.13), (0, 0, z + 0.18), 0.009, surf(0x222222, 0.4), 8, r2=0.003); [b.bar((0, 0.035 - 0.035 * math.cos(a), -0.10 - 0.035 * math.sin(a)), (0, 0.035 - 0.035 * math.cos(a + 0.35), -0.10 - 0.035 * math.sin(a + 0.35)), 0.013, surf(0x5a3a22, 0.4), 8) for a in [0.35 * i for i in range(9)]]; pr = [(0.0, 0.14), (0.20, 0.125), (0.40, 0.07), (0.56, -0.03)]
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            for (r0, z0), (r1, z1) in zip(pr[:-1], pr[1:]): P = [(r0 * math.cos(a0), r0 * math.sin(a0), z + z0), (r1 * math.cos(a0), r1 * math.sin(a0), z + z1), (r1 * math.cos(a1), r1 * math.sin(a1), z + z1), (r0 * math.cos(a1), r0 * math.sin(a1), z + z0)]; b.quad(P, m[i % 2]) if r0 else b.tri(P[:3], m[i % 2]); b.quad([(q[0], q[1], q[2] - 0.004) for q in P[::-1]], m[i % 2]) if r0 else b.tri([(q[0], q[1], q[2] - 0.004) for q in P[2::-1]], m[i % 2])
            b.bar((0, 0, z - 0.12), (0.36 * math.cos(a0), 0.36 * math.sin(a0), z + 0.075), 0.003, surf(0x9aa0a8, 0.3, 1.0), 4); b.bar((0, 0, z + 0.135), (r * math.cos(a0), r * math.sin(a0), z - 0.033), 0.003, surf(0x9aa0a8, 0.3, 1.0), 4)
        s.held(side, b, 'up', 0.0, 'umbrella')

    def x_shopping(s, side='l', c=0xf28482, c2=0xffffff, n=1, items=None):
        b = s.new('shopping'); 
        for i in range(n):
            q = (c, c2)[i % 2]; y = 0.075 * i; k = 1 - 0.18 * i; w, h = 0.25 * k, 0.29 * k; m = surf(q, 0.6); z = -0.10 - h / 2; b.box((0, y, z), (w, 0.10, h), m, 0.004); b.box((0, y - 0.052, z), (w * 0.5, 0.003, h * 0.3), surf(c2 if q == c else c, 0.5), 0.001); [b.pipe([(sx * w * 0.36, y + sy * 0.045, z + h / 2 - 0.01), (sx * 0.095, y * 0.05 + sy * 0.007, 0.012 + 0.004 * i), (0, y * 0.05 + sy * 0.007, 0.018 + 0.004 * i)], 0.0055, surf(0x4a4038, 0.8), 6) for sx in (-1, 1) for sy in (-1, 1)]
        s.held(side, b, 'up', 0.0, 'bag')

    def x_grocery(s, side='l'):
        b = s.new('grocery'); m = surf(0xc89b66, 0.9); b.box((0, -0.02, 0.0), (0.25, 0.17, 0.34), m, 0.006); [b.bar((-0.06, -0.02, 0.1), (-0.10, -0.03, 0.40), 0.028, surf(0xd9983f, 0.75), 10), b.ball((-0.10, -0.03, 0.40), 0.028, surf(0xd9983f, 0.75), 10, 7)]; [b.ball(p, 0.04, surf(c, 0.3, coat=0.4), 12, 8) for p, c in (((0.06, -0.05, 0.19), 0xd62828), ((0.02, 0.02, 0.195), 0xff9f1c))]; [b.box((0.07 + 0.012 * i, 0.03, 0.24 + 0.015 * (i % 2)), (0.02, 0.05, 0.16), surf(0x4f9d3a, 0.7), 0.006, R=kit.roty(0.25 * (i - 1))) for i in range(3)]; s.held(side, b, 'hug', 0.0, 'grocery')

    def x_scissors(s, side='r'): b = s.new('scissors'); m = surf(0xd5dae0, 0.15, 1.0); [(b.box((sg * 0.006, 0, 0.09), (0.013, 0.005, 0.13), m, 0.001, R=kit.roty(sg * 0.12)), b.lathe((sg * 0.024, 0.004, -0.03), [(0.017, 0), (0.023, 0.004), (0.017, 0.008)], surf(0x1a1a1a, 0.4), 14, R=kit.rotx(math.pi / 2)), b.bar((sg * 0.018, 0, -0.01), (-sg * 0.004, 0, 0.035), 0.005, m, 6)) for sg in (-1, 1)]; b.cyl((0, 0, 0.035), 0.007, 0.012, surf(0xd9b24c, 0.3, 1.0), 10, 'y'); s.held(side, b, 'fist', 0.03)

    def x_comb(s, side='l'): b = s.new('comb'); m = surf(0xf4a261, 0.35, coat=0.3); b.box((0, 0, 0.05), (0.014, 0.008, 0.19), m, 0.003); [b.box((-0.022, 0, -0.03 + 0.0095 * i), (0.034, 0.005, 0.0042), m, 0.0) for i in range(18)]; s.held(side, b, 'fist', 0.012)

    def x_rag(s, side='r', c=0xf1faee): b = s.new('rag'); m = cloth((c, 'check', 0x9ad1d4, None, 0.03)); b.grid([[(0.13 * (i / 5 - 0.5) * 2 * (1 - 0.1 * abs(j - 3)), 0.13 * (j / 5 - 0.5) * 2, 0.014 * math.sin(i * 1.9 + j) + 0.012 * math.cos(j * 2.3)) for i in range(6)] for j in range(6)], m); o = s.held(side, b, 'flat', 0.02, 'rag'); o.modifiers.new('sol', 'SOLIDIFY').thickness = 0.008

    def x_scripts(s, side='l'): b = s.new('script'); m = surf(0xfbf6e6, 0.85); b.cyl((0, 0, 0.05), 0.028, 0.30, m, 14); b.cyl((0, 0, 0.05), 0.0295, 0.03, surf(0x9d1f45, 0.5), 14); s.held(side, b, 'fist', 0.0)

    def x_shaker(s, side='l'): b = s.new('shaker'); b.lathe((0, 0, 0), [(0.04, -0.09), (0.047, 0.07)], surf(0x2ce6c4, 0.2, coat=0.6, trans=0.25), 20); b.lathe((0, 0, 0.07), [(0.05, 0), (0.05, 0.035), (0.03, 0.05)], surf(0x15171c, 0.4), 20); b.cyl((0.018, 0, 0.13), 0.014, 0.03, surf(0x15171c, 0.4), 12); b.box((0, -0.0445, -0.01), (0.05, 0.004, 0.05), surf(0xffffff, 0.4), 0.002); s.held(side, b, 'up', 0.045)

    def x_popcorn(s, side='l'): b = s.new('popcorn'); m = cloth((0xf8f4ea, 'v', 0xd62828, None, 0.034)); b.lathe((0, 0, 0), [(0.052, -0.09), (0.075, 0.08)], m, 24); [b.ball((0.055 * math.sqrt(s.rnd.random()) * math.cos(a), 0.055 * math.sqrt(s.rnd.random()) * math.sin(a), 0.085 + 0.03 * s.rnd.random()), 0.018, surf(s.rnd.choice((0xfff3c4, 0xfde9a0, 0xfffbea)), 0.8), 7, 5) for a in [s.rnd.uniform(0, 6.28) for _ in range(38)]]; s.held(side, b, 'up', 0.06)

    def x_briefcase(s, side='l', c=0x3a2418): b = s.new('briefcase'); m = surf(c, 0.35, coat=0.4); g = surf(0xd9b24c, 0.25, 1.0); b.box((0, 0, -0.20), (0.40, 0.11, 0.28), m, 0.02); b.box((0, 0, -0.20), (0.404, 0.114, 0.012), surf(shade(c, 0.6), 0.4), 0.002); b.pipe([(-0.10, 0, -0.06), (-0.10, 0, 0.012), (-0.085, 0, 0.03), (0.085, 0, 0.03), (0.10, 0, 0.012), (0.10, 0, -0.06)], 0.014, m, 8); [b.box((sg * 0.12, -0.058, -0.10), (0.04, 0.008, 0.03), g, 0.003) for sg in (-1, 1)]; b.done; s.held(side, b, 'side', 0.0, 'case')

    def x_lunchbox(s, side='l', c=0xd62828): b = s.new('lunchbox'); b.box((0, 0, -0.16), (0.30, 0.14, 0.17), surf(c, 0.35, coat=0.5), 0.02); b.box((0, 0, -0.075), (0.30, 0.13, 0.03), surf(0xe9edf2, 0.3, 0.6), 0.01); b.pipe([(-0.10, 0, -0.06), (-0.10, 0, 0.012), (-0.085, 0, 0.03), (0.085, 0, 0.03), (0.10, 0, 0.012), (0.10, 0, -0.06)], 0.013, surf(0x222222, 0.6), 8); [b.box((sg * 0.09, -0.073, -0.085), (0.03, 0.008, 0.035), surf(0xc3c8d0, 0.25, 1.0), 0.002) for sg in (-1, 1)]; s.held(side, b, 'side', 0.0, 'case')

    def x_skateboard(s, side='l'): b = s.new('skate'); [b.box((0, y, z), d, m, 0.01, R=R) for y, z, d, m, R in ((0, 0.0, (0.028, 0.21, 0.56), cloth((0x22c1c3, 'multi', [0xff006e, 0xffbe0b, 0x3a86ff], None, 0.06)), None), (0, 0.325, (0.028, 0.21, 0.13), surf(0x1c1c22, 0.9), kit.roty(0.25)), (0, -0.325, (0.028, 0.21, 0.13), surf(0x1c1c22, 0.9), kit.roty(-0.25)))]; [(b.box((0.035, 0, z), (0.04, 0.16, 0.05), surf(0xc3c8d0, 0.3, 1.0), 0.006), [b.cyl((0.06, y, z), 0.03, 0.04, surf(0xf8f4ea, 0.4), 14, 'y') for y in (-0.085, 0.085)]) for z in (-0.2, 0.2)]; s.held(side, b, 'side', 0.0, 'board', turn=kit_rz(90))

    def x_ball(s, side='r', k='basket'):
        b = s.new('ball'); r = 0.12 if k == 'basket' else 0.105; m = surf(0xd9702a, 0.7) if k == 'basket' else surf(0xfafafa, 0.4); ln = surf(0x1c1512, 0.7); b.ball((0, 0, 0), r, m, 24, 16)
        if k == 'basket': [b.lathe((0, 0, 0), [(r + 0.0015, -0.003), (r + 0.0015, 0.003)], ln, 28, caps=False, R=R) for R in (np.eye(3), kit.rotx(math.pi / 2), kit.roty(math.pi / 2))]
        else: [b.cyl(Vector(d).normalized() * (r - 0.0015), 0.034, 0.006, ln, 5, 'z') if False else b.ball(Vector(d).normalized() * (r - 0.028), 0.0315, ln, 8, 6) for d in ((0, 0, 1), (0, 0, -1), (1, 0.3, 0.4), (-1, -0.3, 0.4), (0.3, -1, 0.4), (-0.3, 1, 0.4), (0.8, -0.7, -0.4), (-0.8, 0.7, -0.4))]
        s.held(side, b, 'fist', 0.0, 'ball')

    def x_balloon(s, side='r', c=0xff3d7f): b = s.new('balloon'); b.smooth_lathe((0, 0, 1.0), [(0.001, -0.17), (0.05, -0.14), (0.115, -0.05), (0.135, 0.04), (0.11, 0.12), (0.06, 0.16), (0.001, 0.175)], surf(c, 0.12, coat=0.9), 24); b.lathe((0, 0, 0.82), [(0.018, 0), (0.004, 0.015)], surf(c, 0.2), 10); b.pipe([(0.012 * math.sin(i * 0.9), 0.012 * math.cos(i * 0.7), 0.045 * i) for i in range(19)], 0.002, surf(0xf0f0f0, 0.6), 4); s.held(side, b, 'up', 0.0)

    def x_shopbag(s, side='l', c=0xf28482): s.lib(side, 'shopping_bag', 'bag', c=c)

    def x_wateringcan(s, side='r'): s.lib(side, 'watering_can', 'can')

    def x_portfolio(s, side='l'): b = s.new('portfolio'); b.box((0, 0, -0.26), (0.03, 0.56, 0.44), surf(0x1c1c22, 0.6), 0.01); [b.box((sg * 0.017, y, -0.26 + dz), (0.004, 0.14, 0.11), surf(c, 0.5), 0.001) for sg in (-1, 1) for y, dz, c in ((-0.15, 0.08, 0xffbe0b), (0.02, -0.05, 0xff006e), (0.17, 0.09, 0x3a86ff))]; b.pipe([(0, -0.10, -0.045), (0, -0.10, 0.02), (0, -0.085, 0.036), (0, 0.085, 0.036), (0, 0.10, 0.02), (0, 0.10, -0.045)], 0.012, surf(0x1c1c22, 0.6), 8); s.held(side, b, 'side', 0.0, 'case', turn=kit_rz(90))

    def x_boba(s, side='r'): b = s.new('boba'); b.lathe((0, 0, 0), [(0.036, -0.085), (0.048, 0.075)], surf(0xe9c6a4, 0.25, coat=0.5), 20); [b.ball((0.036 * math.cos(a), 0.036 * math.sin(a), -0.075 + 0.014 * (i % 3)), 0.0105, surf(0x2a1610, 0.3), 7, 5) for i, a in enumerate([0.52 * j for j in range(12)])]; b.lathe((0, 0, 0.075), [(0.05, 0), (0.05, 0.01), (0.03, 0.022)], surf(0xffffff, 0.3), 20); b.bar((0.01, 0, 0.03), (0.025, 0, 0.19), 0.009, surf(0xff4f9a, 0.3), 10); s.held(side, b, 'up', 0.045)

    def x_tablet(s, side='l'): b = s.new('tablet'); b.box((0, 0, 0.09), (0.19, 0.012, 0.26), surf(0x23262e, 0.3, coat=0.4), 0.006); b.box((0, 0.0068, 0.09), (0.172, 0.002, 0.238), surf(0xeaf4ff, 0.15, emit=0.7), 0.0); [b.box((-0.055 + 0.037 * i, 0.0085, 0.02 + 0.022 * i), (0.024, 0.001, 0.05 + 0.044 * i), surf((0x3a86ff, 0x8338ec, 0xff006e, 0xffbe0b)[i], 0.3, emit=0.6), 0.0) for i in range(4)]; s.held(side, b, 'fist', 0.035, 'clipboard')

    def x_dumbbells(s): [s.held(d, b, 'fist', 0.0, 'dumbbell') for d in 'lr' for b in [s.db()]]

    def db(s): b = s.new('dumbbell'); m = surf(0xff4f9a, 0.35, coat=0.4); b.cyl((0, -0.0, -0.012), 0.013, 0.26, surf(0xc3c8d0, 0.3, 1.0), 14); [b.cyl((0, 0, z), 0.043, 0.055, m, 8) for z in (-0.127, 0.127)]; return b

    def x_guitar(s): b = s.new('guitarcase'); m = surf(0x26211f, 0.55); y = s.TD / 2 + 0.10; z = s.zat(0.45); b.cyl((0, y, z - 0.17), 0.20, 0.13, m, 24, 'y'); b.cyl((0, y, z + 0.09), 0.155, 0.13, m, 24, 'y'); b.box((0, y, z + 0.46), (0.12, 0.10, 0.62), m, 0.03); b.box((0, y, z + 0.80), (0.16, 0.10, 0.16), m, 0.03); [b.cyl((x, y + 0.067, z + q), 0.045, 0.004, surf(c, 0.5), 14, 'y') for x, q, c in ((-0.07, -0.2, 0xffbe0b), (0.08, -0.12, 0xe63946), (0.0, 0.1, 0x2ec4b6))]; s.strap(b, surf(0x6b4a2b, 0.6), 1, 0.05); s.put(b, 'spine_02')['bag'] = 1

    def x_map(s, side='l'): b = s.new('map'); [b.box((0.07 * (i - 1.5), 0.012 * (i % 2), 0.06), (0.072, 0.003, 0.24), surf((0xf7f2dc, 0xeaf3df)[i % 2], 0.9), 0.0, rz=0.3 * (1 if i % 2 else -1)) for i in range(4)]; [b.box((0.07 * (i - 1.5), 0.012 * (i % 2) + 0.004, 0.02 + 0.05 * ((i * 7) % 3)), (0.045, 0.002, 0.03), surf(c, 0.8), 0.0, rz=0.3 * (1 if i % 2 else -1)) for i, c in enumerate((0x7cc6ff, 0x90be6d, 0xffb4a2, 0xf9c74f))]; s.held(side, b, 'fist', 0.03, 'map')


def kit_hair(c): return cloth((c, 'hair'), rough=0.6, sheen=0.25)


def kit_rz(a): return Matrix.Rotation(math.radians(a), 3, 'Z')
