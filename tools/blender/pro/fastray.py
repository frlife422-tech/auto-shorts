"""Fast replacement for Scene.ray_cast in heavy sets (the street has thousands of instances and Scene.ray_cast walks all
of them for every ray). World boxes of every visible mesh instance are tested at once with numpy, then only the few boxes
the ray crosses are tested against a per-mesh BVH. Same result as Scene.ray_cast: nearest hit, object, normal.

Still objects are gathered once; everything that can move (animated, constrained, or below such a parent) is refreshed
when the frame changes. Build a new RayWorld after adding or removing objects."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _moves(ob, memo):
    if ob.name in memo: return memo[ob.name]
    ad = ob.animation_data
    m = bool(ad and (ad.action or ad.drivers or len(ad.nla_tracks))) or bool(ob.constraints) or ob.type == 'ARMATURE' \
        or (ob.parent is not None and _moves(ob.parent, memo))
    memo[ob.name] = m
    return m


class RayWorld:
    def __init__(self, scene):
        self.sc = scene; self.bvh = {}; self.frame = None
        memo = {}; dg = bpy.context.evaluated_depsgraph_get(); st = []
        self.dyn = [o for o in scene.objects if o.type == 'MESH' and _moves(o, memo)]
        dn = {o.name for o in self.dyn}
        for i in dg.object_instances:
            ob = i.object
            if ob.type != 'MESH': continue
            if not i.is_instance and ob.original.name in dn: continue
            if i.is_instance and i.parent and _moves(i.parent.original, memo): continue
            if not i.show_self: continue
            it = self._item(ob, i.matrix_world.copy(), dg)
            if it: st.append(it)
        self.static = st; self.sbox = self._boxes(st); self.cells = {}

    def _item(self, ev, M, dg):
        o = ev.original; key = o.name
        if key not in self.bvh:
            me = ev.data
            if me is None or not len(me.polygons): self.bvh[key] = None
            else: self.bvh[key] = (BVHTree.FromObject(ev, dg), np.array([tuple(c) for c in ev.bound_box]))
        b = self.bvh[key]
        if b is None or abs(M.determinant()) < 1e-12: return None
        A = np.array(M); w = b[1] @ A[:3, :3].T + A[:3, 3]
        return (o, b[0], M, M.inverted(), w.min(0) - 1e-4, w.max(0) + 1e-4)

    @staticmethod
    def _boxes(items):
        if not items: return np.zeros((0, 3)), np.zeros((0, 3))
        return np.array([i[4] for i in items]), np.array([i[5] for i in items])

    def _refresh(self):
        f = self.sc.frame_current
        if f == self.frame: return
        dg = bpy.context.evaluated_depsgraph_get(); its = []
        for o in self.dyn:
            ev = o.evaluated_get(dg)
            if ev.hide_viewport or not o.visible_get(): continue
            it = self._item(ev, ev.matrix_world.copy(), dg)
            if it: its.append(it)
        self.dynamic = its; d = self._boxes(its); self.dcol = np.concatenate([d[0], d[1]], 1).T; self.near = {}; self.frame = f

    REACH = 9.0   # rays up to this length only look at the still boxes around their 4 m cell

    def _local(self, on, distance):
        """Boxes a ray from `on` can touch: (6 x n columns, items). Long rays see everything."""
        key = tuple(np.round(on / 4.0).astype(int)) if distance <= self.REACH else None
        if key not in self.near:
            if key is None: k = np.arange(len(self.static))
            else:
                if key not in self.cells:
                    c = np.array(key) * 4.0; r = self.REACH + 2.01
                    self.cells[key] = np.nonzero(np.all((self.sbox[0] <= c + r) & (self.sbox[1] >= c - r), axis=1))[0]
                k = self.cells[key]
            col = np.concatenate([self.sbox[0][k], self.sbox[1][k]], 1).T
            self.near[key] = (np.concatenate([col, self.dcol], 1), k)
        return self.near[key]

    def ray_cast(self, origin, direction, distance=1e9):
        """-> (hit, location, normal, object)"""
        self._refresh(); o = Vector(origin); d = Vector(direction).normalized()
        if distance <= 0 or not (len(self.static) + len(self.dynamic)): return False, None, None, None
        on = np.array(o); dn = np.array(d); dn = np.where(np.abs(dn) < 1e-9, 1e-9, dn)
        col, k = self._local(on, distance); ns = len(k)
        t0 = np.zeros(col.shape[1]); t0 -= 1e18; t1 = -t0
        for ax in range(3):
            a = (col[ax] - on[ax]) / dn[ax]; b = (col[ax + 3] - on[ax]) / dn[ax]
            if dn[ax] < 0: a, b = b, a
            np.maximum(t0, a, out=t0); np.minimum(t1, b, out=t1)
        idx = np.nonzero((t1 >= np.maximum(t0, 0)) & (t0 <= distance))[0]
        best = distance; res = (False, None, None, None)
        for i in idx[np.argsort(t0[idx])]:
            if t0[i] > best: break
            ob, bvh, M, Mi, _, _ = self.static[k[i]] if i < ns else self.dynamic[i - ns]
            R = Mi.to_3x3(); dl = R @ d; kl = dl.length
            loc, nrm, _, dist = bvh.ray_cast(Mi @ o, dl, best * kl)
            if loc is None: continue
            t = dist / kl
            if t <= best: best = t; res = (True, M @ loc, (R.transposed() @ nrm).normalized(), ob)
        return res


_world = {}


def world(scene, rebuild=False):
    if rebuild or scene.name not in _world: _world[scene.name] = RayWorld(scene)
    return _world[scene.name]
