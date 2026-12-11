"""A/B voice test: render the same lines with the free Kokoro TTS (several voices) so they can be
compared with the ElevenLabs takes already saved in voices/0015. Output: build/voicetest/*.mp3"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro import KPipeline

OUT = Path("build/voicetest"); OUT.mkdir(parents=True, exist_ok=True)
ep = json.loads(Path("episodes/0015.json").read_text())
lines = ep["lines"][:6]
NARR = {
    "en": "Bix had one rule: never work out. So when Brutus hid the TV remote inside a dumbbell, Bix did the only logical thing. He moved out. To the moon.",
    "pt": "O Bix tinha uma regra: nunca malhar. Aí o Brutus escondeu o controle da TV dentro de um haltere, e o Bix fez a única coisa lógica. Se mudou. Pra Lua.",
}
# candidate voices per language: (voice, speed)
CAND = {
    "en": {"bix": [("am_puck", 1.1), ("am_echo", 1.1), ("am_liam", 1.1), ("am_adam", 1.05)],
           "brutus": [("am_fenrir", 0.95), ("am_onyx", 0.95), ("am_michael", 0.95), ("bm_george", 0.95)],
           "narr": [("am_michael", 1.0), ("bm_fable", 1.0), ("bm_george", 1.0), ("af_heart", 1.0)]},
    "pt": {"bix": [("pm_alex", 1.15), ("pm_santa", 1.15)],
           "brutus": [("pm_santa", 0.92), ("pm_alex", 0.9)],
           "narr": [("pm_alex", 1.0), ("pf_dora", 1.0), ("pm_santa", 1.0)]},
}
pipes = {}
def pipe(voice):
    code = {"a": "a", "b": "b", "p": "p"}[voice[0]]
    if code not in pipes: pipes[code] = KPipeline(lang_code=code)
    return pipes[code]

def say(text, voice, speed):
    chunks = [a for _, _, a in pipe(voice)(text, voice=voice, speed=speed)]
    return np.concatenate([np.asarray(c) for c in chunks])

GAP = np.zeros(int(24000 * 0.25), dtype=np.float32)
def save(name, audio):
    wav = OUT / f"{name}.wav"; sf.write(wav, audio, 24000)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-b:a", "96k", str(OUT / f"{name}.mp3")], check=True)
    wav.unlink()

for lang in ("en", "pt"):
    for who in ("bix", "brutus"):
        mine = [l[lang] for l in lines if l["who"] == who]
        for voice, speed in CAND[lang][who]:
            save(f"{lang}_{who}_{voice}", np.concatenate(sum([[say(t, voice, speed), GAP] for t in mine], [])))
            print("ok", lang, who, voice, flush=True)
    for voice, speed in CAND[lang]["narr"]:
        save(f"{lang}_narrator_{voice}", say(NARR[lang], voice, speed)); print("ok", lang, "narr", voice, flush=True)
    # one full dialogue with the first-choice pair, same lines as the ElevenLabs take
    b, r = CAND[lang]["bix"][0], CAND[lang]["brutus"][0]
    seq = []
    for l in lines:
        v, s = b if l["who"] == "bix" else r
        seq += [say(l[lang], v, s), GAP]
    save(f"{lang}_DIALOGUE_kokoro", np.concatenate(seq))
print("done")
