"""Moving line-up of the cast (studio, 24 fps, 16:9).
python3 castclip.py <shot 0-6> <out_dir> [first last step] [height] [spp]   renders one shot; frames already on disk are skipped
python3 castclip.py jobs                        writes jobs/castclip.txt (one line per runner, see render-pro.yml)
python3 castclip.py join <dir with the shot mp4s> <out.mp4>"""
import sys, os, math, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FPS = 24; TRIO = [('tony', 'vo', 'sindico'), ('policial', 'entregador', 'gerente'), ('rival', 'vizinha', 'barbeiro'), ('pipoqueiro', 'feirante', 'confeiteiro'), ('diretor', 'seguranca', 'dog'), ('max', 'glorp', 'oops')]
NAME = dict(tony='TONY', vo='VÓ', sindico='SÍNDICO', policial='POLICIAL', entregador='ENTREGADOR', gerente='GERENTE', rival='RIVAL', vizinha='VIZINHA', barbeiro='BARBEIRO', pipoqueiro='PIPOQUEIRO', feirante='FEIRANTE', confeiteiro='CONFEITEIRO', diretor='DIRETOR', seguranca='SEGURANÇA', dog='CACHORRO', max='MAX KNUCKLE', glorp='GLORP', oops='PROF. OOPS')
LEN = [86] * 6 + [130]; TINT = [(.98, .62, .42), (.45, .66, .95), (.62, .82, .45), (.98, .78, .35), (.70, .55, .92), (.35, .72, .72), (.62, .74, .88)]


def cove(deg, y0):
    """Curved studio backdrop in the floor colour, so no horizon line shows."""
    import bpy
    V = []; F = []; r = 5.0; n = 14; L = [(y0 - 30, 0)] + [(y0 + r * math.sin(math.pi / 2 * i / n), r - r * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)] + [(y0 + r, 30)]
    for y, z in L: V += [(-40, y, z), (40, y, z)]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(L) - 1)]; me = bpy.data.meshes.new('cove'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('cove', me); bpy.context.scene.collection.objects.link(o); me.materials.append(bpy.data.materials['floor']); o.rotation_euler.z = math.radians(deg); bpy.data.objects.remove(bpy.data.objects['floor'])


def shot(k, out, a, z, step, H, spp):
    import bpy, chars, cast, dog, castshow as cs, figure_rig as rig
    bpy.ops.wm.read_factory_settings(use_empty=True); clips = chars.load_clips(); sc = bpy.context.scene; sc.render.fps = FPS; n = LEN[k]; fd = os.path.join(out, f'faces{k}_{a}'); t0 = time.time()
    c = TINT[k]; cs.studio(5.5 if k < 6 else 10, tuple(.35 + .5 * x for x in c)); bpy.data.materials['floor'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*[x * .55 for x in c], 1); cove(*((0, 5.5) if k < 6 else (40, 12.0)))
    if k < 6:
        for i, key in enumerate(TRIO[k]):
            x = ((-1.85, .12, 1.72) if k in (2, 4, 5) else (-1.45, 0, 1.45))[i]; y = (.25, -.1, .25)[i]
            if key == 'dog':
                d = dog.build('dog'); d['root'].location.x = x - .1; d['root'].location.y = y - .1; d['root'].rotation_euler.z = math.radians(-40); m = n // 2; dog.act(d, 'sit', 0, m); dog.act(d, 'scratch', m + 1, n); continue
            p = cast.build(key); p.location = (x, y, p.location.z); p.rotation_euler.z = math.radians((8, 0, -8)[i]); rig.perform(p, clips, 0, n, 'Idle_Loop', cast.CAST[key].get('tic'), None, phase=11 * i, face_dir=fd)
        back = .8 if k in (2, 4, 5) else 0; cam = cs.cam((0, -9.8 - back, 1.5), (0, 0, 1.16), 60); cam.keyframe_insert('location', frame=0); cam.location.y = -8.9 - back; cam.keyframe_insert('location', frame=n)
    else:
        R = cast.RESIDENTS; R = list(R.keys()) if isinstance(R, dict) else list(R); lane = [(-1.7, 1), (0.4, 1), (2.5, 1)]
        for li, (y, sg) in enumerate(lane):
            L = []
            for key in R[li::3]: p = cast.build(key); cl = cast.CAST[key].get('clip', 'Walk_Loop'); cl = cl if 'Walk' in cl else 'Walk_Loop'; v = rig.stride(p, clips, cl); sp = min(1.8, max(1.0, .025 / v)); L.append((v * sp, sp, key, p, cl))
            for j, (v, sp, key, p, cl) in enumerate(sorted(L, key=lambda q: -q[0])):          # the quickest walks in front, so nobody walks into the next one
                x0 = -sg * (j * 1.75 - 3.0); rig.perform(p, clips, 0, n, cl, None, lambda f, x0=x0, y=y, sg=sg, v=v: (x0 + sg * v * f, y, 90 * sg), phase=5 * j + li, speed=sp, face_dir=fd); print(key, round(v * FPS, 2), 'm/s', flush=True)
        cs.cam((7.4, -8.6, 2.5), (.2, .3, 1.02), 60)
    if spp == 0: return touch(k, a, z, step)
    cs.setup(H, 16 / 9, spp); sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'; print('built', round(time.time() - t0, 1), flush=True)
    for f in range(a, min(z, n - 1) + 1, step):
        o = os.path.join(out, f'f_{f:04d}.png')
        if os.path.exists(o): continue
        sc.frame_set(f); t = time.time(); sc.render.filepath = os.path.join(out, f'tmp{k}_{f}.png'); bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, o); f % 20 or print('frame', k, f, round(time.time() - t, 1), flush=True)


def touch(k, a, z, step):
    """No actor may touch another one: exact mesh overlap between everybody on the sampled frames (spp 0 runs this instead of rendering)."""
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    sc = bpy.context.scene; root = lambda o: root(o.parent) if o.parent else o; O = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent and not o.hide_render]; bad = {}; n = 0
    for f in range(a, min(z, LEN[k] - 1) + 1, step):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); G = {}; n += 1
        for o in O: e = o.evaluated_get(dg); B = np.array([e.matrix_world @ Vector(c) for c in e.bound_box]); G.setdefault(root(o).name, []).append((o, e, B.min(0), B.max(0)))
        K = list(G); T = {}

        def tree(o, e):
            if o.name not in T: me = e.to_mesh(); T[o.name] = BVHTree.FromPolygons([e.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]) if len(me.polygons) else None; e.to_mesh_clear()
            return T[o.name]
        for i, p in enumerate(K):
            for q in K[i + 1:]:
                for o, e, lo, hi in G[p]:
                    for o2, e2, lo2, hi2 in G[q]:
                        if (lo < hi2).all() and (hi > lo2).all() and tree(o, e) and tree(o2, e2) and tree(o, e).overlap(tree(o2, e2)): bad.setdefault((p, q), []).append((f, o.name, o2.name))
    for q, v in bad.items(): print('TOUCH', q, len(v), v[:2])
    print('shot', k, 'frames', n, 'FAIL' if bad else 'PASS', flush=True)


CUT = [2] * 6 + [6]                                          # runners per shot


def parts(k): n, c = LEN[k], CUT[k]; e = [round(n * i / c) for i in range(c + 1)]; return [(e[i], e[i + 1] - 1) for i in range(c)]


def join(src, mp4):
    from PIL import Image, ImageDraw, ImageFont
    seg = []; out = os.path.join(src, 'join'); os.makedirs(out, exist_ok=True)
    for k in range(7):
        P = [f'{src}/c{k}{i}.mp4' for i in range(CUT[k])]; W, H = (int(x) for x in subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', P[0]], text=True).strip().split(',')[:2])
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../assets/fonts/InterDisplay-Black.otf'), s); T = [NAME[x] for x in TRIO[k]] if k < 6 else ['24 MORADORES']
        for i, w in enumerate(T):
            s = int(W * (.026 if k < 6 else .036)); x = W * (.5 + .27 * (i - 1)) if k < 6 else W / 2; y = H * .915; b = d.textbbox((x, y), w, font=F(s), anchor='mm'); d.rounded_rectangle((b[0] - s * .6, b[1] - s * .5, b[2] + s * .6, b[3] + s * .5), s * .5, fill=(20, 24, 32, 215)); d.text((x, y), w, font=F(s), fill='white', anchor='mm')
        im.save(f'{out}/lab{k}.png'); o = f'{out}/seg{k}.mp4'; n = len(P); subprocess.run(['ffmpeg', '-v', 'error', '-y'] + [q for p in P for q in ('-i', p)] + ['-i', f'{out}/lab{k}.png', '-filter_complex', ''.join(f'[{i}:v]' for i in range(n)) + f'concat=n={n}:v=1[v];[v][{n}:v]overlay', '-r', str(FPS), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', o], check=True); seg.append(f"file '{os.path.abspath(o)}'")
    open(f'{out}/list.txt', 'w').write('\n'.join(seg)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{out}/list.txt', '-c', 'copy', '-movflags', '+faststart', mp4], check=True)


if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == 'join': join(A[1], A[2])
    elif A[0] == 'jobs': open('jobs/castclip.txt', 'w').write(''.join(f'c{k}{i} python3 castclip.py {k} $OUT {a} {z} 1 1080 16\n' for k in range(7) for i, (a, z) in enumerate(parts(k))))
    else: k = int(A[0]); os.makedirs(A[1], exist_ok=True); a, z, s = (int(x) for x in A[2:5]) if len(A) > 4 else (0, LEN[k] - 1, 1); shot(k, A[1], a, z, s, int(A[5]) if len(A) > 5 else 1280, int(A[6]) if len(A) > 6 else 8)
