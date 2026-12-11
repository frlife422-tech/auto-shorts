"""Brutus v2: sculpted in SDF primitives. Shape language: inverted triangle (huge chest/shoulders/traps,
narrow waist), small head with a big square jaw, sturdy shorter legs, big sneakers. Front = -Y, up = +Z, metres."""
import numpy as np
from sdf import Grid, Scaled, ell, cone, rbox, plane, smin, smax, union

H = 1.0  # global scale knob

# joints (right side = +x; mirrored for left)
S = np.array([0.37, 0.02, 1.50])                                    # shoulder
ARM = np.array([0.62, -0.02, -0.78]); ARM /= np.linalg.norm(ARM)    # A-pose upper-arm direction
E = S + 0.31 * ARM                                                  # elbow
FA = np.array([0.55, -0.16, -0.82]); FA /= np.linalg.norm(FA)       # forearm, slight forward bend
W = E + 0.27 * FA                                                   # wrist
HIP = np.array([0.125, 0.0, 0.86]); KNEE = np.array([0.14, -0.015, 0.48]); ANK = np.array([0.14, 0.02, 0.11])


def m(v, s):  # mirror a point to side s (+1 right, -1 left)
    return np.array([v[0] * s, v[1], v[2]])


HEAD_PIVOT, HEAD_S = np.array((0, 0, 1.68)), 1.2


def head_fields(g):
    """Head, hair (buzz cut + brows) and headband fields at design size."""
    cran = ell(g, (0, 0.012, 1.835), (0.112, 0.122, 0.118))
    jaw = rbox(g, (0, -0.03, 1.75), (0.098, 0.082, 0.058), 0.032)
    chin = ell(g, (0, -0.088, 1.705), (0.065, 0.045, 0.045))
    brow = ell(g, (0, -0.088, 1.86), (0.1, 0.04, 0.03))
    cheeks = [ell(g, m((0.06, -0.075, 1.79), s), (0.045, 0.04, 0.035)) for s in (-1, 1)]
    nose = cone(g, (0, -0.105, 1.84), (0, -0.135, 1.795), 0.018, 0.024)
    ears = [ell(g, m((0.112, 0.012, 1.81), s), (0.018, 0.034, 0.042), axis=(0.25 * s, 0.1, 1)) for s in (-1, 1)]
    head = union([cran, jaw], 0.03)
    head = union([head, chin] + cheeks, 0.03)
    head = smin(head, brow, 0.025)
    head = union([head] + ears, 0.01)
    head = smin(head, nose, 0.012)
    # eye sockets (shallow) so the eyeballs sit under the brow
    for s in (-1, 1):
        head = smax(head, -ell(g, m((0.045, -0.12, 1.83), s), (0.036, 0.032, 0.028)), 0.012)
    # cheekbones + chin cleft
    head = union([head] + [ell(g, m((0.075, -0.06, 1.815), s), (0.035, 0.035, 0.022)) for s in (-1, 1)], 0.02)
    head = smax(head, -ell(g, (0, -0.135, 1.703), (0.006, 0.012, 0.02)), 0.006)
    # mouth crease
    head = smax(head, -cone(g, (-0.04, -0.14, 1.733), (0.042, -0.14, 1.742), 0.004, 0.005), 0.006)   # slight smirk

    hair = smax(cran - 0.008, plane(g, (0, 0, 1.875), (0, 0, -1)), 0.01)
    hair = smax(hair, -ell(g, (0, -0.2, 1.86), (0.2, 0.14, 0.1)), 0.02)       # forehead line
    for sd in (-1, 1):   # thick angled brows
        hair = smin(hair, cone(g, m((0.016, -0.118, 1.858), sd), m((0.072, -0.104, 1.872), sd), 0.011, 0.008), 0.0)
    headband = smax(smax(cran - 0.014, plane(g, (0, 0, 1.895), (0, 0, 1)), 0), plane(g, (0, 0, 1.86), (0, 0, -1)), 0)
    return head, hair, headband


def build(vox=0.005):
    g = Grid((-1.0, -0.38, -0.01), (1.0, 0.34, 2.08), vox)
    P = {}

    # ---------------- torso
    rib = ell(g, (0, 0.03, 1.31), (0.27, 0.19, 0.27))
    pecs = [ell(g, m((0.125, -0.115, 1.42), s), (0.15, 0.085, 0.105), axis=(0.15 * s, -0.25, 1)) for s in (-1, 1)]
    lats = [ell(g, m((0.19, 0.06, 1.27), s), (0.13, 0.13, 0.21), axis=(0.35 * s, 0, 1)) for s in (-1, 1)]
    belly = ell(g, (0, -0.01, 1.07), (0.175, 0.14, 0.17))
    pelvis = ell(g, (0, 0.01, 0.93), (0.2, 0.15, 0.12))
    glutes = [ell(g, m((0.085, 0.08, 0.88), s), (0.11, 0.095, 0.105)) for s in (-1, 1)]
    traps = [cone(g, m((0.04, 0.05, 1.66), s), m((0.27, 0.035, 1.55), s), 0.085, 0.06) for s in (-1, 1)]
    neck = cone(g, (0, 0.025, 1.55), (0, 0.0, 1.74), 0.092, 0.078)
    torso = union([rib, belly, pelvis], 0.08)
    torso = union([torso] + lats, 0.06)
    torso = union([torso] + pecs, 0.035)
    torso = union([torso] + glutes, 0.04)
    torso = union([torso] + traps + [neck], 0.05)

    # ---------------- arms
    arms = []
    for s in (-1, 1):
        Ss, Es, Ws = m(S, s), m(E, s), m(W, s)
        a = m(ARM, s); fa = m(FA, s)
        delt = ell(g, Ss + m((0.025, -0.005, 0.015), s), (0.125, 0.12, 0.115), axis=a)
        upper = cone(g, Ss, Es, 0.088, 0.066)
        bicep = ell(g, Ss + a * 0.17 + np.array([0, -0.035, 0]), (0.07, 0.075, 0.11), axis=a)
        tricep = ell(g, Ss + a * 0.13 + np.array([0, 0.04, 0]), (0.07, 0.065, 0.12), axis=a)
        fore = cone(g, Es, Ws, 0.07, 0.048)
        brach = ell(g, Es + fa * 0.08 + np.array([0, -0.01, 0]), (0.07, 0.068, 0.1), axis=fa)
        arm = union([upper, bicep, tricep], 0.03)
        arm = union([arm, fore, brach], 0.035)
        arm = smin(arm, delt, 0.04)
        # big cartoon hand: palm + 4 fingers + thumb, relaxed curl
        hg, HS = Scaled(g, Ws, 1.35), 1.35   # cartoon hands: 35% oversized
        palm_c = Ws + fa * 0.065
        palm = rbox(hg, palm_c, (0.05, 0.028, 0.06), 0.026, axis=fa)
        hand = palm
        side = np.cross(fa, (0, 0, 1)); side /= np.linalg.norm(side)   # across the palm
        for i, off in enumerate((-0.033, -0.011, 0.011, 0.033)):
            base = palm_c + fa * 0.05 + side * off
            ln = 0.058 if i in (1, 2) else 0.05
            tip = base + fa * ln * 0.75 + np.array((0, -0.025, 0)) - side * off * 0.15
            hand = smin(hand, cone(hg, base, tip, 0.019, 0.016), 0.012)
        th_base = palm_c - side * 0.035 * s + np.array((0, -0.02, 0)) + fa * 0.01
        th_tip = th_base - side * 0.025 * s + np.array((0, -0.045, 0)) + fa * 0.03
        hand = smin(hand, cone(hg, th_base, th_tip, 0.021, 0.017), 0.015)
        arm = smin(arm, hand * HS, 0.02)
        arms.append(arm)

    # ---------------- legs
    legs = []
    for s in (-1, 1):
        Hs, Ks, As = m(HIP, s), m(KNEE, s), m(ANK, s)
        thigh = cone(g, Hs + np.array((0, 0, 0.03)), Ks, 0.13, 0.082)
        quad = ell(g, Hs * 0.45 + Ks * 0.55 + np.array((0.01 * s, -0.04, 0.02)), (0.085, 0.08, 0.15), axis=Hs - Ks)
        shin = cone(g, Ks, As, 0.075, 0.048)
        calf = ell(g, Ks + np.array((0, 0.035, -0.12)), (0.07, 0.07, 0.115), axis=Ks - As)
        knee = ell(g, Ks + np.array((0, -0.03, 0)), (0.045, 0.03, 0.045))
        leg = union([thigh, quad], 0.04)
        leg = union([leg, shin, calf, knee], 0.035)
        legs.append(leg)

    # ---------------- head: built at design size, then enlarged about the neck so the face reads on a phone
    hv = Scaled(g, HEAD_PIVOT, HEAD_S)
    head, hair, headband = (f * HEAD_S for f in head_fields(hv))

    body = union([torso] + arms, 0.045)
    body = union([body] + legs, 0.05)
    body = smin(body, head, 0.03)

    # ---------------- clothes (offset shells of the body, clipped to regions -> real thickness and hems)
    cloth = union([rib, belly, pelvis] + lats, 0.1)
    cloth = union([cloth] + pecs, 0.07)
    cloth = union([cloth] + traps, 0.06)
    top = cloth - 0.016
    top = smax(top, plane(g, (0, 0, 0.94), (0, 0, -1)), 0.0)             # hem hangs over the waistband
    for s in (-1, 1):                                                    # deep armholes (tank top)
        top = smax(top, -ell(g, m((0.36, 0.0, 1.35), s), (0.15, 0.3, 0.22)), 0.01)
    top = smax(top, -ell(g, (0, -0.16, 1.62), (0.13, 0.12, 0.16)), 0.01)   # scoop neck front
    top = smax(top, -ell(g, (0, 0.1, 1.72), (0.1, 0.1, 0.11)), 0.01)      # back neck
    top = smax(top, plane(g, (0, 0, 1.66), (0, 0, 1)), 0.0)

    hips = union([pelvis] + glutes, 0.04)
    thighs = [cone(g, m(HIP, s) + np.array((0, 0, 0.03)), m(KNEE, s), 0.13, 0.082) for s in (-1, 1)]
    shorts = union([hips] + thighs, 0.05) - 0.022
    shorts = smin(shorts, belly - 0.02, 0.03)
    shorts = smax(shorts, plane(g, (0, 0, 1.0), (0, 0, 1)), 0.0)
    shorts = smax(shorts, plane(g, (0, 0, 0.64), (0, 0, -1)), 0.0)

    # sneakers + soles
    shoes, soles = [], []
    for s in (-1, 1):
        c = m(ANK, s) + np.array((0, -0.055, -0.045))
        shoe = smin(ell(g, c, (0.075, 0.15, 0.075)), ell(g, m(ANK, s) + np.array((0, 0.01, 0.0)), (0.07, 0.08, 0.08)), 0.04)
        shoe = smax(shoe, plane(g, (0, 0, 0.025), (0, 0, -1)), 0.01)
        sole = smax(ell(g, c + np.array((0, 0, -0.01)), (0.085, 0.165, 0.06)), plane(g, (0, 0, 0.035), (0, 0, 1)), 0.0)
        sole = smax(sole, plane(g, (0, 0, 0.0), (0, 0, -1)), 0.0)
        shoes.append(shoe); soles.append(sole)
    shoe = union(shoes, 0); sole = union(soles, 0)

    # wristbands, headband, buzz cut
    bands = []
    for s in (-1, 1):
        Ws_, fa = m(W, s), m(FA, s)
        bands.append(smax(cone(g, Ws_ - fa * 0.045, Ws_ + fa * 0.005, 0.062, 0.06), -cone(g, Ws_ - fa * 0.1, Ws_ + fa * 0.1, 0.04, 0.04), 0))
    wrist = union(bands, 0)
    P['skin'] = (g, body)
    P['top'] = (g, top)
    P['shorts'] = (g, shorts)
    P['shoe'] = (g, shoe)
    P['sole'] = (g, sole)
    P['band'] = (g, union([wrist, headband], 0))
    P['hair'] = (g, hair)
    eyes = []
    for sd in (-1, 1):
        c = (m((0.044, -0.1, 1.83), sd) - HEAD_PIVOT) * HEAD_S + HEAD_PIVOT
        eyes.append(dict(c=c, r=0.027 * HEAD_S, iris=(0.3, 0.55, 0.85), lid=0.4, fwd=(0.12 * sd, -1, 0)))
    return P, eyes


COLORS = dict(skin=(0.78, 0.52, 0.38), top=(0.8, 0.08, 0.1), shorts=(0.1, 0.1, 0.13), shoe=(0.95, 0.95, 0.95),
              sole=(0.85, 0.15, 0.15), band=(0.97, 0.97, 0.97), hair=(0.16, 0.11, 0.08))
FACE_TARGET = (0, -0.05, 1.86)
