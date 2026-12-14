"""Burn the channel's word-by-word captions (and the hook banner / end call to action) onto a rendered scene.

    python3 captions.py <timeline.json> <video_in.mp4> <video_out.mp4> [EP LANG]

Same look as the 2.5D shorts (shorts/render.py): Inter Display Black, upper case, white with a thick black stroke,
the word being spoken in yellow, chunks of up to 3 words that pop in, centred at y=1170 (61 %: below the faces of
the close-ups, above the platforms' bottom UI). Word times are the TTS timings re-aligned to the audio
(lipsync.align), so the yellow word matches the mouth. With EP/LANG the episode's hook banner shows for the first
3.2 s and its call to action replaces the captions after the last word.
Overlay frames are drawn once per distinct state and hard-linked, then composited by ffmpeg.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lipsync

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FONT = os.path.join(ROOT, 'assets', 'fonts', 'InterDisplay-Black.otf')
W, H, CAPTION_Y = 1080, 1920, 1170
YELLOW, WHITE, BLACK = (255, 212, 0, 255), (255, 255, 255, 255), (0, 0, 0, 255)
CTA = {'en': 'PART 2? FOLLOW!', 'pt': 'PARTE 2? SEGUE!'}
_fonts = {}


def font(size):
    if size not in _fonts: _fonts[size] = ImageFont.truetype(FONT, size)
    return _fonts[size]


def clean(text):
    return text.strip('.,;:…"“”').replace('...', '').upper() or text.upper()


def words_of(T):
    out = []
    for l in T['lines']:
        js = json.load(open(os.path.splitext(l['wav'])[0] + '.json'))
        ws = js.get('words', js)
        ws = lipsync.align(ws, lipsync.energy(l['wav'], T['fps']), T['fps'])
        out.append([dict(text=w['text'], start=w['start'] + l['t0'], end=w['end'] + l['t0']) for w in ws])
    return out


def chunks_of(lines):
    ch = []
    for ws in lines:
        cur = []
        for w in ws:
            if cur and (len(cur) == 3 or w['start'] - cur[-1]['end'] > 0.35): ch.append(cur); cur = []
            cur.append(w)
        if cur: ch.append(cur)
    for i, c in enumerate(ch):
        nxt = ch[i + 1][0]['start'] if i + 1 < len(ch) else c[-1]['end'] + 0.6
        c[0]['until'] = min(nxt, c[-1]['end'] + 0.6)
    return ch


def caption(words, active, size=96):
    f, stroke, space = font(size), 12, size * 0.28
    widths = [f.getbbox(w)[2] for w in words]
    im = Image.new('RGBA', (int(sum(widths) + space * (len(words) - 1)) + stroke * 2 + 8, size + stroke * 2 + 30))
    d, x = ImageDraw.Draw(im), stroke + 4
    for i, (w, ww) in enumerate(zip(words, widths)):
        d.text((x, stroke), w, font=f, fill=YELLOW if i == active else WHITE, stroke_width=stroke, stroke_fill=BLACK)
        x += ww + space
    return im


def banner(text, size=78):
    f = font(size); lines, cur = [], ''
    for word in text.split():
        trial = (cur + ' ' + word).strip()
        if f.getbbox(trial)[2] > W - 160 and cur: lines.append(cur); cur = word
        else: cur = trial
    lines.append(cur)
    lh = size + 14; bw = max(f.getbbox(l)[2] for l in lines) + 70
    im = Image.new('RGBA', (bw, lh * len(lines) + 50)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=34, fill=WHITE, outline=BLACK, width=6)
    for i, l in enumerate(lines): d.text(((bw - f.getbbox(l)[2]) / 2, 22 + i * lh), l, font=f, fill=BLACK)
    return im


def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


def main(tl, vin, vout, ep=None, lang=None):
    T = json.load(open(tl)); fps = T['fps']; N = T['frames']
    lines = words_of(T); chunks = chunks_of(lines); last_end = lines[-1][-1]['end']
    ef = os.path.join(ROOT, 'episodes', f'{ep}.json') if ep else None
    if ef and not os.path.exists(ef): ef = os.path.join(ROOT, 'episodes', 'pilots', f'{ep}.json')
    E = json.load(open(ef)) if ef else {}
    hook = E.get('hook', {}).get(lang) if ep else None
    cta = (E.get('cta') or CTA).get(lang) if ep else None
    tmp = tempfile.mkdtemp(prefix='cap_'); cache = {}
    for f in range(N):
        t = f / fps; key = []
        if hook and t < 3.2: key.append(('hook', min(1.0, round(t / 0.25, 2))))
        cta_on = cta and t > max(last_end, N / fps - 2.5)
        if cta_on: key.append(('cta',))
        else:
            for ci, c in enumerate(chunks):
                if c[0]['start'] <= t < c[0]['until']:
                    act = max(i for i, w in enumerate(c) if w['start'] <= t)
                    key.append(('cap', ci, act, round(min(1.0, (t - c[0]['start']) / 0.12), 2))); break
        key = tuple(key); dst = os.path.join(tmp, f'o_{f + 1:05d}.png')
        if key in cache: os.link(cache[key], dst); continue
        im = Image.new('RGBA', (W, H))
        for k in key:
            if k[0] == 'hook':
                b = banner(hook); p = 0.85 + 0.15 * ease(k[1])
                b = b.resize((int(b.width * p), int(b.height * p)), Image.BILINEAR); im.alpha_composite(b, ((W - b.width) // 2, 170))
            elif k[0] == 'cta':
                b = banner(cta, 92); im.alpha_composite(b, ((W - b.width) // 2, CAPTION_Y - b.height // 2))
            else:
                c = chunks[k[1]]; cap = caption(tuple(clean(w['text']) for w in c), k[2])
                p = 1.0 + 0.18 * (1 - ease(k[3])); cap = cap.resize((int(cap.width * p), int(cap.height * p)), Image.BILINEAR)
                if cap.width > W - 40:
                    s = (W - 40) / cap.width; cap = cap.resize((int(cap.width * s), int(cap.height * s)), Image.BILINEAR)
                im.alpha_composite(cap, ((W - cap.width) // 2, CAPTION_Y - cap.height // 2))
        im.save(dst, compress_level=1); cache[key] = dst
    subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', '-i', vin, '-framerate', str(fps), '-i', os.path.join(tmp, 'o_%05d.png'),
                           '-filter_complex', '[0:v]scale=1080:1920:flags=lanczos[b];[b][1:v]overlay=0:0:format=auto,format=yuv420p[v]',
                           '-map', '[v]', '-map', '0:a?', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-c:a', 'copy',
                           '-movflags', '+faststart', vout])
    print('captions', len(chunks), 'chunks,', len(cache), 'distinct overlays')


if __name__ == '__main__':
    main(*sys.argv[1:])
