"""Bix v2: sculpted in SDF primitives. Shape language: circle/pear. Big round head, soft belly, sloped shoulders,
short limbs drowned in an oversized hoodie, messy hair, heavy lazy eyelids. Front = -Y, up = +Z, metres."""
import numpy as np
from sdf import Grid, Scaled, ell, cone, rbox, plane, smin, smax, union

S = np.array([0.19, 0.02, 0.91])
ARM = np.array([0.5, -0.03, -0.86]); ARM /= np.linalg.norm(ARM)
E = S + 0.21 * ARM
FA = np.array([0.42, -0.2, -0.88]); FA /= np.linalg.norm(FA)
W = E + 0.19 * FA
HIP = np.array([0.095, 0.0, 0.52]); KNEE = np.array([0.105, -0.015, 0.3]); ANK = np.array([0.105, 0.02, 0.085])
HC = np.array((0, 0.01, 1.18))   # head centre


def m(v, s):
    return np.array([v[0] * s, v[1], v[2]])


def build(vox=0.005):
    g = Grid((-0.62, -0.36, -0.01), (0.62, 0.34, 1.5), vox)
    P = {}

    chest = ell(g, (0, 0.02, 0.84), (0.18, 0.145, 0.15))
    belly = ell(g, (0, -0.035, 0.67), (0.205, 0.19, 0.175))
    pelvis = ell(g, (0, 0.01, 0.55), (0.175, 0.14, 0.1))
    shoulders = [cone(g, (0, 0.02, 0.95), m(S, s), 0.075, 0.062) for s in (-1, 1)]
    trunk = union([chest, belly, pelvis] + shoulders, 0.07)
    neck = cone(g, (0, 0.02, 0.92), (0, 0.0, 1.04), 0.07, 0.065)

    arms, hands, sleeves = [], [], []
    for s in (-1, 1):
        Ss, Es, Ws, fa = m(S, s), m(E, s), m(W, s), m(FA, s)
        arm = smin(cone(g, Ss, Es, 0.058, 0.05), cone(g, Es, Ws, 0.05, 0.042), 0.02)
        arms.append(arm)
        hg, HS = Scaled(g, Ws, 1.3), 1.3
        pc = Ws + fa * 0.055
        hand = rbox(hg, pc, (0.042, 0.026, 0.048), 0.024, axis=fa)
        side = np.cross(fa, (0, 0, 1)); side /= np.linalg.norm(side)
        for i, off in enumerate((-0.026, -0.009, 0.009, 0.026)):
            base = pc + fa * 0.038 + side * off
            ln = 0.042 if i in (1, 2) else 0.036
            tip = base + fa * ln * 0.8 + np.array((0, -0.016, 0))
            hand = smin(hand, cone(hg, base, tip, 0.016, 0.014), 0.01)
        tb = pc - side * 0.03 * s + np.array((0, -0.018, 0))
        hand = smin(hand, cone(hg, tb, tb - side * 0.02 * s + np.array((0, -0.035, 0)) + fa * 0.02, 0.017, 0.014), 0.012)
        hands.append(hand * HS)
        # baggy sleeve: arm inflated, cut at the wrist, rolled cuff
        sl = smin(cone(g, Ss, Es, 0.085, 0.078), cone(g, Es, Ws - fa * 0.02, 0.078, 0.068), 0.04)
        sl = smax(sl, plane(g, Ws - fa * 0.01, fa), 0.0)
        cuff = smax(smax(cone(g, Ws - fa * 0.05, Ws, 0.066, 0.066), plane(g, Ws, fa), 0), plane(g, Ws - fa * 0.05, -fa), 0)
        sleeves.append(smin(sl, cuff, 0.01))

    legs, pants = [], []
    for s in (-1, 1):
        Hs, Ks, As = m(HIP, s), m(KNEE, s), m(ANK, s)
        leg = smin(cone(g, Hs + np.array((0, 0, 0.03)), Ks, 0.09, 0.066), cone(g, Ks, As, 0.066, 0.048), 0.03)
        legs.append(leg)
        pl = smin(cone(g, Hs + np.array((0, 0, 0.04)), Ks, 0.105, 0.085), cone(g, Ks, As + np.array((0, 0, 0.03)), 0.085, 0.078), 0.04)
        pants.append(pl)

    # ---------------- head
    cran = ell(g, HC, (0.235, 0.222, 0.212))
    cheeks = [ell(g, m((0.112, -0.105, 1.095), s), (0.085, 0.075, 0.068)) for s in (-1, 1)]
    chin = ell(g, (0, -0.125, 1.04), (0.085, 0.065, 0.05))
    nose = ell(g, (0, -0.228, 1.135), (0.034, 0.03, 0.03))
    ears = [ell(g, m((0.232, 0.01, 1.15), s), (0.024, 0.04, 0.052), axis=(0.3 * s, 0.1, 1)) for s in (-1, 1)]
    head = union([cran] + cheeks + [chin], 0.05)
    head = union([head] + ears, 0.012)
    head = smin(head, nose, 0.015)
    for s in (-1, 1):   # sockets for the big eyes
        head = smax(head, -ell(g, m((0.078, -0.21, 1.2), s), (0.058, 0.05, 0.052)), 0.015)
    head = smax(head, -cone(g, (-0.045, -0.198, 1.068), (0.04, -0.205, 1.074), 0.005, 0.006), 0.008)   # lazy half-smile

    skin = union([neck, head], 0.03)
    skin = union([skin] + hands, 0.0)
    skin = smin(skin, union(legs, 0), 0.0)   # ankles peek out under the pants
    skin = smin(skin, union(arms, 0), 0.0)

    # ---------------- hoodie: baggy trunk + sleeves + hood roll + pocket + hem band
    hood_t = trunk - 0.03
    hood_t = smax(hood_t, plane(g, (0, 0, 0.5), (0, 0, -1)), 0.0)
    hoodie = smin(hood_t, union(sleeves, 0), 0.05)
    hood = ell(g, (0, 0.075, 1.0), (0.185, 0.14, 0.1), axis=(0, 0.45, 1))
    hood = smax(hood, -ell(g, (0, 0.0, 1.03), (0.12, 0.13, 0.14)), 0.02)    # neck opening
    hoodie = smin(hoodie, hood, 0.04)
    pocket = smax(belly - 0.042, -plane(g, (0, -0.1, 0), (0, -1, 0)), 0.0)
    pocket = smax(pocket, rbox(g, (0, -0.2, 0.62), (0.14, 0.2, 0.075), 0.03), 0.0)
    hoodie = smin(hoodie, pocket, 0.008)
    hem = smax(smax(trunk - 0.036, plane(g, (0, 0, 0.545), (0, 0, 1)), 0), plane(g, (0, 0, 0.5), (0, 0, -1)), 0)
    hoodie = smin(hoodie, hem, 0.006)

    strings = []
    for s in (-1, 1):
        a = m((0.045, -0.15, 0.97), s); b = m((0.055, -0.2, 0.8), s)
        strings += [cone(g, a, b, 0.007, 0.007), ell(g, b + np.array((0, 0, -0.012)), (0.011, 0.011, 0.02))]
    string = union(strings, 0)

    pant = union(pants + [pelvis - 0.03], 0.05)
    pant = smax(pant, plane(g, (0, 0, 0.6), (0, 0, 1)), 0.0)
    pant = smax(pant, plane(g, (0, 0, 0.1), (0, 0, -1)), 0.0)

    shoes, soles = [], []
    for s in (-1, 1):
        c = m(ANK, s) + np.array((0, -0.05, -0.035))
        shoe = smin(ell(g, c, (0.07, 0.125, 0.07)), ell(g, m(ANK, s) + np.array((0, 0.01, 0.01)), (0.062, 0.07, 0.07)), 0.04)
        shoe = smax(shoe, plane(g, (0, 0, 0.03), (0, 0, -1)), 0.01)
        sole = smax(ell(g, c + np.array((0, 0, -0.005)), (0.078, 0.138, 0.06)), plane(g, (0, 0, 0.04), (0, 0, 1)), 0.0)
        sole = smax(sole, plane(g, (0, 0, 0.0), (0, 0, -1)), 0.0)
        shoes.append(shoe); soles.append(sole)

    # ---------------- messy hair: cap + fringe + tufts
    hair = smax(cran - 0.014, plane(g, (0, 0, 1.2), (0, 0, -1)), 0.03)
    hair = smax(hair, -ell(g, (0, -0.25, 1.17), (0.2, 0.12, 0.13)), 0.03)     # face opening
    # soft clumps (fat at the root, rounded tip, bent) instead of spikes
    tufts = [((0.0, -0.06, 1.37), (0.03, -0.13, 1.44), 0.06), ((-0.09, -0.03, 1.36), (-0.16, -0.08, 1.42), 0.055),
             ((0.1, -0.04, 1.36), (0.18, -0.07, 1.41), 0.055), ((0.03, 0.07, 1.38), (0.05, 0.13, 1.44), 0.05),
             ((-0.07, -0.16, 1.32), (-0.05, -0.245, 1.27), 0.05), ((0.06, -0.17, 1.32), (0.1, -0.245, 1.26), 0.05),
             ((-0.17, -0.09, 1.3), (-0.235, -0.13, 1.25), 0.045), ((0.18, -0.08, 1.3), (0.24, -0.11, 1.24), 0.045),
             ((-0.01, -0.19, 1.34), (0.0, -0.26, 1.29), 0.05)]
    for a, b, ra in tufts:
        hair = smin(hair, cone(g, a, b, ra, 0.022), 0.045)
    for sd in (-1, 1):   # sleepy brows, raised a bit in the middle
        hair = smin(hair, cone(g, m((0.035, -0.222, 1.275), sd), m((0.11, -0.2, 1.268), sd), 0.012, 0.009), 0.0)

    P['skin'] = (g, skin)
    P['hoodie'] = (g, hoodie)
    P['string'] = (g, string)
    P['pants'] = (g, pant)
    P['shoe'] = (g, union(shoes, 0))
    P['sole'] = (g, union(soles, 0))
    P['hair'] = (g, hair)
    eyes = [dict(c=m((0.078, -0.178, 1.2), s), r=0.05, iris=(0.42, 0.26, 0.13), lid=0.42, fwd=(0.08 * s, -1, 0)) for s in (-1, 1)]
    return P, eyes


COLORS = dict(skin=(0.96, 0.76, 0.6), hoodie=(0.98, 0.74, 0.12), string=(0.97, 0.97, 0.95), pants=(0.3, 0.38, 0.58),
              shoe=(0.22, 0.48, 0.95), sole=(0.97, 0.97, 0.97), hair=(0.22, 0.14, 0.08))
SHEET_TARGET = (0, 0, 0.74)
SHEET_DIST = 4.6
FACE_TARGET = (0, -0.1, 1.17)
FACE_DIST = 2.2
