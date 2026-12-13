# Edit the "old look -> new look" intro (1080x1920, 30 fps) from rendered shots + old episodes.
# Usage: python3 intro_edit.py <shots_dir> <out.mp4>
#   shots_dir holds <shot>.mp4 files (turn_brutus, turn_bix, fly_street, fly_apartment, fly_gym, fly_pizzeria, fly_supermarket, scene_gym, scene_pizzeria, scene_supermarket, scene_street);
#   missing shots are skipped. Old-look footage comes from out/0012_en.mp4 and out/0011_en.mp4 (their burned-in captions are cropped/covered).
import os, sys, subprocess, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SHOTS, OUTP = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
FONT = os.path.join(ROOT, 'assets', 'fonts', 'InterDisplay-Black.otf')
YEL = (255, 204, 0)


def font(sz): return ImageFont.truetype(FONT, sz)


def probe_dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode())


class Clip:
    """Frames of a video file, scaled/cropped to fill 1080x1920, read sequentially from ffmpeg."""
    def __init__(self, path, start=0.0, dur=None, speed=1.0, crop_top=0.0):
        self.path, self.start, self.speed = path, start, speed
        self.dur = dur if dur is not None else (probe_dur(path) - start) / speed
        vf = f"setpts=PTS/{speed},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
        self.p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', str(start), '-i', path, '-t', str(self.dur * speed),
                                   '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        self.last = None

    def frame(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: self.last = Image.frombuffer('RGB', (W, H), b, 'raw', 'RGB', 0, 1).copy()
        return self.last.copy() if self.last else Image.new('RGB', (W, H))


def ease_out_back(t, s=1.7):
    t = min(1.0, max(0.0, t)) - 1; return t * t * ((s + 1) * t + s) + 1


def ease(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


def words_card(img, lines, t, y, size=110, hl=(), stagger=0.09, box=True):
    """Kinetic title: words pop in one by one (overshoot), highlighted words sit in a yellow box."""
    d = ImageDraw.Draw(img); f = font(size); k = 0
    for li, line in enumerate(lines):
        ws = line.split(); widths = [d.textlength(w_, font=f) for w_ in ws]; gap = size * 0.28
        x = (W - (sum(widths) + gap * (len(ws) - 1))) / 2; yy = y + li * size * 1.12
        for w_, ww in zip(ws, widths):
            a = (t - k * stagger) / 0.22; k += 1
            if a <= 0: x += ww + gap; continue
            s = ease_out_back(a); lay = Image.new('RGBA', (int(ww + 60), int(size * 1.5)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            hot = w_.strip('.,!?') in hl
            if hot and box: ld.rounded_rectangle((8, 10, ww + 52, size * 1.32), radius=14, fill=YEL + (255,))
            col = (20, 16, 10) if (hot and box) else ((255, 255, 255) if not hot else YEL)
            if not (hot and box):   # soft shadow under white words
                sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((32, 14), w_, font=f, fill=(0, 0, 0, 170))
                lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
            ld.text((30, 10), w_, font=f, fill=col)
            lw, lh = lay.size; lay = lay.resize((max(1, int(lw * s)), max(1, int(lh * s))))
            img.paste(lay, (int(x + ww / 2 - lay.size[0] / 2 + 0 - 30 * s + 30 * s), int(yy + size * 0.6 - lay.size[1] / 2)), lay)
            x += ww + gap


def chip(img, text, xy, t, col=YEL, fg=(20, 16, 10), size=46):
    if t <= 0: return
    d = ImageDraw.Draw(img); f = font(size); tw = d.textlength(text, font=f); s = ease_out_back(t / 0.25)
    lay = Image.new('RGBA', (int(tw + 48), int(size * 1.6)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((0, 0, tw + 47, size * 1.6 - 1), radius=18, fill=col + (255,)); ld.text((24, size * 0.22), text, font=f, fill=fg)
    lay = lay.resize((max(1, int(lay.size[0] * s)), max(1, int(lay.size[1] * s))))
    img.paste(lay, (int(xy[0]), int(xy[1])), lay)


def vignette(img, k=0.55):
    a = np.asarray(img).astype(np.float32); yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    m = 1 - k * np.clip(r - 0.55, 0, 1) ** 1.5
    return Image.fromarray(np.clip(a * m[..., None], 0, 255).astype(np.uint8))


def glitch(img, amt, seed):
    """Tape/RGB glitch for the old->new switch."""
    rnd = random.Random(seed); a = np.asarray(img).copy()
    sh = int(30 * amt)
    a[..., 0] = np.roll(a[..., 0], sh, axis=1); a[..., 2] = np.roll(a[..., 2], -sh, axis=1)
    for _ in range(int(14 * amt)):
        y0 = rnd.randrange(H - 80); h_ = rnd.randint(10, 80); a[y0:y0 + h_] = np.roll(a[y0:y0 + h_], rnd.randint(-120, 120), axis=1)
    a[::3] = (a[::3] * (1 - 0.35 * amt)).astype(np.uint8)
    return Image.fromarray(a)


def inset(img, small, t, label, xy=(48, 230), w=330):
    """'BEFORE' card: the old look in a rounded frame."""
    if t <= 0: return
    s = ease_out_back(t / 0.3); h = int(w * 16 / 9)
    sm = small.resize((w, h)); mask = Image.new('L', (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=255)
    card = Image.new('RGBA', (w + 16, h + 16), (255, 255, 255, 255)); m2 = Image.new('L', card.size, 0)
    ImageDraw.Draw(m2).rounded_rectangle((0, 0, w + 15, h + 15), 34, fill=255); card.putalpha(m2); card.paste(sm, (8, 8), mask)
    cw, ch = card.size; card = card.resize((max(1, int(cw * s)), max(1, int(ch * s))))
    img.paste(card, (xy[0], xy[1]), card)
    chip(img, label, (xy[0] + 20, xy[1] + h - 40), t - 0.15, col=(235, 40, 40), fg=(255, 255, 255), size=38)


def top_shade(im, h=640, a=0.72):
    """Darken the top of the frame (fades out by h px) so titles read over busy backgrounds."""
    arr = np.asarray(im).astype(np.float32); k = np.clip(1 - np.arange(H) / h, 0, 1) ** 1.6 * a
    arr *= (1 - k)[:, None, None]; return Image.fromarray(arr.astype(np.uint8))


def old_portrait(im):
    """Old-look frame for the BEFORE card: 9:16 crop around the character, burned-in caption band blurred."""
    im = im.convert('RGB'); band = im.crop((0, 700, W, 920)).filter(ImageFilter.GaussianBlur(18)); im.paste(band, (0, 700))
    return im.crop((157, 560, 922, 1920))


def build():
    old12 = os.path.join(ROOT, 'out', '0012_en.mp4'); old11 = os.path.join(ROOT, 'out', '0011_en.mp4')
    S = lambda n: os.path.join(SHOTS, n + '.mp4')
    have = lambda n: os.path.exists(S(n))
    segs = []   # (duration, render(frame_img_source, t_local) -> Image)

    # 1) the old look (two quick beats), title on top
    segs.append(('old_a', 1.4, lambda: Clip(old12, 15.0, 1.4), lambda im, t: (words_card(im, ['THIS WAS'], t, 300, 120), im)[1]))
    segs.append(('old_b', 1.5, lambda: Clip(old11, 50.6, 1.5), lambda im, t: (words_card(im, ['THIS WAS', 'BIX & BRUTUS'], t + 0.6, 300, 120, hl=('BIX', '&', 'BRUTUS'), stagger=0.0), im)[1]))
    # 2) tape glitch out of the old look
    segs.append(('glitch', 0.6, lambda: Clip(old11, 52.1, 0.6), lambda im, t: glitch(im, 0.4 + t, int(t * 100))))
    # 3) black card
    segs.append(('card', 1.3, None, lambda im, t: (words_card(im, ['WE REBUILT', 'EVERYTHING.'], t, 760, 130, hl=('EVERYTHING',)), im)[1]))
    # 4) new world: crane down the street
    if have('fly_street'): segs.append(('street', 3.0, lambda: Clip(S('fly_street')), lambda im, t: (words_card(im, ['NEW WORLD'], t - 0.3, 260, 120, hl=('NEW',)), im)[1]))
    # 5) characters on the turntable with the old look inset
    if have('turn_brutus'):
        oldb = old_portrait(Clip(old12, 14.0, 0.1).frame())   # Brutus close-up
        segs.append(('tb', 4.0, lambda: Clip(S('turn_brutus')), lambda im, t, o=oldb: (inset(im, o, t - 0.4, 'BEFORE'), chip(im, 'BRUTUS', (W - 360, 1500), t - 0.6, size=64), chip(im, 'the coach', (W - 330, 1610), t - 0.8, col=(255, 255, 255), size=40), im)[-1]))
    if have('turn_bix'):
        oldx = old_portrait(Clip(old12, 44.0, 0.1).frame())   # Bix close-up
        segs.append(('tx', 4.0, lambda: Clip(S('turn_bix')), lambda im, t, o=oldx: (inset(im, o, t - 0.4, 'BEFORE'), chip(im, 'BIX', (W - 240, 1500), t - 0.6, size=64), chip(im, 'the excuse expert', (W - 450, 1610), t - 0.8, col=(255, 255, 255), size=40), im)[-1]))
    # 6) the sets
    for n, lab in (('fly_apartment', 'THE APARTMENT'), ('fly_gym', 'IRON TEMPLE GYM'), ('fly_pizzeria', "TONY'S PIZZA"), ('fly_supermarket', 'FRESH MART')):
        if have(n): segs.append((n, 2.4, (lambda n=n: Clip(S(n))), (lambda im, t, lab=lab: (chip(im, lab, (60, 1600), t - 0.3, size=60), im)[1])))
    # 7) acting in the sets
    for n, d in (('scene_gym', 4.5), ('scene_pizzeria', 3.5), ('scene_supermarket', 3.5)):
        if have(n): segs.append((n, d, (lambda n=n: Clip(S(n))), lambda im, t: im))
    # 8) end card over the street scene
    if have('scene_street'):
        segs.append(('end', 4.5, lambda: Clip(S('scene_street'), 0.0, 4.5), lambda im, t: (lambda im: (
            words_card(im, ['SAME CHAOS.'], t, 230, 118), words_card(im, ['NEW LOOK.'], t - 0.5, 370, 118, hl=('NEW',)),
            words_card(im, ['OLD or NEW?'], t - 1.6, 1480, 96, hl=('NEW', 'OLD')), words_card(im, ['comment below'], t - 2.0, 1600, 60, box=False), im)[-1])(top_shade(im))))

    tot = sum(s[1] for s in segs); print('segments', [(s[0], s[1]) for s in segs], 'total', round(tot, 2))
    enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', OUTP + '.video.mp4'], stdin=subprocess.PIPE)
    cuts = []; tcur = 0.0
    for name, dur, mk, fx in segs:
        clip = mk() if mk else None; n = int(round(dur * FPS)); cuts.append((name, tcur))
        for i in range(n):
            t = i / FPS
            im = clip.frame() if clip else Image.new('RGB', (W, H), (8, 8, 10))
            if name.startswith('old') or name == 'glitch':   # soften the old burned-in caption band (it would fight our titles)
                band = im.crop((0, 700, W, 920)).filter(ImageFilter.GaussianBlur(18)); im.paste(band, (0, 700))
            im = fx(im.convert('RGB'), t)
            if i < 3 and cuts and len(cuts) > 1:   # tiny flash on every cut into the new look
                if name not in ('old_b', 'glitch'):
                    a = np.asarray(im).astype(np.float32); im = Image.fromarray(np.clip(a + (3 - i) * 22, 0, 255).astype(np.uint8))
            enc.stdin.write(vignette(im, 0.35).tobytes())
        tcur += dur
    enc.stdin.close(); enc.wait()
    return cuts, tot


def mix(cuts, tot):
    """Music bed + a few whooshes/hits on the cuts (no shrill sounds)."""
    music = os.path.join(ROOT, 'assets', 'music', 'gym.mp3'); sfx = os.path.join(ROOT, 'assets', 'sfx')
    inputs = ['-i', OUTP + '.video.mp4', '-stream_loop', '-1', '-i', music]; filt = []; k = 2; mixes = ['[m]']   # bed loops: the edit outlasts the track
    filt.append(f"[1:a]atrim=0:{tot},afade=t=in:d=0.4,afade=t=out:st={tot - 1.2}:d=1.2,volume=0.55[m]")
    for name, t in cuts:
        snd = {'glitch': 'scratch', 'card': 'hit', 'street': 'whoosh', 'tb': 'whoosh', 'tx': 'whoosh', 'fly_apartment': 'whoosh', 'fly_gym': 'whoosh', 'fly_pizzeria': 'whoosh', 'fly_supermarket': 'whoosh', 'end': 'riser'}.get(name)
        if not snd: continue
        inputs += ['-i', os.path.join(sfx, snd + '.mp3')]
        delay = max(0, int((t - (0.25 if snd == 'whoosh' else 0.0)) * 1000))
        filt.append(f"[{k}:a]adelay={delay}|{delay},volume={0.5 if snd != 'hit' else 0.7}[s{k}]"); mixes.append(f'[s{k}]'); k += 1
    filt.append(f"{''.join(mixes)}amix=inputs={len(mixes)}:normalize=0[a]")
    subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(filt), '-map', '0:v', '-map', '[a]',
                                                                              '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{tot:.3f}', OUTP])
    os.remove(OUTP + '.video.mp4')
    sys.path.insert(0, os.path.join(ROOT, 'tools')); import loudnorm2; print('loudness', loudnorm2.normalize(OUTP))   # -14 LUFS, true peak <= -1.5


if __name__ == '__main__':
    cuts, tot = build(); mix(cuts, tot); print('ok', OUTP)
