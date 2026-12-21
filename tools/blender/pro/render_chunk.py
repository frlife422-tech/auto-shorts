"""Render frames [f0, f1] of a saved director scene. Workbench shadows on the CPU GL driver crash a process after
~7 renders, so director.py renders playblasts in chunks of 6 frames, each in its own process.

    python3 render_chunk.py scene.blend f0 f1 out_prefix
"""
import sys
import bpy
blend, f0, f1, pre = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
bpy.ops.wm.open_mainfile(filepath=blend); sc = bpy.context.scene
for f in range(f0, f1 + 1):
    sc.frame_set(f); sc.render.filepath = f'{pre}{f:04d}.png'; bpy.ops.render.render(write_still=True)
