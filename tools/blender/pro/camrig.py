"""Camera rig for the v2 director:  Camera_Root_Empty -> Camera_Shake_Empty -> Camera.

Root: world position (CONSTANT keys at cuts, BEZIER/AUTO_CLAMPED inside a shot), Track-To an Aim empty.
Shake: NOISE F-Curve modifiers on rotation (low continuous amplitude) + keyed spikes on impacts.
Camera: lens keyed per shot, DOF f/2.8 focused on Focus_Target_Empty (Copy Location of the shot's main face).
Aim / Focus follow the subjects through Copy Location constraints whose influences are keyed per shot.
"""
import math
import bpy
from mathutils import Vector

FRAME_H = {'wide': 3.4, 'low': 3.0, 'med': 1.8, 'ots': 1.8, 'close': 1.2, 'insert': 0.5}
LENS = {'wide': 24, 'low': 24, 'med': 50, 'close': 85, 'insert': 85, 'ots': 50}
EYE = {'wide': 1.35, 'low': 0.45, 'med': None, 'close': None, 'insert': None, 'ots': None}


def _empty(name, parent=None, size=0.2):
    o = bpy.data.objects.new(name, None); o.empty_display_size = size
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o


class Rig:
    def __init__(self, subjects):
        """subjects: {name: (armature, bone, head_tail)} or {name: object} for props."""
        sc = bpy.context.scene
        self.root = _empty('Camera_Root_Empty'); self.shake = _empty('Camera_Shake_Empty', self.root)
        cd = bpy.data.cameras.new('Camera'); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24.0
        cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8; cd.clip_start = 0.05; cd.clip_end = 200
        self.cam = bpy.data.objects.new('Camera', cd); sc.collection.objects.link(self.cam); self.cam.parent = self.shake
        sc.camera = self.cam
        self.aim = _empty('Aim_Empty'); self.aim_off = _empty('Aim_Offset', self.aim)
        self.focus = _empty('Focus_Target_Empty'); cd.dof.focus_object = self.focus
        tt = self.root.constraints.new('TRACK_TO'); tt.target = self.aim_off; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
        self.subj = {}
        for nm, spec in subjects.items():
            ca = self.aim.constraints.new('COPY_LOCATION'); cf = self.focus.constraints.new('COPY_LOCATION')
            for c in (ca, cf):
                c.name = nm; c.influence = 0.0
                if isinstance(spec, tuple):
                    c.target, c.subtarget = spec[0], spec[1]; c.head_tail = spec[2]
                else:
                    c.target = spec
            self.subj[nm] = (ca, cf)
        self.order = list(subjects)
        self.shots = []; self.whips = []
        # continuous handheld noise on the shake empty (~0.12 deg), spikes are keyed on top
        self.shake.rotation_euler = (0, 0, 0)
        for i in range(3): self.shake.keyframe_insert('rotation_euler', index=i, frame=1)
        for i, fc in enumerate(self._fcs(self.shake)):
            m = fc.modifiers.new('NOISE'); m.blend_type = 'REPLACE'; m.scale = 30.0; m.strength = math.radians(0.25 if i != 1 else 0.12); m.phase = 7 + i * 11

    @staticmethod
    def _fcs(ob):
        import chars
        return chars.fcurves(ob.animation_data.action) if ob.animation_data and ob.animation_data.action else []

    def _set_infl(self, which, weights, f, interp='CONSTANT'):
        """weights {subject: w}: chain order makes w=0.5 on the second subject a midpoint."""
        for nm in self.order:
            c = self.subj[nm][0 if which == 'aim' else 1]
            c.influence = weights.get(nm, 0.0); c.keyframe_insert('influence', frame=f)
        for fc in self._fcs(self.aim if which == 'aim' else self.focus):
            for k in fc.keyframe_points:
                if int(round(k.co.x)) == f: k.interpolation = interp

    def shot(self, f, pos, aim_w, focus, lens, aim_dz=0.0, move_to=None, f_end=None):
        """Cut to a new shot at frame f. pos: camera world position; move_to: position at f_end (dolly / track)."""
        self.root.location = pos; self.root.keyframe_insert('location', frame=f)
        if move_to is not None and f_end:
            self.root.location = move_to; self.root.keyframe_insert('location', frame=f_end)
        self.cam.data.lens = lens; self.cam.data.keyframe_insert('lens', frame=f)
        self.aim_off.location = (0, 0, aim_dz); self.aim_off.keyframe_insert('location', frame=f)
        self._set_infl('aim', aim_w, f); self._set_infl('focus', {focus: 1.0}, f)
        self.shots.append(dict(f=f, pos=tuple(pos), aim=aim_w, focus=focus, lens=lens))

    def whip(self, f_cut, frames, aim_from, aim_to):
        """Whip pan: the aim swings from one subject to the other over `frames` frames centred on the cut."""
        a = f_cut - frames // 2; b = a + frames
        self._set_infl('aim', aim_from, a, interp='BEZIER'); self._set_infl('aim', aim_to, b)
        self.whips.append((a, b))

    def spike(self, f, amp_deg=1.6):
        """Impact spike on the shake empty: damped oscillation over ~8 frames on top of the noise."""
        for i, (df, k) in enumerate(((0, 0), (1, 1.0), (2, -0.7), (3, 0.45), (5, -0.2), (8, 0))):
            for ax, w in ((0, 1.0), (2, 0.6)):
                self.shake.rotation_euler[ax] = math.radians(amp_deg * k * w)
                self.shake.keyframe_insert('rotation_euler', index=ax, frame=f + df)
        self.shake.rotation_euler = (0, 0, 0)

    def finish(self):
        """Cuts are CONSTANT keys; every other key BEZIER with AUTO_CLAMPED handles (no LINEAR anywhere)."""
        cut_frames = {s['f'] for s in self.shots}
        for ob in (self.root, self.aim, self.aim_off, self.focus, self.shake, self.cam.data):
            for fc in self._fcs(ob):
                ks = fc.keyframe_points
                for i, k in enumerate(ks):
                    nxt = int(round(ks[i + 1].co.x)) if i + 1 < len(ks) else None
                    if fc.data_path == 'lens': k.interpolation = 'CONSTANT'   # the lens changes on the cut, it never slides to the next shot's
                    elif fc.data_path.endswith('influence'):
                        if k.interpolation != 'BEZIER': k.interpolation = 'CONSTANT'
                    elif nxt in cut_frames and ob in (self.root, self.aim_off):
                        k.interpolation = 'CONSTANT'
                    else:
                        k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
                fc.update()


def place(kind, head, facing, az=20.0, dist=None, lens=None, height=None, bounds=None):
    """Camera position for a shot of a subject whose face is at `head` looking along `facing` (unit xy).
    az: degrees around the subject from straight-on (+ = to the subject's left)."""
    lens = lens or LENS[kind]; H = FRAME_H[kind]
    d = dist or (H / 2) * lens / 12.0   # vertical sensor 24 mm -> half 12 mm
    fx, fy = facing[0], facing[1]; a = math.radians(az)
    dx, dy = fx * math.cos(a) - fy * math.sin(a), fx * math.sin(a) + fy * math.cos(a)
    z = height if height is not None else (EYE[kind] if EYE[kind] is not None else head.z - 0.05)
    p = Vector((head.x + dx * d, head.y + dy * d, z))
    if bounds:
        x0, x1, y0, y1, zt = bounds; m = 0.25
        p.x = min(max(p.x, x0 + m), x1 - m); p.y = min(max(p.y, y0 + m), y1 - m); p.z = min(max(p.z, 0.25), zt - 0.2)
    return p, lens


def face_dir(arm):
    """Horizontal direction the face of `arm` points to now, from the posed Head bone (sitting, carried, falling and
    turned-head poses included). None when the face points mostly up or down (lying)."""
    pb = arm.pose.bones['Head']; rest = pb.bone.matrix_local.to_3x3()
    loc_f = rest.inverted() @ Vector((0, -1, 0))                 # the rig faces -Y at rest
    v = (arm.matrix_world.to_3x3() @ pb.matrix.to_3x3()) @ loc_f; v.z = 0
    return v.normalized() if v.length > 0.35 else None


def prop_center(ob):
    """World centre of the bounding box of an object and its visible mesh children (a prop's visual middle, not its
    root origin, which often sits on the surface it rests on)."""
    ms = [o for o in [ob] + list(ob.children_recursive) if o.type == 'MESH' and not o.hide_render and max(o.matrix_world.to_scale()) > 1e-4]
    if not ms: return ob.matrix_world.translation.copy()
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    return Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])


def prop_face(ob, signed=False):
    """Readable direction of a prop: (unit world normal, one_sided). `signed` props (screens, signs) face the root's local
    -Y; paper-thin props (receipt, card, ticket) read from both sides of their thinnest axis; None for solid ones."""
    if signed: return (ob.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized(), True
    ms = [o for o in [ob] + list(ob.children_recursive) if o.type == 'MESH' and not o.hide_render and max(o.matrix_world.to_scale()) > 1e-4]
    if not ms: return None
    o = max(ms, key=lambda q: q.dimensions.length); d = [o.dimensions[i] for i in range(3)]; i = d.index(min(d)); rest = sorted(d)[1]
    if rest < 1e-4 or d[i] > 0.2 * rest: return None
    v = Vector((0, 0, 0)); v[i] = 1.0
    return (o.matrix_world.to_3x3() @ v).normalized(), False


def in_frame(cam_pos, look, lens, pts, mx=0.96, my=0.92, pad=0.0):
    """True when every world point is inside the 9:16 frame of a camera at cam_pos looking at `look` (24 mm tall sensor).
    pad: half width in metres kept inside on both sides (half a head)."""
    d = Vector(look) - Vector(cam_pos)
    if d.length < 1e-3: return False
    d.normalize(); r = d.cross(Vector((0, 0, 1))); r = r.normalized() if r.length > 1e-3 else Vector((1, 0, 0)); u = r.cross(d)
    ty = 12.0 / lens; tx = 0.5625 * ty
    for p in pts:
        v = Vector(p) - Vector(cam_pos); k = v.dot(d)
        if k < 0.2 or (abs(v.dot(r)) + pad) / k > tx * mx or abs(v.dot(u) / k) > ty * my: return False
    return True


def prop_size(ob):
    """World size of a prop's visible meshes: (widest horizontal extent, height)."""
    pts = [o.matrix_world @ Vector(c) for o in [ob] + list(ob.children_recursive)
           if o.type == 'MESH' and not o.hide_render and max(o.matrix_world.to_scale()) > 1e-4 for c in o.bound_box]
    if not pts: return 0.0, 0.0
    e = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
    return max(e[0], e[1]), e[2]


def front_corners(ob):
    """Centre and four corners (75 %) of the readable front (local -Y side) of a screen / sign prop, in world space."""
    inv = ob.matrix_world.inverted(); ms = [o for o in [ob] + list(ob.children_recursive) if o.type == 'MESH']
    ps = [inv @ (o.matrix_world @ Vector(c)) for o in ms for c in o.bound_box]; lo = [min(p[i] for p in ps) for i in range(3)]; hi = [max(p[i] for p in ps) for i in range(3)]
    cx, cz, y = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2, lo[1] - 0.02; wx, wz = (hi[0] - lo[0]) * 0.375, (hi[2] - lo[2]) * 0.375
    return [ob.matrix_world @ Vector(p) for p in [(cx, y, cz)] + [(cx + a * wx, y, cz + b * wz) for a in (-1, 1) for b in (-1, 1)]]


def eyes_clear(scene, cam_pos, face, ignore=(), half=0.11):
    """Both sides of a face are visible (a lamp post in front of one eye still leaves the centre clear)."""
    d = Vector(face) - Vector(cam_pos); r = Vector((d.y, -d.x, 0))
    if r.length < 1e-3: return True
    r = r.normalized() * half
    return los(scene, cam_pos, Vector(face) + r, ignore)[0] and los(scene, cam_pos, Vector(face) - r, ignore)[0]


def face_seen(scene, cam, arm, min_cos=0.2):
    """(ok, why) for the current frame: is the face of `arm` really readable from the camera? Full 3D angle (a lying character
    filmed from above the crown fails), inside the frame, and at least one eye side unobstructed plus the centre."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    pb = arm.pose.bones['Head']; R = arm.matrix_world.to_3x3() @ pb.matrix.to_3x3() @ pb.bone.matrix_local.to_3x3().inverted()
    n = (R @ Vector((0, -1, 0))).normalized(); up = (R @ Vector((0, 0, 1))).normalized(); rt = n.cross(up).normalized()
    h = arm.matrix_world @ pb.head; t = arm.matrix_world @ pb.tail; k = arm.matrix_world.to_scale().z
    pf = (h + t) * 0.5 + n * 0.3 * k; C = cam.matrix_world.translation; v = (C - pf).normalized()
    if v.dot(n) < min_cos: return False, 'turned away'
    q = w2c(scene, cam, pf)
    if not (0.03 < q.x < 0.97 and 0.03 < q.y < 0.97 and q.z > 0): return False, 'out of frame'
    ig = {o.name for o in arm.children_recursive} | {arm.name}; bad = [los(scene, C, pf + rt * d * k, ig) for d in (-0.13, 0.0, 0.13)]
    if sum(not b[0] for b in bad) >= 2: return False, 'behind ' + next(b[1] for b in bad if not b[0])
    return True, None


def los(scene, cam_pos, target, ignore=()):
    """True when nothing but `ignore` objects stands between the camera and the target point."""
    import fastray
    W = fastray.world(scene); o = Vector(cam_pos); v = Vector(target) - o; dist = v.length; u = v.normalized(); p = o
    for _ in range(8):
        hit, loc, nrm, ob = W.ray_cast(p, u, dist - (p - o).length - 0.02)
        if not hit: return True, None
        if ob.name in ignore or (ob.parent and ob.parent.name in ignore) or ob.get('prop') or ob.get('debris'):
            p = loc + u * 0.01; continue
        return False, ob.name
    return True, None
