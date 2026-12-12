"""3D renderer: the Three.js blocky world (engine3d/) + the same captions, hook and CTA as the 2.5D renderer."""
import io
import json
import os
import struct
import subprocess
import threading
import time
import wave
from pathlib import Path

import numpy as np
from PIL import Image

from . import fx as fxplan
from .render import FPS, H, ROOT, SR, W, Renderer, _loudnorm

ENGINE = ROOT / "engine3d"


def mouth_tracks(lines, audio, total):
    """Per-frame mouth openness (0..1) for each character, from the loudness of their own lines."""
    n = int(total * FPS) + 1
    tracks = {"bix": np.zeros(n, np.float32), "brutus": np.zeros(n, np.float32)}
    win = int(0.04 * SR)
    for ln in lines:
        f0, f1 = int(ln["start"] * FPS), min(int(ln["end"] * FPS) + 1, n)
        rms = np.array([np.sqrt(np.mean(audio[max(int(i / FPS * SR) - win, 0):int(i / FPS * SR) + win] ** 2) + 1e-12)
                        for i in range(f0, f1)])
        if not len(rms):
            continue
        ref = np.quantile(rms, 0.85) + 1e-6
        raw = np.clip((rms / ref - 0.25) / 0.75, 0, 1)
        out, v = np.zeros_like(raw), 0.0
        for i, x in enumerate(raw):
            v = x if x > v else v * 0.55 + x * 0.45      # fast open, softer close
            out[i] = v
        tracks[ln["who"]][f0:f1] = np.maximum(tracks[ln["who"]][f0:f1], out)
    return {k: [round(float(x), 3) for x in v] for k, v in tracks.items()}


def _worker(tl_path: Path, f0: int, f1: int, frames: list, done: threading.Event, errors: list):
    proc = subprocess.Popen(["node", str(ENGINE / "render.mjs"), str(tl_path), str(f0), str(f1)],
                            stdout=subprocess.PIPE)
    read = proc.stdout.read
    for _ in range(f0, f1):
        head = read(4)
        if len(head) < 4:
            break
        (size,) = struct.unpack("<I", head)
        frames.append(read(size))
    if proc.wait() != 0 or len(frames) != f1 - f0:
        errors.append(f"3D worker {f0}-{f1} failed")
    done.set()


def frames_3d(tl_path: Path, f0: int, f1: int, workers: int | None = None):
    """Yield PIL frames in order; several headless Chromium workers render consecutive chunks in parallel."""
    if not (ENGINE / "node_modules").exists():
        subprocess.run(["npm", "ci", "--silent"], cwd=ENGINE, check=True)
    workers = workers or int(os.environ.get("RENDER_WORKERS", min(4, os.cpu_count() or 1)))
    workers = max(1, min(workers, (f1 - f0) // 30 or 1))
    bounds = [f0 + (f1 - f0) * k // workers for k in range(workers + 1)]
    chunks = []
    for k in range(workers):
        c = {"frames": [], "done": threading.Event()}
        c["thread"] = threading.Thread(target=_worker, daemon=True,
                                       args=(tl_path, bounds[k], bounds[k + 1], c["frames"], c["done"], errors := []))
        c["errors"] = errors
        c["thread"].start()
        chunks.append(c)
    for k, c in enumerate(chunks):
        i, n = 0, bounds[k + 1] - bounds[k]
        while i < n:
            if i < len(c["frames"]):
                data, c["frames"][i] = c["frames"][i], None     # free memory as we go
                yield Image.open(io.BytesIO(data)).convert("RGB")
                i += 1
            elif c["done"].is_set():
                raise RuntimeError("; ".join(c["errors"]) or "3D worker stopped early")
            else:
                time.sleep(0.02)
        c["thread"].join()
        if c["errors"]:
            raise RuntimeError("; ".join(c["errors"]))


def render_episode_3d(ep_path: Path, lang: str, out: Path, preview_seconds: float | None = None,
                      start_seconds: float = 0.0) -> Path:
    ep = json.loads(ep_path.read_text())
    work = ROOT / "build" / ep["id"]
    r = Renderer(ep, lang, work)
    total = min(r.total, start_seconds + preview_seconds) if preview_seconds else r.total

    beats = fxplan.plan(r.lines, ep)
    tl = {
        "fps": FPS, "total": r.total, "variant": 0 if lang == "en" else 1,
        "set": ep.get("set", "apartment"),
        "start": ep.get("start", {}),
        "lines": [{k: v for k, v in ln.items() if k not in ("words", "wav", "en", "pt")} for ln in r.lines],
        "mouth": mouth_tracks(r.lines, r.audio, r.total),
        # times of every spoken "huss" (push-up reps sync to them)
        "beats": {who: [round(w["start"], 3) for ln in r.lines if ln["who"] == who for w in ln["words"]
                        if w["text"].lower().strip(".,!?") in ("huss", "huz")] for who in ("bix", "brutus")},
        "fx": beats["fx"],
        "punches": beats["punches"],
    }
    tl_path = work / f"timeline_{lang}.json"
    tl_path.write_text(json.dumps(tl))
    # sounds for physical contacts, timed by the engine's own movement plan (it knows when hands meet)
    plan = json.loads(subprocess.run(["node", str(ENGINE / "render.mjs"), str(tl_path), "plan"],
                                     capture_output=True, text=True, check=True).stdout or "{}")
    beats["sfx"] += fxplan.contact_sfx(plan.get("contacts", []))

    a0, a1 = int(start_seconds * SR), int(total * SR)
    wav_path = work / f"mix_{lang}.wav"
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        voice_sfx = fxplan.mix(r.audio, beats["sfx"])
        wf.writeframes((np.clip(voice_sfx[a0:a1], -1, 1) * 32767).astype(np.int16).tobytes())

    out.parent.mkdir(parents=True, exist_ok=True)
    music = ROOT / "assets" / "music" / ep.get("music", "default.mp3")
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav_path)]
    if music.exists():
        # the music sits higher now, but ducks under every word and sound effect (sidechain compression)
        vol = 1.8 * ep.get("music_volume", 0.11)
        cmd += ["-stream_loop", "-1", "-i", str(music), "-filter_complex",
                "[1:a]asplit=2[v][sc];"
                f"[2:a]volume={vol}[m0];[m0][sc]sidechaincompress=threshold=0.015:ratio=6:attack=20:release=400[md];"
                f"[md]afade=t=out:st={max(total - start_seconds - 1.5, 0)}:d=1.5[m];"
                "[v][m]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    cmd += ["-c:v", "libx264", "-preset", os.environ.get("X264_PRESET", "medium"), "-crf", "19",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    f0, f1 = int(start_seconds * FPS), int(total * FPS)
    for i, img in enumerate(frames_3d(tl_path, f0, f1), start=f0):
        enc.stdin.write(r.overlay(img, i / FPS).convert("RGB").tobytes())
        if i % 150 == 0:
            print(f"  frame {i}/{f1}", flush=True)
    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    _loudnorm(out)
    print(f"rendered {out} ({total - start_seconds:.1f}s)")
    return out
