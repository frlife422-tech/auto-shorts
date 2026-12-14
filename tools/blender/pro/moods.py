"""Lighting moods applied on top of any set after it is built (scene "light": comedy | suspense | epic | night).

comedy   the set as designed: warm, bright, soft (default)
suspense cold and dark: practicals at ~15 %, sky/world down, a hard cold key from the side, almost no fill, and one
         warm "interrogation" spot straight down on the actors; high-contrast tone curve, exposure down
epic     chaos/drama: set dimmed, two strong saturated rims behind the actors (orange / teal), hard warm key,
         high-contrast tone curve
night    sky and daylight sources off, practicals kept, cool moonlight key, dark world
"""
import bpy, math
from mathutils import Vector

ACTOR = ('key', 'rim', 'fill')
SKYISH = ('sky', 'sun', 'moon', 'skyfill', 'fluo', 'sm_panel', 'cyc_')


def _world_strength(sc, mul):
    w = sc.world
    if not (w and w.use_nodes): return
    for n in w.node_tree.nodes:
        if n.type == 'BACKGROUND': n.inputs['Strength'].default_value *= mul


def _tint(c, t, k):
    return tuple(a * (1 - k) + b * k for a, b in zip(c, t))


def _spot(sc, name, loc, aim, energy, color, angle, blend=0.35, size=0.1):
    l = bpy.data.lights.new(name, 'SPOT'); l.energy = energy; l.color = color; l.spot_size = math.radians(angle)
    l.spot_blend = blend; l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def _area(sc, name, loc, aim, energy, color, size):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def _look(sc, name):
    try: sc.view_settings.look = name
    except TypeError: pass   # this build has no such look


def apply(sc, mood, sx, sy, fz, K=1.0, actors=()):
    """actors: (x, y) of each character, so rims and the interrogation lamp hit the people, not the floor."""
    mood = mood or 'comedy'
    if mood == 'comedy': return mood
    objs = {o.name: o for o in sc.objects if o.type == 'LIGHT'}
    actor = {n: objs[n] for n in ACTOR if n in objs}
    setl = [o for n, o in objs.items() if n not in ACTOR]
    c = Vector((sx, sy, fz))
    if mood == 'suspense':
        for o in setl:
            sky = o.name.startswith(SKYISH)
            o.data.energy *= 0.03 if sky else 0.08; o.data.color = _tint(o.data.color, (0.5, 0.62, 1.0), 0.55)
        _world_strength(sc, 0.1)
        k = actor.get('key')
        if k:
            k.data.energy *= 0.45; k.data.size = 0.3; k.data.color = (0.7, 0.82, 1.0)
            k.location = (sx + 2.6, sy - 0.6, fz + 2.0)
        if 'fill' in actor: actor['fill'].data.energy *= 0.05
        if 'rim' in actor: actor['rim'].data.energy *= 1.8; actor['rim'].data.color = (0.55, 0.7, 1.0)
        mx = sum(a[0] for a in actors) / len(actors) if actors else sx; my = sum(a[1] for a in actors) / len(actors) if actors else sy
        # under the ceiling (rooms are ~2.6-2.8 m), slightly in front so the faces get it
        _spot(sc, 'mood_interrogation', (mx, my - 0.5, fz + 2.3), (mx, my - 0.1, fz + 1.0), 700 * K, (1.0, 0.82, 0.55), 70, 0.4)
        _look(sc, 'AgX - High Contrast'); sc.view_settings.exposure = -0.6
    elif mood == 'epic':
        for o in setl: o.data.energy *= 0.22
        _world_strength(sc, 0.25)
        if 'key' in actor: actor['key'].data.energy *= 0.6; actor['key'].data.size = 0.4; actor['key'].data.color = (1.0, 0.78, 0.55)
        if 'fill' in actor: actor['fill'].data.energy *= 0.1
        if 'rim' in actor: actor['rim'].data.energy *= 0.3
        # two hard, saturated back lights in narrow cones aimed at the actors only (they would flood a small room)
        for i, (ax, ay) in enumerate(actors or [(sx, sy)]):
            for side, col, e in ((-1, (1.0, 0.45, 0.1), 1500), (1, (0.2, 0.65, 1.0), 1300)):   # orange left, teal right
                _spot(sc, f'mood_rim_{i}_{side}', (ax + side * 0.9, ay + 1.7, fz + 2.2), (ax, ay, fz + 1.25), e * K, col, 26, 0.2, 0.05)
        _look(sc, 'AgX - High Contrast'); sc.view_settings.exposure = -0.3
    elif mood == 'night':
        for o in setl:
            sky = o.name.startswith(SKYISH)
            o.data.energy *= 0.05 if sky else 0.45
            if sky: o.data.color = _tint(o.data.color, (0.45, 0.6, 1.0), 0.7)
        _world_strength(sc, 0.08)
        if 'key' in actor: actor['key'].data.energy *= 0.35; actor['key'].data.color = (0.6, 0.72, 1.0)
        if 'fill' in actor: actor['fill'].data.energy *= 0.25; actor['fill'].data.color = (0.5, 0.6, 1.0)
        if 'rim' in actor: actor['rim'].data.energy *= 1.4; actor['rim'].data.color = (0.55, 0.7, 1.0)
        sc.view_settings.exposure = -0.55
    else:
        raise ValueError(f'unknown light mood {mood!r}')
    print('mood', mood, 'set lights', len(setl))
    return mood
