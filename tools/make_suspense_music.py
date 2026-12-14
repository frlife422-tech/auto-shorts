"""Original comedy-mystery bed (sneaky pizzicato bass walk, soft clock tick, low drone, a boom every 4 bars), made
from scratch so there are no rights issues. Writes assets/music/suspense.mp3 (48 s, loops cleanly on the bar).
Usage: python3 tools/make_suspense_music.py"""
import numpy as np, os, subprocess, wave
SR = 44100; BPM = 96; BEAT = 60 / BPM; BARS = 19; N = int(SR * BEAT * 4 * BARS)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
t = np.arange(N) / SR; out = np.zeros(N)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
rng = np.random.default_rng(7)


def pluck(f, dur, amp):   # pizzicato: Karplus-Strong string
    n = int(SR * dur); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); y = np.zeros(n)
    for i in range(n):
        y[i] = buf[i % p]; buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.994
    return amp * y * np.exp(-np.arange(n) / SR * 5)


def add(sig, at):
    i = int(at * SR); j = min(N, i + len(sig)); out[i:j] += sig[:j - i]


# bass walk, 8th notes with rests (A minor, chromatic approach), two-bar phrase with a variation every 4 bars
A = [45, None, 48, None, 50, 51, 52, None, 45, None, 48, None, 52, 51, 50, None]
B = [45, None, 45, 48, None, 50, None, 51, 52, None, 55, 54, 53, 52, None, None]
for bar in range(0, BARS - 1, 2):
    ph = B if bar % 8 == 6 else A
    for k, m in enumerate(ph):
        if m is None: continue
        add(pluck(hz(m), 0.5, 0.55 if k % 4 == 0 else 0.4), (bar * 4 + k * 0.5) * BEAT)
# high pizzicato answers on beat 4 of every other bar
for bar in range(1, BARS - 1, 2):
    for k, m in enumerate([76, 75, 72]):
        add(pluck(hz(m), 0.35, 0.18), (bar * 4 + 3 + k * 0.25) * BEAT)
# clock tick on every beat (filtered noise click), tock on the off-beat quieter
for b in range(BARS * 4):
    for off, amp in ((0, 0.12), (0.5, 0.06)):
        n = int(SR * 0.03); cl = rng.uniform(-1, 1, n) * np.exp(-np.arange(n) / SR * 260)
        cl = np.diff(np.concatenate([[0], cl])); add(amp * cl, (b + off) * BEAT)
# low drone (A1 + E2), slow swell, and a soft boom every 4 bars
dr = 0.07 * (np.sin(2 * np.pi * hz(33) * t) + 0.6 * np.sin(2 * np.pi * hz(40) * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * t / (BEAT * 16)))
out += dr
for bar in range(0, BARS - 1, 4):
    n = int(SR * 1.4); tt = np.arange(n) / SR
    add(0.5 * np.sin(2 * np.pi * (55 - 20 * tt) * tt) * np.exp(-tt * 3.5), bar * 4 * BEAT)
# last bar: fade so the loop seam is soft
fade = int(SR * BEAT * 4); out[-fade:] *= np.linspace(1, 0, fade); out[:2000] *= np.linspace(0, 1, 2000)
out = out / np.max(np.abs(out)) * 0.8
tmp = os.path.join(ROOT, 'build', 'suspense.wav'); os.makedirs(os.path.dirname(tmp), exist_ok=True)
with wave.open(tmp, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
dst = os.path.join(ROOT, 'assets', 'music', 'suspense.mp3')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', 'loudnorm=I=-20:TP=-2', '-ar', '44100', '-ac', '1', '-b:a', '128k', dst], check=True)
print('wrote', dst, round(N / SR, 1), 's')
