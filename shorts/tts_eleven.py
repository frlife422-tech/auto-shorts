"""Natural voices through the ElevenLabs API (used when ELEVENLABS_API_KEY is set), with word timings.

Voice ids per character/language live in assets/voices.json, e.g.
  {"en": {"bix": "<voice id>", "brutus": "<voice id>"}, "pt": {...}}
"""
import base64
import json
import os
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.elevenlabs.io/v1"
MODEL = os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2")
# Per character delivery: Bix is lazy and loose, Brutus is loud and punchy.
SETTINGS = {
    "bix": {"stability": 0.35, "similarity_boost": 0.8, "style": 0.45, "use_speaker_boost": True},
    "brutus": {"stability": 0.3, "similarity_boost": 0.8, "style": 0.65, "use_speaker_boost": True},
}


def available() -> bool:
    """A key in ELEVENLABS_API_KEY, or ELEVENLABS_VIA_PROXY=1 when a network secret adds the key header."""
    has_key = bool(os.environ.get("ELEVENLABS_API_KEY")) or os.environ.get("ELEVENLABS_VIA_PROXY") == "1"
    return has_key and (ROOT / "assets" / "voices.json").exists()


def _headers() -> dict:
    h = {"Content-Type": "application/json"}
    if os.environ.get("ELEVENLABS_API_KEY"):
        h["xi-api-key"] = os.environ["ELEVENLABS_API_KEY"]
    return h


def _words_from_alignment(al: dict) -> list[dict]:
    words, cur, start, end = [], "", None, None
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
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


def speak(text: str, lang: str, who: str, out_dir: Path, idx: int) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    mp3, wav, meta = (out_dir / f"{idx:03d}.{e}" for e in ("mp3", "wav", "json"))
    voice = json.loads((ROOT / "assets" / "voices.json").read_text())[lang][who]
    key = f"eleven:{MODEL}:{voice}:{text}"
    if meta.exists() and wav.exists():
        cached = json.loads(meta.read_text())
        if cached.get("key") == key:
            return cached
    body = json.dumps({"text": text, "model_id": MODEL, "voice_settings": SETTINGS[who],
                       **({"language_code": lang} if MODEL.startswith("eleven_flash") or "turbo" in MODEL else {})})
    req = urllib.request.Request(f"{API}/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
                                 data=body.encode(), method="POST",
                                 headers=_headers())
    with urllib.request.urlopen(req, timeout=120) as r:
        res = json.loads(r.read())
    mp3.write_bytes(base64.b64decode(res["audio_base64"]))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp3), "-ac", "1", "-ar", "48000", str(wav)],
                   check=True)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]).decode())
    words = _words_from_alignment(res.get("alignment") or res["normalized_alignment"])
    data = {"key": key, "text": text, "wav": str(wav), "words": words, "duration": dur}
    meta.write_text(json.dumps(data, ensure_ascii=False))
    return data
