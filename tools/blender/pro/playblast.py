"""Assemble a v2 episode playblast (Passo 2, stage 3 of the Bible: viewport playblast with real audio).

    EP=P001 LANGV=pt OUT=/tmp/pb python3 playblast.py          # render every set segment with director.py, then edit
    ... SKIP_RENDER=1                                          # re-edit from frames already rendered in OUT/seg*/

Edit (story frames -> edit frames, see beatline.py):
  * hit-stops: the impact frame is held k extra frames, and k frames of silence are inserted in EVERY audio stem at
    that story frame, so picture and sound stay locked;
  * whip pans: Workbench has no motion blur, so whip frames get a post blur (neighbour-frame mix + horizontal smear);
  * colour: Workbench ignores scene lights, so each frame is graded to its beat's colour temperature
    (warm interiors 3200-4000 K, cold night / interrogation 6500-8000 K); "grade": "flash" washes a flashback out;
  * cards (time jumps, CTA) and word-group captions are drawn on the frame;
  * audio: voices at their story frames, SFX, music ducked -13 dB under speech and muted in "silence" windows.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beatline

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = beatline.ROOT
EP = os.environ.get('EP', 'P001'); LANG = os.environ.get('LANGV', 'pt'); OUT = os.environ.get('OUT', f'/tmp/pb_{EP}')
FPS = 24; SR = 48000; SPF = SR // FPS
FONT = os.path.join(ROOT, 'assets', 'fonts', 'InterDisplay-Black.otf')
os.makedirs(OUT, exist_ok=True)
ep = beatline.load(EP, LANG)


def log(*a): print(*a, flush=True)


# ------------------------------------------------------------------ 1. render the segments
segs = subprocess.run([sys.executable, os.path.join(HERE, 'director.py')], env=dict(os.environ, SEGS='1', QA='warn'),
                      capture_output=True, text=True, check=True).stdout.split('\n')
SEGS = [ln.split()[:4] for ln in segs if ln and ln[0].isdigit()]
SEGS = [(int(i), s, int(a), int(b)) for i, s, a, b in SEGS]
qa_logs = []
SRC = os.environ.get('SRC')   # dir of decrypted render-pro mp4s (get_renders.py) + JOBS = the job list that made them
JOBMAP = []
if SRC:
    for ln in open(os.path.join(HERE, 'jobs', os.environ['JOBS'] + '.txt')):
        if not ln.strip() or ln.startswith('#'): continue
        name = ln.split()[0]; kv = dict(x.split('=', 1) for x in ln.split()[1:] if '=' in x)
        JOBMAP.append((name, int(kv['SEG']), int(kv['RANGE'].split(',')[0]) if 'RANGE' in kv else None))
for i, st, a, b in SEGS:
    d = os.path.join(OUT, f'seg{i}'); os.makedirs(d, exist_ok=True)
    if SRC:   # frames come from the runners: decode them, and build the segment here only for its manifest + scene QA
        for name, sg, r0 in JOBMAP:
            if sg != i: continue
            mp4 = os.path.join(SRC, name + '.mp4')
            if not os.path.exists(mp4): raise FileNotFoundError(mp4)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-start_number', str(r0 or a), os.path.join(d, 'f_%04d.png')], check=True)
        if not os.path.exists(os.path.join(d, 'manifest.json')):
            log(f'build + QA segment {i} ({st}, frames {a}-{b - 1})')
            r = subprocess.run([sys.executable, os.path.join(HERE, 'director.py')], env=dict(os.environ, SEG=str(i), OUT=d, QA='only'),
                               capture_output=True, text=True)
            open(os.path.join(d, 'director.log'), 'w').write(r.stdout + r.stderr)
            if not os.path.exists(os.path.join(d, 'manifest.json')): raise SystemExit(f'segment {i} build failed; see {d}/director.log')
    elif not os.environ.get('SKIP_RENDER') or not os.path.exists(os.path.join(d, 'manifest.json')):
        log(f'render segment {i} ({st}, frames {a}-{b - 1})')
        r = subprocess.run([sys.executable, os.path.join(HERE, 'director.py')], env=dict(os.environ, SEG=str(i), OUT=d, MODE='playblast'),
                           capture_output=True, text=True)
        open(os.path.join(d, 'director.log'), 'w').write(r.stdout + r.stderr)
        if r.returncode: raise SystemExit(f'segment {i} failed (exit {r.returncode}); see {d}/director.log\n' + (r.stdout + r.stderr)[-1500:])
    qa_logs.append(open(os.path.join(d, 'qa_log.txt')).read())
MAN = [json.load(open(os.path.join(OUT, f'seg{i}', 'manifest.json'))) for i, *_ in SEGS]
open(os.path.join(OUT, 'qa_full_log.txt'), 'w').write('\n'.join(qa_logs))


def frame_path(f):
    for (i, st, a, b) in SEGS:
        if a <= f < b: return os.path.join(OUT, f'seg{i}', f'f_{f:04d}.png')
    raise KeyError(f)


# ------------------------------------------------------------------ 2. edit tables
BY_F = {}
for b in ep['beats']:
    for f in range(b['start'], b['end']): BY_F[f] = b
SET_SEG = {f: st for (i, st, a, b) in SEGS for f in range(a, b)}
TEMP_K = {3200: (1.0, 0.80, 0.60), 3600: (1.0, 0.85, 0.69), 4000: (1.0, 0.88, 0.76), 4500: (1.0, 0.91, 0.82),
          5200: (1.0, 0.95, 0.90), 6500: (1.0, 1.0, 1.0), 7500: (0.92, 0.96, 1.0), 8000: (0.89, 0.94, 1.0)}


def gains(k):
    ks = sorted(TEMP_K); k = min(max(k, ks[0]), ks[-1])
    lo = max(x for x in ks if x <= k); hi = min(x for x in ks if x >= k)
    t = 0 if hi == lo else (k - lo) / (hi - lo)
    g = np.array([TEMP_K[lo][c] * (1 - t) + TEMP_K[hi][c] * t for c in range(3)])
    return g / g.max() * (1.0 + (0.04 if k < 5000 else 0.0))


def temp_of(f):
    b = BY_F.get(f, ep['beats'][-1])
    return b.get('temp') or ep.get('temp', {}).get(SET_SEG.get(f, ''), 5200)


WHIP = set()
for m in MAN:
    for a, b in m['whips']: WHIP |= set(range(int(a), int(b) + 1))
CARDS = {}; SFX = {}; SIL = set()
for m in MAN:
    for c in m['cards']: CARDS[(c['f'], json.dumps(c['text']))] = c
    for s in m['sfx']: SFX[(s['name'], s['f'])] = s
    for a, b in m['silence']: SIL |= set(range(a, b))
HS = dict(beatline.hitstops(ep)); EDIT = beatline.edit_frames(ep)

# captions: groups of up to 3 words (break at punctuation), shown from the first word's start to the next group
CAPS = []
for b in ep['beats']:
    for ln in b['lines']:
        ws = ln['words']; trig = beatline.norm(ln['trigger'][LANG]); grp = []
        for wi, w in enumerate(ws):
            grp.append(wi)
            if len(grp) == 3 or w['text'][-1:] in '.,!?…' or wi == len(ws) - 1:
                f0 = ln['start'] + int(round(ws[grp[0]]['start'] * FPS)); f1 = ln['start'] + int(round(ws[grp[-1]]['end'] * FPS)) + 4
                CAPS.append(dict(f0=f0, f1=f1, words=[(ws[i]['text'], trig and trig in beatline.norm(ws[i]['text'])) for i in grp]))
                grp = []
for i in range(len(CAPS) - 1): CAPS[i]['f1'] = min(CAPS[i]['f1'], CAPS[i + 1]['f0'])


def font(sz): return ImageFont.truetype(FONT, sz)


def draw_caption(im, cap):
    d = ImageDraw.Draw(im); W, H = im.size; F = font(int(W * 0.085)); sp = int(W * 0.02)
    parts = [(t.upper(), hot) for t, hot in cap['words']]
    widths = [d.textlength(t, font=F) for t, _ in parts]; tw = sum(widths) + sp * (len(parts) - 1)
    x = (W - tw) / 2; y = int(H * 0.66)
    for (t, hot), w in zip(parts, widths):
        d.text((x, y), t, font=F, fill=(255, 214, 0) if hot else (255, 255, 255), stroke_width=int(W * 0.011), stroke_fill=(0, 0, 0))
        x += w + sp


def draw_card(im, text, age, dur):
    W, H = im.size; a = min(1.0, age / 4, (dur - age) / 4)
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); F = font(int(W * 0.075))
    tw = d.textlength(text, font=F); bw, bh = tw + W * 0.08, W * 0.14; x0, y0 = (W - bw) / 2, H * 0.14
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=int(W * 0.03), fill=(10, 10, 12, int(215 * a)))
    d.text(((W - tw) / 2, y0 + bh * 0.18), text, font=F, fill=(255, 255, 255, int(255 * a)))
    return Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')


_cache = {}


def load(f):
    if f not in _cache:
        if len(_cache) > 8: _cache.pop(next(iter(_cache)))
        _cache[f] = np.asarray(Image.open(frame_path(f)).convert('RGB')).astype(np.float32) / 255.0
    return _cache[f]


def smear(a, px):
    out = np.zeros_like(a); n = 0
    for dx in range(-px, px + 1, max(1, px // 6)):
        out += np.roll(a, dx, axis=1); n += 1
    return out / n


EDIR = os.path.join(OUT, 'edit'); os.makedirs(EDIR, exist_ok=True)
log(f'edit: {len(EDIT)} frames ({len(EDIT) / FPS:.1f} s), {len(HS)} hit-stops, {len(WHIP)} whip frames, {len(CAPS)} caption groups')
for n, f in enumerate(EDIT):
    a = load(f)
    if f in WHIP:   # post motion blur: neighbour mix + horizontal smear
        nb = [load(x) for x in (f - 1, f + 1) if x in SET_SEG and SET_SEG[x] == SET_SEG[f]]
        a = (a * 2 + sum(nb)) / (2 + len(nb)); a = smear(a, 28)
    a = a * gains(temp_of(f))
    if BY_F.get(f, {}).get('grade') == 'flash':   # washed-out flashback
        g = a.mean(axis=2, keepdims=True); a = (a * 0.45 + g * 0.55) * 0.85 + 0.12
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    for c in CARDS.values():
        if c['f'] <= f < c['f'] + c['dur']: im = draw_card(im, c['text'][LANG] if isinstance(c['text'], dict) else c['text'], f - c['f'], c['dur'])
    for cap in CAPS:
        if cap['f0'] <= f < cap['f1']: draw_caption(im, cap)
    im.save(os.path.join(EDIR, f'e_{n:05d}.png'), compress_level=1)


# ------------------------------------------------------------------ 3. audio (story time, then the hit-stop silences)
def decode(path):
    if not os.path.exists(path): raise FileNotFoundError(path)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


N = (ep['frames'] + 2) * SPF
voice = np.zeros(N, np.float32); fx = np.zeros(N, np.float32); talk = np.zeros(N, np.float32)
for b in ep['beats']:
    for ln in b['lines']:
        w = decode(ln['wav']); s0 = (ln['start'] - 1) * SPF; w = w[:N - s0]
        voice[s0:s0 + len(w)] += w; talk[s0:s0 + len(w)] = 1
for s in SFX.values():
    w = decode(os.path.join(ROOT, 'assets', 'sfx', s['name'] + '.mp3')) * 10 ** ((s.get('gain', 0) - 9) / 20)
    s0 = max(0, (s['f'] - 1) * SPF); w = w[:N - s0]; fx[s0:s0 + len(w)] += w
mus = np.zeros(N, np.float32)
if ep.get('music'):
    m = decode(os.path.join(ROOT, 'assets', 'music', ep['music'])); reps = int(math.ceil(N / len(m)))
    mus = np.tile(m, reps)[:N] * 10 ** (-17 / 20)
    k = int(0.25 * SR); env = np.convolve(talk, np.ones(k) / k, mode='same')        # 250 ms smoothing
    duck = 10 ** (-13 * np.clip(env * 1.6, 0, 1) / 20)
    sil = np.ones(N, np.float32)
    for f in SIL: sil[(f - 1) * SPF:f * SPF] = 0
    sil = np.convolve(sil, np.ones(int(0.04 * SR)) / int(0.04 * SR), mode='same')  # 40 ms fades, no clicks
    mus *= duck * sil
mix = voice + fx * 0.8 + mus
out = []; prev = 0
for h, k in sorted(HS.items()):   # insert k frames of silence at each hit-stop story frame (after the impact frame)
    cut = h * SPF; out.append(mix[prev:cut]); out.append(np.zeros(k * SPF, np.float32)); prev = cut
out.append(mix[prev:]); mix = np.concatenate(out)[:len(EDIT) * SPF]
mix = mix / max(1e-6, np.abs(mix).max()) * 0.89
wav = os.path.join(OUT, 'mix.f32'); mix.astype(np.float32).tofile(wav)

# ------------------------------------------------------------------ 4. mux
mp4 = os.path.join(OUT, f'{EP}_{LANG}_playblast.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(EDIR, 'e_%05d.png'),
                '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                '-ar', '48000', '-shortest', '-movflags', '+faststart', mp4], check=True)
os.remove(wav)
log('wrote', mp4)
