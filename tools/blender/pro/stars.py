"""The 10 parody stars (stage 6D): looks, their own haircuts, helmets, shoes, clothes and props, and the live parts (saber, ball, door...).

Everybody is recognisable in a second and carries one joke of ours. No crest, sponsor, logo or chest symbol anywhere.
Looks: starcast.py (group 'star' of cast.CAST). StarWear is mixed into wear.Actor; fx() moves the live parts for figure_rig."""
import math, os
from mathutils import Matrix, Vector
import bpy, numpy as np
import blocky, faces
from city import kit
from figure import surf, cloth, shade, hairmat, SH

LANG = os.environ.get('SHOW_LANG', 'pt')
FRONT = kit.rotx(math.pi / 2)                                                     # prism drawn in (x, z), thickness towards the camera
PINK = 0xff8cc0


class StarWear:
    # ---------------------------------------------------------------- shared
    def txt(s, body, size, m, M, bone, ex=.002):
        """Lettering anywhere on a bone: M places it in rest space (text plane x-z, facing -Y)."""
        o = kit.text(body, (0, 0, 0), size, m, extrude=ex, c='cast'); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.rotation_euler.to_matrix().to_4x4()); cu = o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
        o = bpy.data.objects.new(f'{s.name}_txt', me); kit.put(o, 'cast'); blocky.parent(o, s.arm, bone, M); return o

    def live(s, b, bone, kind, M=None, **k):
        """A part that moves by itself: its origin is the pivot. kind is read by fx()."""
        o = s.put(b, bone, prop=True, M=M); o['fx'] = kind; o['keep'] = 1
        for a, v in k.items(): o[a] = v
        return o

    def panel(s, b, x0, x1, t0, t1, m, t=.016, n=6, out=0.0, ch=.004):
        """Flat piece on the front of the torso that follows its slope."""
        for i in range(n): u0, u1 = s.zat(t0 + (t1 - t0) * i / n), s.zat(t0 + (t1 - t0) * (i + 1) / n); f0, f1 = s.fy(u0), s.fy(u1 - .003); h = u1 - u0; b.box(((x0 + x1) / 2, (f0 + f1) / 2 - out, (u0 + u1) / 2), (x1 - x0, t, math.hypot(h, f1 - f0) + .003), m, ch if n < 3 else .002, R=kit.rotx(-math.atan2(f1 - f0, h)))

    # ---------------------------------------------------------------- haircuts
    def hc_crest(s, b, h, C):                                                         # Cris: gelled front that climbs to one side
        C(b, top=1.05, front=0, side=.46, sd=.05, back=.40); h(-1.0, 1.0, -1.06, .95, 1.0, 1.15, ch=.03); lt = hairmat(0x5a3c30)
        for i in range(5): h(-1.04 + .40 * i, -.60 + .40 * i, -1.26 + .02 * i, .05, 1.02, 1.25 + .075 * i, ch=.03, R=kit.rotx(-.16) @ kit.roty(.10))
        [h(-.86 + .40 * i, -.80 + .40 * i, -1.285 + .02 * i, -.1, 1.10, 1.20 + .075 * i, m=lt, ch=.006, R=kit.rotx(-.16) @ kit.roty(.10)) for i in range(5)]; h(-.92, .92, -.1, .85, 1.12, 1.24, ch=.03)

    def hc_sweep(s, b, h, C):                                                         # Leo: soft side part that falls over the forehead
        C(b, side=.34, back=.18, front=0, top=1.13, sd=.10); [h(-1.12 + .42 * i, -.58 + .42 * i, -1.24, -.72, (.76, .80, .86, .90, .84)[i], 1.17, ch=.024, R=kit.roty(.20)) for i in range(5)]; h(-1.0, .98, -.85, .8, 1.08, 1.21, ch=.03); s.curls(b, 14, .06, (-.95, .95, -.9, .9, 1.12, 1.2))

    def hc_blondhawk(s, b, h, C):                                                     # Ney: shaved dark sides, bleached spikes
        C(b, top=1.04, front=0, side=.58, sd=.03, back=.42); a, c = hairmat(0xf3dc8c), hairmat(0xffefb8); h(-.52, .52, -1.08, .9, 1.0, 1.10, m=a, ch=.02)
        for j in range(6):
            for i in range(3): x = (-.34 + .34 * i + .08 * (j % 2)) * s.HW / 2; y = (-.95 + .34 * j) * s.HD / 2; p = Vector((x, y, s.crown + s.HH * .02)); d = Vector(((i - 1) * .24, -.20 + .13 * j, 1)).normalized(); b.bar(p, p + d * s.HS * (.42 - .035 * abs(j - 1.5)) * (1 if i == 1 else .82), s.HS * .105, (a, c)[(i + j) % 2], 4, r2=.008)

    def hc_shag(s, b, h, C):                                                          # Verde: uneven black mop
        C(b, top=1.15, side=.42, back=.28, front=.86, sd=.13); rn = s.rnd
        for x in (-.92, -.50, -.08, .34, .76): h(x - .27, x + .27, -1.24, -.72, .74 + rn.uniform(0, .10), 1.14, ch=.02, R=kit.roty(rn.uniform(-.2, .2)))
        for _ in range(15): x, y = rn.uniform(-.85, .85), rn.uniform(-.8, .9); h(x - .24, x + .24, y - .24, y + .24, 1.08, 1.24 + rn.uniform(0, .10), ch=.02, R=kit.rotx(rn.uniform(-.3, .3)) @ kit.roty(rn.uniform(-.35, .35)))
        [h(sg * 1.02, sg * 1.24, y, y + .42, .34 + .1 * k, .95, ch=.018, R=kit.roty(-sg * .16)) for sg in (-1, 1) for k, y in enumerate((-.4, .1, .6))]

    def hc_messy(s, b, h, C):                                                         # Harry: never met a comb, forehead open for the scar
        C(b, top=1.15, side=.38, back=.20, front=0, sd=.13); rn = s.rnd
        for x, z, a in ((-.98, .62, .22), (-.66, .74, .10), (.82, .74, -.34), (1.02, .60, -.24)): h(x - .23, x + .23, -1.24, -.72, z, 1.13, ch=.018, R=kit.roty(a))
        h(-.42, .80, -1.18, -.72, .985, 1.14, ch=.018)
        for x, y, l, ax, ay in ((-.6, -.5, .22, -.3, -.45), (0, -.62, .25, -.45, .1), (.6, -.4, .22, -.2, .45), (-.42, .2, .27, .15, -.35), (.36, .25, .30, .2, .3), (0, .72, .24, .5, 0), (-.8, .55, .2, .3, -.6), (.8, .6, .2, .3, .6)): h(x - .25, x + .25, y - .25, y + .25, 1.06, 1.10 + l, ch=.016, R=kit.rotx(ax) @ kit.roty(ay))
        [h(sg * 1.0, sg * 1.22, .62, 1.12, .10 + .16 * k, .5 + .16 * k, ch=.016, R=kit.roty(-sg * (.32 - .1 * k))) for sg in (-1, 1) for k in range(2)]

    def hc_saiyan(s, b, h, C):                                                        # Kakareko: a hedge of spikes twice as tall as his face
        C(b, top=1.04, side=.40, back=.12, front=0, sd=.10); u, v, H = s.HW / 2, s.HD / 2, s.HS; lt = hairmat(0x34323c)
        for x, y, z, d, l, r in ((-.55, -.25, 1.0, (-.85, -.05, .62), .80, .24), (-.22, -.3, 1.05, (-.36, -.10, 1), 1.02, .26), (.22, -.3, 1.05, (.22, -.12, 1), 1.12, .27), (.58, -.2, 1.0, (.80, -.05, .60), .90, .25), (-.9, 0, .78, (-1, 0, .12), .70, .22), (.92, 0, .80, (1, 0, .20), .74, .22), (-.92, .15, .50, (-1, .15, -.28), .48, .18), (.92, .15, .50, (1, .15, -.28), .48, .18), (0, .5, 1.0, (.05, .62, .85), .88, .26), (-.52, .75, .80, (-.55, .85, .35), .72, .23), (.52, .75, .80, (.55, .85, .35), .72, .23), (0, .95, .48, (0, 1, -.15), .52, .22), (-.1, 0, 1.08, (-.10, .25, 1), 1.0, .27), (-.45, -.80, 1.0, (-.45, -.55, .85), .52, .20), (.05, -.85, 1.0, (.10, -.60, .85), .58, .21), (.52, -.80, 1.0, (.50, -.50, .85), .52, .20)):
            p = Vector((x * u, y * v, s.chin + z * s.HH)); d = Vector(d).normalized(); q = p + d * H * l * .52; e = q + (d + Vector((0, 0, .22 if d.z > .3 else -.10))).normalized() * H * l * .48; b.bar(p - d * .03, q, H * r, s.hair, 4, r2=H * r * .72); b.bar(q - (e - q).normalized() * H * r * .30, e, H * r * .74, s.hair, 4, r2=.005)
        for x, z, dx, dz, l, r in ((-.62, .86, -.34, .30, .50, .19), (.0, .90, .06, .42, .54, .20), (.62, .86, .36, .28, .50, .19), (-.34, .62, -.22, -.18, .46, .19), (.34, .64, .20, -.14, .48, .19), (-.70, .40, -.44, -.50, .46, .17), (.02, .38, .02, -.62, .50, .19), (.70, .40, .42, -.52, .46, .17), (-.36, .18, -.16, -.95, .40, .16), (.36, .18, .18, -.95, .40, .16)):      # the back of the head, combed by an explosion
            p = Vector((x * u, v * 1.0, s.chin + z * s.HH)); d = Vector((dx, .85, dz)).normalized(); q = p + d * H * l * .45; e = q + (d + Vector((0, 0, .25 if dz > 0 else -.45))).normalized() * H * l * .50; b.bar(p - d * .04, q, H * r, s.hair, 4, r2=H * r * .72); b.bar(q - (e - q).normalized() * H * r * .30, e, H * r * .74, s.hair, 4, r2=.005)
        for x, z, dx, m in ((-.92, .52, -.10, s.hair), (-.52, .80, .14, s.hair), (-.08, .72, -.10, s.hair), (.36, .80, .16, s.hair), (.90, .54, .08, s.hair)):
            p = Vector((x * u, -v * 1.03, s.crown + .01)); e = Vector(((x + dx) * u, -v * 1.10 - .022, s.chin + z * s.HH)); b.bar(p, p.lerp(e, .45), H * .135, m, 4, r2=H * .115); b.bar(p.lerp(e, .45), e, H * .115, m, 4, r2=.005)

    # ---------------------------------------------------------------- shoes: (batch, spec, side, x, width, front, back, material, second material)
    def sh_cleat(s, b, S, d, x, w, f, bk, m, m2):
        bz = b.bz; gold = S[1] == 0xf2c230; m = surf(S[1], .22 if gold else .34, .85 if gold else 0.0, coat=.6); bz(x - w / 2 + .004, x + w / 2 - .004, f + .004, bk - .002, .014, .030, m2, .006); [b.cyl((x + q * w * .34, y, .009), .011, .018, surf(0xd9dde3, .3, .7), 8) for q in (-1, 1) for y in (f + .035, f + .085, bk - .055, bk - .018)]
        bz(x - w / 2, x + w / 2, f, bk, .026, .092, m, .026); bz(x - w * .40, x + w * .40, f + .06, f + .15, .084, .100, m2, .008); [b.box((x, f + .072 + .024 * i, .1015), (w * .5, .008, .008), m, .002) for i in range(4)]; bz(x - w * .22, x + w * .22, bk - .012, bk + .004, .05, .118, m, .008)
        [b.prism([(-.045, -.012), (.03, .004), (.05, .020), (-.02, .008)], 0, .006, m2, R=kit.rotz(math.pi / 2 * q) @ FRONT, off=(x + q * (w / 2 - .001), (f + bk) / 2, .058)) for q in (-1, 1)]

    def sh_plate(s, b, S, d, x, w, f, bk, m, m2):                                     # armour boot
        bz = b.bz; m = cloth((S[1], 'metal')); g = cloth((S[2], 'metal')); bz(x - w / 2 - .006, x + w / 2 + .006, f - .008, bk + .006, 0, .034, g, .008); bz(x - w / 2, x + w / 2, f + .05, bk, .030, .104, m, .016); bz(x - w * .46, x + w * .46, f, f + .085, .028, .084, g, .020); [b.box((x, f + .10 + .03 * i, .104), (w * .8, .016, .012), m, .003) for i in range(3)]
        t = s.new('shaft'); W = s.LW; t.box((x, 0, SH + .085), (W * 1.06, W * 1.06, .20), m, .016); t.box((x, 0, SH + .185), (W * 1.12, W * 1.12, .030), g, .008); t.box((x, -W * .54, SH + .09), (W * .5, .02, .12), g, .008); s.put(t, f'calf_{d}')

    def sh_web(s, b, S, d, x, w, f, bk, m, m2):
        mw = cloth((0xd8232f, 'web', 0x5c0a12, None, .075), rough=.6); b.bz(x - w / 2, x + w / 2, f, bk, .012, .096, mw, .028); b.bz(x - w / 2 + .004, x + w / 2 - .004, f + .003, bk - .003, 0, .016, surf(0x7a0f18, .7), .004); W = s.LW; h = s.knee - SH - .03; t = s.new('shaft'); t.box((x, 0, SH + h / 2 - .01), (W * 1.0, W * 1.0, h), mw, .014); t.box((x, 0, SH + h - .012), (W * 1.03, W * 1.03, .016), surf(0x7a0f18, .7), .004); s.put(t, f'calf_{d}')

    def sh_batslip(s, b, S, d, x, w, f, bk, m, m2):
        m = cloth(S[1], rough=.95, sheen=.8); k = surf(0x20212b, .7); b.bz(x - w / 2, x + w / 2, f, bk, 0, .026, m2, .010); b.bz(x - w / 2, x + w / 2, f, .012, .022, .098, m, .026); fb = s.new('sockfoot'); fb.bz(x - s.LW * .44, x + s.LW * .44, -.02, s.LW / 2 - .006, .02, .098, cloth(0x4b4f5e), .016); s.put(fb, f'foot_{d}')
        for q in (-1, 1): p = Vector((x + q * w * .26, f + .045, .088)); b.bar(p, p + Vector((q * .014, .004, .062)), .024, k, 4, r2=.003); b.ball((x + q * w * .17, f - .001, .064), .0105, k, 8, 6); b.prism([(q * .003, 0), (q * .02, 0), (q * .0115, -.018)][::q], 0, .006, surf(0xffffff, .3), R=FRONT, off=(x + q * .006, f + .001, .044))

    def sh_bare(s, b, S, d, x, w, f, bk, m, m2):
        b.bz(x - w / 2, x + w / 2, f + .055, bk, 0, .100, s.skin, .030); nail = surf(shade(s.skinhex, 1.35), .35); n = 4; tw = w / n
        for i in range(n): k = 1.25 if i == (0 if x > 0 else n - 1) else 1 - .05 * i; X = x - w / 2 + tw * (i + .5); b.box((X, f + .045, .036 * k), (tw * .94, .105 * k, .072 * k), s.skin, .020); b.box((X, f - .008 * k + .002, .050 * k), (tw * .55, .012, .026), nail, .004)

    # ---------------------------------------------------------------- tops
    def t_kit(s, T, m):
        """Football shirt: ribbed collar, side vents, big number front and back, own name on the back."""
        s.neckring(cloth((T['trim'], 'rib')), .040, .62); c = surf(T.get('nc', 0xffffff), .6); z = s.zat(.50); s.text(T['num'], T.get('ns', .30), c, (0, s.fy(z) - .003, z), 'spine_02'); s.text(T['num'], s.TH * .50, c, (0, s.TD / 2 + .004, s.zat(.42)), 'spine_02', back=True); s.text(T['name'], .085, c, (0, s.TD / 2 + .004, s.zat(.84)), 'spine_02', back=True)
        z = s.L + .112; w = s.width(z); tp = s.look.get('taper') or (1, 1, 1, 1); s.B('spine_02', 'hem', (w * 1.02, s.TD * tp[1] * 1.02, .035), (0, 0, z), cloth(T.get('hem', T['trim'])), bevel=.008)

    def t_plate(s, T, m):
        """Captain Iron: chest, belly and back plates, gold shoulder caps, and the microwave."""
        r, g, k = cloth(m), cloth((T['gold'], 'metal')), surf(0x24252d, .45, .4); b = s.new('plates'); W = s.TW
        [s.panel(b, sg * .012 if sg > 0 else -W * .485, W * .485 if sg > 0 else -.012, .60, .985, r, .040, 1, .010, .016) for sg in (-1, 1)]; s.panel(b, -W * .30, W * .30, .34, .57, r, .034, 1, .006, .014); s.panel(b, -W * .24, W * .24, .13, .31, r, .030, 1, .004, .012); [b.box((sg * s.width(s.zat(.3)) * .5, 0, s.zat(z)), (.018, s.TD * .7, s.TH * .10), g, .006) for sg in (-1, 1) for z in (.20, .33, .46)]
        b.box((0, s.TD / 2 + .010, s.zat(.72)), (W * .84, .045, s.TH * .46), r, .018); [b.box((0, s.TD / 2 + .008, s.zat(z)), (W * .56, .034, s.TH * .12), g if z < .3 else r, .010) for z in (.22, .38)]; [b.cyl((sg * W * .2, s.TD / 2 + .036, s.zat(.74)), .062, .022, k, 20, 'y') for sg in (-1, 1)]; [b.cyl((sg * W * .2, s.TD / 2 + .044, s.zat(.74)), .046, .014, surf(0xffd98a, .3, emit=2.0), 20, 'y') for sg in (-1, 1)]
        s.around(b, s.zat(.08), .016, .055, g); b.lathe((0, 0, s.top - .008), [(s.HS * .40, 0), (s.HS * .42, .02), (s.HS * .33, .055)], g, 24); s.put(b, 'spine_02')
        for d, sg in (('l', 1), ('r', -1)):
            A, w = s.AL, s.AW; s.B(f'upperarm_{d}', 'cap', (w * 1.16, w * 1.24, w * 1.20), (sg * (s.ax + w * .10), 0, s.az + .012), g, bevel=w * .30, seg=4); s.B(f'upperarm_{d}', 'band', (.030, w * 1.07, w * 1.07), (sg * (s.ax + A * .38), 0, s.az), g, bevel=.006); s.B(f'lowerarm_{d}', 'gauntlet', (A * .30, w * 1.14, w * 1.14), (sg * (s.ax + A * .80), 0, s.az), r, bevel=.022); s.B(f'lowerarm_{d}', 'gauntband', (.028, w * 1.20, w * 1.20), (sg * (s.ax + A * .67), 0, s.az), g, bevel=.008)
            s.B(f'thigh_{d}', 'cuisse', (s.LW * .84, .034, (s.L - s.knee) * .60), (sg * s.lx, -s.LW * .5 - .004, (s.L + s.knee) / 2 + .02), g, bevel=.012); s.B(f'calf_{d}', 'poleyn', (s.LW * .78, .052, s.LW * .60), (sg * s.lx, -s.LW * .5 - .006, s.knee), g, bevel=.018)
        s.microwave()

    def microwave(s):
        """His 'reactor': a microwave door with popcorn behind it, a clock that says 0:30 and a door that opens."""
        z = s.zat(.765); y = s.fy(z) - .034; w, h = s.TW * .42, s.TH * .27; k = surf(0x2f303a, .35, .3, coat=.5); b = s.new('micro'); t = .020; b.box((0, y - .012, z), (w + .05, .050, h + .05), k, .014); b.box((0, y - .036, z), (w - .02, .012, h - .02), surf(0x9fe9ff, .3, emit=1.1), .002); rn = s.rnd
        for i in range(46): a = rn.uniform(-.46, .46); q = rn.random(); b.ball((a * (w - .03), y - .046 - .004 * rn.random(), z - h * .5 + .016 + q * q * h * .42), rn.uniform(.009, .015), surf(rn.choice((0xfff6da, 0xffeab0, 0xfffdf2)), .7), 7, 5)
        cz = z - h / 2 - .058; b.box((0, y - .006, cz), (w * .86, .036, .044), k, .008); b.box((-w * .12, y - .026, cz), (w * .46, .006, .032), surf(0x0b2a30, .2), .002); [b.cyl((w * (.20 + .11 * i), y - .027, cz), .010, .010, surf((0x7dff9a, 0xff5a4d)[i], .3, emit=1.2), 12, 'y') for i in range(2)]; s.put(b, 'spine_02'); s.txt('0:30', .032, surf(0x7dff9a, .3, emit=3.0), Matrix.Translation((-w * .12, y - .030, cz)), 'spine_02')
        d = s.new('microdoor'); fr = surf(0x4a4c59, .3, .5, coat=.5); [d.box(c, q, fr, .005) for c, q in (((w / 2, -.004, h / 2 + .005), (w + .034, t, .022)), ((w / 2, -.004, -h / 2 - .005), (w + .034, t, .022)), ((-.005, -.004, 0), (.022, t, h + .03)), ((w + .005, -.004, 0), (.022, t, h + .03)))]; d.box((w / 2, -.004, 0), (w, .006, h), surf(0xc8f4ff, .04, coat=1.0, alpha=.14), 0); [d.bar((w * (i + 1) / 7, -.009, -h / 2), (w * (i + 1) / 7, -.009, h / 2), .0016, fr, 4) for i in range(6)]
        d.bar((w - .012, -.030, -h * .32), (w - .012, -.030, h * .32), .0075, surf(0xe9edf2, .2, .9), 8); [d.bar((w - .012, -.006, q * h * .30), (w - .012, -.030, q * h * .30), .006, surf(0xe9edf2, .2, .9), 6) for q in (-1, 1)]; s.live(d, 'spine_02', 'door', Matrix.Translation((-w / 2, y - .050, z)))

    def t_webs(s, T, m):
        """Spider Kid: blue suit, red webbed chest, belt and shoulders."""
        w = cloth((0xd8232f, 'web', 0x5c0a12, None, .075), rough=.6); b = s.new('webpanel'); W = s.TW; s.panel(b, -W * .31, W * .31, .16, .99, w, .014, 5, .002); b.box((0, s.TD / 2 + .004, s.zat(.60)), (W * .60, .014, s.TH * .80), w, .003); s.around(b, s.zat(.12), .008, .060, w); [b.box((sg * W * .40, 0, s.top + .002), (W * .2 + .006, s.TD + .012, .020), w, .005) for sg in (-1, 1)]; [b.box((sg * W * .40, y, s.zat(.86)), (W * .2 + .004, .012, s.TH * .28), w, .003) for sg in (-1, 1) for y in (s.fy(s.zat(.86)) - .002, s.TD / 2 + .003)]; s.put(b, 'spine_02'); s.neckring(w, .046, .54)

    def t_pajama(s, T, m):
        """The Bat Guy: flannel pyjamas under a very serious cape."""
        mm = cloth(m); tr = cloth(0x2b2d38); s.shirtcollar(mm); b = s.new('placket'); s.panel(b, -.026, .026, .08, .94, mm, .012, 8, .004); s.put(b, 'spine_02'); s.buttons([s.zat(z) for z in (.18, .36, .54, .72, .88)], surf(0xf1ece0, .35), r=.014); b = s.new('zzz'); z = s.zat(.62); x = s.TW * .23; b.box((x, s.fy(z) - .006, z), (.22, .014, .15), cloth(0x20212b), .018); [b.box((x, s.fy(z) - .012, z + q * .066), (.17, .006, .005), cloth(0xe0b12e), 0) for q in (-1, 1)]; s.put(b, 'spine_02'); s.txt('Zzz', .098, surf(0xe0b12e, .55), Matrix.Translation((x, s.fy(z) - .016, z)), 'spine_02')
        s.pocket(-s.TW * .24, s.zat(.60), mm, .14, .14, tr)

    def t_bare(s, T, m):
        """Big Green Buddy: nothing but muscles, modelled, not painted."""
        b = s.new('muscle'); k = s.skin; W = s.TW; dk = surf(shade(s.skinhex, .72), .6)
        for sg in (-1, 1):
            a, c = (.012, W * .43) if sg > 0 else (-W * .43, -.012); s.panel(b, a, c, .62, .90, k, .080, 1, .010, .036); b.ball((sg * W * .27, s.fy(s.zat(.66)) - .050, s.zat(.665)), .018, dk, 10, 6, .6)
            for j in range(3): x = sg * W * .098; s.panel(b, x - W * .085, x + W * .085, .20 + .135 * j, .325 + .135 * j, k, .050, 1, .006, .022)
            b.box((sg * W * .23, .02, s.top + .035), (W * .26, s.TD * .56, .11), k, .045, R=kit.roty(sg * .42)); b.box((sg * W * .24, s.TD / 2 + .004, s.zat(.70)), (W * .40, .07, s.TH * .42), k, .034, R=kit.roty(sg * .10)); b.box((sg * W * .335, s.fy(s.zat(.40)) + .012, s.zat(.40)), (W * .13, .05, s.TH * .36), k, .024, R=kit.roty(-sg * .16))
        s.put(b, 'spine_02')
        for d, sg in (('l', 1), ('r', -1)): s.B(f'upperarm_{d}', 'delt', (s.AW * 1.10, s.AW * 1.16, s.AW * 1.12), (sg * (s.ax + s.AW * .10), 0, s.az + .02), k, bevel=s.AW * .36, seg=4); s.B(f'upperarm_{d}', 'biceps', (s.AL * .24, s.AW * .96, s.AW * .5), (sg * (s.ax + s.AL * .33), 0, s.az + s.AW * .30), k, bevel=s.AW * .20, seg=4)
        for d, sg in (('l', 1), ('r', -1)):                                          # ragged hem of the trousers: teeth all round the shin
            t = s.new('rags'); W_ = s.LW * 1.05; x = sg * s.lx; z = s.knee - s.LW * .10; mp = cloth(s.look['legs']['m']); t.box((x, 0, (z + s.knee + s.LW * .52) / 2), (W_, W_, s.knee + s.LW * .52 - z), mp, .030); n = 5
            for i in range(n):
                q = W_ / n; u = -W_ / 2 + q * i; l = .055 + .035 * ((i * 7 + (d == 'l') * 3) % 4)
                for R, off in ((FRONT, (x, -W_ / 2 + .014, z)), (kit.rotz(math.pi) @ FRONT, (x, W_ / 2 - .014, z)), (kit.rotz(math.pi / 2) @ FRONT, (x + W_ / 2 - .014, 0, z)), (kit.rotz(-math.pi / 2) @ FRONT, (x - W_ / 2 + .014, 0, z))): t.prism([(u, .02), (u + q * .5, -l), (u + q, .02)], 0, .014, mp, R=R, off=off)
            s.put(t, f'calf_{d}')

    def t_gloom(s, T, m):
        """Lord Gloom: quilted suit, chest and shoulder armour, belt with boxes, and a progress panel stuck at 99%."""
        g = cloth((0x17181f, 'gloss')); st = surf(0x6d7183, .28, .8); b = s.new('armour'); W = s.TW; s.panel(b, -W * .46, W * .46, .72, .99, g, .040, 1, .008, .018); [b.box((sg * W * .37, 0, s.top + .012), (W * .30, s.TD + .05, .040), g, .016) for sg in (-1, 1)]; b.box((0, s.TD / 2 + .008, s.zat(.80)), (W * .9, .036, s.TH * .36), g, .016); [b.box((sg * W * .33, s.fy(s.zat(.5)) - .004, s.zat(.5)), (.040, .020, s.TH * .40), g, .008) for sg in (-1, 1)]
        s.around(b, s.zat(.10), .014, .070, g); [b.box((x, s.fy(s.zat(.10)) - .030, s.zat(.10)), (q, .036, .072), st if i == 1 else g, .008) for i, (x, q) in enumerate(((-W * .26, .10), (0, .11), (W * .26, .10)))]; [b.cyl((sg * W * .26 + .02 * k, s.fy(s.zat(.10)) - .050, s.zat(.10)), .007, .008, surf((0xff3b3b, 0x63f0e4)[k > 0], .3, emit=2.0), 10, 'y') for sg in (-1, 1) for k in (-1, 1)]
        z = s.zat(.53); y = s.fy(z); w, h = .27, .225; b.box((0, y - .018, z), (w, .052, h), st, .014); b.box((0, y - .042, z), (w - .034, .010, h - .034), surf(0x0f2f3a, .15, coat=.7), .004); [b.box((-.085 + .034 * i, y - .044, z - h / 2 + .0085), (.022, .010, .009), surf((0xff3b3b, 0xffc53a, 0x63f0e4, 0x9aa0b4, 0x9aa0b4, 0xff3b3b)[i], .3, emit=.9), .001) for i in range(6)]; s.put(b, 'spine_02'); cy = surf(0x63f0e4, .3, emit=3.2); s.txt('99%', .046, cy, Matrix.Translation((0, y - .050, z)), 'spine_02')
        r = s.new('spin')
        for i in range(8): a = i * math.pi / 4; r.ball((.070 * math.cos(a), 0, .070 * math.sin(a)), .0045 + .0011 * i, cy, 10, 7)
        s.live(r, 'spine_02', 'spin', Matrix.Translation((0, y - .050, z)))
        for d, sg in (('l', 1), ('r', -1)): w = s.AW; s.B(f'upperarm_{d}', 'cap', (w * 1.10, w * 1.18, w * 1.14), (sg * (s.ax + w * .08), 0, s.az + .010), g, bevel=w * .28, seg=4); s.B(f'lowerarm_{d}', 'gauntlet', (s.AL * .26, w * 1.12, w * 1.12), (sg * (s.ax + s.AL * .82), 0, s.az), g, bevel=.020); s.B(f'calf_{d}', 'greave', (s.LW * .80, .040, (s.knee - SH) * .74), (sg * s.lx, -s.LW * .5 - .004, (s.knee + SH) / 2 + .01), g, bevel=.014)

    def t_gi(s, T, m):
        """Kakareko: crossed orange jacket over a blue shirt, blue sash with real tails."""
        o, bl = cloth(m), cloth(T['under']); b = s.new('gi'); W = s.TW; dk = cloth(shade(m, .86) if isinstance(m, int) else shade(m[0], .86))
        zt = s.top - .002; zb = s.zat(.50); y = min(s.fy(zt - .02), s.fy(zb)) ; b.prism([(-W * .22, zt), (0, zb), (W * .22, zt)], 0, .010, bl, R=FRONT, off=(0, y + .004, 0))
        for sg in (-1, 1): P = [(sg * W * .20, zt), (sg * W * .30, zt), (sg * W * .055 - .02, s.zat(.40)), (-sg * W * .02, s.zat(.46))]; b.prism(P[::-sg], 0, .016 + .004 * (sg > 0), dk, R=FRONT, off=(0, y + .002, 0)); b.box((sg * W * .25, 0, s.top + .006), (W * .105, s.TD + .02, .016), dk, .004)
        s.put(b, 'spine_02'); s.neckring(bl, .036, .60); b = s.new('sash'); z = s.zat(.10); s.around(b, z, .016, .090, bl); f = s.fy(z) - .030; b.box((W * .10, f, z), (.085, .046, .085), bl, .018); s.put(b, 'pelvis'); ms = cloth(T['under'], soft=True); [s.flap(f'sash{i}', 'pelvis', [(W * .10 + q - .030, f - .020), (W * .10 + q + .030, f - .020), (W * .10 + q + .030, f), (W * .10 + q - .030, f)], z - .01, l, ms, 'front', n=2, stiff=.7, legs='l') for i, (q, l) in enumerate(((-.034, .30), (.036, .24)))]

    # ---------------------------------------------------------------- helmets (the face, lenses included, is painted by faces.py)
    def x_ironhelm(s, c=0xb5202a, g=0xf0b429):
        b = s.new('helm'); m, y = cloth((c, 'metal')), cloth((g, 'metal')); h = s.hb; h(b, -1.12, 1.12, -1.08, 1.14, .92, 1.13, m, .035); h(b, -.92, .92, -.92, 1.0, 1.10, 1.21, m, .035); h(b, -1.12, 1.12, .92, 1.17, -.06, 1.05, m, .03); [h(b, sg * .985, sg * 1.13, -1.09, 1.12, -.06, 1.04, m, .024) for sg in (-1, 1)]; h(b, -1.10, 1.10, -1.13, -.96, .82, 1.09, m, .022)
        W, D = s.HW / 2, s.HD / 2; b.prism([(-W * .20, s.crown), (-W * .13, s.chin + s.HH * .66), (0, s.chin + s.HH * .60), (W * .13, s.chin + s.HH * .66), (W * .20, s.crown)], 0, .022, m, R=FRONT, off=(0, -D * 1.02, 0)); [b.prism([(sg * W * 1.10, s.chin + s.HH * .52), (sg * W * .80, s.chin + s.HH * .30), (sg * W * .58, s.chin - .015), (sg * W * 1.10, s.chin - .015)][::-sg], 0, .024, m, R=FRONT, off=(0, -D * 1.015, 0)) for sg in (-1, 1)]
        h(b, -.60, .60, -1.10, -.92, -.055, .055, y, .012); [(b.cyl((sg * W * 1.15, .01, s.chin + s.HH * .50), .068, .024, y, 20, 'x'), b.cyl((sg * W * 1.19, .01, s.chin + s.HH * .50), .036, .024, surf(0x9fe9ff, .3, emit=2.0), 16, 'x')) for sg in (-1, 1)]; [h(b, sg * .36 - .05, sg * .36 + .05, -.9, .95, 1.19, 1.235, y, .008) for sg in (-1, 1)]; s.put(b, 'Head')

    def x_cowl(s, c=0x20212b):
        b = s.new('cowl'); m = surf(c, .62); h = s.hb; W, D = s.HW / 2, s.HD / 2; h(b, -1.07, 1.07, -1.06, 1.10, .95, 1.085, m, .028); h(b, -1.07, 1.07, .95, 1.12, -.12, 1.02, m, .024); [h(b, sg * .975, sg * 1.09, -1.045, 1.08, -.12, 1.02, m, .016) for sg in (-1, 1)]; h(b, -1.02, 1.02, -.92, 1.05, -.13, -.01, m, .016)
        [h(b, sg * .82, sg * 1.085, -1.075, -.95, -.10, .42, m, .012) for sg in (-1, 1)]; [b.box((sg * W * .50, -D * 1.03, s.chin + s.HH * .715), (W * .92, .030, .034), m, .010, R=kit.roty(sg * -.20)) for sg in (-1, 1)]; b.prism([(-W * .13, s.chin + s.HH * .70), (-W * .15, s.chin + s.HH * .40), (0, s.chin + s.HH * .325), (W * .15, s.chin + s.HH * .40), (W * .13, s.chin + s.HH * .70)], 0, .034, m, R=FRONT, off=(0, -D * 1.0, 0))
        for sg in (-1, 1): p = Vector((sg * W * .80, -.02, s.crown - .02)); b.bar(p, p + Vector((sg * .012, .004, .135)), .062, m, 4, r2=.036); b.bar(p + Vector((sg * .012, .004, .135)), p + Vector((sg * .010, .012, .27)), .036, m, 4, r2=.004)
        s.put(b, 'Head'); b = s.new('cowlneck'); b.box((0, 0, s.top + .012), (s.HW * 1.24, s.HD * 1.20, .080), m, .026); [b.box((sg * s.TW * .37, 0, s.top + .014), (s.TW * .30, s.TD + .055, .034), m, .012) for sg in (-1, 1)]; s.put(b, 'spine_02')

    def x_gloomhelm(s, c=0x17181f):
        b = s.new('helm'); m = cloth((c, 'gloss')); g = surf(0x454857, .25, .5, coat=.6); h = s.hb; W, D = s.HW / 2, s.HD / 2; h(b, -1.06, 1.06, -1.06, 1.10, .90, 1.08, m, .045); h(b, -.84, .84, -.86, .90, 1.05, 1.17, m, .040); h(b, -.12, .12, -1.14, 1.05, 1.0, 1.205, m, .016)
        [h(b, sg * 1.03, sg * 1.15, -1.02, 1.12, -.20, .98, m, .022, R=kit.roty(-sg * .16)) for sg in (-1, 1)]; h(b, -1.12, 1.12, 1.02, 1.16, -.24, 1.0, m, .022, R=kit.rotx(.16)); [h(b, sg * 1.10, sg * 1.36, -1.10, 1.22, -.27, -.13, m, .016) for sg in (-1, 1)]; h(b, -1.34, 1.34, 1.12, 1.36, -.29, -.15, m, .016)
        [b.box((sg * W * .50, -D * 1.09, s.chin + s.HH * .80), (W * 1.08, .058, .050), m, .016, R=kit.roty(sg * -.20)) for sg in (-1, 1)]; [b.prism([(sg * W * 1.02, s.chin + s.HH * .46), (sg * W * .56, s.chin + s.HH * .40), (sg * W * .38, s.chin + s.HH * .03), (sg * W * .62, s.chin - .02), (sg * W * 1.02, s.chin + s.HH * .10)][::-sg], 0, .030, g, R=FRONT, off=(0, -D * 1.0, 0)) for sg in (-1, 1)]
        P = [(-W * .13, s.chin + s.HH * .46), (-W * .36, s.chin + s.HH * .08), (W * .36, s.chin + s.HH * .08), (W * .13, s.chin + s.HH * .46)]; b.prism(P, 0, .040, g, R=FRONT, off=(0, -D * 1.0, 0)); [b.box((0, -D - .043, s.chin + s.HH * (.13 + .062 * i)), (W * (.56 - .10 * i), .010, .012), surf(0x08090c, .4), .002) for i in range(4)]; h(b, -.62, .62, -1.08, -.9, -.09, .07, g, .012); [b.cyl((sg * W * .50, -D - .040, s.chin + s.HH * .045), .020, .030, surf(0x8b90a5, .25, .9), 14, 'y') for sg in (-1, 1)]
        s.put(b, 'Head')

    # ---------------------------------------------------------------- accessories
    def x_armband(s, text=None):
        w = s.AW * 1.21; x = s.ax + s.AL * .185; s.B('upperarm_l', 'armband', (.085, w, w), (x, 0, s.az), cloth(0xffffff), bevel=.012); [s.B('upperarm_l', 'armbandln', (.010, w + .004, w + .004), (x + q * .034, 0, s.az), cloth(0x1d1a22), bevel=.004) for q in (-1, 1)]
        T = text or ('EU' if LANG == 'pt' else 'ME'); m = surf(0x1d1a22, .6); s.txt(T, .062, m, Matrix.Translation((x, -w / 2 - .003, s.az)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y'), 'upperarm_l'); s.txt(T, .062, m, Matrix.Translation((x, 0, s.az + w / 2 + .003)) @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Rotation(-math.pi / 2, 4, 'Y'), 'upperarm_l')

    def x_shortbeard(s, c):
        b = s.new('shortbeard'); m = hairmat(c); h = s.hb; h(b, -.99, .99, -1.055, -.60, -.045, .135, m, .012); [(h(b, sg * .74, sg * 1.02, -1.052, -.55, .10, .36, m, .010), h(b, sg * .97, sg * 1.035, -.98, .30, -.03, .52, m, .008)) for sg in (-1, 1)]; h(b, -.97, .97, -.9, -.25, -.045, .02, m, .010)
        [h(b, sg * .02 if sg > 0 else -.34, .34 if sg > 0 else -.02, -1.09, -.95, .325, .375, m, .006, R=kit.roty(sg * .10)) for sg in (-1, 1)]; h(b, -.10, .10, -1.075, -.95, .10, .165, m, .005); s.put(b, 'Head')

    def football(s, r=.105):
        b = s.new('football'); b.ball((0, 0, 0), r, surf(0xfafafa, .38, coat=.3), 26, 18); k = surf(0x2b2b38, .5); g = (1 + 5 ** .5) / 2
        for v in [Vector(p).normalized() for a in (-1, 1) for c in (-g, g) for p in ((0, a, c), (a, c, 0), (c, 0, a))]: q = v.to_track_quat('Z', 'Y').to_matrix(); P = [(r * .34 * math.cos(i * 1.2566), r * .34 * math.sin(i * 1.2566)) for i in range(5)]; b.prism(P, 0, .0035, k, R=np.array(q), off=tuple(v * (r * .945)))
        return b

    def x_football(s):
        """The ball that never leaves his foot. figure_rig calls fx(): it stays on the floor, touching the boot, and rolls."""
        o = s.football().done(coll='cast'); o.parent = s.arm; o.matrix_parent_inverse = Matrix(); o['fx'] = 'ball'; o['prop'] = 1; o['keep'] = 1; o['r'] = .105; o['x'] = -s.lx; o['y'] = -s.LW / 2 - .09 - .105 - .004; o.location = (o['x'], o['y'], .105); o.rotation_mode = 'QUATERNION'

    def x_stretcher(s):
        b = s.new('stretcher'); w = surf(0x8a5a35, .55, coat=.2); c = cloth(0xf1ece0); y = s.TD / 2 + .085; z0, z1 = s.L - .30, s.top + s.HS + .16; [b.bar((x, y, z0), (x, y, z1), .021, w, 12) for x in (-.105, .105)]; [b.bar((x, y, z), (x, y, z + .13), .025, surf(0x2b2d38, .7), 12) for x in (-.105, .105) for z in (z0, z1 - .13)]; zc = (z0 + z1) / 2 + .02; h = (z1 - z0) * .66; b.box((0, y + .010, zc), (.190, .075, h), c, .030); [b.box((0, y + .010, zc + q * h * .30), (.205, .090, .035), surf(0x2456b8, .6), .008) for q in (-1, 1)]
        t = surf(0x159a94, .5); b.box((0, y + .052, zc), (.030, .008, .100), t, .002); b.box((0, y + .052, zc), (.100, .008, .030), t, .002); s.strap(b, surf(0x5a3a22, .6), 1, .040); s.put(b, 'spine_02')['bag'] = 1

    def x_kneeplaster(s, sg=1):
        b = s.new('kneeplaster'); m = surf(0xf3cfa4, .8); y = -s.LW * .5 - .004; [b.box((sg * s.lx, y - .003 * i, s.knee), (s.LW * .74, .010, .038), m, .004, R=kit.roty(a)) for i, a in enumerate((.6, -.6))]; b.box((sg * s.lx, y - .006, s.knee), (.040, .010, .040), surf(0xffffff, .8), .004); s.put(b, 'calf_l' if sg > 0 else 'calf_r')

    def x_pouches(s, c=0xe0b12e):
        b = s.new('pouches'); m = surf(c, .5, coat=.2); z = s.zat(.09); s.around(b, z, .014, .055, m); f = s.fy(z) - .026; b.box((0, f - .004, z), (.075, .022, .066), surf(shade(c, 1.1), .3, .6), .006); [(b.box((x, f, z - .004), (.075, .040, .078), m, .010), b.box((x, f - .018, z + .022), (.079, .012, .026), surf(shade(c, .8), .5), .004)) for x in [s.TW * q for q in (-.38, -.22, .22, .38)]]; s.put(b, 'pelvis')

    def x_batcape(s, c=0x20212b, ln=None, cut=.085, clasp=0xe0b12e):
        """Cape cut in scallops; long enough to step on, which is the joke."""
        w = s.TW / 2 + .035; y = s.TD / 2 + .024; n = 9; X = [-w + 2 * w * i / (n - 1) for i in range(n)]; wave = lambda i: .012 * (i % 2); o = [(x, y + wave(i)) for i, x in enumerate(X)] + [(x, y + .022 + wave(i)) for i, x in reversed(list(enumerate(X)))]; ln = ln or s.top - .035
        ob = s.flap('cape', 'spine_02', o, s.top + .005, ln, cloth(c, soft=True), 'rear', n=4, flare=1.38, stiff=.9, w0=1.8); V = ob.data.vertices; k = len(o)
        for j in range(k):
            i = j if j < n else k - 1 - j
            for r_, q in ((1, 1.0), (2, .35)):
                if i % 2: V[len(V) - r_ * k + j].co.z += cut * q
        b = s.new('clasp'); [b.cyl((sg * s.TW * .27, s.fy(s.zat(.95)) - .012, s.zat(.95)), .024, .014, surf(clasp, .3, .7), 16, 'y') for sg in (-1, 1)]; s.put(b, 'spine_02')

    def x_torch(s, side='r'):
        """Torch that is always on; the cone is a prop of its own so a scene can swap it for a real spot."""
        b = s.new('torch'); m = surf(0xc43b3b, .3, coat=.5); k = surf(0x23242c, .5); R = kit.rotx(math.pi / 2); b.lathe((0, 0, 0), [(.026, -.10), (.028, -.095), (.028, .07), (.044, .115), (.046, .150), (.040, .152)], m, 22, R=R); b.lathe((0, 0, 0), [(.0385, .1525), (.001, .1525)], surf(0xfff6cf, .2, emit=9.0), 22, R=R); b.box((0, 0, .031), (.018, .050, .010), k, .003); [b.lathe((0, 0, 0), [(.0295, z), (.0295, z + .008)], k, 22, caps=False, R=R) for z in (-.08, -.06, -.04)]; return s.held(side, b, 'aim', 0.0, 'torch')

    def x_bird(s, sg=1):
        """A small yellow tenant on the shoulder."""
        b = s.new('bird'); y = cloth((0xffd23e, 'knit')); d = cloth(0xf2b01e); k = surf(0x17110f, .15); b.ball((0, 0, .060), .056, y, 16, 11, .92); b.ball((0, -.030, .132), .043, y, 16, 11); [b.box((q * .054, .012, .062), (.014, .070, .046), d, .010, R=kit.rotx(-.3)) for q in (-1, 1)]; b.box((0, .072, .052), (.040, .060, .012), d, .004, R=kit.rotx(.35)); b.bar((0, -.068, .128), (0, -.102, .122), .013, surf(0xff8a2b, .4), 4, r2=.002); [b.ball((q * .024, -.066, .144), .0068, k, 8, 6) for q in (-1, 1)]; [b.bar((q * .018, 0, 0), (q * .018, 0, .02), .004, surf(0xff8a2b, .5), 6) for q in (-1, 1)]; [b.bar((0, .0, .172), (q * .008, .012, .194), .004, d, 5) for q in (-1, 0, 1)]
        s.live(b, 'spine_02', 'bird', Matrix.Translation((sg * s.TW * .30, -.02, s.top + .085)) @ Matrix.Rotation(.35 * sg, 4, 'Z'))

    def x_daisy(s, sg=-1): b = s.new('daisy'); p = Vector((sg * s.HW * .60, -s.HD * .36, s.chin + s.HH * .80)); R = Vector((sg * .6, -1, .15)).to_track_quat('Z', 'Y').to_matrix(); [b.box(p + R @ Vector((.030 * math.cos(i * 1.0472), .030 * math.sin(i * 1.0472), 0)), (.034, .020, .008), surf(0xffffff, .7), .006, R=np.array(R @ Matrix.Rotation(i * 1.0472, 3, 'Z'))) for i in range(6)]; b.ball(p + R @ Vector((0, 0, .004)), .015, surf(0xffcf3a, .6), 10, 7); s.put(b, 'Head')

    def x_tape(s):
        x, ez, r = s.eye(); b = s.new('tape'); y = -s.HD / 2 - .024; b.box((0, y, ez + r * .22), (.040, .024, .034), surf(0xfafaf5, .8), .005, R=kit.roty(.12)); [b.box((q * .010, y - .012, ez + r * .22), (.002, .002, .030), surf(0xcfcfc8, .8), 0) for q in (-1, 0, 1)]; s.put(b, 'Head')

    def x_robehood(s, c=0x23222e, lin=0x5b3a94): b = s.new('hood'); m, l = cloth(c), cloth(lin); b.box((0, s.TD * .5 + .02, s.top - .015), (s.HS * 1.10, .11, .17), m, .045, R=kit.rotx(-.2)); b.box((0, s.TD * .5 - .035, s.top + .070), (s.HS * .86, .06, .030), l, .012); s.put(b, 'spine_02')

    def x_duckpocket(s):
        """One of his 'successful' spells, living in the chest pocket."""
        z = s.zat(.44); x = s.TW * .355; y = s.fy(z) - .030; b = s.new('duckpocket'); m = cloth(0x2f2e3c); b.box((x, y + .006, z - .030), (.120, .040, .105), m, .010); q = surf(0xffd23e, .5); b.ball((x, y - .004, z + .046), .038, q, 14, 10); b.box((x, y - .046, z + .038), (.032, .030, .010), surf(0xff8a2b, .4), .004); [b.ball((x + e * .017, y - .036, z + .056), .0058, surf(0x17110f, .15), 8, 6) for e in (-1, 1)]; s.put(b, 'spine_02')

    def x_spellwand(s, side='r'):
        b = s.new('spellwand'); w = surf(0x7a4a26, .45, coat=.35); d = surf(0x4a2a14, .45, coat=.3); b.lathe((0, 0, 0), [(.014, -.075), (.019, -.066), (.015, -.045), (.017, 0), (.015, .045), (.018, .052), (.012, .060), (.0095, .20), (.0055, .33), (.003, .335)], w, 14); [b.lathe((0, 0, 0), [(.0178, z), (.0178, z + .006)], d, 14, caps=False) for z in (-.030, -.012, .006, .024)]; return s.held(side, b, 'fist', 0.0, 'spellwand')

    def x_gumhand(s, side='r'):
        """Bubble gum that will not let go: a string from the hand to somebody's receipt."""
        b = s.new('gumhand'); m = surf(PINK, .16, coat=.8); b.ball((0, 0, 0), .044, m, 14, 10, .8); P = [(0, -.006, -.02), (.02, -.05, -.10), (.05, -.10, -.15), (.09, -.13, -.135), (.12, -.14, -.09)]; [b.bar(P[i], P[i + 1], (.022, .012, .009, .012)[i], m, 8, r2=(.012, .009, .012, .018)[i]) for i in range(4)]; r = surf(0xfdfdf8, .85); b.box((.135, -.142, -.13), (.075, .004, .150), r, .001, R=kit.roty(.15)); [b.box((.137, -.1455, -.09 - .018 * i), (.050 - .014 * (i % 2), .002, .005), surf(0x8d8d8a, .8), 0, R=kit.roty(.15)) for i in range(5)]; return s.held(side, b, 'up', 0.0, 'gumhand')

    def x_stuck(s):
        """What the gum picked up today: a sock, a bus ticket and a price tag on his back."""
        y = s.TD / 2 + .012; b = s.new('stuck'); m = surf(PINK, .16, coat=.8)
        for x, z, r in ((-.10, .74, .042), (.12, .52, .036), (-.06, .30, .032)): b.ball((x * s.TW / .54, y, s.zat(z)), r, m, 14, 8, .5)
        k = cloth((0xffffff, 'h', 0x2ec4b6, None, .045)); b.box((-.10 * s.TW / .54, y + .022, s.zat(.60)), (.062, .024, .145), k, .010, R=kit.roty(.12)); b.box((-.082 * s.TW / .54, y + .022, s.zat(.60) - .080), (.105, .026, .050), k, .014, R=kit.roty(.12)); b.box((.12 * s.TW / .54, y + .018, s.zat(.46)), (.085, .004, .105), surf(0xffd23f, .8), .001, R=kit.roty(-.2)); b.box((-.05 * s.TW / .54, y + .014, s.zat(.24)), (.075, .004, .050), surf(0xf6f2ea, .8), .001, R=kit.roty(.3)); s.put(b, 'spine_02')['bag'] = 1

    def x_saber(s, side='r'):
        """Red saber that switches on like a progress bar: nine cells, one after the other."""
        b = s.new('saber'); m = surf(0x9aa0b4, .22, .9); k = surf(0x15161c, .5); b.lathe((0, 0, 0), [(.018, -.120), (.023, -.112), (.023, -.080), (.020, -.076), (.020, .070), (.026, .078), (.026, .108), (.021, .114)], m, 20); [b.lathe((0, 0, 0), [(.0222, z), (.0222, z + .012)], k, 20, caps=False) for z in (-.060, -.038, -.016, .006, .028)]; b.box((0, -.024, .056), (.014, .012, .022), surf(0xff3b3b, .3, emit=1.6), .003); o = s.held(side, b, 'fist', 0.0, 'saber', scale=1.0); names = []
        for i in range(9): c = s.new(f'cell{i}'); c.cyl((0, 0, .046), .0165, .080, surf(0xff0a0a, .3, emit=3.2), 14); c.cyl((0, 0, .046), .0075, .084, surf(0xff6a5a, .3, emit=6.0), 10); q = c.done(coll='cast'); q.parent = o; q.matrix_parent_inverse = Matrix(); q.location = (0, 0, .118 + .092 * i); q['fx'] = 'cell'; q['i'] = i; q['prop'] = 1
        return o

    def x_noodles(s, side='l'):
        """The meal that recharges him; the noodles go down as he eats."""
        b = s.new('noodles'); w = surf(0xfdfaf2, .2, coat=.7); r = surf(0xd2402e, .3, coat=.6); b.smooth_lathe((0, 0, 0), [(.034, -.050), (.036, -.040), (.062, -.026), (.092, .010), (.104, .046), (.100, .048), (.088, .014), (.056, -.016), (.001, -.020)], w, 30); b.lathe((0, 0, 0), [(.1045, .030), (.1055, .044)], r, 30, caps=False); b.lathe((0, 0, 0), [(.037, -.052), (.037, -.042)], r, 24); o = s.held(side, b, 'up', .0, 'noodles', grip='tray', scale=1.0)
        c = s.new('broth'); c.lathe((0, 0, 0), [(.094, .026), (.001, .027)], surf(0xd9822b, .12, coat=.8), 28); rn = s.rnd; n = surf(0xffe29a, .4, coat=.3)
        for i in range(16): a = rn.uniform(0, 6.28); q = rn.uniform(.02, .06); P = [Vector((q * math.cos(a) + .030 * math.cos(a + 1.3 * j) * (1 + .3 * j), q * math.sin(a) + .030 * math.sin(a + 1.3 * j) * (1 + .3 * j), .030 + .014 * math.sin(j * 1.7 + i))) for j in range(6)]; c.pipe([p if Vector((p.x, p.y)).length < .086 else Vector((p.x, p.y, p.z)) * (.086 / Vector((p.x, p.y)).length) for p in P], .0052, n, 6)
        c.ball((.040, -.030, .038), .026, surf(0xfffdf5, .4), 14, 9, .7); c.ball((.040, -.030, .050), .013, surf(0xffa21f, .3, coat=.6), 12, 8, .7); [c.cyl((-.045 + .018 * i, .036 - .012 * i, .040), .013, .008, surf((0xff9ec4, 0x6fbf4a, 0x6fbf4a)[i], .6), 12) for i in range(3)]; q = c.done(coll='cast'); q.parent = o; q.matrix_parent_inverse = Matrix(); q['fx'] = 'broth'; q['prop'] = 1; return o

    def x_chopsticks(s, side='r'):
        b = s.new('chopsticks'); m = surf(0xa86c38, .4, coat=.4); [b.bar((q * .009, 0, .06), (q * .003, 0, -.20), .0055, m, 8, r2=.0035) for q in (-1, 1)]; [b.bar((q * .0092, 0, .06), (q * .0085, 0, .035), .0062, surf(0xd2402e, .4), 8) for q in (-1, 1)]; return s.held(side, b, 'fist', .012, 'chopsticks')


# ------------------------------------------------------------------ live parts
def parts(arm): return [o for o in arm.children_recursive if o.get('fx')]


def fx(arm, spec, t, f=None):
    """Pose the live parts for one instant; keyed when f is given. A tic drives them through its own 'fx' dict: saber 0..1, door 0..1, eat 0..1, ball (dx, dy, dz)."""
    P = arm.get('_fx')
    if P is None: P = arm['_fx'] = [o.name for o in parts(arm)] or ['']
    v = (spec or {}).get('fx', {})
    for nm in P:
        o = bpy.data.objects.get(nm)
        if o is None: continue
        k = o['fx']; keys = []
        if k in ('spin', 'door', 'bird') and 'm0' not in o: o['m0'] = [x for r in o.matrix_basis for x in r]
        if k == 'spin': o.rotation_mode = 'XYZ'; o.rotation_euler.y = math.floor(t * 9) * math.pi / 4; keys = ['rotation_euler']
        elif k == 'door': o.rotation_mode = 'XYZ'; o.rotation_euler.z = -math.radians(115) * v.get('door', 0.0); keys = ['rotation_euler']
        elif k == 'bird': j = v.get('bird', 0.0); o.rotation_mode = 'XYZ'; o.delta_location.z = .018 * abs(math.sin(t * 5.2)) * (math.sin(t * 1.1) > .2) + j; o.delta_rotation_euler.z = .45 * math.sin(math.floor(t * 1.6) * 2.4); keys = ['delta_location', 'delta_rotation_euler']
        elif k == 'cell': q = max(.001, min(1.0, v.get('saber', 1.0) * 9 - o['i'])); o.scale = (1 if q > .01 else .001, 1 if q > .01 else .001, q); keys = ['scale']
        elif k == 'broth': q = 1 - v.get('eat', 0.0); o.location.z = -.040 * (1 - q); o.scale = (.45 + .55 * q,) * 2 + (max(.05, q),); keys = ['location', 'scale']
        elif k == 'ball': ball(arm, o, v.get('ball'), f); keys = ['location', 'rotation_quaternion']
        if f is not None: [o.keyframe_insert(q, frame=f) for q in keys]


_BALL = {}


def ball(arm, o, off, f):
    """Keep the football on the floor against the right boot (or where the tic puts it) and roll it by the distance it travelled."""
    from mathutils import Quaternion
    P = arm.pose.bones['foot_r']; M = P.matrix @ arm.data.bones['foot_r'].matrix_local.inverted(); p = M @ Vector((o['x'], o['y'], .105)); h = arm.matrix_world.translation.z; q = Vector((p.x, p.y, o['r'] - h * 0))
    if off: q = Vector((o['x'] + off[0], o['y'] + off[1], o['r'] + off[2]))
    W = arm.matrix_world @ q; st = _BALL.get(o.name)
    if f is None or st is None or f <= st[0] or f - st[0] > 1: r = Quaternion()
    else: d = W - st[1]; d.z = 0; r = Quaternion(Vector((0, 0, 1)).cross(d), d.length / o['r']) @ st[2] if d.length > 1e-5 else st[2]
    _BALL[o.name] = (f if f is not None else -99, W, r); o.location = q; o.rotation_quaternion = arm.matrix_world.to_quaternion().inverted() @ r
