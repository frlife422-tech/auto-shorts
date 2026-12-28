"""Pose sheet of a star, 1920x1080: front, walk, back, seated, the gesture as acted in starclip and the 12 faces.
python3 starsheet.py <star> <out.png> [spp] [scale] [frame of the acted gesture.png] [where the crop is centred, 0-1]"""
import sys, os, math
import numpy as np
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import castshow as cs, castclip, starclip, cast, faces, chars, figure_rig as rig
from city import kit
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../assets/fonts/InterDisplay-Black.otf')
PT = dict(neutral='neutro', happy='feliz', sad='triste', angry='bravo', rage='fúria', shocked='chocado', scared='assustado', smug='convencido', suspicious='desconfiado', scheming='tramando', tired='cansado', disgusted='enojado', confused='confuso', crying='chorando', love='apaixonado', proud='orgulhoso', embarrassed='sem graça', laughing='gargalhada')

if __name__ == '__main__':
    k, out = sys.argv[1:3]; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 40; Z = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0; px = lambda v: round(v * Z); L = cast.CAST[k]
    out_ = out + '.tmp.png'; W_, H_ = 1920, 1080; sheet = Image.new('RGB', (px(W_), px(H_)), (18, 22, 34)); d = ImageDraw.Draw(sheet); ft = lambda s: ImageFont.truetype(FONT, px(s)); pw, ph, top = 268, 560, 72; G = sys.argv[5] if len(sys.argv) > 5 else None; gx = float(sys.argv[6]) if len(sys.argv) > 6 else .5; tint = (.50, .74, .90) if k in ('cris', 'ferro', 'aranha', 'kaka') else tuple(.35 + .65 * v for v in starclip.S_[k][2]); fw, fh = 317, 216
    bpy.ops.wm.read_factory_settings(use_empty=True); clips = chars.load_clips(); cs.studio(6); castclip.cove(0, 4.0); q = [n for m in bpy.data.materials if m.name.startswith('floor') and m.use_nodes for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']; sc = bpy.context.scene; [(n.id_data.links.remove(n.inputs['Base Color'].links[0]) if n.inputs['Base Color'].links else None, setattr(n.inputs['Base Color'], 'default_value', (*[v ** 2.2 for v in tint], 1))) for n in q]; bpy.data.worlds[0].node_tree.nodes['Background'].inputs[0].default_value = (*[.45 + .5 * v for v in tint], 1); a = cast.build(k); E = ('neutral',) + faces.CORE; edge = dict(fill=(255, 255, 255), stroke_width=px(2), stroke_fill=(20, 24, 36))
    PT.update(panic='pânico', shock_x='choque total')

    def span(loc, tgt):                                                            # edges of the whole figure (arms, cape, props, stool) seen from loc, as slopes: left, right, bottom, top
        dg = bpy.context.evaluated_depsgraph_get(); f = (Vector(tgt) - Vector(loc)).normalized(); r_ = f.cross(Vector((0, 0, 1))).normalized(); u = r_.cross(f); R = []
        for o in [x for x in bpy.data.objects if x.type == 'MESH' and not x.hide_render and (x in a.children_recursive or x.name.startswith('stool'))]:
            e = o.evaluated_get(dg); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); e.to_mesh_clear()
            if not len(v): continue
            M = np.array(e.matrix_world); q_ = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3] - np.array(loc); z = q_ @ np.array(f); X, Y = q_ @ np.array(r_) / z, q_ @ np.array(u) / z; R.append((X.min(), X.max(), Y.min(), Y.max()))
        R = np.array(R); return R[:, 0].min(), R[:, 1].max(), R[:, 2].min(), R[:, 3].max()

    def shoot(w, hh, loc, tgt, lens, shift=(0, 0)): c_ = cs.cam(loc, tgt, lens).data; c_.shift_x, c_.shift_y = shift; cs.setup(px(hh), w / hh, spp); sc.render.filepath = out_; bpy.ops.render.render(write_still=True); return Image.open(out_).convert('RGB').resize((px(w), px(hh)))
    for i, m in enumerate(('frente', 'andando', 'costas', 'sentado')):                            # seated last: it takes the bag off
        a.location = (0, 0, 0); a.rotation_euler = (0, 0, math.radians({'frente': -14, 'andando': -38, 'costas': 165, 'gesto': -10}.get(m, 0)))
        if m == 'sentado':
            b = kit.Batch('stool'); wd = chars.mat('wood', (0.35, 0.2, 0.1), rough=.6); w = max(.5, a.data.bones['upperarm_l'].head_local.x + .12); b.bz(-w, w, -.45, 0, .39, .45, wd, .01); b.bz(-w, w, 0, .05, 0, .95, wd, .01); [b.bz(x - .03, x + .03, -.43, -.37, 0, .39, wd, .005) for x in (-w + .05, w - .05)]; b.done(); rig.sit_still(a, clips, (0, 0), 0, frame_=8, emo=L.get('emo'))
        else: rig.pose_still(a, clips, 'Walk_Loop' if m == 'andando' else 'Idle_Loop', 12 if m == 'andando' else 8, L.get('tic') if m == 'gesto' else None, float(os.environ.get('T', 1.1)))
        rig.up()
        if i == 0:                                                                 # everybody fills the same share of the panel; the faces come from this pose
            dg = bpy.context.evaluated_depsgraph_get(); H = max(1.75, max((o.matrix_world @ Vector(c)).z for o in a.children if o.type == 'MESH' and not o.hide_render for c in o.evaluated_get(dg).bound_box)); dist = H * 3.0
            hb = next(o for o in a.children if o.type == 'MESH' and o.name.split('.')[0].endswith('_head')); B = [hb.matrix_world @ Vector(c) for c in hb.bound_box]; c = sum(B, Vector()) / 8; r = max(max(p[j] for p in B) - min(p[j] for p in B) for j in (0, 2)); y0 = top + ph + 4
        yaw = 30 if m == 'sentado' else 0; loc = (math.sin(math.radians(yaw)) * dist, -math.cos(math.radians(yaw)) * dist, H * .62); tgt = (0, 0, H * .49); l_, r2, b_, t_ = span(loc, tgt); hw = (r2 - l_) / 2 * 1.07; hv = (t_ - b_) / 2 * 1.16
        if i == 0: pw = int(min(float(os.environ.get('PW', 336)), max(268, ph * hw * 78 / 18)))                       # broad figures get broader panels, the gesture gives the room
        F_ = min(78, 18 * pw / ph / hw, 18 / hv); im = shoot(pw, ph, loc, tgt, F_, ((l_ + r2) / 2 * F_ / 36, ((b_ + t_) / 2 - .02 * 18 / F_) * F_ / 36)); print(m, pw, round(F_, 1), flush=True); sheet.paste(im, (px(4 + i * (pw + 3)), px(top))); d.text((px(16 + i * (pw + 3)), px(top + ph - 34)), m.upper(), font=ft(20), **edge)
        if i: continue
        for j, e in enumerate(E):
            rig.face(a, e); im = shoot(fw, fh, (0, c.y - r * 5.2, c.z + r * .12), (c.x, c.y, c.z + r * .06), 78); x, y = 4 + (j % 6) * (fw + 2), y0 + (j // 6) * (fh + 3); sheet.paste(im, (px(x), px(y))); d.text((px(x + 8), px(y + fh - 26)), PT.get(e, e), font=ft(16), **edge)
        rig.face(a, L.get('emo', 'happy'))
    if G:
        im = Image.open(G).convert('RGB'); x0 = 4 + 4 * (pw + 3); w = W_ - 4 - x0; q = im.height * w / ph; l = min(max(0, im.width * gx - q / 2), im.width - q); sheet.paste(im.crop((round(l), 0, round(l + q), im.height)).resize((px(w), px(ph)), Image.LANCZOS), (px(x0), px(top))); d.text((px(x0 + 12), px(top + ph - 34)), 'GESTO', font=ft(20), **edge)
    d.text((px(16), px(12)), L['who'].upper(), font=ft(42), fill=(255, 208, 60)); sheet.save(out); os.remove(out_); print('sheet', k, flush=True)
