"""The street as seen from a door: a panorama of the full city, shown behind the glass when only one room is loaded.
    python3 -m city.plate <town.blend> <place> <out.exr> <local x> <local y> <height> [width] [spp]        width 0.5-1.0 of the picture = the half that looks to local -y (yaw 0)"""
import math, os, sys, time
import bpy
from city import kit, light, rooms
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plates')


def main():
    blend, place, out, x, y, z = sys.argv[1:7]; W, spp = (int(v) for v in (sys.argv[7:] + ['4096', '48'][len(sys.argv) - 7:])); bpy.ops.wm.open_mainfile(filepath=blend); kit.COL.update({c.name: c for c in bpy.data.collections}); sc = bpy.context.scene; t = time.time()
    light.apply('day', 1.0, 58)
    for o in bpy.data.objects:
        q = rooms.local(place, o.matrix_world.translation)
        if place in o.name or (o.type == 'FONT' and 0 < q.x < 18 and -3 < q.y < 14): o.hide_render = True          # the house itself and its letters: the camera stands in its door
    cam = bpy.data.cameras.new('pano'); cam.type = 'PANO'; cam.panorama_type = 'EQUIRECTANGULAR'; cam.clip_end = 3000; c = bpy.data.objects.new('pano', cam); sc.collection.objects.link(c); sc.camera = c; c.location = rooms.world(place, (float(x), float(y), float(z))); c.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
    r = sc.render; r.engine = 'CYCLES'; q = sc.cycles; q.samples = spp; q.use_denoising = True; q.max_bounces = 5; q.diffuse_bounces = 2; q.transparent_max_bounces = 12; q.sample_clamp_indirect = 5; q.use_adaptive_sampling = True; r.use_compositing = False
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, W // 2, 100; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = .5, 1, .18, .86
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'DWAA'; r.filepath = out; bpy.ops.render.render(write_still=True); print('plate', out, round(time.time() - t), 's', os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main()
