"""2.5D renderer: background + talking sprites + word-by-word captions -> 1080x1920 mp4."""
import json
import shutil
import math
import subprocess
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import tts, tts_eleven


def speak(text, lang, who, out_dir, idx, emo="neutral", tag=None):
    """ElevenLabs when a key and voice ids are configured, otherwise the free edge-tts voices."""
    if tts_eleven.available():
        return tts_eleven.speak(text, lang, who, out_dir.parent / f"eleven_{lang}", idx, emo, tag)
    return tts.speak(text, lang, who, out_dir, idx)

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS, SR = 1080, 1920, 30, 48000
MIN_DURATION = 61.5          # TikTok pays only for videos longer than 1 minute
LINE_GAP = 0.06             # near-continuous dialogue: the next line starts right after the last word
MAX_PAUSE = 0.35            # a script "pause" is a comic beat, never dead air
FONT = str(ROOT / "assets" / "fonts" / "InterDisplay-Black.otf")
YELLOW, WHITE, BLACK = (255, 212, 0, 255), (255, 255, 255, 255), (0, 0, 0, 255)

# Character placement in background ("world") pixels. Brutus behind, Bix in front.
CAST = {
    "brutus": {"cx": 820, "height": 950, "bottom_pad": 40},
    "bix": {"cx": 360, "height": 760, "bottom_pad": -175},
}
DRAW_ORDER = ["brutus", "bix"]

CTA = {"en": "PART 2? FOLLOW!", "pt": "PARTE 2? SEGUE!"}
# captions sit in the lower-middle band (~61 % down), like the reference shorts (55-75 %): faces stay above them,
# and the platforms' own buttons and titles (bottom ~25 %) stay below
CAPTION_Y = 1170


# ---------------------------------------------------------------- assets
@lru_cache(maxsize=None)
def sprite(who: str, emo: str, mouth: str) -> Image.Image:
    im = Image.open(ROOT / "assets" / "chars" / who / f"{emo}_{mouth}.png").convert("RGBA")
    h = CAST[who]["height"]
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


@lru_cache(maxsize=None)
def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT, size)


# ---------------------------------------------------------------- timeline
def build_timeline(ep: dict, lang: str, work: Path):
    """TTS every line, lay them out in time and mix one mono track."""
    lines, t = [], 0.4
    # voices already generated (and checked) for this episode are kept in voices/<id>/<lang>/: reuse them, so the
    # CI render costs no ElevenLabs credits and sounds exactly like the reviewed preview
    kept = ROOT / "voices" / ep.get("id", "") / lang
    if kept.is_dir():
        dst = work / "tts" / f"eleven_{lang}"
        dst.mkdir(parents=True, exist_ok=True)
        for f in kept.iterdir():
            if not (dst / f.name).exists():
                shutil.copy(f, dst / f.name)
    for i, ln in enumerate(ep["lines"]):
        res = speak(ln[lang], lang, ln["who"], work / "tts" / lang, i, ln.get("emo", "neutral"), ln.get("tag"))
        # edge-tts leaves ~0.5s of silence at the end; cut it so the dialogue feels snappy
        spoken = min(res["duration"], res["words"][-1]["end"] + 0.15) if res["words"] else res["duration"]
        lines.append({**ln, "start": t, "end": t + spoken, "wav": res["wav"],
                      "words": [{**w, "start": w["start"] + t, "end": w["end"] + t} for w in res["words"]]})
        t += spoken + LINE_GAP + min(ln.get("pause", 0), MAX_PAUSE)
    if t + 1.2 < MIN_DURATION - 1.0:
        print(f"WARNING: script is short: {MIN_DURATION - t - 1.2:.1f}s of silence pads it to {MIN_DURATION}s. Add lines.")
    total = max(t + 1.2, MIN_DURATION)
    audio = np.zeros(int(total * SR) + SR, dtype=np.float32)
    for ln in lines:
        with wave.open(ln["wav"]) as wf:
            pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        s = int(ln["start"] * SR)
        audio[s:s + len(pcm)] += pcm
        ln["peak_rms"] = float(np.sqrt(np.mean(pcm ** 2)) + 1e-6)
    return lines, total, audio[: int(total * SR)]


def caption_chunks(lines):
    chunks = []
    for ln in lines:
        cur = []
        for w in ln["words"]:
            if cur and (len(cur) == 3 or w["start"] - cur[-1]["end"] > 0.35):
                chunks.append(cur)
                cur = []
            cur.append(w)
        if cur:
            chunks.append(cur)
    for i, c in enumerate(chunks):
        nxt = chunks[i + 1][0]["start"] if i + 1 < len(chunks) else c[-1]["end"] + 0.6
        c[0]["chunk_until"] = min(nxt, c[-1]["end"] + 0.6)
    return chunks


# ---------------------------------------------------------------- drawing
@lru_cache(maxsize=512)
def render_caption(words: tuple, active: int, size: int = 96) -> Image.Image:
    f, stroke, space = font(size), 12, size * 0.28
    widths = [f.getbbox(w)[2] for w in words]
    tw = int(sum(widths) + space * (len(words) - 1)) + stroke * 2 + 8
    im = Image.new("RGBA", (tw, size + stroke * 2 + 30), (0, 0, 0, 0))
    d, x = ImageDraw.Draw(im), stroke + 4
    for i, (w, ww) in enumerate(zip(words, widths)):
        d.text((x, stroke), w, font=f, fill=YELLOW if i == active else WHITE, stroke_width=stroke, stroke_fill=BLACK)
        x += ww + space
    return im


@lru_cache(maxsize=8)
def render_banner(text: str, size: int = 78) -> Image.Image:
    f = font(size)
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if f.getbbox(trial)[2] > W - 160 and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    lines.append(cur)
    lh = size + 14
    bw = max(f.getbbox(l)[2] for l in lines) + 70
    im = Image.new("RGBA", (bw, lh * len(lines) + 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=34, fill=WHITE, outline=BLACK, width=6)
    for i, l in enumerate(lines):
        d.text(((bw - f.getbbox(l)[2]) / 2, 22 + i * lh), l, font=f, fill=BLACK)
    return im


def clean_word(text: str) -> str:
    """Caption style: upper case, no periods/commas (keep ! and ?)."""
    return text.strip(".,;:…\"“”").replace("...", "").upper() or text.upper()


def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Renderer:
    def __init__(self, ep: dict, lang: str, work: Path):
        self.ep, self.lang = ep, lang
        self.lines, self.total, self.audio = build_timeline(ep, lang, work)
        self.chunks = caption_chunks(self.lines)
        self.bg = Image.open(ROOT / "assets" / "bg" / f"{ep.get('bg', 'gym_home')}.jpg").convert("RGBA")
        self.cam = None
        self.mouth_state = {}

    def line_at(self, t):
        for ln in self.lines:
            if ln["start"] - 0.05 <= t <= ln["end"] + LINE_GAP:
                return ln
        return None

    def mouth_open(self, ln, t) -> bool:
        if ln is None or not (ln["start"] <= t <= ln["end"]):
            return False
        a, b = int((t - 0.035) * SR), int((t + 0.035) * SR)
        rms = float(np.sqrt(np.mean(self.audio[max(a, 0):b] ** 2) + 1e-9))
        key = ln["who"]
        was = self.mouth_state.get(key, False)
        is_open = rms > ln["peak_rms"] * (0.55 if was else 0.8)  # hysteresis avoids flicker
        self.mouth_state[key] = is_open
        return is_open

    def frame(self, t: float) -> Image.Image:
        ln = self.line_at(t)
        speaker = ln["who"] if ln else None
        world = self.bg.copy()
        bw, bh = world.size
        for who in DRAW_ORDER:
            if who == speaker:
                emo = ln.get("emo", "neutral")
                mouth = "open" if self.mouth_open(ln, t) else "closed"
                k = 1.0 + (0.025 if mouth == "open" else 0.0)
            else:
                emo = (ln.get("react") if ln else None) or "neutral"
                mouth, k = "closed", 1.0
            breathe = 1.0 + 0.008 * math.sin(t * 2.2 + (0 if who == "bix" else 1.7))
            sp = sprite(who, emo, mouth)
            sw, sh = sp.width, round(sp.height * k * breathe)
            sp = sp.resize((sw, sh), Image.BILINEAR) if sh != sp.height else sp
            c = CAST[who]
            world.alpha_composite(sp, (int(c["cx"] - sw / 2), int(bh + c["bottom_pad"] - sh)))

        # camera: drift toward the speaker and slowly push in during each line
        if ln:
            tx = 0.5 * bw + 0.45 * (CAST[ln["who"]]["cx"] - 0.5 * bw)
            p = ease((t - ln["start"]) / max(ln["end"] - ln["start"], 0.1))
            tz = 1.0 + 0.10 * p + (0.06 if ln.get("emo") in ("shocked", "angry") else 0)
        else:
            tx, tz = 0.5 * bw, 1.0
        target = np.array([tx, bh * 0.56, tz])
        self.cam = target if self.cam is None else self.cam + (target - self.cam) * 0.12
        cx, cy, z = self.cam
        if ln and ln.get("emo") in ("shocked", "angry") and t - ln["start"] < 0.35:
            cx += 9 * math.sin(t * 90)
            cy += 7 * math.cos(t * 77)
        cw, ch = W / z, H / z
        x0 = min(max(cx - cw / 2, 0), bw - cw)
        y0 = min(max(cy - ch / 2, 0), bh - ch)
        img = world.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        return self.overlay(img, t)

    def overlay(self, img: Image.Image, t: float) -> Image.Image:
        """Hook banner, word-by-word captions and the end call to action."""
        img = img.convert("RGBA")
        # hook banner during the first seconds
        if t < 3.2 and self.ep.get("hook"):
            b = render_banner(self.ep["hook"][self.lang])
            pop = 0.85 + 0.15 * ease(t / 0.25)
            b2 = b.resize((int(b.width * pop), int(b.height * pop)), Image.BILINEAR)
            img.alpha_composite(b2, ((W - b2.width) // 2, 170))

        last_end = self.lines[-1]["end"]
        cta_on = t > max(last_end, self.total - 2.5)

        # word-by-word captions
        for c in ([] if cta_on else self.chunks):
            if c[0]["start"] <= t < c[0]["chunk_until"]:
                active = max(i for i, w in enumerate(c) if w["start"] <= t) if t >= c[0]["start"] else 0
                cap = render_caption(tuple(clean_word(w["text"]) for w in c), active)
                pop = 1.0 + 0.18 * (1 - ease((t - c[0]["start"]) / 0.12))
                cap2 = cap.resize((int(cap.width * pop), int(cap.height * pop)), Image.BILINEAR)
                if cap2.width > W - 40:
                    s = (W - 40) / cap2.width
                    cap2 = cap2.resize((int(cap2.width * s), int(cap2.height * s)), Image.BILINEAR)
                img.alpha_composite(cap2, ((W - cap2.width) // 2, CAPTION_Y - cap2.height // 2))
                break

        # call to action at the end
        if cta_on:
            b = render_banner((self.ep.get("cta") or CTA)[self.lang], 92)   # an episode can set its own end card
            img.alpha_composite(b, ((W - b.width) // 2, CAPTION_Y - b.height // 2))
        return img.convert("RGB")


def render_episode(ep_path: Path, lang: str, out: Path, preview_seconds: float | None = None) -> Path:
    ep = json.loads(ep_path.read_text())
    work = ROOT / "build" / ep["id"]
    r = Renderer(ep, lang, work)
    total = min(r.total, preview_seconds) if preview_seconds else r.total
    wav_path = work / f"mix_{lang}.wav"
    pcm = (np.clip(r.audio[: int(total * SR)], -1, 1) * 32767).astype(np.int16)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    out.parent.mkdir(parents=True, exist_ok=True)
    music = ROOT / "assets" / "music" / ep.get("music", "default.mp3")
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav_path)]
    if music.exists():
        cmd += ["-stream_loop", "-1", "-i", str(music), "-filter_complex",
                "[2:a]volume=0.10[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(total * FPS)
    for i in range(n):
        proc.stdin.write(r.frame(i / FPS).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    _loudnorm(out)
    print(f"rendered {out} ({total:.1f}s)")
    return out


def _loudnorm(path):
    """Two-pass loudness normalisation to -14 LUFS / true peak <= -1.5 dBTP (tools/loudnorm2.py)."""
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import loudnorm2
    i, tp = loudnorm2.normalize(str(path))
    print(f"  loudness {i} LUFS / {tp} dBTP -> -14 LUFS")
