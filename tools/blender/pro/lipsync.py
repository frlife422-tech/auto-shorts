"""Lip sync from the TTS word timings + the audio itself (no external tools).

visemes(words, wav, lang='en', fps=24, t0=0.0) -> {frame: viseme}
  words: [{'text', 'start', 'end'}] (ElevenLabs alignment, seconds from the start of the clip)
  Letters -> mouth shapes with English / Portuguese rules (M/B/P close, F/V lip on teeth, O/U round, A open...),
  spread over each word (vowels hold longer), shapes shorter than 2 frames merged, closed in pauses and
  wherever the audio is quiet. Viseme names match faces.VIS.
"""
import re, subprocess, struct, unicodedata

DIGRAPHS = {
    'en': [('tion', 'IEIL'), ('ough', 'O'), ('oo', 'U'), ('ou', 'O'), ('ow', 'O'), ('aw', 'O'), ('ee', 'E'), ('ea', 'E'),
           ('ai', 'E'), ('ay', 'E'), ('oy', 'OE'), ('th', 'L'), ('sh', 'U'), ('ch', 'U'), ('ph', 'F'), ('wh', 'U'),
           ('ck', 'I'), ('ng', 'I'), ('qu', 'UI')],
    'pt': [('ção', 'IAU'), ('ões', 'OI'), ('ão', 'AU'), ('lh', 'L'), ('nh', 'I'), ('ch', 'U'), ('rr', 'I'), ('ss', 'I'),
           ('qu', 'I'), ('gu', 'I'), ('ou', 'O'), ('ei', 'E'), ('ai', 'AE'), ('oi', 'OE')],
}
LETTER = {
    'a': 'A', 'e': 'E', 'i': 'I', 'y': 'E', 'o': 'O', 'u': 'U', 'w': 'U',
    'm': 'M', 'b': 'M', 'p': 'M', 'f': 'F', 'v': 'F',
    'l': 'L', 'n': 'L', 'd': 'L', 't': 'L',
    'j': 'U', 'r': 'I', 's': 'I', 'z': 'I', 'c': 'I', 'k': 'I', 'g': 'I', 'q': 'I', 'x': 'I', 'h': '',
}
VOWEL = set('AEOU')


def word_shapes(word, lang):
    w = unicodedata.normalize('NFC', word.lower())
    w = re.sub(r"[^a-zà-ÿ']", '', w).replace("'", '')
    magic = None
    if lang == 'en' and len(w) > 2 and w.endswith('e') and w[-2] not in 'aeiouy' and w[-3] in 'aiou':   # twice, made, home, cute
        magic = (len(w) - 3, {'a': 'E', 'i': 'A', 'o': 'O', 'u': 'U'}[w[-3]])
    if lang == 'en' and len(w) > 3 and w.endswith('e') and w[-2] not in 'aeiou': w = w[:-1]   # silent e
    if lang == 'en' and 2 <= len(w) <= 4 and w.endswith('y') and w[-2] not in 'aeiou': w = w[:-1] + '\x01'   # cry, my, why
    out, i = [], 0
    dg = DIGRAPHS.get(lang, DIGRAPHS['en'])
    while i < len(w):
        for g, v in dg:
            if w.startswith(g, i): out += list(v); i += len(g); break
        else:
            ch = unicodedata.normalize('NFD', w[i])[0]
            v = 'A' if ch == '\x01' else (magic[1] if magic and i == magic[0] else LETTER.get(ch, 'I'))
            if v: out.append(v)
            i += 1
    shapes = []
    for v in out:   # collapse repeats
        if not shapes or shapes[-1] != v: shapes.append(v)
    return shapes or ['I']


def energy(wav, fps):
    """RMS per video frame (0..1, normalised to the loud parts) of a mono 16-bit wav, via ffmpeg."""
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    n = len(raw) // 2; sm = struct.unpack(f'<{n}h', raw[:n * 2]); hop = 16000 // fps
    rms = []
    for k in range(0, n, hop):
        seg = sm[k:k + hop]
        rms.append((sum(x * x for x in seg) / max(1, len(seg))) ** 0.5)
    ref = sorted(rms)[int(len(rms) * 0.95)] if rms else 1.0
    return [min(1.0, r / (ref or 1.0)) for r in rms]


def segments(en, thr=0.06, close=3, min_len=2):
    """Voiced frame runs [a, b) from the energy curve; gaps shorter than `close` frames are bridged."""
    segs, a = [], None
    for f, e in enumerate(list(en) + [0.0]):
        if e >= thr and a is None: a = f
        elif e < thr and a is not None: segs.append([a, f]); a = None
    out = []
    for s in segs:
        if out and s[0] - out[-1][1] < close: out[-1][1] = s[1]
        else: out.append(s)
    return [s for s in out if s[1] - s[0] >= min_len]


def align(words, en, fps, t0=0.0):
    """The TTS word timings drift a few frames around pauses (a word lands in silence, the next one starts early).
    Partition the words into the audio's voiced segments (dynamic programming on start/end distance), then stretch
    each group linearly into its segment. Returns new word dicts (seconds)."""
    segs = segments(en)
    W = len(words)
    if not segs or not W: return words
    while len(segs) > W:   # more voiced runs than words: merge across the shortest pause
        k = min(range(len(segs) - 1), key=lambda i: segs[i + 1][0] - segs[i][1])
        segs[k:k + 2] = [[segs[k][0], segs[k + 1][1]]]
    S = len(segs)
    st = [(w['start'] - t0) * fps for w in words]; en_ = [(w['end'] - t0) * fps for w in words]
    INF = float('inf'); dp = [[INF] * W for _ in range(S)]; bk = [[0] * W for _ in range(S)]
    for j in range(W):
        dp[0][j] = abs(st[0] - segs[0][0]) + abs(en_[j] - segs[0][1])
    for k in range(1, S):
        for j in range(k, W):
            for i in range(k, j + 1):   # segment k holds words i..j
                c = dp[k - 1][i - 1] + abs(st[i] - segs[k][0]) + abs(en_[j] - segs[k][1])
                if c < dp[k][j]: dp[k][j], bk[k][j] = c, i
    groups, j = [], W - 1
    for k in range(S - 1, -1, -1):
        i = bk[k][j] if k else 0; groups.append((k, i, j)); j = i - 1
    out = [dict(w) for w in words]
    for k, i, j in groups:
        a0, b0 = st[i], max(en_[j], st[i] + 1e-3); a1, b1 = segs[k]
        sc_ = (b1 - a1) / (b0 - a0)
        for n in range(i, j + 1):
            out[n]['start'] = t0 + (a1 + (st[n] - a0) * sc_) / fps
            out[n]['end'] = t0 + (a1 + (en_[n] - a0) * sc_) / fps
    return out


def visemes(words, wav=None, lang='en', fps=24, t0=0.0, frame0=1):
    """{frame: viseme} for the frames this clip covers; frame0 = scene frame where the audio starts."""
    en = energy(wav, fps) if wav else None
    if en is not None: words = align(words, en, fps, t0)
    track = {}
    for w in words:
        sh = word_shapes(w['text'], lang)
        a, b = w['start'] - t0, w['end'] - t0
        wt = [2.0 if s in VOWEL else (1.4 if s in 'MF' else 1.0) for s in sh]
        tot = sum(wt); t = a
        for s, k in zip(sh, wt):
            d = (b - a) * k / tot
            f0, f1 = int(round(t * fps)), int(round((t + d) * fps))
            for f in range(f0, max(f1, f0 + 1)): track[f] = s
            t += d
    if not track: return {}
    last = max(track)
    seq = []
    for f in range(0, last + 3):
        v = track.get(f, 'rest')
        if en is not None and v not in ('M', 'F') and f < len(en) and en[f] < 0.06: v = 'rest'
        seq.append(v)
    # merge runs shorter than 2 frames into the neighbour (keep closures: M stays even at 1 frame)
    runs = []
    for v in seq:
        if runs and runs[-1][0] == v: runs[-1][1] += 1
        else: runs.append([v, 1])
    # a 1-frame shape never merges into a pause (that swallowed short words); it joins the neighbouring shape
    out = []
    for i, (v, n) in enumerate(runs):
        if n < 2 and v not in ('M', 'rest') and out and out[-1][0] != 'rest':
            out[-1][1] += n
        elif n < 2 and v not in ('M', 'rest') and i + 1 < len(runs) and runs[i + 1][0] != 'rest':
            runs[i + 1][1] += n
        elif v == 'rest' and n < 2 and out and i + 1 < len(runs):   # 1-frame dip inside speech: hold the shape
            out[-1][1] += n
        else:
            out.append([v, n])
    res, f = {}, 0
    for v, n in out:
        for _ in range(n): res[frame0 + f] = v; f += 1
    return res
