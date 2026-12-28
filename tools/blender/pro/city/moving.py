"""Everything that moves in a place, on camera: doors, drawers, display cases, curtains, escalators, rides, machines.
   python3 -m city.moving <place.blend> <part> <outdir> f0 f1 step H spp     |     python3 -m city.moving jobs"""
import math, os, sys, time
import bpy
from . import kit, rooms
from .inside import set_joint

N = 72


def ease(a, b, f): t = min(1.0, max(0.0, (f - a) / (b - a))); return t * t * (3 - 2 * t)


def swing(f, a=6, b=28, c=46, d=66): return ease(a, b, f) - ease(c, d, f)


def joints(*names, w=swing, full=1.0, start=0.0):
    """Open and close the joints whose name holds one of these words."""
    def go():
        O = [o for o in bpy.data.objects if 'joint' in o and any(n in o.name for n in names)]; assert O, names
        for o in O:
            for f in range(N + 1): set_joint(o, (start + (full - start) * w(f)) * o['lim']); [o.keyframe_insert(k, frame=f) for k in ('location', 'rotation_euler', 'scale')]
    return go


def escalator(): from . import mall; mall.run(0, N)


def ride(name, a0, speed):
    def go():
        from . import places
        for o in [q for q in bpy.data.objects if q.get('ride') and q.name.startswith(name)]:
            for f in range(N + 1): places.turn(o, a0 + speed * f); [q.keyframe_insert(k, frame=f) for q in [o, *o.children] for k in ('location', 'rotation_euler')]
    return go


def arcade(claw=None, n=N):
    def go(): from . import arcade as A; A.alive(0, n, claw=claw)
    return go


def both(*F): return lambda: [f() for f in F]


PARTS = {       # part: (place, light, camera, target, lens, what moves)
    'case': ('bakery', 'day', (4.35, 6.95, 1.7), (2.9, 5.7, 0.95), 15, joints('bakery_case_2')),
    'till': ('bakery', 'day', (6.1, 7.25, 1.75), (5.35, 5.6, 1.08), 24, joints('bakery_till')),
    'ovens': ('bakery', 'day', (5.2, 8.9, 1.7), (6.9, 11.7, 1.0), 20, both(joints('oven_2'), joints('proofer'), joints('turntable', w=lambda f: f / N))),
    'popper': ('cinema', 'night', (10.75, 11.7, 1.85), (9.75, 10.3, 1.65), 16, joints('popper_L', 'popper_R')),
    'screen': ('cinema', 'night', (13.5, 14.6, 4.2), (13.5, 28.0, 2.6), 17, joints('cinema_curtain', w=lambda f: ease(8, 60, f))),
    'doors': ('cinema', 'day', (8.9, 7.6, 1.9), (8.9, 2.8, 1.45), 20, joints('cinema_entry')),
    'stage': ('theatre', 'night', (13.5, 8.6, 2.2), (13.5, 21.4, 2.3), 17, joints('theatre_curtain', w=lambda f: ease(8, 62, f), full=1.0)),
    'escalator': ('mall', 'day', (19.3, 6.6, 1.75), (20.6, 13.0, 2.6), 18, escalator),
    'horses': ('funland', 'night', (106.0, 33.9, 2.0), (113.4, 39.0, 2.3), 15, ride('carousel', 0, 1.1)),
    'ferris': ('funland', 'night', (108.0, 53.5, 1.7), (116.6, 62.0, 8.8), 13, ride('ferris', 10, 0.55)),
    'hockey': ('arcade', 'night', (6.7, 6.9, 1.95), (8.75, 4.8, 0.85), 18, arcade()),
    'hoops': ('arcade', 'night', (3.55, 8.4, 1.8), (1.3, 11.8, 1.45), 16, arcade()),
    'claw': ('arcade', 'night', (4.15, 3.45, 1.75), (2.75, 1.35, 1.3), 31, arcade(claw=4, n=144)),
}


def main():
    A = sys.argv[1:]
    if A[0] == 'jobs':
        for p, q in PARTS.items():
            for k in range(2): print(f'{p}{k} python3 -m city.rooms build {q[0]} /tmp/w.blend && python3 -m city.moving /tmp/w.blend {p} $OUT {k * 36} {k * 36 + 35} 1 720 40')
        return
    bpy.ops.wm.open_mainfile(filepath=A[0]); part, out = A[1], A[2]; f0, f1, st, H, spp = map(int, A[3:8]); n, mood, p, t, lens, go = PARTS[part]
    sc = bpy.context.scene; kit.COL.update({c.name: c for c in bpy.data.collections}); m = rooms.place(n); m.VIEWS['moving'] = (p, t, lens, 16 / 9); rooms.quality(sc, spp); rooms.camera(n, 'moving'); rooms.lit(n, mood); go(); os.makedirs(out, exist_ok=True)
    sc.render.resolution_y = H; sc.render.resolution_x = H * 16 // 9
    for f in range(f0, f1 + 1, st):
        q = os.path.join(out, f'f_{f:04d}.png')
        if os.path.exists(q): continue
        t = time.time(); sc.frame_set(f); sc.render.filepath = q; bpy.ops.render.render(write_still=True); print(part, f, round(time.time() - t), 's', flush=True)


if __name__ == '__main__': main()
