"""Blender asset library for hand work in the Blender UI (Asset Browser), built from the same code as the renders.

    QUAT=... python3 asset_library.py [OUT_DIR]      (default build/asset_library/)

One .blend per part (characters, each set, props), each built in its own Blender process (building every set in
one session crashed Blender): the Asset Browser shows every marked asset of every .blend in the library folder.

What goes in, every item marked as an asset with a preview:
  * characters: Bix and Brutus (blocky rig, faces, clothes), one collection each;
  * cast_fixed / cast_screen / cast_residents: the rest of the cast (cast.py), one collection each, tagged with
    the group; the description gives height, tic and walk. Voices: docs/vozes_elenco.md;
  * star_<key>: the ten parody stars, one file each (starasset.py): body, 12 faces, walk, gesture, seat pose, signature scene;
  * sets: every set in sets.py in its own collection, 80 m apart along X so they can all be opened side by side,
    each with its SNAP points: empties named SNAP_<set>_<spot> at the set's staging spots (center, left, right,
    seats, counters... whatever the set function returns), shown as arrows. Snap an actor's origin to one
    (Snap: Selection to Active) and it stands where the renders stage it;
  * objects: the library of objects.py (118 hand objects), one collection each, tagged by group;
  * props: the older hand props that do not need a character (gift, wallet, soda, plant, megaphone, pizza box).
To use it: Preferences > File Paths > Asset Libraries > add the folder; it shows in the Asset Browser.
The .blends are build products (not committed): run this after changing a set or a character.
"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = A[0] if A else os.path.join(ROOT, 'build', 'asset_library')
PART = A[1] if len(A) > 1 else None
SETS = ['apartment', 'gym', 'street', 'pizzeria', 'supermarket', 'studio', 'car']
if PART is None:   # driver: one process per part
    import subprocess
    os.makedirs(OUT, exist_ok=True)
    for part in ['characters', 'cast_fixed', 'cast_screen', 'cast_residents', 'props', 'objects'] + SETS:
        r = subprocess.run([sys.executable, os.path.abspath(__file__), OUT, part], capture_output=True, text=True)
        print(part, 'OK' if r.returncode == 0 else f'FAILED ({r.returncode})', [l for l in r.stdout.splitlines() if l.startswith(('set ', 'wrote', 'skipped'))])
    import cast
    for k in cast.STARS: r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'starasset.py'), k, os.path.join(OUT, f'star_{k}.blend')], capture_output=True, text=True); print('star', k, 'OK' if r.returncode == 0 else f'FAILED ({r.returncode})')
    sys.exit(0)
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars, blocky, sets, props
sc = bpy.context.scene


def grab(name, before, offset=(0, 0, 0), catalog=None):
    """Move every object created since `before` into a new collection `name`, shifted by `offset`; mark it an asset."""
    new = [o for o in bpy.data.objects if o.name not in before]
    col = bpy.data.collections.new(name); sc.collection.children.link(col)
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
        if o.parent is None: o.location = (o.location[0] + offset[0], o.location[1] + offset[1], o.location[2] + offset[2])
    col.asset_mark()
    if catalog: col.asset_data.description = catalog
    return col


def snap(set_name, spots):
    for k, v in spots.items():
        if not (isinstance(v, (tuple, list)) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v)): continue
        e = bpy.data.objects.new(f'SNAP_{set_name}_{k}', None); e.empty_display_type = 'SINGLE_ARROW'; e.empty_display_size = 0.6
        e.location = (v[0], v[1], 0.0); e.rotation_euler = (0, 0, 3.14159); sc.collection.objects.link(e); e['snap'] = 1


if PART == 'characters':
    for i, who in enumerate(('bix', 'brutus')):
        import cast
        before = set(o.name for o in bpy.data.objects); cast.build(who)
        grab(f'CHAR_{who}', before, (i * 2.4, 0, 0), catalog=f'{who.title()} (blocky rig: UE bone names, faces -Y)')
elif PART.startswith('cast_'):
    import cast, dog
    for i, k in enumerate({'cast_fixed': cast.FIXED, 'cast_screen': cast.SCREEN, 'cast_residents': cast.RESIDENTS}[PART]):
        before = set(o.name for o in bpy.data.objects); dog.build() if k == 'dog' else cast.build(k); L = cast.CAST.get(k, {})
        c = grab(f'CAST_{k}', before, (i % 8 * 2.6, i // 8 * 3.0, 0), catalog='stray dog' if k == 'dog' else f"{k}: {cast.height(k):.2f} m, tic {L.get('tic')}, walk {L.get('clip', 'Walk_Loop')}"); c.asset_data.tags.new(PART[5:])
elif PART == 'objects':
    import objects
    for i, (k, q) in enumerate(objects.OB.items()):
        before = set(o.name for o in bpy.data.objects); objects.make(k); c = grab(f'OB_{k}', before, (i % 14 * 1.2, i // 14 * 1.2, 0), catalog=f"{q['pt']} ({q['group']}), pega: {q['grip'] or 'duas maos'}"); c.asset_data.tags.new(q['group'])
elif PART == 'props':
    for k, (fn, kw) in enumerate([(props.gift, {}), (props.wallet, {'name': 'wallet'}), (props.soda, {'name': 'soda'}),
                                  (props.plant, {'name': 'plant'}), (props.megaphone, {'name': 'megaphone'})]):
        before = set(o.name for o in bpy.data.objects)
        try: fn(**kw)
        except Exception as e: print('skipped', fn.__name__, e); continue
        grab(f'PROP_{fn.__name__}', before, (k * 1.2, 0.0, 0.0), catalog=f'prop {fn.__name__}')
    before = set(o.name for o in bpy.data.objects); sets.pizza_box((0, 0, 0)); grab('PROP_pizza_box', before, (7.0, 0.0, 0.0))
else:
    before = set(o.name for o in bpy.data.objects); spots = getattr(sets, PART)() or {}
    snap(PART, spots); col = grab(f'SET_{PART}', before, catalog=f'set {PART}: SNAP_* empties mark the staging spots')
    print('set', PART, len(col.objects), 'objects, snaps', [k for k in spots if isinstance(spots[k], (tuple, list)) and len(spots[k]) == 2])
f = os.path.join(OUT, f'{PART}.blend'); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print('wrote', f)
