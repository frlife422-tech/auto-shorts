"""Expression sheet of the stars on the finished heads: python3 starfaces.py <out.png> <keys,comma> [px] [spp]   (neutral + the 11 official emotions, one row each; one process per star, the kit caches do not survive a new file)"""
import sys, os, math
import bpy
from mathutils import Vector
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import castshow as cs, cast, faces, chars, figure_rig as rig

if __name__ == '__main__':
    out, keys = sys.argv[1], sys.argv[2].split(',')
    if len(keys) > 1:
        import subprocess
        for k in keys: subprocess.run([sys.executable, __file__, f'{out}.{k}.png', k] + sys.argv[3:], check=True, stdout=subprocess.DEVNULL)
        R = [Image.open(f'{out}.{k}.png') for k in keys]; sheet = Image.new('RGB', (R[0].width, sum(i.height for i in R))); [sheet.paste(im, (0, i * im.height)) for i, im in enumerate(R)]; sheet.save(out); [os.remove(f'{out}.{k}.png') for k in keys]; sys.exit()
    H = int(sys.argv[3]) if len(sys.argv) > 3 else 240; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 8; E = ('neutral',) + faces.CORE; sheet = Image.new('RGB', (H * len(E), H * len(keys)))
    for r, k in enumerate(keys):
        bpy.ops.wm.read_factory_settings(use_empty=True); clips = chars.load_clips(); cs.studio(2); cs.setup(H, 1, spp); a = cast.build(k); a.rotation_euler = (0, 0, math.radians(-16)); rig.pose_still(a, clips, 'Idle_Loop', 8); h = next(o for o in a.children if o.name.split('.')[0].endswith('_head')); C = h.matrix_world.translation; w = cast.CAST[k]['dims'][4]; cs.cam(C + Vector((0, -6 * w - 1, .25 * w)), C + Vector((0, 0, .10 * w)), 36 * (6 * w + 1) / (w * 2.05)); sc = bpy.context.scene; sc.render.image_settings.file_format = 'PNG'
        for i, e in enumerate(E): rig.face(a, e); sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); sheet.paste(Image.open(out + '.tmp.png').convert('RGB'), (i * H, r * H))
        sheet.save(out); print('faces', k, flush=True)
    os.remove(out + '.tmp.png')
