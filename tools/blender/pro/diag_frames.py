"""Diagnose camera / QA problems on a scene saved by director.py (SAVE_QA=<file>.blend):

    python3 diag_frames.py scene.blend out_dir 120,245,310

For every frame: camera position, focused target, how frontal the target's face is to the camera (1 frontal,
0 profile, < 0 nape) and the first object between the camera and the face; plus a quick Workbench still
(out_dir/d_<frame>.png, 270x480, no shadows) so the problem can be looked at."""
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camrig  # noqa: E402

blend, out, frames = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene; cam = sc.camera; os.makedirs(out, exist_ok=True)
sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = 270, 480; sc.render.resolution_percentage = 100
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_shadows = False; sh.show_cavity = False
sc.render.image_settings.file_format = 'PNG'
focus = bpy.data.objects.get('Focus_Target_Empty')
for f in frames:
    sc.frame_set(f); cp = cam.matrix_world.translation
    act = [c for c in focus.constraints if c.influence > 0.5] if focus else []
    tgt = act[-1].target if act else None; info = ''
    if tgt is not None and tgt.type == 'ARMATURE':
        p = tgt.matrix_world @ tgt.pose.bones['Head'].tail; fd = camrig.face_dir(tgt); v = cp - p; v.z = 0
        ig = {o.name for o in tgt.children_recursive} | {tgt.name}
        okk, ob = camrig.los(sc, cp, p + (tgt.matrix_world.to_3x3() @ Vector((0, -0.25, 0))), ig)
        info = f'face {tgt.name} at {tuple(round(x, 2) for x in p)} front {v.normalized().dot(fd) if fd and v.length > 1e-3 else None} los {okk} {ob or ""}'
    elif tgt is not None:
        info = f'prop {tgt.name} centre {tuple(round(x, 2) for x in camrig.prop_center(tgt))} los {camrig.los(sc, cp, camrig.prop_center(tgt), {tgt.name})}'
    print(f'frame {f}: cam {tuple(round(x, 2) for x in cp)} lens {cam.data.lens:.0f} {info}')
    sc.render.filepath = os.path.join(out, f'd_{f:04d}.png'); bpy.ops.render.render(write_still=True)
