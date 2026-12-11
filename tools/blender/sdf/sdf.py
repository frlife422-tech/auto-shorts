"""Tiny signed-distance-field sculpting kit (numpy) for code-built stylized characters.

Bodies are 'sculpted' the way a sculptor blocks out primitives (ellipsoids, tapered capsules, rounded boxes)
and blends them with a smooth minimum, which gives organic muscle transitions instead of tube-and-ball joints.
The field is then meshed with marching cubes (scikit-image).
"""
import numpy as np
from skimage.measure import marching_cubes


class Grid:
    def __init__(self, lo, hi, vox):
        self.lo, self.vox = np.array(lo, np.float32), float(vox)
        self.shape = tuple(int(np.ceil((h - l) / vox)) + 1 for l, h in zip(lo, hi))
        ax = [self.lo[i] + np.arange(self.shape[i], dtype=np.float32) * vox for i in range(3)]
        self.x, self.y, self.z = np.meshgrid(*ax, indexing='ij')

    def mesh(self, field, level=0.0):
        v, f, n, _ = marching_cubes(field, level, spacing=(self.vox,) * 3)
        v = v + self.lo
        return v, f[:, ::-1]   # flip winding so normals face outward


def _basis(axis, up=(0, 0, 1)):
    """Rotation whose local Z is `axis` (columns = local x, y, z in world)."""
    z = np.array(axis, float); z /= np.linalg.norm(z)
    u = np.array(up, float)
    if abs(z @ u) > 0.95: u = np.array((0, 1, 0), float)
    x = np.cross(u, z); x /= np.linalg.norm(x)
    y = np.cross(z, x)
    return np.stack([x, y, z], 1)


def ell(g, c, r, axis=None):
    """Ellipsoid (approximate SDF, iq). r = semi-axes in local x,y,z; axis = direction of local z."""
    px, py, pz = g.x - c[0], g.y - c[1], g.z - c[2]
    if axis is not None:
        R = _basis(axis)
        px, py, pz = (px * R[0, 0] + py * R[1, 0] + pz * R[2, 0], px * R[0, 1] + py * R[1, 1] + pz * R[2, 1],
                      px * R[0, 2] + py * R[1, 2] + pz * R[2, 2])
    k0 = np.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2)
    k1 = np.sqrt((px / r[0] ** 2) ** 2 + (py / r[1] ** 2) ** 2 + (pz / r[2] ** 2) ** 2)
    return (k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)).astype(np.float32)


def cone(g, a, b, ra, rb):
    """Round cone (tapered capsule) from a (radius ra) to b (radius rb). Exact SDF (iq)."""
    a, b = np.array(a, np.float32), np.array(b, np.float32)
    ba = b - a; l2 = float(ba @ ba); rr = ra - rb; a2 = l2 - rr * rr; il2 = 1.0 / l2
    px, py, pz = g.x - a[0], g.y - a[1], g.z - a[2]
    y = px * ba[0] + py * ba[1] + pz * ba[2]
    z = y - l2
    qx, qy, qz = px * l2 - ba[0] * y, py * l2 - ba[1] * y, pz * l2 - ba[2] * y
    x2 = qx * qx + qy * qy + qz * qz
    y2, z2 = y * y * l2, z * z * l2
    k = np.sign(rr) * rr * rr * x2
    d = np.where(np.sign(z) * a2 * z2 > k, np.sqrt(x2 + z2) * il2 - rb,
        np.where(np.sign(y) * a2 * y2 < k, np.sqrt(x2 + y2) * il2 - ra,
                 (np.sqrt(x2 * a2 * il2) + y * rr) * il2 - ra))
    return d.astype(np.float32)


def rbox(g, c, h, rad, axis=None):
    """Rounded box: half-extents h, corner radius rad."""
    px, py, pz = g.x - c[0], g.y - c[1], g.z - c[2]
    if axis is not None:
        R = _basis(axis)
        px, py, pz = (px * R[0, 0] + py * R[1, 0] + pz * R[2, 0], px * R[0, 1] + py * R[1, 1] + pz * R[2, 1],
                      px * R[0, 2] + py * R[1, 2] + pz * R[2, 2])
    qx, qy, qz = np.abs(px) - h[0] + rad, np.abs(py) - h[1] + rad, np.abs(pz) - h[2] + rad
    out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
    return (out + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - rad).astype(np.float32)


def plane(g, p, n):
    """Half-space; negative on the side the normal points AWAY from (i.e. keeps p - n side)."""
    n = np.array(n, np.float32); n /= np.linalg.norm(n)
    return ((g.x - p[0]) * n[0] + (g.y - p[1]) * n[1] + (g.z - p[2]) * n[2]).astype(np.float32)


def smin(a, b, k):
    """Polynomial smooth union; k = blend radius in metres."""
    if k <= 0: return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return (b * (1 - h) + a * h - k * h * (1 - h)).astype(np.float32)


def smax(a, b, k):
    return -smin(-a, -b, k)


def union(parts, k):
    d = parts[0]
    for p in parts[1:]: d = smin(d, p, k)
    return d


def mirror(fn):
    """Call fn(sign) for both sides and return [left, right]."""
    return [fn(-1), fn(1)]


class Scaled:
    """View of a grid scaled by s about pivot: f(Scaled(g, p, s)) * s builds a part s times bigger."""
    def __init__(self, g, pivot, s):
        self.x = (g.x - pivot[0]) / s + pivot[0]
        self.y = (g.y - pivot[1]) / s + pivot[1]
        self.z = (g.z - pivot[2]) / s + pivot[2]
