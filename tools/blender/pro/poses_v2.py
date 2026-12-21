"""Pose library for the v2 pilots, on top of acting.py's IK (rig space: front = -Y, character's left = +X).

Each pose returns ({bone: direction}, twist) like acting.POSES; cycles take t in 0..1 (frame / period).
    act = acting.pose_action(arm, 'carry_two', poses_v2.P['carry_two'], frames=48, period=24)
"""
import math
from mathutils import Vector
import acting
from acting import reach, chest, body, V


def _both(arm, l, r, pl=None, pr=None, **k):
    d = reach(arm, 'l', l, pole=pl, **k); d.update(reach(arm, 'r', r, pole=pr, **k)); return d


def carry_arms(arm, t=0.0):       # cradle one person across both forearms at chest height
    c = chest(arm); b = body(arm); y = b['front'] - 0.32; z = c['sh_z'] - 0.2; x = c['sh_x'] * 0.62
    d = _both(arm, (x, y, z), (-x, y, z), (0.9, 0.2, -0.5), (-0.9, 0.2, -0.5))
    d['spine_03'] = V(0, 0.12, 1); d['Head'] = V(0, -0.15, 1)
    return d, {'hand_l': 70, 'hand_r': -70}


def carry_two(arm, t=0.0):        # one person clamped under each arm (hands at the hips, elbows out)
    c = chest(arm); x = c['sh_x'] + 0.3; z = c['sh_z'] - 0.5
    d = _both(arm, (x, -0.12, z), (-x, -0.12, z), (0.6, 0.6, 0.2), (-0.6, 0.6, 0.2))
    d['spine_03'] = V(0, 0.08, 1)
    return d, {}


def carry_back(arm, t=0.0):       # piggyback: hands behind at the hips holding the rider's legs
    c = chest(arm); b = body(arm); x = c['sh_x'] * 0.85; y = b['back'] + 0.12; z = c['sh_z'] - 0.62
    d = _both(arm, (x, y, z), (-x, y, z), (0.8, -0.3, 0.2), (-0.8, -0.3, 0.2))
    d['spine_01'] = V(0, -0.22, 1); d['spine_03'] = V(0, -0.2, 1); d['Head'] = V(0, -0.05, 1)
    return d, {}


def handshake(arm, t=0.0):        # right hand out in front at the waist; t > 0 pumps it (crushing shake)
    c = chest(arm); b = body(arm); pump = 0.06 * math.sin(t * math.tau * 2)
    d = reach(arm, 'r', (-c['sh_x'] * 0.35, b['front'] - 0.42, c['sh_z'] - 0.38 + pump), pole=(-0.7, 0.4, -0.6))
    return d, {'hand_r': -90}


def hood_lift(arm, t=0.0):        # right fist up and forward, holding someone by the hood
    c = chest(arm); b = body(arm)
    d = reach(arm, 'r', (-c['sh_x'] * 0.25, b['front'] - 0.38, c['sh_z'] + 0.38), pole=(-0.8, 0.3, -0.5))
    d['spine_03'] = V(0, 0.1, 1)
    return d, {'hand_r': -90}


def overhead(arm, t=0.0):         # both hands above the head (a chair stack / a person)
    c = chest(arm); x = c['sh_x'] * 0.6; z = c['head'].z + c['hs'] * 1.9
    d = _both(arm, (x, -0.04, z), (-x, -0.04, z), (1, 0.3, 0), (-1, 0.3, 0))
    d['Head'] = V(0, -0.1, 1)
    return d, {}


def one_hand_up(arm, t=0.0):      # right palm up above the head (lifts a couch one-handed), left fist on the hip
    c = chest(arm); b = body(arm)
    d = reach(arm, 'r', (-c['sh_x'] * 0.55, -0.02, c['head'].z + c['hs'] * 1.8), pole=(-1, 0.2, 0))
    d.update(reach(arm, 'l', (c['sh_x'] * 0.95, b['front'] * 0.1, c['sh_z'] - 0.48), pole=(1, 0.6, 0)))
    return d, {'hand_r': -90}


def block_door(arm, t=0.0):       # arms spread wide, slightly up: "nobody leaves"
    d = {}
    for s, g in (('l', 1), ('r', -1)):
        d['upperarm_' + s] = V(g, -0.05, 0.18); d['lowerarm_' + s] = V(g, -0.05, 0.3); d['hand_' + s] = V(g, -0.1, 0.4)
    d['spine_03'] = V(0, 0.06, 1)
    return d, {}


def point_two(arm, t=0.0, side=-1):   # both hands point to one side (side -1 = character's right)
    c = chest(arm); b = body(arm); z = c['sh_z'] - 0.05
    tx = side * (c['sh_x'] + 0.55)
    d = _both(arm, (tx + 0.12, b['front'] - 0.2, z), (tx - 0.05, b['front'] - 0.28, z - 0.06))
    d['Head'] = V(side * 0.35, -0.1, 1)
    return d, {}


def rip(arm, t=0.0):              # both fists in front of the chest pulling apart (t 0 together -> 1 apart)
    c = chest(arm); b = body(arm); y = b['front'] - 0.3; z = c['sh_z'] - 0.12
    x = 0.08 + (c['sh_x'] * 1.1) * min(1.0, max(0.0, t))
    return _both(arm, (x, y, z), (-x, y, z), (0.8, 0.4, -0.5), (-0.8, 0.4, -0.5)), {'hand_l': 90, 'hand_r': -90}


def thumbs_up(arm, t=0.0):
    c = chest(arm); b = body(arm)
    d = reach(arm, 'r', (-c['sh_x'] * 0.55, b['front'] - 0.3, c['sh_z'] + 0.02), pole=(-0.6, 0.5, -0.7))
    d['spine_03'] = V(0, 0.18, 1); d['Head'] = V(0, 0.1, 1)   # chest puffed out
    return d, {'hand_r': -170}


def x_arms(arm, t=0.0):           # forearms crossed in an X in front of the face ("no!")
    c = chest(arm); b = body(arm); y = b['front'] - 0.28; z = c['sh_z'] + 0.22
    return _both(arm, (-0.1, y, z), (0.1, y - 0.04, z), (0.9, 0.3, -0.4), (-0.9, 0.3, -0.4)), {}


def push_low(arm, t=0.0):         # both hands forward low (cart handle / tipping the cart)
    c = chest(arm); b = body(arm); y = b['front'] - 0.45; z = c['sh_z'] - 0.42
    d = _both(arm, (c['sh_x'] * 0.6, y, z), (-c['sh_x'] * 0.6, y, z), (0.7, 0.4, -0.6), (-0.7, 0.4, -0.6))
    d['spine_03'] = V(0, -0.2, 1)
    return d, {'hand_l': 90, 'hand_r': -90}


def dive(arm, t=0.0):             # superman: arms forward-up (the root pitches the body; legs trail)
    c = chest(arm); b = body(arm); y = b['front'] - 0.7; z = c['sh_z'] + 0.25
    d = _both(arm, (c['sh_x'] * 0.5, y, z), (-c['sh_x'] * 0.5, y, z), (1, 0, -0.2), (-1, 0, -0.2))
    d['thigh_l'] = V(0.05, 0.25, -1); d['thigh_r'] = V(-0.05, 0.35, -1); d['calf_l'] = V(0, 0.4, -1); d['calf_r'] = V(0, 0.55, -1)
    return d, {}


def squeeze(arm, t=0.0):         # both palms pressed together in front of the chest (crushing a sack)
    c = chest(arm); b = body(arm); y = b['front'] - 0.26; z = c['sh_z'] - 0.22
    d = _both(arm, (0.07, y, z), (-0.07, y, z), (1, 0.2, -0.3), (-1, 0.2, -0.3))
    d['spine_03'] = V(0, -0.12, 1)
    return d, {'hand_l': 90, 'hand_r': -90}


def hug_low(arm, t=0.0):          # arms wrapped around something low in front (Bix hugging the couch arm)
    c = chest(arm); b = body(arm); y = b['front'] - 0.25; z = c['sh_z'] - 0.35
    return _both(arm, (c['sh_x'] * 0.3, y, z), (-c['sh_x'] * 0.3, y, z), (1, 0.2, -0.3), (-1, 0.2, -0.3)), {}


def tap_down(arm, t=0.0):         # right hand slaps down in front (counter bell, pizza box lid); t pulses
    c = chest(arm); b = body(arm); up = 0.12 * max(0.0, math.cos(t * math.tau))
    return reach(arm, 'r', (-c['sh_x'] * 0.45, b['front'] - 0.4, c['sh_z'] - 0.5 + up), pole=(-0.6, 0.5, -0.6)), {}


def hold_up(arm, t=0.0):          # right hand holds something up at face height toward the camera (ticket, receipt)
    c = chest(arm); b = body(arm)
    return reach(arm, 'r', (-c['sh_x'] * 0.3, b['front'] - 0.36, c['sh_z'] + 0.25), pole=(-0.7, 0.4, -0.6)), {'hand_r': -90}


def fan(arm, t=0.0):              # both hands in front fanning out cash
    c = chest(arm); b = body(arm); y = b['front'] - 0.3; z = c['sh_z'] - 0.2
    return _both(arm, (0.14, y, z), (-0.14, y, z + 0.04)), {'hand_l': 40, 'hand_r': -60}


def mime_eat(arm, t=0.0):         # hand to the mouth and back (customer miming "pizza")
    c = chest(arm); b = body(arm); k = 0.5 - 0.5 * math.cos(t * math.tau)
    tgt = Vector((-c['sh_x'] * 0.35, b['front'] - 0.3, c['sh_z'] - 0.25)).lerp(Vector((-0.05, c['face'].y - 0.08, c['face'].z - 0.1)), k)
    return reach(arm, 'r', tgt, pole=(-0.8, 0.3, -0.6)), {'hand_r': -90}


def knit(arm, t=0.0):             # grandma knitting: hands close together in front, small alternating jabs
    c = chest(arm); b = body(arm); y = b['front'] - 0.22; z = c['sh_z'] - 0.36; j = 0.03 * math.sin(t * math.tau * 2)
    return _both(arm, (0.07, y + j, z + j), (-0.07, y - j, z - j)), {'hand_l': 60, 'hand_r': -60}


def flail(arm, t=0.0):            # carried person kicking and waving (cycle): arms and legs out of phase
    s = math.sin(t * math.tau); c2 = math.cos(t * math.tau * 1.3)
    d = {'upperarm_l': V(0.8, -0.2 + 0.4 * s, 0.3 + 0.5 * c2), 'lowerarm_l': V(0.6, -0.4, 0.8 + 0.3 * s),
         'upperarm_r': V(-0.8, -0.2 - 0.4 * s, 0.3 - 0.5 * c2), 'lowerarm_r': V(-0.6, -0.4, 0.8 - 0.3 * s),
         'thigh_l': V(0.1, -0.5 - 0.35 * s, -0.8), 'calf_l': V(0.05, 0.2 + 0.5 * s, -1),
         'thigh_r': V(-0.1, -0.5 + 0.35 * s, -0.8), 'calf_r': V(-0.05, 0.2 - 0.5 * s, -1)}
    return d, {}


def stretch(arm, t=0.0):          # happy stretch, both arms up and wide
    c = chest(arm); z = c['head'].z + c['hs'] * 1.5; x = c['sh_x'] + 0.25
    return _both(arm, (x, 0.02, z), (-x, 0.02, z), (1, 0.4, 0), (-1, 0.4, 0)), {}


def shield_mouth(arm, t=0.0):     # both hands over the mouth (Bix hiding the bitten-crust smile)
    c = chest(arm); f = c['face']
    return _both(arm, (0.06, f.y - 0.06, f.z - 0.08), (-0.06, f.y - 0.07, f.z - 0.1), (0.9, 0.2, -0.5), (-0.9, 0.2, -0.5)), {}


def lean_post(arm, t=0.0):        # right hand on a lamppost at shoulder height to the side, slumped
    c = chest(arm)
    d = reach(arm, 'r', (-c['sh_x'] - 0.45, -0.05, c['sh_z'] + 0.05), pole=(-0.5, 0.5, -0.8))
    d['spine_03'] = V(-0.2, -0.1, 1); d['Head'] = V(-0.15, -0.2, 1)
    return d, {}


P = {k: v for k, v in globals().items() if callable(v) and not k.startswith('_') and k not in
     ('reach', 'chest', 'body', 'V', 'Vector')}
for _k, _f in P.items(): _f._pose = 'v2_' + _k
CYCLES = {'flail': 18, 'mime_eat': 20, 'knit': 16, 'handshake': 12, 'tap_down': 10}   # period (frames) for cycling poses
