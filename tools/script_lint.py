#!/usr/bin/env python3
"""Script linter: fails an episode that repeats the series' formula (knowledge/writers_room.md, section 5).

Usage: python3 tools/script_lint.py episodes/0016.json [--strict]
Checks the episode against itself and against the episodes before it (by id). Exit 1 on any FAIL.
"""
import json, glob, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BANNED_EN = [r"that'?s not how .* works", r"\bbig news\b", r"every single (time|year)", r"\bbasically\b", r"\bliterally\b",
             r"\bnew deal\b", r"thanks,? coach"]
BANNED_PT = [r"não é assim que .* funciona", r"\bnotícia bomba\b", r"\bliteralmente\b", r"\bbasicamente\b", r"valeu,? (treinador|coach)",
             r"\bteu\b", r"\btua\b", r"\btu\b"]
MECHS = {'redefine', 'literal', 'tiny-number', 'status-flip', 'physical', 'rule-of-three', 'callback', 'understatement',
         'brutus-lens', 'reveal', 'misdirect', 'visual'}
# the owner's 5 mandatory formats (2026-12-14), rotated between episodes
FORMATS = {'work-chaos', 'bet', 'role-flip', 'mystery', 'transit'}
# frame 1 must already be moving: a physical act or an extreme face (no static characters, no static wide shot)
OPEN_ACTS = {'fright', 'jump', 'slam', 'shocked', 'double', 'spill', 'throw', 'trip', 'stumble', 'cheer', 'angry', 'punch',
             'hit', 'flop', 'scared', 'squat', 'faceplant', 'rain', 'victory'}
OPEN_EMOS = {'shock_x', 'rage', 'panic'}
GYMWORDS = re.compile(r"\b(gym|workout|reps?|leg day|squats?|push-?ups?|protein|gains|bench|dumbbell|planks?)\b", re.I)
CRUTCH = re.compile(r"^(okay|ok|fine|so|well|wait)\b", re.I)


def tag(ep, k):
    return next((t.split(':', 1)[1] for t in ep.get('tags', []) if t.startswith(k + ':')), None)


def words(s):
    return re.findall(r"[\w'’-]+", s)


def lint(path, strict=False):
    ep = json.load(open(path)); eid = ep['id']; L = ep['lines']; out = []
    prev = sorted((json.load(open(p)) for p in glob.glob(os.path.join(ROOT, 'episodes', '*.json')) + glob.glob(os.path.join(ROOT, 'episodes', 'pilots', '*.json'))
                   if os.path.basename(p)[:-5] < eid), key=lambda e: e['id'])
    def fail(m): out.append(('FAIL', m))
    def warn(m): out.append(('WARN', m))

    # --- variety against the series
    fmt = tag(ep, 'format')
    if not fmt: fail('no format:<id> tag (see writers_room.md section 3)')
    elif fmt not in FORMATS: fail(f'format "{fmt}" is not one of the 5 mandatory formats {sorted(FORMATS)}')
    elif fmt in [tag(e, 'format') for e in prev[-2:]]: fail(f'format "{fmt}" was used in one of the last 2 episodes')
    # --- assets the render will look for
    mu = ep.get('music')
    if mu and not os.path.exists(os.path.join(ROOT, 'assets', 'music', mu)): fail(f'music "{mu}" is not in assets/music')
    for l in L:
        sfx = l.get('drop_sfx')
        if sfx and not os.path.exists(os.path.join(ROOT, 'assets', 'sfx', sfx + '.mp3')) and not glob.glob(os.path.join(ROOT, 'assets', 'sfx', sfx + '.*')):
            fail(f'drop_sfx "{sfx}" is not in assets/sfx')
    for lg in ('en', 'pt'):   # the cover title: big text over the thumb close-up, readable at a glance
        cv = (ep.get('cover') or {}).get(lg)
        if not cv: fail(f'no "cover" title ({lg}): 2-5 words over the cover close-up')
        elif len(cv.split()) > 5: fail(f'cover title ({lg}) has {len(cv.split())} words (max 5)')
    # --- retention rules
    l0 = L[0]; mv0 = (l0.get('move') or {}).get('style') == 'run'
    if l0.get('act') not in OPEN_ACTS and l0.get('emo') not in OPEN_EMOS and not mv0:
        fail(f'line 0 starts static (act {l0.get("act")}, emo {l0.get("emo")}): frame 1 must be mid-action or an extreme face')
    if len(ep.get('scenes', [])) < 2: fail('single scene: use micro-scenes (a cut in time/place, a flashback, a cold open)')
    if not any(l.get('drop') for l in L): fail('no "drop" (music cut to silence before a punchline, then the SFX hit)')
    nt = sum(bool(l.get('thumb')) for l in L)
    if nt != 1: fail(f'{nt} lines marked "thumb" (exactly 1: the peak emotion, shot in an extreme close-up for the cover)')
    gw = sum(len(GYMWORDS.findall(l['en'])) for l in L)
    if gw > 6: warn(f'{gw} gym words: the gym is one universe among many, not the centre of every episode')
    op, en = ep.get('open'), ep.get('end')
    if not op: fail('no "open" type (how the episode starts: action, claim, question, chaos, reveal, pov...)')
    elif op in [e.get('open') for e in prev[-3:]]: fail(f'opening type "{op}" repeats one of the last 3 episodes')
    if not en: fail('no "end" type (callback, loop, flip, topper, new-question...)')
    elif en in [e.get('end') for e in prev[-5:]]: fail(f'ending type "{en}" repeats one of the last 5 episodes')
    def shouted(e):
        w = words(e['lines'][0]['en'])
        return bool(w) and w[0].lower() in ('bix', 'brutus')
    if shouted(ep) and any(shouted(e) for e in prev[-3:]): fail('first line opens on a shouted name, and so did one of the last 3')
    sets = {s.get('set') for s in ep.get('scenes', [])} or {ep.get('set')}
    if len(sets) == 1 and all(len({s.get('set') for s in e.get('scenes', [])} or {e.get('set')}) == 1 and e.get('set') == ep.get('set') for e in prev[-2:]):
        warn(f'same single set "{ep.get("set")}" as the last 2 episodes')

    # --- per language text checks
    for lang, banned in (('en', BANNED_EN), ('pt', BANNED_PT)):
        txt = [l[lang] for l in L]
        chars = sum(len(t) for t in txt)
        if chars < 880: fail(f'{lang}: {chars} characters of dialogue (< 880, the video would be under ~61 s)')
        for i, t in enumerate(txt):
            for b in banned:
                if re.search(b, t, re.I): fail(f'{lang} line {i}: banned phrase /{b}/: "{t}"')
        bang = sum(t.rstrip().endswith(('!', '!?', '?!')) for t in txt) / len(txt)
        if bang > 0.40: fail(f'{lang}: {bang:.0%} of the lines end in "!" (max 40%)')
        calm = sum(t.rstrip().endswith('.') for t in txt)
        if calm < 3: fail(f'{lang}: only {calm} calm/dry lines ending in "." (min 3)')
        cr = sum(bool(CRUTCH.match(t.strip())) for t in txt)
        if cr > 2: fail(f'{lang}: {cr} lines start with a crutch word (okay/fine/so/well/wait; max 2)')
        names = sum(bool(re.search(r'\b(Bix|Brutus)\b', t)) for t in txt)
        if names > len(txt) * 0.3: warn(f'{lang}: a name appears in {names}/{len(txt)} lines (cut most of them)')

    # --- jokes: mechanisms, Brutus share, echo lines
    P = [(i, l) for i, l in enumerate(L) if l.get('punch')]
    if len(P) < 7: fail(f'{len(P)} lines marked "punch" (min 7 laughs in a minute)')
    ms = [l.get('mech') for _, l in P]
    bad = [m for m in ms if m not in MECHS]
    if bad: fail(f'unknown or missing "mech" on punch lines: {bad}')
    if len(set(ms) - {None}) < 4: fail(f'only {len(set(ms) - {None})} joke mechanisms (min 4)')
    for (i, a), (j, b) in zip(P, P[1:]):
        if a.get('mech') == b.get('mech'): fail(f'lines {i} and {j}: two punchlines in a row with the same mechanism "{a.get("mech")}"')
    br = sum(l['who'] == 'brutus' for _, l in P)
    if P and br / len(P) < 0.35: fail(f'Brutus has {br}/{len(P)} punchlines (min 35%)')
    vis = sum(l.get('mech') in ('visual', 'physical') for _, l in P)
    if vis < 2: fail(f'{vis} visual/physical punchlines (min 2: the picture must be the joke sometimes)')
    for i, l in P:
        if l['who'] == 'brutus' and i > 0:
            a = {w.lower() for w in words(L[i - 1]['en']) if len(w) > 3}; b = {w.lower() for w in words(l['en']) if len(w) > 3}
            if b and len(a & b) / len(b) > 0.6: fail(f'line {i}: Brutus punchline mostly echoes the line before it')

    # --- rhythm and action
    n = [len(words(l['en'])) for l in L]
    if not any(all(x <= 4 for x in n[k:k + 3]) for k in range(len(n) - 2)): fail('no rapid-fire run (3 lines in a row of <= 4 words)')
    if max(n) < 12: warn('no longer line (a rant of 12+ words) to break the rhythm')
    acts = {l.get('act') for l in L} - {None, 'talk', 'idle'}
    if len(acts) < 6: fail(f'only {len(acts)} different actions {sorted(acts)} (min 6)')
    still = [i for i, l in enumerate(L) if not l.get('act') and not l.get('react_act') and not l.get('move')]
    if len(still) > len(L) * 0.25: warn(f'{len(still)} lines with no body action or reaction: {still}')
    whos = ''.join('x' if l['who'] == 'bix' else 'r' for l in L)
    if 'xx' not in whos and 'rr' not in whos and len(L) > 10: warn('strict A-B-A-B alternation for the whole episode')

    for lvl, m in out: print(f'{lvl}: {m}')
    nf = sum(l == 'FAIL' for l, _ in out)
    print(f'{eid}: {"PASS" if nf == 0 else f"{nf} FAIL"}, {sum(l == "WARN" for l, _ in out)} WARN')
    return nf == 0 and (not strict or not out)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    ok = all([lint(p, '--strict' in sys.argv) for p in args])
    sys.exit(0 if ok else 1)
