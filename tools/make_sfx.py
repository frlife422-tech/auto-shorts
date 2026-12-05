"""Generate the sound-effect library once with the ElevenLabs sound-generation API -> assets/sfx/<name>.mp3.

  python tools/make_sfx.py            # only the missing ones
  python tools/make_sfx.py boing      # (re)make one
Needs ELEVENLABS_API_KEY (or ELEVENLABS_VIA_PROXY=1 in a cloud session). Costs a few hundred credits in total.
"""
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from shorts.tts_eleven import API, _headers, _ssl  # noqa: E402

OUT = ROOT / "assets" / "sfx"
# name: (prompt, seconds)
SFX = {
    "whoosh": ("fast cartoon whoosh swipe, clean, no music", 0.6),
    "pop": ("short cartoon bubble pop, cute, crisp", 0.5),
    "boing": ("cartoon spring boing jump sound effect", 0.8),
    "thud": ("cartoon body falling flat on a wooden floor, heavy comedic thud", 0.8),
    "hit": ("punchy comedic bass drop impact hit, short, dramatic", 1.0),
    "scratch": ("vinyl record scratch stop, comedy", 0.8),
    "cash": ("cash register ka-ching with coins", 1.0),
    "ding": ("bright single bell ding, idea moment", 0.8),
    "trombone": ("sad trombone wah wah wah waah, comedy fail", 2.2),
    "gulp": ("cartoon nervous gulp swallow", 0.6),
    "snore": ("cartoon lazy snore, one breath", 1.6),
    "riser": ("short cartoon suspense riser build-up whoosh", 1.2),
    "sparkle": ("magical sparkle chime twinkle, short", 0.8),
    "grunt": ("strong man effort grunt lifting a weight, cartoon", 0.7),
    "clap": ("two hands meeting in a loud crisp high five slap, single hit, no voices", 0.5),
    "pat": ("soft friendly pat on the shoulder, hand on a cotton t-shirt, single muffled tap", 0.5),
}


def make(name: str):
    prompt, secs = SFX[name]
    body = json.dumps({"text": prompt, "duration_seconds": secs, "prompt_influence": 0.6}).encode()
    req = urllib.request.Request(f"{API}/sound-generation?output_format=mp3_44100_128", data=body,
                                 headers=_headers(), method="POST")
    with urllib.request.urlopen(req, context=_ssl(), timeout=120) as r:
        (OUT / f"{name}.mp3").write_bytes(r.read())
    print("made", name)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    names = sys.argv[1:] or [n for n in SFX if not (OUT / f"{n}.mp3").exists()]
    for n in names:
        make(n)
