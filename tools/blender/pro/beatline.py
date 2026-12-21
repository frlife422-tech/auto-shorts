"""Beat timeline for v2 episodes (pure Python, no bpy): shared by director.py, qa_validator.py and playblast.py.

Story time = the frames Blender renders. Edit time = story time plus the hit-stop holds (a hit-stop repeats the impact
frame k times in the edit and inserts k frames of silence in every audio stem at that story frame, so picture and
sound stay locked).

Time references inside the technical JSON (all in frames):
    "B"            beat start            "B.end"      beat end
    "L0"           line 0 start          "L0.end"     line 0 end
    "L0.trig"      start of line 0's trigger word (the [IMP] frame)
    "L0.w2"        start of word 2 of line 0
    "@123"         absolute story frame
  each may end with +n / -n (frames), e.g. "L1.trig-5".
"""
import json, os, re, unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FPS = 24
_BY_ID = {}
REF = re.compile(r'^(B|B\.end|L(\d+)(?:\.(end|trig|w(\d+)))?|@(\d+))([+-]\d+)?$')


def norm(w):
    w = unicodedata.normalize('NFKD', w).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', w)


def load(ep_id, lang='pt'):
    path = os.path.join(ROOT, 'episodes', 'v2', f'{ep_id}.json')
    ep = json.load(open(path))
    tech = os.path.join(ROOT, 'episodes', 'v2', f'{ep_id}.tech.json')
    if os.path.exists(tech):   # staging (technical JSON) merged onto the approved lines, beat by beat
        T = json.load(open(tech))
        for k, v in T.items():
            if k != 'beats': ep[k] = v
        by = {b['id']: b for b in T.get('beats', [])}
        for b in ep['beats']:
            t = by.get(b['id'], {})
            lines = t.pop('lines', None)
            b.update(t)
            for i, extra in enumerate(lines or []): b['lines'][i].update(extra)
    vdir = os.path.join(ROOT, 'voices', 'v2', ep_id, lang)
    n = 0; f = 1
    for bi, b in enumerate(ep['beats']):
        b['index'] = bi; _BY_ID[b['id']] = b
        b['start'] = f
        cur = f + b.get('lead', 8)
        for li, ln in enumerate(b['lines']):
            v = json.load(open(os.path.join(vdir, f'{n:03d}.json')))
            ln['n'] = n; n += 1
            ln['wav'] = os.path.join(vdir, f'{n - 1:03d}.wav')
            if 'at' in ln: cur = resolve_in(b, ln['at'])
            ln['start'] = cur
            ln['words'] = v['words']
            ln['dur_f'] = int(round(v['duration'] * FPS))
            ln['end'] = cur + ln['dur_f']
            want = norm(ln['trigger'][lang])
            hit = [w for w in v['words'] if norm(w['text']).startswith(want) or want in norm(w['text'])]
            if not hit: raise ValueError(f'{ep_id} beat {b["id"]} line {li}: trigger "{want}" not in the voice words')
            ln['trig'] = cur + int(round(hit[0]['start'] * FPS))
            ln['wordf'] = [cur + int(round(w['start'] * FPS)) for w in v['words']]
            cur = ln['end'] + ln.get('gap', b.get('gap', 6))
        last = b['lines'][-1]['end'] if b['lines'] else f
        b['end'] = max(f + b.get('min', 0), last + b.get('tail', 12))
        f = b['end']
    ep['frames'] = f - 1   # last story frame (beats cover [start, end))
    ep['lang'] = lang
    return ep


def resolve_in(b, ref):
    """Resolve a reference against beat b (lines must already have start/end/trig)."""
    if isinstance(ref, (int, float)): return int(ref)
    mb = re.match(r'^b(\d+):(.*)$', ref.replace(' ', ''))
    if mb:   # another beat: "b4:L0.trig"
        b = _BY_ID[int(mb.group(1))]; ref = mb.group(2)
    m = REF.match(ref.replace(' ', ''))
    if not m: raise ValueError(f'bad time reference {ref!r}')
    head, li, part, wi, ab, off = m.groups()
    off = int(off) if off else 0
    if head == 'B': v = b['start']
    elif head == 'B.end': v = b['end']
    elif ab is not None: v = int(ab)
    else:
        ln = b['lines'][int(li)]
        v = {None: ln.get('start'), 'end': ln.get('end'), 'trig': ln.get('trig')}.get(part) if not wi else ln['wordf'][int(wi)]
    return int(v) + off


def hitstops(ep):
    """[(story_frame, k)] sorted: every act with a hit-stop."""
    out = []
    for b in ep['beats']:
        for a in b.get('acts', []):
            if a.get('hitstop'): out.append((resolve_in(b, a['impact']), int(a['hitstop'])))
    return sorted(out)


def to_edit(ep, f):
    """Story frame -> edit frame (after the holds)."""
    return f + sum(k for h, k in hitstops(ep) if h < f)


def edit_frames(ep):
    """The edit as a list of story frames (each hit-stop frame repeated k extra times)."""
    hs = dict(hitstops(ep)); out = []
    for f in range(1, ep['frames'] + 1):
        out.append(f)
        out += [f] * hs.get(f, 0)
    return out


if __name__ == '__main__':
    import sys
    e = load(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'pt')
    for b in e['beats']:
        print(f"beat {b['id']:>2}  {b['start']:>5}-{b['end']:<5} ({(b['end'] - b['start']) / FPS:4.1f}s) set={b.get('set')}",
              ' | '.join(f"L{i} {l['start']}-{l['end']} trig@{l['trig']}" for i, l in enumerate(b['lines'])))
    print('frames', e['frames'], f'{e["frames"] / FPS:.1f}s', 'hitstops', hitstops(e))
