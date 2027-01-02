"""One performance per episode: what every actor does is a function of the frame of the WHOLE episode, the cameras only cut inside it (docs/biblia_producao.md, Part V.C).
keys(f, x=[(frame, value), ...], ...)     eased channels of a route or spec
arms(b, f, [(frame, fade, pose), ...])    pose(b, f) -> dict(l=, r=): a list of gestures, each one melts into the next
Path(points, stride)                      a walk or run: the legs turn exactly as far as the ground goes by
WIN=a:z in the environment builds only that stretch of the episode (the same frames, the same numbers)."""
import math, os
import numpy as np
import figure_rig as rig
W = rig.W; UP, FWD = (0, 0, 1), (0, -1, 0)


def smooth(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def key(f, K):
    """Eased value between keys (frame, value[, kind]); kind of the arriving key: 's' ease both ends, 'i' accelerates and hits, 'o' leaves at once and glides out, 'l' straight."""
    if f <= K[0][0]: return K[0][1]
    for p, q in zip(K, K[1:]):
        if f <= q[0]: t = (f - p[0]) / (q[0] - p[0]); k = q[2] if len(q) > 2 else 's'; t = t ** 2.2 if k == 'i' else 1 - (1 - t) ** 2.2 if k == 'o' else t if k == 'l' else smooth(t); return p[1] + (q[1] - p[1]) * t
    return K[-1][1]


def keys(f, **c): return {k: key(f, v) for k, v in c.items()}


def ring(f, f0, amp, hz=2.6, fade=9.0, ph=0.0): return 0.0 if f < f0 else amp * math.exp(-(f - f0) / fade) * math.sin(2 * math.pi * hz * (f - f0) / 24 + ph)          # what is left of a hit


def hop(f, a, z, h): u = (f - a) / (z - a); return 4 * h * u * (1 - u) if 0 < u < 1 else 0.0


def blend(A, B, k):
    """Two sets of arm targets, k = share of the second."""
    if k <= 0: return A
    if k >= 1: return B
    at = lambda d: ('mix', *d['mix']) if 'mix' in d else d['p']; o = {}
    for sd in 'lr': a, b = A[sd], B[sd]; o[sd] = dict(b if k > .5 else a, mix=(at(a), at(b), k)); o[sd].pop('p', None)
    return o


def arms(b, f, L):
    """Only the gestures that are on screen now are worked out."""
    i = max((j for j, q in enumerate(L) if q[0] <= f), default=0); d = L[i][2](b, f)
    if i and f < L[i][0] + L[i][1]: d = blend(arms(b, f, L[:i]), d, smooth((f - L[i][0]) / L[i][1]))
    return d


def pick(f, L, default=None):
    """Last entry (frame, value) that has started."""
    v = default
    for a, x in L:
        if a <= f: v = x
    return v


def talk(f, a, z, n=4): return 'AEOM'[int(f) // n % 4] if a <= f < z else None


class Path:
    """points = [(frame, x, y)]: a smooth line through the places at those frames, speed eased at both ends. at(f) -> x, y, yaw (degrees), phase(f) = metres walked."""
    def __init__(s, pts, yaw0=None, yaw1=None, turn=8, ease=True):
        s.a, s.z = pts[0][0], pts[-1][0]; P = np.array([q[1:3] for q in pts], float); E = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); C = []; T = []
        for i in range(len(P) - 1):
            for t in np.linspace(0, 1, 40, endpoint=i == len(P) - 2): a, b, c, d = E[i:i + 4]; C.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)); T.append(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t)
        C = np.array(C); S = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))]); F = np.arange(s.a, s.z + 1); u = (F - s.a) / (s.z - s.a); r = .16
        if ease: v = np.clip(np.minimum(u / r, (1 - u) / r), 0, 1); v = v * v * (3 - 2 * v) + .04; k = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)]); k = k / k[-1] * S[-1]
        else: k = np.interp(F, T, S)
        s.s = k; s.x, s.y = np.interp(k, S, C[:, 0]), np.interp(k, S, C[:, 1]); q = np.linspace(0, S[-1], 200); X, Y = np.interp(q, S, C[:, 0]), np.interp(q, S, C[:, 1]); w = np.unwrap(np.arctan2(np.gradient(X), -np.gradient(Y))); s.w = np.degrees(np.interp(k, q, w)); near = lambda v, r_: v + 360 * round((r_ - v) / 360); s.w += near(s.w[0], yaw0) - s.w[0] if yaw0 is not None else 0
        for g, i in enumerate(F):
            if yaw0 is not None: s.w[g] = yaw0 + (s.w[g] - yaw0) * smooth(g / turn)
            if yaw1 is not None: s.w[g] += (near(yaw1, s.w[g]) - s.w[g]) * smooth(1 - (s.z - i) / turn)
        s.end = float(s.w[-1])

    def at(s, f): i = min(max(f - s.a, 0), len(s.x) - 1); return dict(x=float(s.x[i]), y=float(s.y[i]), yaw=float(s.w[i]), gait=1.0 if s.a < f < s.z else 0.0)

    def rate(s, stride): return lambda g: float(s.s[min(max(int(g), 0), len(s.s) - 1)]) / stride          # phase of the walking clip, g frames after the start


def win(n):
    """(first frame, frames) of the stretch to build."""
    if not os.environ.get('WIN'): return 0, n
    a, z = (int(v) for v in os.environ['WIN'].split(':')); return a, z - a
