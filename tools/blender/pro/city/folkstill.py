"""Stills of a place with its regulars inside the full town: python3 -m city.folkstill <city.blend> <place> <mood:view,view mood:view…> <outdir> [height] [samples]
The real street stands behind the windows. The duo and the residents of FOLK are seated and measured first; a crossing is printed."""
import sys, os, time
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city import kit, light, rooms, folk
import chars


def main():
    f, n, jobs, out = sys.argv[1:5]; H = int(sys.argv[5]) if len(sys.argv) > 5 else 480; spp = int(sys.argv[6]) if len(sys.argv) > 6 else 20
    bpy.ops.wm.open_mainfile(filepath=f); sc = bpy.context.scene; kit.COL.update({c.name: c for c in bpy.data.collections}); m = rooms.place(n); O = np.array(rooms.PLACES[n][1]); folk.ORG = O; clips = chars.load_clips(); A = folk.place(n, O, clips); kids = {o.name for _, a in A for o in [a] + list(a.children)}
    S = [o for o in bpy.data.collections['in_' + n].objects if o.type == 'MESH' and not o.hide_render and o.name not in kids and 'footrest' not in o.name and 'cushion' not in o.name]
    for i, (k, a) in enumerate(A):
        R = folk.crossings(a, S + [o for _, b in A[i + 1:] for o in b.children if o.type == 'MESH' and not o.hide_render]); R and print('CROSS', n, k, R[:4], flush=True)
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 5; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03; sc.render.use_persistent_data = True
    if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
    os.makedirs(out, exist_ok=True)
    for job in jobs.split():
        mood, views = job.split(':')
        for v in views.split(','):
            if v == 'duo':                                                         # the pair stands on its own marks for the upright picture
                for _, a in [q for q in A if q[0] in ('bix', 'brutus')]: [bpy.data.objects.remove(o, do_unlink=True) for o in list(a.children) + [a]]
                A = [q for q in A if q[0] not in ('bix', 'brutus')]; rooms.cast(n)
            light.apply(mood, 0.6, 58, getattr(m, 'GLOW', 0.3)); sc.view_settings.exposure += getattr(m, 'EXP', {}).get(mood, -1.45 if mood == 'night' else 0.0); rooms.dim(n, getattr(m, 'FILL', {}).get(mood, 0.75 if mood == 'night' else 1.0))
            asp = rooms.camera(n, v); sc.render.resolution_y = H if asp > 1 else int(H * 16 / 9); sc.render.resolution_x = int(sc.render.resolution_y * asp) // 2 * 2; t = time.time(); sc.render.filepath = os.path.join(out, f'{n}_{v}_{mood}.png'); bpy.ops.render.render(write_still=True); print('shot', n, v, mood, round(time.time() - t), 's', flush=True)


if __name__ == '__main__': main()
