"""Multi-scene episodes: plan the render jobs, then cut the rendered scenes into one short.

  python3 episode.py jobs EP LANG [chunk=14] [pct=100] [spp=16]
      -> jobs/<ep>_<lang>.txt for render-pro.yml: every scene split into RANGE chunks of `chunk` frames, plus the
         cover still (THUMB=only). Scene lengths come from scene.py TL=only (needs the voices).
  python3 episode.py assemble EP LANG DIR OUT.mp4
      DIR holds s<k>.mp4 (scene k video, no audio) and s<k>/timeline.json for every scene, optionally thumb.png.
      Writes OUT.mp4 (with audio and captions), OUT_timeline.json and, with thumb.png, OUT_cover.jpg.

The cut:
  * scene k with "card": {"en": ..., "pt": ...} opens on a 0.75 s title card (its first frame blurred and darkened,
    the text slamming in) with a whoosh. A cut in time/place reads at once and costs under a second.
  * the voices of every scene, shifted by where the scene lands in the cut;
  * music bed under the whole cut (ducked under the voices), and on every "drop" line it cuts to total silence
    for the 0.45 s gap scene.py leaves before the line and stays out under the punchline; at the line's end an
    exaggerated hit ("drop_sfx", default hit) lands and the music comes back;
  * word-by-word captions over the merged timeline (captions.py).
"""
import json, os, re, shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
FONT = os.path.join(ROOT, 'assets', 'fonts', 'InterDisplay-Black.otf')
FPS, W, H = 24, 1080, 1920
CARD_F = 18           # title card length in frames (0.75 s)
DROP = 0.45           # must match scene.py DROP


def load_ep(ep):
    p = os.path.join(ROOT, 'episodes', f'{ep}.json')
    if not os.path.exists(p): p = os.path.join(ROOT, 'episodes', 'pilots', f'{ep}.json')
    return json.load(open(p))


def ff(*a): subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', *a])


# ---------------------------------------------------------------- jobs
def jobs(ep_id, lang, chunk=14, pct=100, spp=16):
    E = load_ep(ep_id); scenes = E.get('scenes') or [{'lines': list(range(len(E['lines'])))}]
    env = f"VOICES={os.environ['VOICES']} " if os.environ.get('VOICES') else ''
    out = [f'# {ep_id} {lang}: {len(scenes)} scenes, chunks of {chunk} frames, {pct}%, {spp} spp (episode.py jobs)']
    thumb_scene = None
    for k, s in enumerate(scenes):
        tmp = tempfile.mkdtemp(prefix='tl_')
        subprocess.check_call(['python3', os.path.join(HERE, 'scene.py'), '--', tmp, ep_id, lang, '0'],
                              env=dict(os.environ, SCENE=str(k), TL='only'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        n = json.load(open(os.path.join(tmp, 'timeline.json')))['frames']; shutil.rmtree(tmp)
        if any(E['lines'][i].get('thumb') for i in s['lines']): thumb_scene = k
        for c, a in enumerate(range(1, n + 1, chunk)):
            out.append(f'{ep_id}_{lang}_s{k}__{c:03d} {env}SCENE={k} RANGE={a},{min(n, a + chunk - 1)} PERF=fast '
                       f'python3 scene.py -- $OUT {ep_id} {lang} 0 {pct} {spp}')
        out.append(f'{ep_id}_{lang}_qa{k} {env}SCENE={k} QA=only QA_STRICT=1 python3 scene.py -- $OUT {ep_id} {lang} 0 {pct} {spp}')
        print('scene', k, n, 'frames')
    if thumb_scene is not None:
        out.append(f'{ep_id}_{lang}_thumb {env}SCENE={thumb_scene} THUMB=only python3 scene.py -- $OUT {ep_id} {lang} 0 100 64')
    p = os.path.join(HERE, 'jobs', f'{ep_id}_{lang}.txt'); open(p, 'w').write('\n'.join(out) + '\n'); print('wrote', p)


def fixjobs(ep_id, lang, spec, pad=12):
    """Re-render only what changed: spec = line indices and/or scene frame ranges ("4,10,s2:1150-1187").
    Picks the chunks of jobs/<ep>_<lang>.txt overlapping each line (+-pad frames, so blends in/out are redone too)
    and writes jobs/<ep>_<lang>_fix.txt with the SAME shot names; finish_episode.py lays them over the originals."""
    E = load_ep(ep_id); scenes = E.get('scenes') or [{'lines': list(range(len(E['lines'])))}]
    want = {}   # scene -> [(f0, f1)]
    tls = {}
    def tl(k):
        if k not in tls:
            tmp = tempfile.mkdtemp(prefix='tl_')
            subprocess.check_call(['python3', os.path.join(HERE, 'scene.py'), '--', tmp, ep_id, lang, '0'],
                                  env=dict(os.environ, SCENE=str(k), TL='only'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            tls[k] = json.load(open(os.path.join(tmp, 'timeline.json'))); shutil.rmtree(tmp)
        return tls[k]
    for it in str(spec).split(','):
        if it.startswith('s'):
            k, r = it[1:].split(':'); a, b = r.split('-'); want.setdefault(int(k), []).append((int(a), int(b))); continue
        i = int(it); k = next(k for k, sc in enumerate(scenes) if i in sc['lines'])
        L = next(l for l in tl(k)['lines'] if l['i'] == i)
        want.setdefault(k, []).append((int(L['t0'] * FPS) + 1 - pad, int(round(L['t1'] * FPS)) + 1 + pad))
    src = os.path.join(HERE, 'jobs', f'{ep_id}_{lang}.txt'); out = [f'# {ep_id} {lang} fix: {spec} (episode.py fixjobs)']
    for ln in open(src):
        m = re.match(r'\S+_s(\d+)__\d+ .*RANGE=(\d+),(\d+)', ln)
        if m and any(a <= int(m.group(3)) and int(m.group(2)) <= b for a, b in want.get(int(m.group(1)), [])): out.append(ln.rstrip())
    p = os.path.join(HERE, 'jobs', f'{ep_id}_{lang}_fix.txt'); open(p, 'w').write('\n'.join(out) + '\n')
    print('wrote', p, len(out) - 1, 'chunks')


# ---------------------------------------------------------------- cut
def font(sz): return ImageFont.truetype(FONT, sz)


def wrap(d, text, f, width):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textbbox((0, 0), t, font=f)[2] > width and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]


def card(scene_mp4, text, out_mp4):
    """0.75 s card over the scene's first frame: blurred, darkened, text slams in (scale 1.35 -> 1.0 in 4 frames)."""
    tmp = tempfile.mkdtemp(prefix='card_')
    ff('-i', scene_mp4, '-frames:v', '1', os.path.join(tmp, 'bg.png'))
    bg = Image.open(os.path.join(tmp, 'bg.png')).convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(18))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (0, 0, 0)), 0.55)
    d0 = ImageDraw.Draw(bg); f = font(118); L = wrap(d0, text.upper(), f, W - 140)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); lh = int(118 * 1.12)
    y = H // 2 - lh * len(L) // 2 - 60
    for i, ln in enumerate(L):
        w = d.textbbox((0, 0), ln, font=f)[2]
        d.text(((W - w) / 2, y + i * lh), ln, font=f, fill=(255, 212, 0) if i == len(L) - 1 else (255, 255, 255), stroke_width=12, stroke_fill='black')
    for k in range(CARD_F):
        s = 1.0 + 0.35 * max(0.0, 1 - k / 4) ** 2
        L_ = lay.resize((int(W * s), int(H * s)), Image.LANCZOS); fr = bg.copy().convert('RGBA')
        x0, y0 = (L_.width - W) // 2, (L_.height - H) // 2; fr.alpha_composite(L_.crop((x0, y0, x0 + W, y0 + H)))
        fr.convert('RGB').save(os.path.join(tmp, f'c_{k:03d}.png'))
    ff('-framerate', str(FPS), '-i', os.path.join(tmp, 'c_%03d.png'), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out_mp4)
    shutil.rmtree(tmp)


def cover(thumb, E, lang, out):
    img = Image.open(thumb).convert('RGBA').resize((W, H))
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for y in range(900): sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * (1 - y / 900))))
    img.alpha_composite(sh); d = ImageDraw.Draw(img)
    text = ((E.get('cover') or E.get('hook') or {}).get(lang) or '').upper(); sz = 132
    while sz > 70:
        f = font(sz); L = wrap(d, text, f, W - 120)
        if len(L) <= 4: break
        sz -= 8
    y = 230
    for i, ln in enumerate(L):
        w = d.textbbox((0, 0), ln, font=f)[2]
        d.text(((W - w) / 2, y), ln, font=f, fill=(255, 212, 0) if i == len(L) - 1 else (255, 255, 255), stroke_width=14, stroke_fill='black')
        y += int(sz * 1.12)
    img.convert('RGB').save(out, quality=92); return out


def assemble(ep_id, lang, d, out):
    E = load_ep(ep_id); scenes = E.get('scenes') or [{}]; tmp = tempfile.mkdtemp(prefix='ep_')
    parts, lines, cards, off = [], [], [], 0
    for k, s in enumerate(scenes):
        mp4 = os.path.join(d, f's{k}.mp4'); T = json.load(open(os.path.join(d, f's{k}', 'timeline.json')))
        txt = (s.get('card') or {}).get(lang)
        if txt:
            cp = os.path.join(tmp, f'card{k}.mp4'); card(mp4, txt, cp); parts.append(cp); cards.append(off / FPS); off += CARD_F
        parts.append(mp4)
        for l in T['lines']: lines.append(dict(l, t0=l['t0'] + off / FPS, t1=l['t1'] + off / FPS, scene=k))
        off += T['frames']
    TL = dict(fps=FPS, frames=off, duration=off / FPS, lines=lines, cards=cards)
    tl_path = os.path.splitext(out)[0] + '_timeline.json'; json.dump(TL, open(tl_path, 'w'), indent=1)
    # picture: one concat, re-encoded once
    inp = sum((['-i', p] for p in parts), [])
    fl = ''.join(f'[{i}:v]fps={FPS},scale={W}:{H},setsar=1[v{i}];' for i in range(len(parts)))
    fl += ''.join(f'[v{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=1:a=0[v]'
    pic = os.path.join(tmp, 'pic.mp4')
    ff(*inp, '-filter_complex', fl, '-map', '[v]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', pic)
    # sound
    dur = off / FPS; inputs, fl, vox = ['-i', pic], [], []
    for k, l in enumerate(lines):
        inputs += ['-i', l['wav']]; ms = int(l['t0'] * 1000)
        fl.append(f'[{k + 1}:a]aresample=48000,aformat=channel_layouts=mono,adelay={ms}|{ms}[v{k}]'); vox.append(f'[v{k}]')
    n = len(lines) + 1; sfx = []   # (path, time, gain)
    for c in cards: sfx.append(('whoosh', c, 0.9))
    gates = []
    for l in lines:
        if l.get('drop'):
            gates.append((max(0.0, l['t0'] - DROP), l['t1'])); sfx.append((l.get('sfx') or 'hit', l['t1'], 1.0))
    for name, at, g in sfx:
        inputs += ['-i', os.path.join(ROOT, 'assets', 'sfx', name + '.mp3')]; ms = int(at * 1000)
        fl.append(f'[{n}:a]aresample=48000,aformat=channel_layouts=mono,volume={g},adelay={ms}|{ms}[s{n}]'); vox.append(f'[s{n}]'); n += 1
    fl.append(f"{''.join(vox)}amix=inputs={len(vox)}:normalize=0,apad,atrim=0:{dur:.3f}[vox]")
    mu = E.get('music')
    if mu:
        inputs += ['-stream_loop', '-1', '-i', os.path.join(ROOT, 'assets', 'music', mu)]
        g = '+'.join(f'between(t,{a:.3f},{b:.3f})' for a, b in gates) or '0'
        vol = E.get('music_volume', 0.12)
        fl.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=mono,atrim=0:{dur:.3f},volume='if({g},0,{vol})':eval=frame,"
                  f"afade=t=in:d=0.4,afade=t=out:st={max(0, dur - 1):.3f}:d=1[mb]")
        fl += ['[vox]asplit[vx][sc]', '[mb][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md]',
               '[vx][md]amix=inputs=2:normalize=0[a]']
    else:
        fl.append('[vox]anull[a]')
    mixed = os.path.join(tmp, 'mixed.mp4')
    ff(*inputs, '-filter_complex', ';'.join(fl), '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
       '-t', f'{dur:.3f}', mixed)
    sys.path.insert(0, os.path.join(ROOT, 'tools')); import loudnorm2; print('loudness', loudnorm2.normalize(mixed))
    import captions; captions.main(tl_path, mixed, out, ep_id, lang)
    th = os.path.join(d, 'thumb.png')
    if os.path.exists(th): print('cover', cover(th, E, lang, os.path.splitext(out)[0] + '_cover.jpg'))
    shutil.rmtree(tmp); print('wrote', out, round(dur, 2), 's', len(cards), 'cards', len(gates), 'drops')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'jobs': jobs(a[1], a[2], *map(int, a[3:]))
    elif a[0] == 'assemble': assemble(*a[1:5])
    elif a[0] == 'fixjobs': fixjobs(a[1], a[2], a[3], *map(int, a[4:]))
    else: print(__doc__)
