"""Joins the scenes of an episode and lays the guide captions over them (no voice): who speaks and what. Noises are never written on the picture (the user, 2026-12-29).

    python3 animatic.py <ep01|ep02|ep05> <dir with scene.mp4> <out.mp4> [mudo]          mudo = the same cut with no caption at all

Captions: episodes/v2/<ep>.guide.json = {"titulo", "cenas": [[scene, frames]], "legendas": [[scene, first, last, who, text]]}, frames count from the start of the scene. "sons": [[scene, first, last, noise]] is only for the sound mix: it is not drawn."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); FONT = os.path.join(ROOT, 'assets', 'fonts', 'InterDisplay-Black.otf'); W, H, FPS = 1080, 1920, 24
COL = dict(bix=(255, 160, 40), brutus=(255, 92, 74), cris=(255, 210, 60), sombrio=(196, 150, 255), ney=(120, 225, 120), enfermeira=(120, 220, 230), plateia=(200, 210, 225))
NAME = dict(bix='BIX', brutus='BRUTUS', cris='CRIS R7', sombrio='LORDE SOMBRIO', ney='NEY DESMAIO', enfermeira='ENFERMEIRA', plateia='PLATEIA')


def wrap(d, t, f, w):
    L, c = [], ''
    for q in t.split():
        n = (c + ' ' + q).strip()
        if c and d.textlength(n, font=f) > w: L.append(c); c = q
        else: c = n
    return L + [c]


def card(who, text, k=1.0):
    """One caption as a full transparent frame. k = size while it pops in."""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); size = int(66 * k); f = ImageFont.truetype(FONT, size); L = wrap(d, text, f, 940); y = 1430 - len(L) * size * .58
    g = ImageFont.truetype(FONT, int(34 * k)); w = d.textlength(NAME[who], font=g); d.rounded_rectangle((W / 2 - w / 2 - 22, y - 62, W / 2 + w / 2 + 22, y - 10), 18, fill=(14, 14, 20, 235)); d.text((W / 2, y - 36), NAME[who], font=g, fill=COL[who], anchor='mm')
    for i, l in enumerate(L): d.text((W / 2, y + size * (.62 + 1.12 * i)), l, font=f, fill=(255, 255, 255), stroke_width=int(size * .13), stroke_fill=(0, 0, 0), anchor='mm')
    return im


def frames(p): return int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', p]))


def flashes(p):
    """A part that turns black from one frame to the next while the rest of the picture stays (a broken material on the render machine)."""
    import numpy as np
    r = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', p, '-vf', 'scale=270:480', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout; v = np.frombuffer(r, np.uint8).reshape(-1, 480, 270, 3).max(-1).astype(np.int16); B = []
    for i in range(1, len(v)):
        for a, b in ((v[i - 1], v[i]), (v[i], v[i - 1])):
            if ((a > 60) & (b < 14)).mean() > .003 and np.median(abs(a - b)) < 3 and (abs(a - b) > 30).mean() < .10: B.append(i)
    return B


def main(ep, src, out, mudo=''):
    G = json.load(open(os.path.join(ROOT, 'episodes', 'v2', f'{ep}.guide.json'))); t0, n = {}, 0
    for s, k in G['cenas']:
        q = frames(f'{src}/{s}.mp4'); assert q == k, (s, 'has', q, 'frames, expected', k); t0[s] = n; n += k
    L = [(t0[s] + a, t0[s] + b, who, t) for s, a, b, who, t in G['legendas']]; L.sort(); L = [] if mudo else L; size = dict(map(tuple, G['cenas']))
    bad = {s: b for s, _ in G['cenas'] if (b := flashes(f'{src}/{s}.mp4'))}; print('black flashes:', bad or 'none')
    for s, a, b, who, t in G['legendas']: assert who in NAME and 0 <= a < b < size[s] and len(t.split()) <= 15, (s, a, b, t)
    for p, q in zip(L, L[1:]): assert p[1] < q[0], ('overlap', p, q)
    blank = Image.new('RGBA', (W, H)).tobytes(); cache = {}
    open(out + '.txt', 'w').write(''.join(f"file '{os.path.abspath(src)}/{s}.mp4'\n" for s, _ in G['cenas']))
    P = subprocess.Popen(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', out + '.txt', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0', '-filter_complex', f'[0:v]scale={W}:{H}:flags=lanczos,setpts=N/{FPS}/TB[v];[v][1:v]overlay=format=auto,format=yuv420p', '-r', str(FPS), '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for f in range(n):
        c = next((q for q in L if q[0] <= f <= q[1]), None)
        if c is None: P.stdin.write(blank); continue
        k = (.72, 1.10, 1.04, 1.0)[min(3, f - c[0])]; key = (c, k)
        if key not in cache: cache[key] = card(c[2], c[3], k).tobytes()
        P.stdin.write(cache[key]); cache = {q: v for q, v in cache.items() if q[0] == c}
    P.stdin.close(); assert P.wait() == 0; os.remove(out + '.txt'); print(out, n, 'frames', round(n / FPS, 1), 's', round(os.path.getsize(out) / 1e6, 1), 'MB')


if __name__ == '__main__': main(*sys.argv[1:5])
