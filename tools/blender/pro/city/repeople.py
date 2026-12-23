"""Swap only the people of a built city: python3 -m city.repeople <in.blend> <out.blend> [crowd|side_streets] (quick turn-round while placing them)."""
import sys, time, collections
import bpy
from . import kit, people

if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); c = bpy.data.collections['people']; [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects)]; [bpy.data.collections.remove(q) for q in [bpy.data.collections.get('cast')] if q]; bpy.ops.outliner.orphans_purge(do_recursive=True); kit.COL.clear(); kit.COL['people'] = c; t = time.time()
    # refreshing the scene is slow with the town in it: pose the people in an empty scene, then bring them home
    town = bpy.context.scene; tmp = bpy.data.scenes.new('casting'); bpy.context.window.scene = tmp; tmp.collection.children.link(c); getattr(people, sys.argv[3] if len(sys.argv) > 3 else 'crowd')(); bpy.context.window.scene = town; bpy.data.scenes.remove(tmp); print('people', round(time.time() - t, 1), 's', len(c.objects)); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=False)
