"""Natural voices through the ElevenLabs API (used when ELEVENLABS_API_KEY is set), with word timings.

Voice ids per character/language live in assets/voices.json, e.g.
  {"en": {"bix": "<voice id>", "brutus": "<voice id>"}, "pt": {...}}
"""
import base64
import json
import os
import ssl
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.elevenlabs.io/v1"
MODEL = os.environ.get("ELEVENLABS_MODEL", "eleven_v3")
# Per character delivery: Bix is lazy and loose, Brutus is loud and punchy.
SETTINGS = {
    "bix": {"stability": 0.35, "similarity_boost": 0.8, "style": 0.45, "use_speaker_boost": True},
    "brutus": {"stability": 0.3, "similarity_boost": 0.8, "style": 0.65, "use_speaker_boost": True},
}
# eleven_v3 only takes stability 0.0 (creative), 0.5 (natural) or 1.0 (robust) and acts out [audio tags]
V3_SETTINGS = {"bix": {"stability": 0.5, "similarity_boost": 0.8}, "brutus": {"stability": 0.5, "similarity_boost": 0.8}}
# playback speed per language/character, pitch kept (atempo). The PT Bix voice (Joao Pedro) drawled: 12 chars/s vs
# Brutus' 13.6; the owner asked for it faster (2026-12-05)
TEMPO = {"pt": {"bix": 1.15}}
# silences inside a line longer than this (s) are cut down to it: the same voice also left ~1 s gaps between short
# sentences ("Ta. Uma flexao. Pela pizza.")
MAX_GAP = {"pt": {"bix": 0.22}}
# everyone else: no pause inside a line longer than this (owner, 2026-12-06: lines must feel almost continuous)
DEFAULT_MAX_GAP = 0.25
# default performance tag per emotion (a line can override it with "tag", or "" for none)
EMO_TAGS = {
    "bix": {"happy": "[excited]", "angry": "[annoyed]", "shocked": "[surprised]", "sad": "[sighs]", "neutral": "",
            "tired": "[deadpan]", "smug": "[sarcastic]", "scheming": "[mischievously]", "panic": "[nervous]",
            "shock_x": "[surprised]", "suspicious": "[curious]"},
    "brutus": {"happy": "[excited]", "angry": "[shouting]", "shocked": "[shocked]", "sad": "[sad]", "neutral": "",
               "rage": "[shouting]", "shock_x": "[shocked]", "panic": "[panicked]", "suspicious": "[dramatic]", "smug": "[proud]"},
}


def available() -> bool:
    """A key in ELEVENLABS_API_KEY, or ELEVENLABS_VIA_PROXY=1 when a network secret adds the key header."""
    has_key = bool(os.environ.get("ELEVENLABS_API_KEY")) or os.environ.get("ELEVENLABS_VIA_PROXY") == "1"
    return has_key and (ROOT / "assets" / "voices.json").exists()


def _ssl():
    """Trust the session proxy's CA when one is configured (cloud sessions); default trust store otherwise."""
    paths = [os.environ.get("SSL_CERT_FILE")]
    if os.environ.get("ELEVENLABS_VIA_PROXY") == "1":
        paths.append("/root/.ccr/ca-bundle.crt")
    for path in paths:
        try:
            if path and Path(path).is_file():
                return ssl.create_default_context(cafile=path)
        except OSError:          # e.g. no permission to look inside /root on a CI runner
            continue
    return ssl.create_default_context()


def _headers() -> dict:
    h = {"Content-Type": "application/json"}
    if os.environ.get("ELEVENLABS_API_KEY"):
        h["xi-api-key"] = os.environ["ELEVENLABS_API_KEY"]
    return h


def _words_from_alignment(al: dict) -> list[dict]:
    """Group character timings into words, skipping [audio tags] so they never show in captions."""
    words, cur, start, end, depth = [], "", None, None, 0
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch == "[":
            depth += 1
            continue
        if ch == "]":
            depth = max(depth - 1, 0)
            continue
        if depth:
            continue
        if ch.isspace():
            if cur:
                words.append({"text": cur, "start": start, "end": end})
            cur, start = "", None
            continue
        if start is None:
            start = s
        cur += ch
        end = e
    if cur:
        words.append({"text": cur, "start": start, "end": end})
    return words


def _tighten(wav: Path, words: list, max_gap: float) -> list:
    """Shorten every pause inside the clip to max_gap seconds (rewrites the wav) and move the word timings with it."""
    import wave
    import numpy as np
    with wave.open(str(wav)) as f:
        sr, pcm = f.getframerate(), np.frombuffer(f.readframes(f.getnframes()), np.int16)
    hop = sr // 100                                   # 10 ms frames
    n = len(pcm) // hop
    if n < 10:
        return words
    rms = np.sqrt(np.mean(pcm[:n * hop].astype(np.float32).reshape(n, hop) ** 2, axis=1))
    quiet = rms < max(rms.max() * 0.03, 60)           # ~ -30 dB below the loudest part
    keep = int(max_gap * 100)
    cuts, i = [], 0                                   # (start_frame, frames_removed)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if i > 0 and j < n and j - i > keep:      # inner pause -> max_gap
                cuts.append((i + keep // 2, j - i - keep))
            elif (i == 0 or j == n) and j - i > 5:     # lead-in / tail -> 50 ms
                cuts.append((i if i == 0 else i + 5, j - i - 5))
            i = j
        else:
            i += 1
    if not cuts:
        return words
    mask = np.ones(len(pcm), bool)
    for a, k in cuts:
        mask[a * hop:(a + k) * hop] = False
    with wave.open(str(wav), "wb") as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(sr)
        f.writeframes(pcm[mask].tobytes())

    def remap(t):
        out = t
        for a, k in cuts:
            a_s, k_s = a / 100, k / 100
            if t >= a_s + k_s:
                out -= k_s
            elif t > a_s:
                out -= t - a_s
        return out
    return [{**w, "start": round(remap(w["start"]), 3), "end": round(remap(w["end"]), 3)} for w in words]


def speak(text: str, lang: str, who: str, out_dir: Path, idx: int, emo: str = "neutral", tag: str | None = None) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    if MODEL == "eleven_v3":
        tag = EMO_TAGS[who].get(emo, "") if tag is None else tag
        text = f"{tag} {text}".strip() if tag and not text.startswith("[") else text
    mp3, wav, meta = (out_dir / f"{idx:03d}.{e}" for e in ("mp3", "wav", "json"))
    voice = json.loads((ROOT / "assets" / "voices.json").read_text())[lang][who]
    tempo = TEMPO.get(lang, {}).get(who, 1.0)
    max_gap = MAX_GAP.get(lang, {}).get(who, DEFAULT_MAX_GAP)
    key = f"eleven:{MODEL}:{voice}:{text}" + (f":x{tempo}" if tempo != 1.0 else "") + (f":g{max_gap}" if max_gap else "")
    if meta.exists() and (wav.exists() or mp3.exists()):
        cached = json.loads(meta.read_text())
        if cached.get("key") == key:
            if not wav.exists():      # voices kept in the repo (voices/) ship as mp3 + json: rebuild the wav the same way
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp3), "-ac", "1", "-ar", "48000",
                                *(["-af", f"atempo={tempo}"] if tempo != 1.0 else []), str(wav)], check=True)
                if max_gap:
                    _tighten(wav, [], max_gap)
            cached["wav"] = str(wav)
            return cached
    settings = V3_SETTINGS[who] if MODEL == "eleven_v3" else SETTINGS[who]
    body = json.dumps({"text": text, "model_id": MODEL, "voice_settings": settings,
                       **({"language_code": lang} if MODEL in ("eleven_v3", "eleven_flash_v2_5", "eleven_turbo_v2_5") else {})})
    req = urllib.request.Request(f"{API}/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
                                 data=body.encode(), method="POST",
                                 headers=_headers())
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180, context=_ssl()) as r:
                res = json.loads(r.read())
            break
        except urllib.error.HTTPError as err:
            detail = err.read().decode(errors="replace")[:300]
            if err.code in (429, 500, 502, 503) and attempt < 3:
                time.sleep(5 * (attempt + 1))
                continue
            raise RuntimeError(f"ElevenLabs {err.code}: {detail}") from err
    mp3.write_bytes(base64.b64decode(res["audio_base64"]))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp3), "-ac", "1", "-ar", "48000",
                    *(["-af", f"atempo={tempo}"] if tempo != 1.0 else []), str(wav)], check=True)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]).decode())
    words = _words_from_alignment(res.get("alignment") or res["normalized_alignment"])
    if tempo != 1.0:
        words = [{**w, "start": w["start"] / tempo, "end": w["end"] / tempo} for w in words]
    if max_gap:
        words = _tighten(wav, words, max_gap)
        dur = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]).decode())
    data = {"key": key, "text": text, "wav": str(wav), "words": words, "duration": dur}
    meta.write_text(json.dumps(data, ensure_ascii=False))
    return data
