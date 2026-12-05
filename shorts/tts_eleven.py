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
# default performance tag per emotion (a line can override it with "tag", or "" for none)
EMO_TAGS = {
    "bix": {"happy": "[excited]", "angry": "[annoyed]", "shocked": "[surprised]", "sad": "[sighs]", "neutral": ""},
    "brutus": {"happy": "[excited]", "angry": "[shouting]", "shocked": "[shocked]", "sad": "[sad]", "neutral": ""},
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


def speak(text: str, lang: str, who: str, out_dir: Path, idx: int, emo: str = "neutral", tag: str | None = None) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    if MODEL == "eleven_v3":
        tag = EMO_TAGS[who].get(emo, "") if tag is None else tag
        text = f"{tag} {text}".strip() if tag and not text.startswith("[") else text
    mp3, wav, meta = (out_dir / f"{idx:03d}.{e}" for e in ("mp3", "wav", "json"))
    voice = json.loads((ROOT / "assets" / "voices.json").read_text())[lang][who]
    key = f"eleven:{MODEL}:{voice}:{text}"
    if meta.exists() and wav.exists():
        cached = json.loads(meta.read_text())
        if cached.get("key") == key:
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
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp3), "-ac", "1", "-ar", "48000", str(wav)],
                   check=True)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]).decode())
    words = _words_from_alignment(res.get("alignment") or res["normalized_alignment"])
    data = {"key": key, "text": text, "wav": str(wav), "words": words, "duration": dur}
    meta.write_text(json.dumps(data, ensure_ascii=False))
    return data
