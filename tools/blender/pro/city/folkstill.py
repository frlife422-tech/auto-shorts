"""Stills of a place with its regulars inside the full town: python3 -m city.folkstill <city.blend> <place> <mood:view,view mood:view…> <outdir> [height] [samples]
The real street stands behind the windows. The duo and the residents of FOLK are seated and measured first; a crossing is printed."""
import sys, os, time
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city import kit, light, rooms, folk
import chars


def main():
    f, n, jobs, out = sys.argv[1:5]; H = int(sys.argv[5]) if len(sys.argv) > 5 else 480; spp = int(sys.argv[6]) if len(sys.argv) > 6 else 20
    bpy.ops.wm.open_mainfile(filepath=f); sc = bpy.context.scene; kit.COL.update({c.name: c for c in bpy.data.collections}); m = rooms.place(n); O = np.array(rooms.PLACES[n][1]); folk.ORG = O; clips = chars.load_clips()
    for k in {q[0] for q in folk.FOLK[n]} | {'bix', 'brutus'}:                      # nobody is in the street and inside at the same time
        for o in [o for o in bpy.data.objects if o.name.split('.')[0] == 'ch_' + k and o.type == 'ARMATURE']: [bpy.data.objects.remove(q, do_unlink=True) for q in list(o.children_recursive) + [o]]
    crowd = bpy.data.collections.new('passers'); sc.collection.children.link(crowd)
    for o in list(bpy.data.collections['people'].objects): crowd.objects.link(o); bpy.data.collections['people'].objects.unlink(o)
    far = [l for l in bpy.context.view_layer.layer_collection.children if not l.exclude and l.name not in ('people', 'cast', 'in_' + n, 'buildings', 'street')]          # 'cast' stays: people are built and posed in it
    for l in far: l.exclude = True                                                 # the city steps aside while the people are posed
    t0 = time.time(); A = folk.place(n, O, clips); kids = {o.name for _, a in A for o in [a] + list(a.children)}
    S = [o for o in bpy.data.collections['in_' + n].objects if o.type == 'MESH' and not o.hide_render and o.name not in kids and 'footrest' not in o.name and 'cushion' not in o.name and '_beam' not in o.name]
    for i, (k, a) in enumerate(A):
        R = folk.crossings(a, S + [o for _, b in A[i + 1:] for o in b.children if o.type == 'MESH' and not o.hide_render]); R and print('CROSS', n, k, R[:4], flush=True)
    print('posed', round(time.time() - t0), 's', [l.name for l in bpy.context.view_layer.layer_collection.children if not l.exclude], flush=True)
    for l in far: l.exclude = False
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 5; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03; sc.render.use_persistent_data = True
    if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
    os.makedirs(out, exist_ok=True)
    show = {o.name for o in bpy.data.collections['people'].objects if not o.hide_render}
    shots = 0
    for job in jobs.split():
        mood, views = job.split(':')
        for v in views.split(','):
            shots += 1
            if v == 'duo':                                                         # the pair stands on its own marks for the upright picture
                for _, a in [q for q in A if q[0] in ('bix', 'brutus')]: [bpy.data.objects.remove(o, do_unlink=True) for o in list(a.children) + [a]]
                A = [q for q in A if q[0] not in ('bix', 'brutus')]; [setattr(l, 'exclude', True) for l in far]; rooms.cast(n); [setattr(l, 'exclude', False) for l in far]
            rooms.lit(n, mood, v == 'street')
            if v == 'duo': show |= {o.name for o in bpy.data.collections['people'].objects if not o.hide_render}
            asp = rooms.camera(n, v); [setattr(o, 'hide_render', o.name not in show) for o in bpy.data.collections['people'].objects]          # camera() hides everybody but the pair
            if v == 'duo':                                                         # a resident right beside the lens would only show as a cut-off piece at the edge
                bpy.context.view_layer.update(); c0 = bpy.data.objects['citycam'].location; pair = [o.matrix_world.translation for o in bpy.data.collections['people'].objects if o.type == 'ARMATURE' and o.name.split('.')[0] in ('ch_bix', 'ch_brutus') and not o.hide_render]
                for k, b in A:
                    if k not in ('bix', 'brutus') and min([((b.matrix_world.translation - c0).xy).length - 0.7] + [((b.matrix_world.translation - q).xy).length for q in pair]) < 1.5: [setattr(o, 'hide_render', True) for o in b.children_recursive]
            sc.render.resolution_y = H if asp > 1 else int(H * 16 / 9); sc.render.resolution_x = int(sc.render.resolution_y * asp) // 2 * 2; t = time.time(); sc.render.filepath = os.path.join(out, f'{n}_{v}_{mood}.png' if not os.environ.get('SEQ') else f'f_{shots:04d}.png'); bpy.ops.render.render(write_still=True); print('shot', n, v, mood, round(time.time() - t), 's', flush=True)


if __name__ == '__main__': main()
