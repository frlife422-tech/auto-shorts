"""Generate royalty-free background loops, one per mood, fully in code (no licences to worry about).

  python tools/make_music.py            -> assets/music/{gym,money,life,chill}.mp3
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 44100
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "music"
rng = np.random.default_rng(7)

NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def env(n, a=0.005, d=0.15, s=0.0, r=0.05):
    t = np.arange(n) / SR
    e = np.where(t < a, t / a, np.exp(-(t - a) / max(d, 1e-4)) * (1 - s) + s)
    tail = int(r * SR)
    if tail and n > tail:
        e[-tail:] *= np.linspace(1, 0, tail)
    return e


def osc(kind, f, n, detune=0.0):
    t = np.arange(n) / SR
    ph = (f * (1 + detune)) * t
    if kind == "sine":
        return np.sin(2 * np.pi * ph)
    if kind == "square":
        return np.sign(np.sin(2 * np.pi * ph)) * 0.6
    if kind == "saw":
        return 2 * (ph % 1) - 1
    if kind == "tri":
        return 2 * np.abs(2 * (ph % 1) - 1) - 1
    raise ValueError(kind)


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):          # simple one-pole, fine for short loops
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def kick(n):
    t = np.arange(n) / SR
    f = 50 + 120 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def snare(n):
    t = np.arange(n) / SR
    return (rng.uniform(-1, 1, n) * 0.7 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t * 18)


def hat(n):
    noise = rng.uniform(-1, 1, n)
    hp = noise - lowpass(noise, 6000)
    return hp * np.exp(-np.arange(n) / SR * 60)


def clap(n):
    t = np.arange(n) / SR
    burst = sum(np.roll(np.exp(-t * 80), int(k * SR)) for k in (0, 0.01, 0.02))
    return rng.uniform(-1, 1, n) * burst * np.exp(-t * 10) * 0.6


def chord_notes(name, octave=4):
    root = NOTE[name.rstrip("m")]
    minor = name.endswith("m")
    base = 12 * (octave + 1) + root
    return [base, base + (3 if minor else 4), base + 7]


def place(buf, sig, at, gain=1.0):
    s = int(at * SR)
    e = min(len(buf), s + len(sig))
    if s < len(buf):
        buf[s:e] += sig[: e - s] * gain


def song(bpm, chords, style, bars=16, lead_scale=None, seed=1):
    r = np.random.default_rng(seed)
    beat = 60 / bpm
    total = bars * 4 * beat
    n = int(total * SR)
    drums, bass, keys, lead = (np.zeros(n) for _ in range(4))
    for bar in range(bars):
        ch = chords[bar % len(chords)]
        notes = chord_notes(ch)
        t0 = bar * 4 * beat
        # drums
        for b in range(4):
            tb = t0 + b * beat
            if style["kick"] == "four" or b in (0, 2) or (style["kick"] == "bounce" and b == 3):
                place(drums, kick(int(0.4 * SR)), tb, 1.0)
            if b in (1, 3):
                place(drums, (clap if style.get("clap") else snare)(int(0.3 * SR)), tb, 0.55)
            for h in range(style.get("hats", 2)):
                place(drums, hat(int(0.08 * SR)), tb + h * beat / style.get("hats", 2), 0.22 if h % 2 else 0.3)
        # bass: root on a rhythm pattern
        for step, length in style["bass"]:
            f = hz(notes[0] - 24 + (12 if step % 2 and style.get("octave_bass") else 0))
            m = int(length * beat * SR)
            sig = osc(style.get("bass_wave", "saw"), f, m) * env(m, d=length * beat * 0.7, s=0.3)
            place(bass, sig, t0 + step * beat / 2, 0.5)
        # keys: chord stabs or pads
        for step in style["stabs"]:
            m = int((beat * 0.45 if style.get("short_keys") else beat * 1.8) * SR)
            sig = sum(osc(style.get("key_wave", "square"), hz(x), m, d) for x in notes for d in (-0.003, 0.003))
            sig *= env(m, d=0.12 if style.get("short_keys") else 0.9, s=0.0 if style.get("short_keys") else 0.4)
            place(keys, sig / 6, t0 + step * beat / 2, 0.5)
        # lead: playful motif from the scale, repeating every 2 bars
        if lead_scale and bar % 4 not in style.get("lead_rest", ()):
            motif_seed = (bar // 2) % 2
            rr = np.random.default_rng(seed * 10 + motif_seed)
            pos = 0.0
            while pos < 4 * beat - 1e-6:
                length = rr.choice([0.5, 0.5, 1.0]) * beat
                if rr.random() > 0.25:
                    deg = lead_scale[rr.integers(len(lead_scale))]
                    m = int(length * 0.9 * SR)
                    sig = osc(style.get("lead_wave", "tri"), hz(notes[0] + deg + 12), m) * env(m, d=length * 0.6, s=0.2)
                    place(lead, sig, t0 + pos, 0.32)
                pos += length
    keys = lowpass(keys, style.get("key_cut", 2500))
    bass = lowpass(bass, 700)
    mix = drums * 0.8 + bass * 0.9 + keys * 0.7 + lead * 0.6
    mix /= np.max(np.abs(mix)) + 1e-9
    return np.tanh(mix * 1.3) * 0.85


MOODS = {
    # gym: fast four-on-the-floor, punchy
    "gym": dict(bpm=126, chords=["Am", "F", "C", "G"], lead_scale=[0, 3, 5, 7, 10],
                style=dict(kick="four", clap=True, hats=4, bass=[(i, 0.45) for i in range(8)], octave_bass=True,
                           stabs=[1, 3, 5, 7], short_keys=True, key_wave="saw", key_cut=3000, lead_rest=(3,))),
    # money: sneaky, bouncy, comic tension
    "money": dict(bpm=104, chords=["Dm", "Dm", "A#", "A"], lead_scale=[0, 3, 5, 6, 7],
                  style=dict(kick="bounce", hats=2, bass=[(0, 0.5), (3, 0.5), (4, 0.5), (6, 0.5)], bass_wave="square",
                             stabs=[1, 5], short_keys=True, key_wave="square", key_cut=1800, lead_wave="square")),
    # life: light and happy
    "life": dict(bpm=112, chords=["C", "G", "Am", "F"], lead_scale=[0, 2, 4, 7, 9],
                 style=dict(kick="half", hats=2, bass=[(0, 1.0), (4, 1.0), (6, 0.5)], bass_wave="tri",
                            stabs=[0, 2, 4, 6], short_keys=True, key_wave="tri", key_cut=4000)),
    # chill: lazy lofi for Bix moments
    "chill": dict(bpm=84, chords=["Fm", "C#", "D#", "C"], lead_scale=[0, 3, 7, 10],
                  style=dict(kick="half", hats=2, bass=[(0, 1.5), (5, 1.0)], bass_wave="sine",
                             stabs=[0, 4], short_keys=False, key_wave="tri", key_cut=1400, lead_rest=(1, 3))),
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, cfg in MOODS.items():
        audio = song(cfg["bpm"], cfg["chords"], cfg["style"], bars=16, lead_scale=cfg["lead_scale"], seed=len(name))
        wav = OUT / f"{name}.wav"
        with wave.open(str(wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes((audio * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-b:a", "160k", str(OUT / f"{name}.mp3")],
                       check=True)
        wav.unlink()
        print("wrote", OUT / f"{name}.mp3", f"{len(audio) / SR:.1f}s")
