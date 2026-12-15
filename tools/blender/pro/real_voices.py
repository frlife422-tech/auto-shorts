"""Real (paid) voices for an episode through ElevenLabs, in the format scene.py reads (voices/<EP>/<lang>/NNN.*).

    ELEVENLABS_VIA_PROXY=1 python3 real_voices.py <EP> [en|pt ...]
Spends ElevenLabs characters: only run it once the owner has approved the script and the spend. Cached per line
(text + voice + settings), so a re-run only pays for lines that changed.
"""
import json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from shorts import tts_eleven


def main(ep_id, langs):
    p = ROOT / 'episodes' / f'{ep_id}.json'
    if not p.exists(): p = ROOT / 'episodes' / 'pilots' / f'{ep_id}.json'
    ep = json.loads(p.read_text())
    for lang in langs:
        d = ROOT / 'voices' / ep_id / lang; tot = 0.0
        for i, l in enumerate(ep['lines']):
            r = tts_eleven.speak(l[lang], lang, l['who'], d, i, l.get('emo', 'neutral'), l.get('tag'))
            tot += r['duration']; print(ep_id, lang, i, l['who'], round(r['duration'], 2), 's', r['text'][:60], flush=True)
        print(ep_id, lang, 'speech total', round(tot, 1), 's')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:] or ['en', 'pt'])
