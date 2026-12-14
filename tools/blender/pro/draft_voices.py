"""Free draft voices (Microsoft Edge TTS) for testing a new script in the engine before any paid voice is recorded.

    python3 draft_voices.py <EP> [en|pt ...]
Writes build/draft_voices/<EP>/<lang>/NNN.{mp3,wav,json} in the same format as voices/ (duration + word timings).
Render with VOICES=build/draft_voices to use them. Drafts are only for blocking, timing and stills: never published.
"""
import asyncio, json, os, subprocess, sys
import certifi
if os.environ.get('SSL_CERT_FILE'):   # behind a TLS-inspecting proxy edge_tts must trust its CA (it pins certifi's bundle)
    certifi.where = lambda: os.environ['SSL_CERT_FILE']
import edge_tts
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
VOICE = {'en': {'bix': ('en-US-AndrewNeural', '+8%', '-2Hz'), 'brutus': ('en-US-GuyNeural', '+4%', '-12Hz')},
         'pt': {'bix': ('pt-BR-AntonioNeural', '+8%', '+0Hz'), 'brutus': ('pt-BR-AntonioNeural', '+2%', '-14Hz')}}


async def one(text, voice, rate, pitch, mp3):
    c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary='WordBoundary'); words = []
    with open(mp3, 'wb') as f:
        async for ch in c.stream():
            if ch['type'] == 'audio': f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                s = ch['offset'] / 1e7; words.append(dict(text=ch['text'], start=round(s, 3), end=round(s + ch['duration'] / 1e7, 3)))
    return words


def main(ep_id, langs):
    p = os.path.join(ROOT, 'episodes', f'{ep_id}.json')
    if not os.path.exists(p): p = os.path.join(ROOT, 'episodes', 'pilots', f'{ep_id}.json')
    ep = json.load(open(p))
    for lang in langs:
        d = os.path.join(ROOT, 'build', 'draft_voices', ep_id, lang); os.makedirs(d, exist_ok=True)
        for i, l in enumerate(ep['lines']):
            v, rate, pitch = VOICE[lang][l['who']]; mp3 = os.path.join(d, f'{i:03d}.mp3'); wav = mp3[:-4] + '.wav'
            words = asyncio.run(one(l[lang], v, rate, pitch, mp3))
            subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp3, '-ar', '48000', '-ac', '1', wav])
            dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav]))
            json.dump(dict(key=f'edge-draft:{v}', text=l[lang], wav=wav, words=words, duration=round(dur, 3)), open(mp3[:-4] + '.json', 'w'))
            print(lang, i, l['who'], round(dur, 2), 's', len(words), 'words')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:] or ['en'])
