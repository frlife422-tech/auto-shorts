"""Paid ElevenLabs voices for a v2 (beat-based) episode: episodes/v2/<EP>.json -> voices/v2/<EP>/<lang>/NNN.*

    ELEVENLABS_VIA_PROXY=1 python3 voices_v2.py <EP> pt
Only run with the owner's approval of the spend. Cached per line (text + voice + settings): a re-run pays only
for changed lines. Fails if a line's trigger word is missing from the returned word timestamps.
"""
import json, re, sys, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from shorts import tts_eleven


def norm(w):
    w = unicodedata.normalize('NFKD', w).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', w)


def lines(ep):
    return [dict(l, beat=b['id']) for b in ep['beats'] for l in b['lines']]


def main(ep_id, langs):
    ep = json.loads((ROOT / 'episodes' / 'v2' / f'{ep_id}.json').read_text())
    bad = []
    for lang in langs:
        d = ROOT / 'voices' / 'v2' / ep_id / lang; tot = 0.0
        for i, l in enumerate(lines(ep)):
            r = tts_eleven.speak(l[lang], lang, l['who'], d, i, l.get('emo', 'neutral'), l.get('tag'))
            tot += r['duration']
            trig = norm(l['trigger'][lang]); hit = [w for w in r['words'] if norm(w['text']) == trig]
            print(ep_id, lang, i, 'beat', l['beat'], l['who'], round(r['duration'], 2), 's', r['text'][:60],
                  '| trigger', l['trigger'][lang], '@', hit[0]['start'] if hit else 'MISSING', flush=True)
            if not hit: bad.append((lang, i, l['trigger'][lang]))
        print(ep_id, lang, 'speech total', round(tot, 1), 's')
    if bad: sys.exit(f'trigger words missing from the timestamps: {bad}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:] or ['pt'])
