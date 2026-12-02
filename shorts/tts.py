"""Free text-to-speech with word timings (Microsoft Edge voices via edge-tts)."""
import asyncio
import json
import os
import subprocess
from pathlib import Path

import edge_tts

# Voice casting per language. pitch/rate give each character a distinct sound.
VOICES = {
    "en": {
        "bix": {"voice": "en-US-BrianNeural", "pitch": "+12Hz", "rate": "+4%"},
        "brutus": {"voice": "en-US-ChristopherNeural", "pitch": "-6Hz", "rate": "+10%"},
    },
    "pt": {
        "bix": {"voice": "pt-BR-AntonioNeural", "pitch": "+18Hz", "rate": "+6%"},
        "brutus": {"voice": "pt-BR-AntonioNeural", "pitch": "-14Hz", "rate": "+8%"},
    },
}


async def _speak(text: str, cfg: dict, mp3: Path) -> list[dict]:
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    comm = edge_tts.Communicate(text, cfg["voice"], pitch=cfg["pitch"], rate=cfg["rate"],
                                boundary="WordBoundary", proxy=proxy)
    words = []
    with open(mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({"text": chunk["text"],
                              "start": chunk["offset"] / 1e7,
                              "end": (chunk["offset"] + chunk["duration"]) / 1e7})
    return words


def speak(text: str, lang: str, who: str, out_dir: Path, idx: int) -> dict:
    """Synthesize one line -> {'wav': path, 'words': [...], 'duration': s}. Cached on disk."""
    out_dir.mkdir(parents=True, exist_ok=True)
    mp3, wav, meta = (out_dir / f"{idx:03d}.{e}" for e in ("mp3", "wav", "json"))
    if meta.exists() and wav.exists():
        cached = json.loads(meta.read_text())
        if cached.get("text") == text:
            return cached
    words = asyncio.run(_speak(text, VOICES[lang][who], mp3))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp3), "-ac", "1", "-ar", "48000", str(wav)],
                   check=True)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]).decode())
    data = {"text": text, "wav": str(wav), "words": words, "duration": dur}
    meta.write_text(json.dumps(data, ensure_ascii=False))
    return data
