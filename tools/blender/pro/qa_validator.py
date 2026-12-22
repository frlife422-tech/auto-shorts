"""Gatekeeper QA for v2 episodes. Aborts (SystemExit) with explicit error codes when any rule fails.

    python3 qa_validator.py P001 [pt]        # JSON-level checks (no Blender)
    director.py calls run_scene(...)         # scene-level checks on the built segment, before any render

QA_01_HOOK              real movement in the first 48 frames
QA_02_MATERIALIZATION   every entity a line mentions ('show') is on camera during that line
QA_03_PROP_CONSTRAINTS  Child Of / mesh swap with spawn < action <= despawn
QA_04_TIMING_SYNC       anticipation 4-6 frames before the trigger word, hit-stop 2-3 frames
QA_05_BEZIER_AND_SHAKE  no LINEAR keys anywhere; Camera_Shake_Empty noise active
QA_06_ANTI_REPEAT       no Mixamo action repeated by a character within 4 beats
QA_07_NO_FALLBACK       <= 1 phone screen per episode; every referenced asset exists (FileNotFoundError otherwise)
QA_08_CAMERA_LOS_AND_FLOOR  ray from the camera reaches the focused face; feet never below the floor
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beatline

ROOT = beatline.ROOT
CODES = ['QA_01_HOOK', 'QA_02_MATERIALIZATION', 'QA_03_PROP_CONSTRAINTS', 'QA_04_TIMING_SYNC', 'QA_05_BEZIER_AND_SHAKE',
         'QA_06_ANTI_REPEAT', 'QA_07_NO_FALLBACK', 'QA_08_CAMERA_LOS_AND_FLOOR']


class Report:
    def __init__(self, title):
        self.title = title; self.res = {c: [] for c in CODES}; self.info = {c: [] for c in CODES}

    def fail(self, code, msg): self.res[code].append(msg)
    def ok(self, code, msg): self.info[code].append(msg)

    def finish(self, path=None, abort=True):
        lines = [f'==== {self.title}']
        bad = 0
        for c in CODES:
            if not self.res[c] and not self.info[c]: lines.append(f'[ -- ] {c}: not applicable here'); continue
            st = 'FAIL' if self.res[c] else 'PASS'; bad += bool(self.res[c])
            lines.append(f'[{st}] {c}: ' + ('; '.join(self.info[c][:6]) if not self.res[c] else ''))
            for m in self.res[c][:40]: lines.append(f'        ERROR {c}: {m}')
        lines.append(f'==== result: {"APPROVED" if not bad else f"REJECTED ({bad} rule(s) failed)"}')
        txt = '\n'.join(lines); print(txt)
        if path:
            with open(path, 'a') as fh: fh.write(txt + '\n')
        if bad and abort:
            first = next(c for c in CODES if self.res[c])
            raise SystemExit(f'{first}: {self.res[first][0]}')
        return not bad


# ---------------------------------------------------------------- JSON level
def run_static(ep, path=None, abort=True):
    r = Report(f'{ep["id"]} ({ep["lang"]}) static checks')
    B = ep['beats']; R = beatline.resolve_in
    # QA_01: something moves (a move or an act) in the first 48 frames
    early = [f"{e['who']} {e.get('act', 'move')}@{R(b, e['t'])}" for b in B for e in b.get('moves', []) + b.get('acts', []) if R(b, e['t']) <= 48]
    (r.ok if early else r.fail)('QA_01_HOOK', 'movement in frames 1-48: ' + ', '.join(early[:3]) if early else 'no move/act starts in the first 48 frames')
    # QA_02: every 'show' entity of a line exists in that beat (cast / extras / props)
    n = 0
    for b in B:
        have = {e['who'] for e in b.get('cast', [])} | {e['id'] for e in b.get('props', [])} | {p for x in B for p in [e['id'] for e in x.get('props', [])]}
        have |= {e['who'] for x in B for e in x.get('cast', [])}
        for li, ln in enumerate(b['lines']):
            for s in ln.get('show', []):
                n += 1
                if s not in have: r.fail('QA_02_MATERIALIZATION', f'beat {b["id"]} line {li} mentions "{s}" but nothing builds it')
    # every named position exists on the beat's set (a typo would only blow up minutes into the scene build)
    marks = ep.get('marks', {}); names = {e['who'] for b in B for e in b.get('cast', [])}; npos = 0
    for b in B:
        sets_ = [b['set']] if isinstance(b.get('set'), str) else [q[0] for q in b.get('sets') or b.get('set') or []]
        known = names | {m for q in sets_ for m in marks.get(q, {})}
        for kind in ('cast', 'moves', 'turns', 'shots'):
            for e in b.get(kind, []) or []:
                to = e.get('to'); vals = [e.get('at'), e.get('from'), e.get('pos'), e.get('face')] + (to if isinstance(to, list) and to and not isinstance(to[0], (int, float)) else [to])
                for v in vals:
                    if not isinstance(v, str): continue
                    npos += 1; base, _, off = v.partition('+')
                    try: good = base in known and all(abs(float(q)) < 99 for q in off.split(',') if off)
                    except ValueError: good = False
                    if not good: r.fail('QA_02_MATERIALIZATION', f'beat {b["id"]} {kind}: unknown position "{v}"')
    r.ok('QA_02_MATERIALIZATION', f'{n} mentioned entities all built, {npos} named positions exist')
    # QA_03: prop lifecycle
    k = 0
    for b in B:
        for p in b.get('props', []):
            sp = R(b, p.get('spawn', 'B')); de = R(b, p['despawn']) if p.get('despawn') else 10 ** 9
            uses = [R(b, h['t']) for h in p.get('hold', [])] + ([R(b, p['worn']['t'])] if p.get('worn') else [])
            if p.get('swap'): uses.append(R(b, p['swap']['t']))
            if p.get('action'): uses.append(R(b, p['action']))
            for u in uses:
                k += 1
                if not (sp < u <= de): r.fail('QA_03_PROP_CONSTRAINTS', f'prop {p["id"]}: action at {u} outside (spawn {sp}, despawn {de}]')
            if p.get('swap') and p['kind'] not in ('flour_sack', 'apron'): r.fail('QA_03_PROP_CONSTRAINTS', f'prop {p["id"]}: swap on a kind with no pieces')
    r.ok('QA_03_PROP_CONSTRAINTS', f'{k} prop actions inside their lifecycles')
    # QA_04: anticipation 4-6 frames before the impact; impact on the trigger word; hit-stop 2-3
    m = 0
    for b in B:
        for e in b.get('acts', []):
            if not e.get('impact'): continue
            m += 1; fi = R(b, e['impact'])
            if not e.get('antic'): r.fail('QA_04_TIMING_SYNC', f'beat {b["id"]} {e["who"]} {e["act"]}: impact without anticipation'); continue
            d = fi - R(b, e['antic'])
            if not 4 <= d <= 6: r.fail('QA_04_TIMING_SYNC', f'beat {b["id"]} {e["who"]} {e["act"]}: anticipation {d} frames before impact (want 4-6)')
            if e.get('line') is not None:
                tf = b['lines'][e['line']]['trig']
                if abs(fi - tf) > 1: r.fail('QA_04_TIMING_SYNC', f'beat {b["id"]} {e["act"]}: impact {fi} not on trigger word @{tf}')
            hs = e.get('hitstop', 0)
            if e.get('line') is not None and not 2 <= hs <= 3: r.fail('QA_04_TIMING_SYNC', f'beat {b["id"]} {e["act"]}: hit-stop {hs} (want 2-3)')
    r.ok('QA_04_TIMING_SYNC', f'{m} impacts: anticipation 4-6 f, impact on the trigger word, hit-stop 2-3 f')
    # QA_06: Mixamo repeats per character within 4 beats
    seen = {}
    for bi, b in enumerate(B):
        for e in b.get('acts', []):
            if not e['act'].startswith('mx:'): continue
            key = (e['who'], e['act'])
            if key in seen and bi - seen[key] < 4: r.fail('QA_06_ANTI_REPEAT', f'{e["who"]} repeats {e["act"]} in beats {B[seen[key]]["id"]} and {b["id"]}')
            seen[key] = bi
    r.ok('QA_06_ANTI_REPEAT', f'{len(seen)} Mixamo uses, none repeated within 4 beats')
    # QA_07: phone screens and assets
    phones = [p['id'] for b in B for p in b.get('props', []) if p['kind'] == 'phone']
    if len(phones) > 1: r.fail('QA_07_NO_FALLBACK', f'{len(phones)} phone screens ({phones}); max 1')
    files = [os.path.join(ROOT, 'assets', 'music', ep['music'])] if ep.get('music') else []
    for b in B:
        for p in b.get('props', []):
            if p.get('args', {}).get('clip'): files.append(os.path.join(ROOT, p['args']['clip']))
        for s in b.get('sfx', []) + [dict(name=e['sfx']) for e in b.get('acts', []) if e.get('sfx')]:
            files.append(os.path.join(ROOT, 'assets', 'sfx', s['name'] + '.mp3'))
        for ln in b['lines']: files.append(ln['wav'])
    miss = [f for f in files if not os.path.exists(f)]
    for f in miss: r.fail('QA_07_NO_FALLBACK', f'missing asset {os.path.relpath(f, ROOT)}')
    r.ok('QA_07_NO_FALLBACK', f'{len(phones)} phone screen(s); {len(files)} asset files present')
    return r.finish(path, abort)


# ---------------------------------------------------------------- scene level
def run_scene(ep, ctx, path, abort=True):
    import bpy, math, itertools, camrig
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view as w2c
    import chars
    sc = bpy.context.scene; FA, FB = ctx['fa'], ctx['fb']; ARM = ctx['arm']; rig = ctx['rig']
    r = Report(f'{ep["id"]} ({ep["lang"]}) scene checks, segment {ctx["set"]} frames {FA}-{FB - 1}')
    cam = rig.cam

    def head(w, f):
        sc.frame_set(f); a = ARM[w]; pb = a.pose.bones['Head']; return a.matrix_world @ pb.tail

    def on_cam(p):
        v = w2c(sc, cam, p); return 0.02 < v.x < 0.98 and 0.02 < v.y < 0.98 and v.z > 0.1

    # QA_01 (first segment only): a character really travels / gestures in frames 1-48
    if FA <= 1:
        best = ('', 0.0)
        for w, a in ARM.items():
            pts = []
            for f in range(1, 49, 4):
                sc.frame_set(f); pts.append([a.matrix_world @ a.pose.bones[b].head for b in ('pelvis', 'hand_l', 'hand_r')])
            d = max((p[i] - pts[0][i]).length for p in pts for i in range(3))
            if d > best[1]: best = (w, d)
        (r.ok if best[1] > 0.35 else r.fail)('QA_01_HOOK', f'max displacement in frames 1-48: {best[0]} {best[1]:.2f} m' + ('' if best[1] > 0.35 else ' (< 0.35 m: no real action on the hook)'))
    # QA_03: a held prop stays where it was gripped: its distance to the holding bone is constant while the Child Of is on
    nh = 0
    for ob in list(sc.objects):
        for c in [c for c in ob.constraints if c.type == 'CHILD_OF' and c.name.startswith('hold_') and c.subtarget]:
            ds = []
            for f in range(FA, FB, 3):
                sc.frame_set(f)
                if c.influence > 0.5 and not ob.hide_render:
                    ds.append((f, (ob.matrix_world.translation - c.target.matrix_world @ c.target.pose.bones[c.subtarget].head).length))
            if not ds: continue
            nh += 1; far = [f for f, d in ds if abs(d - ds[0][1]) > 0.12]
            if far: r.fail('QA_03_PROP_CONSTRAINTS', f'held prop "{ob.name}" drifts off {c.name} from frame {far[0]} (up to {max(abs(d - ds[0][1]) for _, d in ds):.2f} m)')
    r.ok('QA_03_PROP_CONSTRAINTS', f'{nh} holds checked frame by frame against the holding bone')
    # QA_02: 'show' entities on camera during their line (>= 8 frames)
    n = 0
    for b in ctx['beats']:
        for li, ln in enumerate(b['lines']):
            if not FA <= ln['start'] < FB: continue
            for s in ln.get('show', []):
                n += 1; hits = 0
                for f in range(ln['start'], min(ln['end'] + 12, FB), 2):
                    sc.frame_set(f)
                    if s in ARM: p = head(s, f); hid = False
                    elif s in ctx['props']:
                        ob = ctx['props'][s][0]; p = camrig.prop_center(ob); hid = ob.hide_render or ob.scale.length < 1e-3
                        if hid:   # after a mesh swap the entity is its pieces
                            vis = [q for q in ctx['props'][s][1] if not q.hide_render and q.scale.length > 1e-3]
                            if vis: p = camrig.prop_center(vis[0]); hid = False
                    else: r.fail('QA_02_MATERIALIZATION', f'beat {b["id"]} line {li}: "{s}" not in this segment'); break
                    if not hid and on_cam(p): hits += 1
                if hits * 2 < 8 and (s in ARM or s in ctx['props']): r.fail('QA_02_MATERIALIZATION', f'beat {b["id"]} line {li}: "{s}" on camera {hits * 2} frames (< 8)')
    r.ok('QA_02_MATERIALIZATION', f'{n} mentioned entities on camera during their lines')
    # QA_03: Child Of influence keys and mesh swaps
    k = 0
    for pid, (root, pieces, fsp, fde) in ctx['props'].items():
        for c in root.constraints:
            if c.type != 'CHILD_OF': continue
            k += 1
            fcs = [fc for fc in chars.fcurves(root.animation_data.action) if c.name in fc.data_path and fc.data_path.endswith('influence')]
            if not fcs: r.fail('QA_03_PROP_CONSTRAINTS', f'{pid}: {c.name} has no keyed influence'); continue
            on = [kp.co.x for kp in fcs[0].keyframe_points if kp.co.y > 0.5]
            if on and not (fsp < min(on) and max(on) <= fde): r.fail('QA_03_PROP_CONSTRAINTS', f'{pid}: held {min(on):.0f}-{max(on):.0f} outside its life {fsp}-{fde}')
        if pieces:
            sw = [kp.co.x for fc in chars.fcurves(root.animation_data.action) if fc.data_path == 'scale' for kp in fc.keyframe_points if kp.co.y < 1e-3]
            if not sw: r.fail('QA_03_PROP_CONSTRAINTS', f'{pid}: mesh swap missing (intact never scaled to 0)'); continue
            f = int(min(sw)); sc.frame_set(f); k += 1
            if not root.hide_render: r.fail('QA_03_PROP_CONSTRAINTS', f'{pid}: intact mesh still renders at the swap frame {f}')
            if any(p.hide_render for p in pieces): r.fail('QA_03_PROP_CONSTRAINTS', f'{pid}: pieces not visible at the swap frame {f}')
            sc.frame_set(f - 1)
            if root.hide_render: r.fail('QA_03_PROP_CONSTRAINTS', f'{pid}: intact mesh hidden before the impact ({f - 1})')
    for b, e in ctx['carry']:   # the carried body must really ride the carrier's bone (pelvis within 0.8 m of it)
        if not e.get('_ok'): continue
        k += 1; far = []
        for f in range(max(e['_f0'], FA), min(e['_f1'], FB), 4):
            sc.frame_set(f); a, c_ = ARM[e['who']], ARM[e['by']]
            d = ((a.matrix_world @ a.pose.bones['pelvis'].head) - (c_.matrix_world @ c_.pose.bones[e['_bone']].head)).length
            if d > 0.8: far.append((f, d))
        if far: r.fail('QA_03_PROP_CONSTRAINTS', f'carry {e["who"]} by {e["by"]}.{e["_bone"]}: body {far[0][1]:.1f} m off the carrier at frames {far[0][0]}-{far[-1][0]}')
    r.ok('QA_03_PROP_CONSTRAINTS', f'{k} Child Of / swap / carry checks')
    # QA_04: impacts in this segment
    for im in ctx['impacts']:
        if not FA <= im['impact'] < FB: continue
        if im['antic'] is None or not 4 <= im['impact'] - im['antic'] <= 6:
            r.fail('QA_04_TIMING_SYNC', f'{im["who"]} {im["act"]}: anticipation {None if im["antic"] is None else im["impact"] - im["antic"]} f before impact')
        if im['line'] is not None and not 2 <= im['hitstop'] <= 3: r.fail('QA_04_TIMING_SYNC', f'{im["act"]}: hit-stop {im["hitstop"]}')
        sq = {round(kp.co.x): kp.co.y for fc in chars.fcurves(ARM[im['who']].animation_data.action) if fc.data_path == 'scale' and fc.array_index == 2 for kp in fc.keyframe_points} \
            if ARM[im['who']].animation_data and ARM[im['who']].animation_data.action else {}
        if abs(sq.get(im['impact'], 0) - 1.08) > 1e-3: r.fail('QA_04_TIMING_SYNC', f'{im["who"]} {im["act"]}: no 1.08 stretch key on the impact frame')
    r.ok('QA_04_TIMING_SYNC', f'{sum(FA <= i["impact"] < FB for i in ctx["impacts"])} impacts keyed (0.92 -> 1.08 -> 1.0)')
    # QA_05: the lens belongs to the shot (it changes on the cut, never slides toward the next one)
    sh_ = ctx['rig'].shots
    for i_, x_ in enumerate(sh_):
        n_ = sh_[i_ + 1]['f'] if i_ + 1 < len(sh_) else ctx['fb']
        for f_ in {(x_['f'] + n_) // 2, n_ - 1}:
            sc.frame_set(f_)
            if abs(sc.camera.data.lens - x_['lens']) > 0.5: r.fail('QA_05_BEZIER_AND_SHAKE', f'shot @{x_["f"]}: lens {sc.camera.data.lens:.0f} mm at frame {f_}, planned {x_["lens"]:.0f}'); break
    # QA_05: every walk really travels (feet stepping on the spot = a move cancelled by mistake)
    nwalk = 0
    for w, f0, end, L, f1 in ctx.get('walks', []):
        a0, a1 = max(f0, FA), min(end, FB - 1)
        if a1 - a0 < 14 or L < 0.3 or f1 <= f0: continue
        fcs = {fc.array_index: fc for fc in chars.fcurves(ctx['root'][w].animation_data.action) if fc.data_path == 'location'}
        at = lambda f: Vector([fcs[i].evaluate(f) if i in fcs else 0.0 for i in (0, 1)])
        went = sum((at(min(f + 4, a1)) - at(f)).length for f in range(a0, a1, 4)); want = L * (a1 - a0) / (f1 - f0); nwalk += 1
        if want > 0.4 and went < 0.5 * want: r.fail('QA_05_BEZIER_AND_SHAKE', f'{w} walks on the spot frames {a0}-{a1}: {went:.2f} m of {want:.2f} m')
    # QA_05: no LINEAR; shake noise
    lin = []
    for a in bpy.data.actions:
        for fc in chars.fcurves(a):
            if any(kp.interpolation == 'LINEAR' for kp in fc.keyframe_points): lin.append(f'{a.name}:{fc.data_path}')
    for x in lin[:10]: r.fail('QA_05_BEZIER_AND_SHAKE', f'LINEAR keys in {x}')
    sh = bpy.data.objects.get('Camera_Shake_Empty')
    noise = [m for fc in chars.fcurves(sh.animation_data.action) for m in fc.modifiers if m.type == 'NOISE' and not m.mute and m.strength > 0] if sh and sh.animation_data else []
    if len(noise) < 2: r.fail('QA_05_BEZIER_AND_SHAKE', 'Camera_Shake_Empty has no active NOISE modifiers')
    roots = [o for o in bpy.data.objects if o.name.endswith('_Root')]
    r.ok('QA_05_BEZIER_AND_SHAKE', f'{sum(len(chars.fcurves(a)) for a in bpy.data.actions)} F-curves, 0 LINEAR; {len(noise)} noise channels; {nwalk} walks really travel; {len(roots)} Root_Empty')
    # QA_08: whoever speaks is seen speaking. In shots that aim at the speaker the face must be readable (3D angle, in frame, not
    # covered) in >= 65 % of the frames; cutaways to what the line is about may take the rest, never more than 70 % of the line.
    import fastray
    fastray.world(sc, rebuild=True); cuts = sorted(rig.shots, key=lambda q: q['f']); wh = set(f for a, b in rig.whips for f in range(a, b + 1)); nl = 0
    for b in ctx['beats']:
        for ln in b['lines']:
            if not FA <= ln['start'] < FB or ln['who'] not in ARM: continue
            on, why, tot = [], {}, 0
            for f in range(ln['start'], min(ln['end'] + 1, FB), 3):
                if f in wh: continue
                tot += 1; act = [q for q in cuts if q['f'] <= f]
                if not act: continue
                sc.frame_set(f); ok_, w_ = camrig.face_seen(sc, cam, ARM[ln['who']])
                if ln['who'] in act[-1]['aim'] or ok_:
                    on.append(ok_)
                    if not ok_: why[w_] = why.get(w_, 0) + 1
            nl += 1; good = sum(on)
            if on and good < 0.65 * len(on): r.fail('QA_08_CAMERA_LOS_AND_FLOOR', f'beat {b["id"]}: {ln["who"]} speaks {ln["start"]}-{ln["end"]} with the face readable in {good}/{len(on)} of its own shots ({why})')
            elif tot and good < 0.3 * tot: r.fail('QA_08_CAMERA_LOS_AND_FLOOR', f'beat {b["id"]}: {ln["who"]} speaks {ln["start"]}-{ln["end"]} almost off screen ({good}/{tot})')
    r.ok('QA_08_CAMERA_LOS_AND_FLOOR', f'{nl} lines: the speaker is seen speaking')
    # QA_08: line of sight to the focused face (whip frames excluded) and feet above the floor
    import camrig, fastray
    fastray.world(sc, rebuild=True)
    whip = set(f for a, b in rig.whips for f in range(a, b + 1))
    blocked, half = [], []
    for f in range(FA, FB, 3):
        if f in whip: continue
        sc.frame_set(f)
        act = [c for c in rig.focus.constraints if c.influence > 0.5]
        if not act: continue
        c = act[-1]; tgt = c.target
        if tgt.name.startswith('mark:'): continue   # an aim point on the set (e.g. a fixed CCTV view), not a face
        if tgt.type == 'ARMATURE':
            p = tgt.matrix_world @ tgt.pose.bones['Head'].tail
            pf = p + (tgt.matrix_world.to_3x3() @ Vector((0, -0.25, 0)))
            ig = {o.name for o in tgt.children_recursive} | {tgt.name}
        else:
            pf = camrig.prop_center(tgt); ig = {tgt.name} | {o.name for o in tgt.children_recursive}
        okk, ob = camrig.los(sc, cam.matrix_world.translation, pf, ig)
        if not okk: blocked.append((f, c.name, ob))
        elif tgt.type == 'ARMATURE' and not camrig.eyes_clear(sc, cam.matrix_world.translation, pf, ig): half.append((f, c.name))
        if tgt.type == 'ARMATURE':   # the focused face must not be seen from behind (nape shots)
            fw = camrig.face_dir(tgt); v = cam.matrix_world.translation - p; v.z = 0
            if fw is not None and v.length > 1e-3 and v.normalized().dot(fw) < -0.1: blocked.append((f, c.name, 'the camera behind the head'))
            up = p + Vector((0, 0, 0.2)); q1, q2 = w2c(sc, cam, p), w2c(sc, cam, up)
            rt_ = cam.matrix_world.to_3x3() @ Vector((0.15, 0, 0)); sd = (w2c(sc, cam, p - rt_), w2c(sc, cam, p + rt_))   # most of the head's width too
            if not all(0.0 < q.x < 1.0 and 0.02 < q.y < 0.99 and q.z > 0 for q in (q1, q2) + sd): blocked.append((f, c.name, 'the edge of the frame'))
        else:
            q1 = w2c(sc, cam, pf)
            if not (0.02 < q1.x < 0.98 and 0.02 < q1.y < 0.98 and q1.z > 0): blocked.append((f, c.name, 'the edge of the frame'))
    runs = []
    for f, w, ob in blocked:
        if runs and f - runs[-1][1] <= 3 and runs[-1][2] == w: runs[-1][1] = f
        else: runs.append([f, f, w, ob])
    for a, b, w, ob in runs:
        if b - a >= 6: r.fail('QA_08_CAMERA_LOS_AND_FLOOR', f'face of {w} hidden by {ob} frames {a}-{b}')
    runs = []
    for f, w in half:
        if runs and f - runs[-1][1] <= 3 and runs[-1][2] == w: runs[-1][1] = f
        else: runs.append([f, f, w])
    for a, b, w in runs:
        if b - a >= 12: r.fail('QA_08_CAMERA_LOS_AND_FLOOR', f'half of the face of {w} hidden frames {a}-{b}')
    low = []
    for w, a in ARM.items():
        carried = [c for c in a.pose.bones['pelvis'].constraints if c.type == 'CHILD_OF']
        for f in range(FA, FB, 4):
            sc.frame_set(f)
            if a.matrix_world.translation.z < -10: continue
            if any(c.influence > 0.01 for c in carried): continue
            z = min((a.matrix_world @ a.pose.bones[f'foot_{s}'].head).z for s in ('l', 'r'))
            if z < -0.03: low.append((w, f, z))
    # QA_08: bodies never pass through each other (torso boxes seen from above, 6 cm of contact allowed; a carried body is contact by design)
    def box(o):
        m = o.matrix_world; q = [m @ Vector(c) for c in o.bound_box]; ex = [(m.to_3x3() @ a).to_2d() for a in (Vector((1, 0, 0)), Vector((0, 1, 0)))]
        return [v.to_2d() for v in q], [a.normalized() for a in ex if a.length > 1e-4], min(v.z for v in q), max(v.z for v in q)
    torso = {w: bpy.data.objects.get(f'{w}_torso') for w in ARM}; torso = {w: o for w, o in torso.items() if o is not None}
    linked = lambda x, y, f: any({x, y} == {e['who'], e['by']} and e['_f0'] - 6 <= f <= e['_f1'] + 14 for _, e in ctx['carry'] if e.get('_ok'))
    hits, pairs = {}, list(itertools.combinations(sorted(torso), 2))
    for f in range(FA, FB, 3) if pairs else ():
        sc.frame_set(f); bx = {w: box(o) for w, o in torso.items() if ARM[w].matrix_world.translation.z > -10}
        for x, y in pairs:
            if x not in bx or y not in bx or linked(x, y, f): continue
            (qa, ea, za, zb), (qb, eb, zc, zd) = bx[x], bx[y]
            if (qa[0] - qb[0]).length > 2.5 or min(zb, zd) - max(za, zc) < 0.1: continue
            dep = 9.0
            for ax in ea + eb:
                pa, pb_ = [v.dot(ax) for v in qa], [v.dot(ax) for v in qb]; dep = min(dep, min(max(pa), max(pb_)) - max(min(pa), min(pb_)))
            seen = [w2c(sc, cam, sum((v.to_3d() for v in q_), Vector()) / 8 + Vector((0, 0, z_))) for q_, z_ in ((qa, (za + zb) / 2), (qb, (zc + zd) / 2))]
            if not any(-0.05 < q_.x < 1.05 and -0.05 < q_.y < 1.05 and q_.z > 0 for q_ in seen): continue   # off camera
            if dep > 0.06: hits.setdefault((x, y), []).append((f, dep))
    for (x, y), v in hits.items():
        run = [v[0]]
        for q in v[1:] + [(10 ** 9, 0)]:
            if q[0] - run[-1][0] > 3:
                if len(run) >= 2: r.fail('QA_08_CAMERA_LOS_AND_FLOOR', f'{x} and {y} pass through each other frames {run[0][0]}-{run[-1][0]} (up to {max(d for _, d in run):.2f} m)')
                run = []
            run.append(q)
    for w, f, z in low[:8]: r.fail('QA_08_CAMERA_LOS_AND_FLOOR', f'{w} foot at z={z:.3f} (below the floor) on frame {f}')
    r.ok('QA_08_CAMERA_LOS_AND_FLOOR', f'{len(range(FA, FB, 3))} frames ray-cast, {len(blocked)} short occlusions tolerated (< 6 f); feet >= floor; {len(pairs)} body pairs apart')
    return r.finish(path, abort)


if __name__ == '__main__':
    e = beatline.load(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'pt')
    run_static(e)
