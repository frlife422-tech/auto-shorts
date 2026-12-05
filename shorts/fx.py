"""Comedy "beats" planned from the script: emote pop-ups over the heads, zoom punches and sound effects.

One plan feeds both the 3D engine (emotes, punches) and the audio mix (SFX), so picture and sound always agree.
Lines can add their own: "fx": [{"kind": "money", "who": "bix", "at": 0.4}], "sfx": "scratch" or
[{"name": "trombone", "at": 1.2}] ("at" = seconds after the line starts; negative = before it).
"""
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SFX_DIR = ROOT / "assets" / "sfx"
SR = 48000
GAIN = {"hit": 0.5, "whoosh": 0.3, "pop": 0.35, "boing": 0.4, "thud": 0.5, "cash": 0.38,
        "sparkle": 0.3, "gulp": 0.4, "trombone": 0.42, "scratch": 0.45, "riser": 0.3, "ding": 0.35,
        "snore": 0.35, "grunt": 0.35, "clap": 0.55, "pat": 0.45}
MONEY = {"money", "dollars", "dollar", "broke", "rich", "paycheck", "salary", "rent", "bills", "cash", "millionaire",
         "dinheiro", "grana", "rico", "salário", "salario", "pobre", "falido", "aluguel", "contas", "milionário", "milionario"}
OTHER = {"bix": "brutus", "brutus": "bix"}


def _word(w):
    return w["text"].lower().strip(".,!?;:…\"'")


def plan(lines: list, ep: dict) -> dict:
    fx, sfx, punches = [], [], []
    last_fx = {"bix": -9.0, "brutus": -9.0}
    acts = {w: (ep.get("start", {}).get(w, {}) or {}).get("act", "idle") for w in ("bix", "brutus")}
    last_cash = -99.0

    def add_fx(who, kind, t, dur=1.5, force=False):
        if t - last_fx[who] >= (1.0 if force else 2.0):
            fx.append({"who": who, "kind": kind, "t": round(t, 3), "dur": dur})
            last_fx[who] = t
            return True
        return False

    def add_sfx(name, t):
        if (SFX_DIR / f"{name}.mp3").exists():
            sfx.append({"name": name, "t": round(max(t, 0.0), 3)})

    for i, ln in enumerate(lines):
        s, who = ln["start"], ln["who"]
        other = OTHER[who]
        emo, react = ln.get("emo", "neutral"), ln.get("react", "neutral")
        # speaker
        if emo == "shocked":
            add_fx(who, "shock", s + 0.02, force=True)
            add_sfx("hit", s)
            punches.append(s + 0.02)
        elif emo == "angry":
            add_fx(who, "anger", s + 0.12)          # silent: the old steam whistle was grating
        elif emo == "sad" and add_fx(who, "sweat", s + 0.15):
            add_sfx("gulp", s + 0.15)
        # listener reaction
        if react == "shocked" and add_fx(other, "shock", s + 0.35):
            add_sfx("pop", s + 0.35)
        elif react == "angry":
            add_fx(other, "anger", s + 0.4)
        elif react == "sad":
            add_fx(other, "sweat", s + 0.4)
        elif react == "happy" and i % 3 == 0:
            add_fx(other, "heart", s + 0.4)
        # body acts that start on this line (an act carried over from the last line makes no new sound)
        for w, act in ((who, ln.get("act") or "talk"), (other, ln.get("react_act"))):
            if not act or act == acts[w]:
                continue
            acts[w] = act
            if act == "jump":
                for k in range(3):
                    if s + 0.12 + 0.62 * k < ln["end"]:
                        add_sfx("boing", s + 0.12 + 0.62 * k)
            elif act == "flop":
                add_sfx("thud", s + 0.45)
            elif act == "flex" and add_fx(w, "sparkle", s + 0.3):
                add_sfx("sparkle", s + 0.3)
            elif act == "shrug" and add_fx(w, "question", s + 0.2):
                add_sfx("pop", s + 0.2)
            elif act == "facepalm":
                add_fx(w, "sweat", s + 0.4)
            elif act == "curl":
                add_sfx("grunt", s + 0.5)
        # money words -> "$" + cash register (at most every 6 s)
        for w in ln.get("words", []):
            if _word(w) in MONEY and w["start"] - last_cash > 6:
                if add_fx(who, "money", w["start"], force=True):
                    add_sfx("cash", w["start"])
                    last_cash = w["start"]
                break
        # zoom punch on the first shouted word of the line
        for w in ln.get("words", []):
            if "!" in w["text"] and (not punches or w["start"] - punches[-1] >= 1.5):
                punches.append(round(w["start"], 3))
                break
        # explicit extras from the script
        for e in ln.get("fx", []):
            add_fx(e.get("who", who), e["kind"], s + e.get("at", 0.2), e.get("dur", 1.5), force=True)
        extra = ln.get("sfx")
        for e in ([{"name": extra}] if isinstance(extra, str) else extra or []):
            add_sfx(e["name"], s + e.get("at", 0.0))
    if len(lines) > 1:
        add_sfx("whoosh", lines[1]["start"] - 0.15)          # the first cut after the hook
    # one sound at a time: drop anything starting within 0.2 s of a louder one
    sfx.sort(key=lambda e: e["t"])
    kept = []
    for e in sfx:
        if kept and e["t"] - kept[-1]["t"] < 0.2:
            if GAIN.get(e["name"], 0.3) > GAIN.get(kept[-1]["name"], 0.3):
                kept[-1] = e
            continue
        kept.append(e)
    return {"fx": sorted(fx, key=lambda e: e["t"]), "sfx": kept, "punches": sorted(set(punches))}


@lru_cache(maxsize=None)
def load(name: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(SFX_DIR / f"{name}.mp3"), "-f", "f32le",
                          "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def contact_sfx(contacts: list) -> list:
    """Sound cues for touches between the characters (times come from the 3D engine's plan)."""
    out = []
    for c in contacts:
        t, kind = c["t"], c["kind"]
        if kind == "highfive":
            out += [{"name": "whoosh", "t": round(t - 0.18, 3)}, {"name": "clap", "t": round(t - 0.01, 3)}]
        elif kind == "pat":
            out += [{"name": "pat", "t": round(t + d, 3)} for d in (0.0, 0.4)]
        elif kind == "shove":
            out += [{"name": "whoosh", "t": round(t - 0.15, 3)}, {"name": "hit", "t": round(t, 3)},
                    {"name": "thud", "t": round(t + 0.4, 3)}]
    return [e for e in out if (SFX_DIR / f"{e['name']}.mp3").exists()]


def mix(audio: np.ndarray, events: list) -> np.ndarray:
    out = audio.copy()
    for e in events:
        pcm = load(e["name"]) * GAIN.get(e["name"], 0.3)
        a = int(e["t"] * SR)
        if a >= len(out):
            continue
        n = min(len(pcm), len(out) - a)
        out[a:a + n] += pcm[:n]
    return out
