"""The map of Brickville. x = east, y = north, metres. Everything has ONE place.

              y=112 ------------- North Road -------------
                 |  houses |        PARK: lake, court    |
   MAPLE STREET  |  houses |        running track        |  ELM STREET
     (x=-60)     |  yards / back lot                     |   (x=60)
              y=10  apartments gym barber books TONY'S bakery MART | alley | toys BANK
     ==================== MAIN AVENUE (y -6..6) =========================
              y=-10  cafe pet |          |  POLICE  records flowers
     (x=-28) West Side St.    |  PLAZA   |  East Side St. (x=28)
              y=-54 ------------ Hall Street -----------------
                                TOWN HALL
"""
import math, random
from .kit import *
from . import kit, buildings as B, civic as CV, furniture as F, landmarks as LM, nature as NA, people as P, places as PL, streets as ST, vehicles as V

Z = 0.155                      # top of the pavements
PLAZA = (0.0, -28.0)
SPOTS = {'plaza': (0, -28), 'tony': (-8.5, 8.2), 'avenue': (0, 0), 'mart': (18, 8), 'home': (-47, 8), 'hall': (0, -61), 'park': (10, 66), 'alley': (28, 14), 'maple': (-60, 50)}


def rounded(x0, x1, y0, y1, r=3.0, n=8, ins=0.0):
    x0, x1, y0, y1 = x0 + ins, x1 - ins, y0 + ins, y1 - ins; r = max(0.05, r - ins); P = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)): P += [(cx + r * math.cos(math.radians(a0 + 90 * k / n)), cy + r * math.sin(math.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return P


HOLES = [(-52.7, -47.1, 10.3, 22.7), (-40.69, -31.31, 10.31, 27.73), (-11.69, 1.69, 10.31, 22.76), (11.31, 25.69, 10.31, 29.81), (-30.69, -22.31, 10.31, 22.69), (39.31, 52.69, 10.31, 22.69), (-46.8, -41.31, 10.31, 22.69), (35.31, 46.69, -22.69, -10.31),
         (-97.69, -80.31, 10.31, 22.69), (-66.69, -54.41, -80.69, -67.31), (67.31, 80.09, 10.31, 23.69), (-46.69, -36.31, 51.01, 61.39), (2.31, 10.69, 10.31, 22.69), (-95.3, -75.7, -39.4, -13.3), (-43.6, -17.4, -91.6, -62.7), (79.2, 107.8, -47.5, -15.4), (80.81, 93.59, 10.31, 22.69)]      # no pavement under a real interior
HOLED = ('home', 'gym', 'tony', 'mart', 'barber', 'bank', 'laundry', 'police', 'hospital', 'school', 'office', 'granny', 'bakery', 'cinema', 'theatre', 'mall', 'arcade')          # the place of each hole


def minus(poly, holes):
    """Convex polygon minus rectangles, as a list of convex polygons."""
    def cut(P, ax, v, keep):                                                    # keep = -1: the side below v, 1: above
        R = []
        for p, q in zip(P[-1:] + P[:-1], P):
            u, w = keep * (p[ax] - v), keep * (q[ax] - v)
            if (u > 0) != (w > 0): t = u / (u - w); R.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            if w > 0: R.append(q)
        return R
    out = [list(poly)]
    for x0, x1, y0, y1 in holes:
        new = []
        for P in out:
            xs, ys = [p[0] for p in P], [p[1] for p in P]
            if max(xs) <= x0 or min(xs) >= x1 or max(ys) <= y0 or min(ys) >= y1: new.append(P); continue
            m = cut(cut(P, 0, x0, 1), 0, x1, -1); new += [q for q in (cut(P, 0, x0, -1), cut(P, 0, x1, 1), cut(m, 1, y0, -1) if m else [], cut(m, 1, y1, 1) if m else []) if len(q) > 2]
        out = new
    return out


def road_paint():
    m = pbr('paint_w', 'asphalt_02', 0.3, tint=0xf4f2ea, grey=True, nrm=0.5, dirt=0.35, ground=True, wet=True, rough=0.8); y = pbr('paint_y', 'asphalt_02', 0.3, tint=0xf7b91c, grey=True, nrm=0.5, dirt=0.35, ground=True, wet=True, rough=0.8); return m, y


def ground():
    CUR('ground'); asp = pbr('asphalt', 'asphalt_02', 0.3, tint=0x74767c, grey=True, nrm=0.9, dirt=0.3, wet=True, ground=True); walk = pbr('walk', 'square_concrete_pavers', 0.42, tint=0xd8cfc0, grey=True, nrm=1.0, dirt=0.3, wet=True, ground=True); kerb = pbr('kerb', 'granite_tile', 0.6, tint=0xbdb8ae, grey=True, dirt=0.3, wet=True)
    lawn = pbr('lawn', 'leafy_grass', 0.4, tint=0x5f9f3a, grey=True, dirt=0.25, ground=True); lot = pbr('lot', 'brushed_concrete', 0.35, tint=0xa9a398, grey=True, dirt=0.4, wet=True, ground=True)
    b = Batch('roads'); b.bz(-140, 140, -110, 130, -0.4, 0, asp, 0); b.done()
    b = Batch('blocks'); BL = [(-139, -64, -50, -6), (-24, 24, -50, -6), (32, 139, -50, -6), (-139, 139, -109, -58), (-139, -64, 6, 104), (-56, 56, 6, 104), (64, 139, 6, 104), (-139, 139, 112, 129), (-56, -32, -50, -6)]
    BL[0] = (-139, -32, -50, -6); BL.pop()
    for x0, x1, y0, y1 in BL: [b.prism(q, -0.2, 0.15, kerb) for q in minus(rounded(x0, x1, y0, y1), HOLES)]; [b.prism(q, 0.0, Z, walk) for q in minus(rounded(x0, x1, y0, y1, ins=0.2), HOLES)]
    b.done()
    b = Batch('lots')
    for x0, x1, y0, y1, m in ((-53, 53, 22, 31, lot), (-38, 53, 32, 101, lawn), (-53, -40, 32, 101, lawn), (-138, -67, 10, 103, lawn), (67, 138, 24, 103, lawn), (-138, -36, -49, -24, lawn), (48, 138, -49, -24, lawn), (-138, 138, -108, -78, lawn), (-138, 138, 114, 129, lawn)): [b.prism(q, 0.1, Z + 0.02, m) for q in minus(rounded(x0, x1, y0, y1, 1.5), HOLES)]
    b.done()
    w, y = road_paint(); b = Batch('markings'); z0, z1 = 0.0, 0.006
    seg = [(-137, -68), (-52, -36), (-20, 20), (36, 52), (68, 137)]
    for a, c in seg:
        for s in (-1, 1): b.bz(a, c, s * 0.14 - 0.05, s * 0.14 + 0.05, z0, z1, y, 0)
        for s in (-1, 1):
            x = a + 1.0
            while x < c - 5.2: b.bz(x, x + 0.1, *sorted((s * 3.75, s * 5.75)), z0, z1, w, 0); x += 5.6           # parking bays
            b.bz(a + 1, x + 0.1, s * 3.75 - 0.05, s * 3.75 + 0.05, z0, z1, w, 0)
    cross = [(-66, 'x', (-6, 6)), (-54, 'x', (-6, 6)), (-34, 'x', (-6, 6)), (-22, 'x', (-6, 6)), (22, 'x', (-6, 6)), (34, 'x', (-6, 6)), (54, 'x', (-6, 6)), (66, 'x', (-6, 6)), (0, 'x', (-6, 6)), (8, 'y', (-64, -56)), (8, 'y', (56, 64)), (-8, 'y', (-32, -24)), (-8, 'y', (24, 32)), (-48, 'y', (-32, -24)), (-48, 'y', (24, 32)), (0, 'X', (-58, -50))]
    for p, ax, (a, c) in cross:                                               # crosswalks (ladder)
        n = int((c - a - 0.5) / 0.9)
        for i in range(n):
            q = a + 0.5 + i * (c - a - 0.5) / n
            if ax in 'xX': b.bz(p - 1.4, p + 1.4, q, q + 0.48, z0, z1 + 0.001, w, 0)
            else: b.bz(q, q + 0.48, p - 1.2, p + 1.2, z0, z1 + 0.001, w, 0)
    for xs in (-60, 60):
        yy = 14
        while yy < 102: b.bz(xs - 0.06, xs + 0.06, yy, yy + 2.2, z0, z1, y, 0); yy += 5
    for xs in (-28, 28):
        yy = -45
        while yy < -12: b.bz(xs - 0.06, xs + 0.06, yy, yy + 2.2, z0, z1, y, 0); yy += 5
    x = -136
    while x < 136:
        if abs(abs(x + 1) - 28) > 5 and abs(x + 1) > 3: b.bz(x, x + 2.2, -54.06, -53.94, z0, z1, y, 0)
        x += 5
    b.done()
    b = Batch('drains'); dk = plain('c_metal', 0x2a2d31, 0.4, metal=0.6)
    for x in range(-120, 121, 15):
        if any(abs(x - q) < 6 for q in (-60, 60)) or abs(abs(x) - 28) < 6: continue
        for s in (-1, 1): b.box((x + 4, s * 5.78, 0.004), (0.8, 0.36, 0.012), dk, 0); [b.box((x + 3.68 + 0.09 * k, s * 5.78, 0.012), (0.035, 0.3, 0.012), plain('v_alloy', 0xc9ced4, 0.25, metal=0.9), 0) for k in range(8)]
    b.done()
    for p in ((-15, 1.6), (12, -1.8), (44, 1.5), (-44, -2), (28, -20), (-28, -36), (-60, 30), (60, 40), (6, -54)): kit.model('water_manhole_cover', (*p, 0.0), 20)


def CUR(n): kit.CURRENT[0] = n; kit.coll(n)


FAR = ['HOT TAKES CAFE|7a3b2a|ffe9b8', 'PLOT TWIST|24544a|f7dfa0', '', 'CLIP JOINT|173a63|ffffff', 'STEMS & CO|5c3d78|ffe0f0', 'VINYL VILLAGE|2b1b3d|ff70d0', 'PAWS & CLAWS|139a8a|ffffff', 'WIND-UP WORLD|c8202a|ffe600', 'KNEAD MORE|b8472f|fff0d8',
       '', '', '', '', '', 'NAP CAFE|3a4a7a|ffe9b8', 'OVERDUE BOOKS|6b2f2f|f7dfa0', 'SPIN CYCLE|1a7fae|ffffff', 'HAIR WE GO|8d2323|ffffff', 'THE GREEN THUMB|1f5a3a|fff4c8', '', 'GOOD BOY SUPPLY|e08a1a|ffffff', 'DICE & DOLLS|6a4c93|ffe600', 'ROLL WITH IT|e9527f|ffffff']
GONE = {0, 1, 2, 7, 8, 9, 10, 11, 12, 13, 19, 20, 21}      # their plots went to Funland's gate, the mall, the cinema, the theatre, the office, the hospital and the school


def shops():
    CUR('buildings'); X = B.building; y = 10.0
    X('home', (-53, y, 0), 0, 12, 5, ['lobby', 'laundry'], 'brick', 0xa9482f, 'frame_w', 1, seed=1, balcony=True, tank=True, hollow=dict(shops=[0, 1], floors=[1]))
    X('gym', (-41, y, 0), 0, 10, 2, ['gym'], 'brick2', 0x5b6470, 'frame_k', 0, seed=2, dep=18.0, sides=(False, True), hollow=dict(shops=[0], door=(7.6, 8.8, 2.75)))
    X('barber', (-31, y, 0), 0, 9, 3, ['barber'], 'stucco', 0x74c0b4, 'frame_w', 2, seed=3, garden=True, hollow=dict(shops=[0]))
    X('books', (-22, y, 0), 0, 10, 3, ['books'], 'brick', 0xc8793a, 'frame_g', 3, seed=4)
    X('tony', (-12, y, 0), 0, 14, 4, ['pizza', 'lobby'], 'stucco', 0xf0c069, 'frame_g', 1, seed=5, tank=True, hollow=dict(shops=[0], door=(9.9, 11.1, 2.75)))
    X('bakery', (2, y, 0), 0, 9, 2, ['bakery'], 'siding', 0xf39ab0, 'frame_w', 2, seed=6, garden=True, hollow=dict(shops=[0]))
    X('mart', (11, y, 0), 0, 15, 2, ['market'], 'brick2', 0xf1ead8, 'frame_w', 0, seed=7, dep=20.0, hollow=dict(shops=[0], door=(10.5, 13.0, 2.9)))
    X('toys', (30, y, 0), 0, 9, 3, ['toys'], 'stucco', 0x5aa9e6, 'frame_w', 3, seed=8)
    X('bank', (39, y, 0), 0, 14, 3, ['bank'], 'stone', 0xeadfc6, 'frame_k', 2, seed=9, hollow=dict(shops=[0], floors=[0], high=1))
    # south side of the avenue (facing north) and the two sides of the plaza
    X('cafe', (-35, -10, 0), 180, 12, 3, ['cafe'], 'brick', 0x8f4a3a, 'frame_k', 2, seed=10, balcony=True)
    X('pet', (-47, -10, 0), 180, 11, 2, ['pet'], 'stucco', 0xf4a259, 'frame_w', 0, seed=11)
    X('sw3', (-58, -10, 0), 180, 13, 4, ['lobby', 'flowers|PETAL PUSHERS|8a3a5a|ffe6f0'], 'brick2', 0xcdd6c4, 'frame_g', 1, seed=12, tank=True)
    X('police', (47, -10, 0), 180, 12, 2, ['police'], 'stone', 0xc9d6e4, 'frame_b', 0, seed=13, hollow=dict(shops=[0], door=(8.7, 9.9, 2.75)))
    X('record', (58, -10, 0), 180, 11, 3, ['record'], 'brick2', 0x8a5fb0, 'frame_k', 3, seed=14)
    X('se3', (72, -10, 0), 180, 14, 4, ['cafe|DRIP DROP CAFE|1f5f6b|ffe9b8', 'lobby'], 'brick', 0xb8543a, 'frame_w', 2, seed=15, balcony=True)
    X('pw1', (-35, -47, 0), 90, 12, 4, ['lobby', 'books|SECOND STORY|24544a|f7dfa0'], 'stucco', 0xe9806e, 'frame_w', 3, seed=16, balcony=True); X('pw2', (-35, -35, 0), 90, 12, 3, ['bakery|PIE HARD|b8472f|fff0d8', 'lobby'], 'brick', 0xd8a24a, 'frame_g', 1, seed=17)
    X('pe1', (35, -23, 0), -90, 12, 3, ['flowers', 'lobby'], 'stucco', 0x8fc9a3, 'frame_w', 2, seed=18, garden=True); X('pe2', (35, -35, 0), -90, 12, 4, ['lobby', 'toys|DR. TEDDY|c8202a|ffe600'], 'brick2', 0xf2d27c, 'frame_r', 0, seed=19, tank=True)
    LM.townhall((14, -64, 0), 180)
    X('ph1', (30, -62, 0), 180, 13, 4, ['lobby', 'cafe|JURY DUTY DINER|173a63|ffd76a'], 'brick', 0xb04a35, 'frame_w', 1, seed=20)
    # avenue ends and Hall Street, so every view closes on buildings
    pal = [(0xc65a3f, 'brick', 'frame_w'), (0xf0c987, 'stucco', 'frame_g'), (0x7fa7c9, 'stucco', 'frame_w'), (0xa14d38, 'brick', 'frame_k'), (0xe9e0cc, 'stone', 'frame_k'), (0x9ac4a8, 'stucco', 'frame_w'), (0xd98b6a, 'brick2', 'frame_g')]; rnd = random.Random(77); kinds = ['cafe', 'books', 'laundry', 'barber', 'flowers', 'record', 'pet', 'toys', 'bakery']; k = 0
    for x0, yy, rz, n in ((67, 10, 0, 5), (-125, 10, 0, 4), (86, -10, 180, 1), (100, -10, 180, 1), (114, -10, 180, 1), (-72, -10, 180, 1), (-86, -10, 180, 1), (-100, -10, 180, 1), (44, -62, 180, 1), (58, -62, 180, 1), (72, -62, 180, 1), (86, -62, 180, 1), (-31, -62, 180, 1), (-45, -62, 180, 1), (-59, -62, 180, 1), (-73.3, -62, 180, 1)):
        for i in range(n):
            c = pal[k % 7]; fl = rnd.choice((2, 3, 4)); own = kinds[k % 9] + '|' + FAR[k]
            if k == 1: X('arcade', (x0 + 13.5, yy, 0), 0, 13.4, 2, ['arcade'], 'brick', 0x5a3f8a, 'frame_k', 0, seed=41, hollow=dict(shops=[0]))
            if k not in GONE: X('far%d' % k, (x0 + i * 13.5 if rz == 0 else x0, yy, 0), rz, 13.4, fl, [own, 'lobby'] if k % 2 else [own], c[1], c[0], c[2], k % 4, seed=40 + k, tank=k % 3 == 0)
            k += 1
    # alley behind the mart: fire escape side, bins, crates
    for i, yy in enumerate((12.5, 14.4)): kit.model('metal_trash_can', (26.7, yy, Z), 90, 0.75)
    for p, a in (((29.3, 13.6), 20), ((29.2, 14.6), -15), ((26.8, 17.5), 40)): kit.model('trashbag', (*p, Z), a, 1.0)
    for p, a, s in (((29.3, 16.5, Z), 10, 1), ((29.25, 17.4, Z), -8, 1), ((29.3, 16.9, Z + 0.42), 30, 0.8)): kit.model('cardboard_box_01', p, a, s)
    kit.model('utility_box_01', (26.45, 20, Z), 90); kit.model('plastic_crate_01', (26.8, 16.0, Z), 5); kit.model('plastic_crate_01', (26.8, 16.0, Z + 0.3), 12); kit.model('old_tyre', (29.4, 19, Z), 0); lamp('SPOT', 'alley', (28, 18, 4.4), 180, 0xffb566, 0.1, 120)


def houses():
    CUR('buildings'); col = [(0xf2e2b6, 0xb0533a), (0x9cc7d8, 0x5b6470), (0xf0a48e, 0x8a4a3a), (0xc7dba6, 0x9c5a3c), (0xffffff, 0x3f6f8f), (0xe8c0d4, 0x7a4b5e), (0xf6cf70, 0xa5452f), (0xa9b8e0, 0x55607a)]; k = 0
    for yy in (36, 52, 68, 84):
        if yy != 52: LM.house((-47, yy + 8.4, Z), -90, 200 + k, *col[k % 8])          # Grandma lives at 52
        k += 1
        LM.house((-73, yy, Z), 90, 200 + k, *col[k % 8]); k += 1
    for yy in (32, 48, 64, 80): LM.house((73, yy + 8.4, Z), -90, 200 + k, *col[(k + 3) % 8]); k += 1


def plaza():
    CUR('plaza'); cx, cy = PLAZA; z = Z; rnd = random.Random(12)
    pave = pbr('plazapave', 'herringbone_pavement', 0.5, tint=0xd9a184, grey=True, nrm=1.0, dirt=0.25, wet=True, ground=True); ring = pbr('plazaring', 'cobblestone_floor_04', 0.45, tint=0xcfc4b0, grey=True, nrm=1.2, dirt=0.25, wet=True, ground=True); edge = pbr('plazaedge', 'granite_tile', 0.7, tint=0xf0e6d4, grey=True, dirt=0.2, wet=True); lawn = bpy.data.materials['lawn']
    b = Batch('plaza_floor'); b.prism(rounded(-20.6, 20.6, cy - 18.6, cy + 18.6, 1.5), 0.1, z + 0.006, pave)
    b.lathe((cx, cy, 0.1), [(9.6, 0), (9.6, z - 0.1 + 0.012), (4.9, z - 0.1 + 0.012)], ring, 72, caps=False); b.lathe((cx, cy, 0.1), [(9.85, 0), (9.85, z - 0.1 + 0.018), (9.6, z - 0.1 + 0.018)], edge, 72, caps=False)
    for x, y, w, h in ((0, cy + 18.75, 41.6, 0.3), (0, cy - 18.75, 41.6, 0.3), (-20.75, cy, 0.3, 37.2), (20.75, cy, 0.3, 37.2)): b.box((x, y, z), (w, h, 0.03), edge, 0)
    cells = []
    for sx in (-1, 1):
        for sy in (-1, 1):                                                    # four lawns around the fountain circle
            P = [(3.6, 18.0), (3.6, 11.4)] + [(12.2 * math.sin(a), 12.2 * math.cos(a)) for a in np.linspace(math.radians(19), math.radians(71), 12)] + [(11.4, 3.6), (20.0, 3.6), (20.0, 18.0)]; P = [(cx + sx * x, cy + sy * y) for x, y in P]
            if sx * sy < 0: P = P[::-1]
            c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); hx, hy = cx + sx * 15.5, cy + sy * 13.5
            tris = [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
            for p, q in tris: b.tri([(hx, hy, z + 0.1), (*p, z + 0.1), (*q, z + 0.1)] if (p[0] - hx) * (q[1] - hy) - (p[1] - hy) * (q[0] - hx) > 0 else [(hx, hy, z + 0.1), (*q, z + 0.1), (*p, z + 0.1)], lawn); L = math.hypot(q[0] - p[0], q[1] - p[1]); b.box(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z + 0.06), (L + 0.12, 0.2, 0.16), edge, 0.02, rz=math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])))
            for i in range(17):
                for j in range(15):
                    x, y = 4.2 + i, 4.2 + j
                    if x < 19.6 and y < 17.6 and math.hypot(x, y) > 12.9: cells.append((cx + sx * x, cy + sy * y))
    b.done(); gz = (cx + 14.2, cy - 12.2); cells = [c for c in cells if math.hypot(c[0] - gz[0], c[1] - gz[1]) > 3.4]; NA.grass(cells, z + 0.1, rnd)
    F.fountain((cx, cy, z)); F.gazebo((*gz, z + 0.08)); F.clockpost((22.4, -8.4, z), 25)
    h = Batch('hedges')
    for sx in (-1, 1):
        for sy in (-1, 1):
            NA.hedge(h, cx + sx * 4.3, cy + sy * 12.6, cx + sx * 4.3, cy + sy * 17.4, 0.7, 0.55, z + 0.1, 3 + sx + 2 * sy); NA.hedge(h, cx + sx * 12.6, cy + sy * 4.3, cx + sx * 19.3, cy + sy * 4.3, 0.7, 0.55, z + 0.1, 13 + sx + 2 * sy)
    h.done()
    for sx, sy, ts in ((-1, 1, [('pink', 8.5, 12.8), ('round', 16.8, 15.2), ('gold', 17.4, 8.4), ('cypress', 6.2, 16.6)]), (1, 1, [('maple', 9.0, 13.2), ('pink', 17.2, 15.4), ('round', 17.0, 8.6), ('cypress', 6.2, 16.6)]), (-1, -1, [('round', 9.2, 13.0), ('maple', 17.0, 15.2), ('pink', 17.2, 8.2), ('cypress', 6.2, 16.6)]), (1, -1, [('gold', 7.4, 15.6), ('pink', 18.4, 6.6)])):
        for k, x, y in ts: NA.tree(k, (cx + sx * x, cy + sy * y, z + 0.08), 1.12 if k != 'cypress' else 0.8, rnd)
        for i, a in enumerate((28, 45, 62)):
            if not (sx > 0 and sy < 0 and i != 1): NA.flowerbed((cx + sx * 13.4 * math.sin(math.radians(a)), cy + sy * 13.4 * math.cos(math.radians(a)), z + 0.1), 0.95, 0.6, ('red', 'yellow', 'pink', 'purple', 'white')[(i + 2 * sx + sy) % 5], rnd)
        for _ in range(5): x, y = rnd.uniform(6, 19), rnd.uniform(6, 17); (math.hypot(x, y) > 13.8 and not (sx > 0 and sy < 0)) and NA.bush((cx + sx * x, cy + sy * y, z + 0.08), 0.9, rnd.choice(('green', 'dark', 'white', 'purple')), rnd)
    for i in range(8):
        a = math.radians(45 * i + 22.5); F.bench((cx + 10.6 * math.sin(a), cy + 10.6 * math.cos(a), z + 0.006), -math.degrees(a)) if i in (0, 1, 2, 3, 4, 5, 6, 7) else None
    for i in range(4): a = math.radians(90 * i + 45); F.lamp_plaza((cx + 11.4 * math.sin(a), cy + 11.4 * math.cos(a), z), -math.degrees(a)); F.bin_((cx + 11.2 * math.sin(a + 0.09), cy + 11.2 * math.cos(a + 0.09), z))
    for sx in (-1, 1):
        for y in (cy + 16.5, cy - 16.5): F.lamp_plaza((cx + sx * 3.1, y, z), 0)
        for x in (15.5,): [F.lamp_plaza((cx + sx * x, cy + s * 3.1, z), 90) for s in (-1, 1)]
    P = [(cx + 8.9 * math.sin(math.radians(45 * i)), cy + 8.9 * math.cos(math.radians(45 * i)), z) for i in (0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5)]; [F.pole(p) for p in P]; F.strings([(p[0], p[1], p[2] + 4.55) for p in P + P[:1]], 0.55)
    # along the plaza's avenue side: cafe tables, kiosk, hot dogs, bikes
    F.kiosk((cx - 12.5, cy + 19.9 - 0.3, z), 180); F.foodcart((-7.3, -8.1, z), 180)
    for i, (x, y) in enumerate(((13.2, 19.6), (16.0, 19.9), (18.8, 19.5))): F.cafe((cx + x, cy + y, z), 25 * i, (0xe63946, 0xfff4e3) if i % 2 else (0x2a9d8f, 0xfff4e3))
    F.rack((cx - 17.6, cy + 19.8, z), 0); F.bike((cx - 18.0, cy + 19.8, z), 90, 0xff4d4d); F.bike((cx - 17.2, cy + 19.75, z), 90, 0x3fc1c9, -7)
    kit.model('football', (cx - 8.2, cy + 8.0 + 5.6, z + 0.1), 0); 


def chalk(x, y, rz):
    """Today's menu in chalk on the pizzeria's board."""
    a = math.radians(rz); w = plain('chalk', 0xf6f3e6, 0.95); p = plain('chalk_p', 0xff9db0, 0.95); g = plain('chalk_y', 0xffe28a, 0.95)
    for t, h, s, m in (("TODAY", 1.2, 0.17, g), ("PIZZA $3", 0.96, 0.135, w), ("SODA $1", 0.76, 0.135, w), ("NO REFUNDS", 0.55, 0.095, p)):
        o = CHALK_Y + (h - 0.5) * CHALK_T; text(t, (x - o * math.sin(a), y + o * math.cos(a), Z + h), s, m, rz, 0.0015, rx=90 - math.degrees(math.atan(CHALK_T)), c='street')


CHALK_Y, CHALK_T = -0.296, 0.174


def avenue():
    CUR('street'); rnd = random.Random(5); z = Z; kinds = ['round', 'gold', 'pink', 'maple']
    clear = lambda x, r=6.5: all(abs(x - q) > r for q in (-60, 60)) and all(abs(abs(x) - 28) > r for _ in (0,))
    MAST = {1: (-54.6, 65.4, -33.3, 22.7), -1: (54.6, -22.7, 33.3, -65.4)}; near = lambda x, s, r: any(abs(x - q) < r for q in MAST[s])      # keep clear of the signal masts
    k = 0
    for x in range(-126, 127, 14):
        for s in (1, -1):
            if s > 0 and abs(abs(x) - 60) < 8: continue
            if s < 0 and abs(abs(x) - 28) < 8: continue
            if near(x, s, 2.0): continue
            if s > 0 and x == 98: x = 93.6           # off the axis of Funland's gate
            F.lamp_avenue((x + (5.2 if s < 0 and x == -84 else 1.6 if s > 0 and x == -42 else 2.0 if s < 0 and x == 42 else 0), s * 6.75, z), 0 if s > 0 else 180)          # -84: beside the cinema's marquee, not over its title; -42 and 42: off the doors of the laundry and the police
        for s in (1, -1):
            xx = x + 7
            if (s > 0 and abs(abs(xx) - 60) < 7) or (s < 0 and abs(abs(xx) - 28) < 7) or (s > 0 and 24 < xx < 32): continue
            if s < 0 and abs(xx) < 24: continue
            if near(xx, s, 6.5) or xx == -35 or (s > 0 and xx == -105): continue
            if (s < 0 and (-97 < xx < -74 or 82 < xx < 106)) or (s > 0 and 93 < xx < 108): k += 1; continue
            if s > 0 and xx in (-91, -77): k += 1; continue     # hospital: doors and ambulance drive
            if s > 0 and xx == -7: continue                     # keep Tony's front open
            if s > 0 and xx == 7: xx = 2.2                     # beside the bakery, not over its sign
            if s > 0 and xx in (-21, 49): xx += 0.4 if xx < 0 else 2.6          # beside the doors of the barber shop and the bank
            F.treepit((xx, s * (6.95 if xx == 35 else 7.1), z), kinds[k % 4], 0.92 if s > 0 and xx == 35 else 0.84 if s < 0 and xx == 77 else 0.98, rnd); k += 1          # the toy shop's awning is close
    for x, s, st, a, n in ((-54.6, 1, 'g', 0, 'MAPLE ST'), (54.6, -1, 'g', 180, 'ELM ST'), (-22.7, -1, 'r', 180, 'PLAZA ST'), (33.3, -1, 'g', 180, 'PLAZA ST'), (-65.4, -1, 'g', 180, None), (65.4, 1, 'r', 0, 'ELM ST'), (-33.3, 1, 'r', 0, 'MAIN AVE'), (22.7, 1, 'g', 0, 'MAIN AVE')): F.traffic((x, s * 6.6, z), a, st, n)
    for x, s in ((-50, 1), (-26, 1), (-19, 1), (-8, 1), (3.2, 1), (14, 1), (34, 1), (48, 1), (-40, -1), (-52, -1), (40, -1), (52, -1), (68, -1)):
        F.meter((x, s * 6.45, z), 0 if s < 0 else 180); F.meter((x + 5.6, s * 6.45, z), 0 if s < 0 else 180) if clear(x + 5.6) else None
    kit.model('fire_hydrant', (-1.4, 6.7, z), 180, 0.62); kit.model('fire_hydrant', (41, -6.7, z), 0, 0.62); kit.model('fire_hydrant', (-20.5, -6.7, z), 0, 0.62)
    F.mailbox((-17.7, 6.9, z), 0); F.newsbox((-19.6, 6.9, z), 0, 'red'); F.newsbox((-19.05, 6.9, z), 0, 'blue'); F.newsbox((-18.5, 6.9, z), 0, 'yellow'); F.mailbox((37.6, -6.9, z), 180)
    F.busstop((8.0, -7.6, z), 180); F.busstop((-46.52, 7.6, z), 0)          # doors stay clear: rooms.in_town checks it
    for x, s in ((-2.6, 1), (12.4, 1), (-30.5, 1), (33.0, 1), (4.5, -1), (-12.0, -1), (44.5, -1), (-43, -1)): F.bin_((x, s * 7.0, z), 0, 'green' if x > 0 else 'blue')
    F.cafe((-9.6, 8.9, z), 10, (0xd8262c, 0xfff4e3), False); F.cafe((-1.9, 8.95, z), -15, (0xd8262c, 0xfff4e3), False); F.cafe((-37.5, -8.7, z), 0, (0x35524a, 0xf3e7c9), False); F.cafe((-41.0, -8.8, z), 30, (0x35524a, 0xf3e7c9), False); F.cafe((4.0, 8.9, z), 0, (0xf7a6c1, 0xfff6ee), False)
    kit.model('standing_chalkboard_01', (-4.1, 8.4, z), 12, 1.0); chalk(-4.1, 8.4, 12); kit.model('standing_chalkboard_01', (-35.6, -8.3, z), 170, 1.0)
    for i, (x, s, c) in enumerate(((-11.6, 1, 'red'), (1.6, 1, 'pink'), (10.75, 1, 'yellow'), (-21.6, 1, 'purple'), (39.6, 1, 'white'), (52.4, 1, 'white'), (-31.4, 1, 'red'), (36, -1, 'yellow'), (46.4, -1, 'white'), (-46.4, -1, 'pink'))): F.planter((x, s * 9.55, z), 0, c, 0.85)
    for i in range(2): F.planter(((16.0, 20.8)[i], 7.0, z), 0, ('yellow', 'pink')[i], 0.8)
    kit.model('hand_truck', (24.8, 9.6, z), 200); kit.model('wooden_crate_01', (25.4, 9.3, z), 10, 0.8); kit.model('wooden_crate_02', (25.5, 9.35, z + 0.42), 25, 0.7)
    for x in (-24.6, 24.6): F.bollard((x * 0.96, -6.6, z)); 
    for i in range(7): F.bollard((-3 + i * 1.0, -9.4, z))
    # corner posters and barber pole
    b = Batch('barberpole'); [b.cyl((-22.75, 9.72, 1.75 + 0.1 * i), 0.1, 0.1, [plain('f_red', 0xd22c2c, 0.35), plain('c_white', 0xf4f1ea, 0.6), plain('f_blue', 0x1f5fae, 0.35)][i % 3], 16) for i in range(11)]; [b.ball((-22.75, 9.72, zz), 0.13, plain('f_steel', 0xb6bdc3, 0.3, metal=0.9), 12, 7) for zz in (1.66, 2.86)]; b.done()
    F.litter([(rnd.uniform(-52, 52), s * rnd.uniform(6.6, 7.6), 14) for s in (-1, 1) for _ in range(26)] + [(rnd.uniform(-19, 19), -28 + rnd.choice((-1, 1)) * rnd.uniform(4, 17), 8) for _ in range(18)] + [(28 + rnd.uniform(-1, 1), rnd.uniform(11, 21), 12) for _ in range(6)], rnd)
    F.litter([(rnd.uniform(-52, 52), s * 5.75, 10) for s in (-1, 1) for _ in range(20)], rnd, 0.002)
    # Hall Street, the side streets, Maple and Elm
    for x in (-90, -72, -54, -40, -20, 20, 40, 54, 72, 90): F.lamp_avenue((x, -58.75, z), 0) if False else F.lamp_avenue((x, -58.8, z), 180); 
    for x, k_ in ((-9, 'cypress'), (9, 'cypress'), (-12, 'round'), (12, 'round'), (-47, 'maple'), (47, 'pink'), (-63, 'round'), (63, 'gold')): F.treepit((x, -59.4, z), k_, 1.0, rnd)
    for yy in (-16, -30, -44):
        for s in (-1, 1): F.lamp_plaza((s * 22.6, yy, z), 90); F.treepit((s * 32.9, yy + 5, z), 'cypress' if s > 0 and yy == -30 else kinds[(yy // 7) % 4], 0.85, rnd)
    for yy in range(18, 104, 14):
        for xs in (-60, 60):
            F.lamp_avenue((xs - 4.75, yy, z), -90 + 180 * 0 + 0) if False else F.lamp_avenue((xs + 4.75, yy, z), -90); F.treepit((xs - 5.1, yy + 7, z), ('round', 'pink', 'maple', 'gold')[(yy // 14) % 4], 1.05, rnd)


def park():
    CUR('park'); rnd = random.Random(33); z = Z + 0.03; b = Batch('park'); path = pbr('parkpath', 'concrete_pavement', 0.4, tint=0xe2c9a0, grey=True, dirt=0.2, ground=True, wet=True); sand = plain('sand', 0xe8cf9a, 0.95, bump=0.6, bscale=20); track = plain('track', 0xc85a3c, 0.9, bump=0.5, bscale=60)
    N = 72; lake = [(10 + (15 + 2.5 * math.sin(2 * a) + 1.5 * math.cos(3 * a)) * math.cos(a), 72 + (10 + 1.6 * math.sin(3 * a + 1)) * math.sin(a)) for a in [2 * math.pi * k / N for k in range(N)]]; b.prism([(10 + (x - 10) * 1.07, 72 + (y - 72) * 1.1) for x, y in lake], 0, z + 0.02, sand); b.prism(lake, 0, z + 0.04, F.water())
    for (x, y) in lake[::3]: q = rnd.uniform(0.25, 0.6); b.ball((10 + (x - 10) * 1.05, 72 + (y - 72) * 1.06, z), q, plain('rock', 0x9aa0a0, 0.9, bump=0.8, bscale=6), 8, 5, 0.6)

    def loop(r0, r1, m, zz, cx=10, cy=72, sx=1.0, sy=1.0):
        A = np.linspace(0, 2 * math.pi, 65)
        for a, c in zip(A[:-1], A[1:]): b.quad([(cx + r0 * math.cos(a) * sx, cy + r0 * math.sin(a) * sy, zz), (cx + r1 * math.cos(a) * sx, cy + r1 * math.sin(a) * sy, zz), (cx + r1 * math.cos(c) * sx, cy + r1 * math.sin(c) * sy, zz), (cx + r0 * math.cos(c) * sx, cy + r0 * math.sin(c) * sy, zz)], m)
    loop(23, 26, track, z + 0.012, sx=1.15, sy=0.72); b.bz(8.5, 11.5, 32, 54, z, z + 0.012, path, 0); b.bz(-37, -18, 70.5, 73, z, z + 0.012, path, 0)
    b.bz(-34, -18, 40, 62, z, z + 0.014, plain('court', 0x2f7fb8, 0.8, bump=0.3), 0); b.bz(-32.5, -19.5, 41.5, 60.5, z, z + 0.018, plain('court2', 0xd9683f, 0.8, bump=0.3), 0); wl = plain('c_white', 0xf4f1ea, 0.6); [b.bz(x0, x1, y0, y1, z, z + 0.022, wl, 0) for x0, x1, y0, y1 in ((-32.5, -19.5, 50.95, 51.05), (-32.5, -32.4, 41.5, 60.5), (-19.6, -19.5, 41.5, 60.5), (-32.5, -19.5, 41.5, 41.6), (-32.5, -19.5, 60.4, 60.5))]; b.lathe((-26, 51, z), [(1.8, 0), (1.8, 0.022), (1.7, 0.022)], wl, 32, caps=False)
    dk = plain('c_metal', 0x2a2d31, 0.4, metal=0.6)
    for y, s in ((41.2, 1), (60.8, -1)): b.bar((-26, y - s * 0.8, z), (-26, y - s * 0.8, z + 3.2), 0.09, dk, 10); b.bar((-26, y - s * 0.8, z + 3.0), (-26, y + s * 0.3, z + 3.3), 0.06, dk, 8); b.box((-26, y + s * 0.35, z + 3.45), (1.8, 0.05, 1.1), wl); b.lathe((-26, y + s * 0.62, z + 3.05), [(0.23, 0), (0.23, 0.03)], plain('f_red', 0xd22c2c, 0.35), 18, caps=False)
    b.done()
    FREE = B.FOOT + list(PL.SITES.values()) + [(-53, 53, 22, 33.4), (12, 36, 30, 38), (-82, -64, 32, 102), (-56, -38, 32, 102), (64, 82, 28, 102), (-86, -66, 22, 34), (-89, -81, 38, 76), (81, 89, 62, 88), (-138, 138, 104, 113.6), (-138, -34, -51, -48), (36, 138, -51, -48), (-38, 53, 99.5, 104), (-57, -47, 112, 116)]
    clear = lambda x, y, r: not any(a - r < x < c + r and e - r < y < f + r for a, c, e, f in FREE)
    ok = lambda x, y: clear(x, y, 2.4) and ((x - 10) / 35) ** 2 + ((y - 72) / 23.5) ** 2 > 1 and not (-36 < x < -16 and 38 < y < 64) and not (7 < x < 13 and y < 54) and not (y > 69 and y < 75 and x < -18)
    n = 0
    while n < 85:
        x, y = rnd.uniform(-37, 52), rnd.uniform(33.5, 100)
        if ok(x, y): NA.tree(rnd.choice(('round', 'round', 'maple', 'gold', 'pink', 'pine', 'pine')), (x, y, z), rnd.uniform(0.95, 1.35), rnd); n += 1
    for _ in range(60):
        x, y = rnd.uniform(-37, 52), rnd.uniform(33, 100); ok(x, y) and NA.bush((x, y, z), 1.1, rnd.choice(('green', 'dark', 'yellow', 'pink')), rnd)
    for i in range(10): a = 2 * math.pi * i / 10; F.bench((10 + 22 * 1.15 * math.cos(a) * 1.21, 72 + 22 * 0.72 * math.sin(a) * 1.25, z), math.degrees(a) - 90); F.lamp_plaza((10 + 27.5 * 1.15 * math.cos(a + 0.2), 72 + 27.5 * 0.72 * math.sin(a + 0.2), z))
    for p in ((-10, 40), (-6, 44), (24, 40), (30, 43)): kit.model('wooden_picnic_table', (*p, z), rnd.uniform(0, 180))
    # green belt and woods around the town
    for x0, x1, y0, y1, c in ((-137, -86, 26, 102, 120), (-137, -36, -48, -27, 60), (50, 137, -48, -27, 60), (-137, 137, -107, -80, 150), (-137, 137, 115, 128, 110), (-53, -36, 34, 100, 10)):
        for _ in range(c):
            k, x, y, q = rnd.choice(('round', 'pine', 'pine', 'gold', 'maple')), rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(1.0, 1.6)
            if clear(x, y, 2.7 * q): NA.tree(k, (x, y, z), q, rnd)


def horizon():
    """Hills with woods and a far skyline, so no view ends in nothing."""
    CUR('horizon'); rnd = random.Random(9); b = Batch('hills'); g = [plain('hill%d' % i, c, 0.95, bump=0.8, bscale=0.6, vary=0.18) for i, c in enumerate((0x5d9a4a, 0x4a8a52, 0x6fa860))]; b.bz(-900, 900, -900, 900, -3, -0.42, g[0], 0)
    for i in range(46): a = 2 * math.pi * i / 46 + rnd.uniform(-0.05, 0.05); R = rnd.uniform(330, 520); r = rnd.uniform(60, 120); b.ball((R * math.cos(a), R * math.sin(a), -12), r, g[i % 3], 24, 12, rnd.uniform(0.3, 0.55))
    b.done(); n = 0
    while n < 1500:                                                           # woods around the town
        x, y = rnd.uniform(-300, 300), rnd.uniform(-240, 330)
        if abs(x) < 143 and -113 < y < 133: continue
        if math.sin(x * 0.031 + 1) + math.sin(y * 0.037) + rnd.gauss(0, 0.5) < -0.2: continue
        NA.tree(rnd.choice(('round', 'round', 'pine', 'pine', 'pine', 'gold', 'maple')), (x, y, -0.45), rnd.uniform(1.2, 2.1), rnd); n += 1
    b = Batch('skyline'); m = [plain('far%d' % i, c, 0.7) for i, c in enumerate((0x9fb4c8, 0xb9c2cf, 0x8aa3bd))]; wn = glow('farwin', 0xffb85c, 0.55, 0.0, body=(0.35, 0.45, 0.55)); rw = random.Random(31)
    for q in m: kit.dim_at_night(q, 0.12)                                     # a dark shape against the sky, so its lit windows do not float
    for i in range(60):
        x = rnd.uniform(-330, 330); y = rnd.choice((-1, 1)) * rnd.uniform(330, 420); w, h = rnd.uniform(12, 24), rnd.uniform(18, 62) * (1.25 - abs(x) / 320); b.box((x, y, h / 2 - 1), (w, w, h), m[i % 3], 0); s = -1 if y > 0 else 1
        for r_ in range(int(h / 4)):
            for c in range(int(w / 3)):
                rnd.random()
                for j in range(4): rw.random() < 0.42 and b.box((x - w / 2 + 1.15 + 3 * c + 1.4 * (j % 2), y + s * (w / 2 + 0.05), 1.2 + 4 * r_ + 2 * (j // 2)), (0.7, 0.1, 1.0), wn, 0)
    b.done()


def traffic(rnd=None):
    """Parked cars in the bays, moving ones in the lanes. Moving cars keep their start in `path` for animation."""
    CUR('vehicles'); rnd = random.Random(15); pal = [0xe63946, 0x2ec4b6, 0xffb703, 0x3a86c8, 0xf4f1ea, 0x8ac926, 0xff7f51, 0x6a4c93, 0x22577a, 0xf28482, 0x343a40]; k = 0; ks = ['sedan', 'hatch', 'suv', 'pickup', 'hatch', 'sedan']
    for a, c in ((-52, -36), (-20, 20), (36, 52), (68, 137), (-137, -68)):
        for s in (-1, 1):
            x = a + 1.0
            while x < c - 5.2:
                xc = x + 2.8; free = (s < 0 and abs(xc - 8) < 7) or (s > 0 and abs(xc + 36.5) < 5) or abs(xc) < 2.6 or (s > 0 and (-12.5 < xc < -2 or 92 < xc < 109)) or (s < 0 and (-92 < xc < -79 or 87 < xc < 100)) or rnd.random() < 0.3
                if s > 0 and (-92.5 < xc < -85.5 or -82.5 < xc < -69 or 70 < xc < 77.5): free = True          # hospital doors, ambulance drive, office doors
                if not free: kd = 'hatch' if s < 0 and abs(xc + 105) < 1 else ks[k % 6]; V.car(kd, pal[(k * 3) % 11], (xc + rnd.uniform(-0.15, 0.15), s * (4.62 if kd == 'pickup' else 4.78), 0), 180 if s > 0 else 0, seed=k, lights=False)
                k += 1; x += 5.6
    V.car('van', 0xf4f1ea, (-16.8, 4.75, 0), 180, seed=60, lights=False, label=("TONY'S", 0xb3201f))
    mv = [V.car('sedan', 0xffc21a, (-12.5, -1.9, 0), 0, seed=70, taxi=True), V.car('hatch', 0xe63946, (13.5, 1.9, 0), 180, seed=71), V.car('bus', 0xe4572e, (-41, -2.0, 0), 0, seed=72), V.car('suv', 0x2a9d8f, (43, 1.95, 0), 180, seed=73), V.car('pickup', 0x3a86c8, (28.75, -31.1, 0), 90, seed=74), V.car('sedan', 0x6a4c93, (-28.95, -41, 0), -90, seed=75), V.car('hatch', 0xffb703, (-12, -52, 0), 180, seed=76), V.car('sedan', 0xf28482, (-58.1, 44, 0), 90, seed=77), V.car('suv', 0xf4f1ea, (80, -1.9, 0), 0, seed=78)]
    for i, r in enumerate(mv): r['moving'] = 1; V.drive(r, 1.3 * i)


def interiors():
    from . import rooms
    for n in rooms.PLACES: rooms.raise_(n)


def fit_crowns():
    """Street trees grow flat against a facade instead of through it: squeeze the crown on that side."""
    bpy.context.view_layer.update()
    for o in [q for q in bpy.data.collections['trees'].objects if q.name.startswith('tree')]:
        x, y, _ = o.location; r = max(max(abs(c[0]), abs(c[1])) for c in o.bound_box) * o.scale[0]; dx = dy = 99.0
        for a, c, e, f in B.FOOT + [q for k, q in PL.SITES.items() if k != 'funland']:
            if a <= x <= c and e <= y <= f: continue
            if e - r < y < f + r and not a <= x <= c: dx = min(dx, max(a - x, x - c))
            if a - r < x < c + r and not e <= y <= f: dy = min(dy, max(e - y, y - f))
        if min(dx, dy) - 0.95 < r:                                     # the farther axis may keep its size when only one side is tight
            sx, sy = min(1, max(0.4, (dx - 0.95) / r)), min(1, max(0.4, (dy - 0.95) / r)); sx, sy = (sx, 1) if dx < dy else (1, sy); o.rotation_euler[2] = math.pi / 2 * round(o.rotation_euler[2] / (math.pi / 2)); q = round(o.rotation_euler[2] / (math.pi / 2)) % 2; o.scale[0] *= sy if q else sx; o.scale[1] *= sx if q else sy


def build(part=None):
    B.MATS.clear(); F.SRC.clear(); V.SRC.clear(); NA.SRC.clear(); B.FOOT.clear(); kit.COL.clear(); import time
    for f in (P.crowd, ground, shops, CV.build, interiors, houses, plaza, avenue, PL.build, ST.build, park, horizon, traffic, fit_crowns):     # people first: every part refreshes the scene, cheap only while it is empty
        if part and f.__name__ not in part: continue
        t = time.time(); f(); print(f'{f.__module__[5:]}.{f.__name__:10s} {time.time() - t:5.1f}s', flush=True)
