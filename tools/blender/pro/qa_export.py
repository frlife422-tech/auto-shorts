"""Turns the frame-by-frame gate reports into episodes/v2/<ep>.qa.json, which Brickville Studio crosses with the finished video.

    python3 qa_export.py <ep> <dir with scene.gate>"""
import json, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
PART = dict(shoulder='ombro', upperarm='braço', elbow='cotovelo', forearm='antebraço', wristband='punho', hand='mão', fingers='dedos', head='cabeça', hair='cabelo', helm='capacete', cap='ombreira', thigh='coxa', shorts='calção', shortshem='calção', hips='quadril', kneecap='joelho', calf='perna', ankle='tornozelo', foot='pé', sole='sola', torso='tronco', flap='roupa', watch='relógio', sleevehem='manga')
WHO = dict(juiz='Brutus', brutus='Brutus', bix='Bix', cris='Cris', ney='Ney', sombrio='Lorde', r09='enfermeira')
ART = dict(ombro='o', braço='o', cotovelo='o', antebraço='o', punho='o', dedos='os', cabelo='o', capacete='o', calção='o', quadril='o', joelho='o', tornozelo='o', pé='o', tronco='o', relógio='o')


def part(w): q = PART.get(re.split(r'[_ .]', w)[0]); return (ART.get(q, 'a'), q) if q else ('o', 'corpo')


def body(who, rest):
    """'cris', 'elbow juiz_upperarm' -> 'O cotovelo do Cris encosta no braço do Brutus'"""
    a, p = part(rest); W_ = WHO.get(who, 'figurante'); m = re.search(r'inside own (\w+)', rest); de = 'da' if W_ == 'enfermeira' else 'do'
    if m: x, q = part(m[1]); return f'{a.capitalize()} {p} {de} {W_} encosta{'m' if a == 'os' else ''} n{x} própri{x} {q}'
    o = rest.split()[-1]; k = o.split('_')[0]; x, q = part(o[len(k) + 1:]) if k in WHO or re.match(r'r\d+$', k) else ('o', 'cenário'); w2 = WHO.get(k, 'figurante' if re.match(r'r\d+$', k) else '')
    return f'{a.capitalize()} {p} {de} {W_} encosta{'m' if a == 'os' else ''} n{x} {q}' + (f' {"da" if w2 == "enfermeira" else "do"} {w2}' if w2 else '')


def read(p):
    """Body contacts over 60 mm block; smaller ones and hidden faces are notes for the eye."""
    t = open(p, encoding='utf8').read(); done = 'gate ' in t.splitlines()[-1] if t.strip() else False; F = {}
    if not done: return None
    if 'LOOSE FAIL' in t:
        for m in re.finditer(r'^   (\w+) (.+?) (\d+) mm, (\d+) frames (\d+)-(\d+), worst (\d+)$', t, re.M):
            x = body(m[1], m[2]); mm = int(m[3]); q = dict(tipo='corpo', nivel='bloqueia' if mm > 60 else 'aviso', quadro=int(m[7]), mm=mm, texto=f'{x} ({mm} mm por dentro).', medida=f'{mm} mm em {m[4]} medições', proposta='Afastar os dois no script da cena e medir de novo.')
            if x not in F or F[x]['mm'] < mm: F[x] = q
    m = re.search(r'^SIGHT FAIL .*?(\{.*\})', t, re.M); V = eval(m[1], {}) if m else {}
    for k, v in V.items():
        if k in WHO and int(v.strip('%')) < 50: f = re.search(rf'^   SIGHT {k} face hidden by \S+\s+\d+x frames (\d+)-', t, re.M); F['v' + k] = dict(tipo='visao', nivel='aviso', quadro=int(f[1]) if f else 0, texto=f'O rosto {"da" if k == "r09" else "do"} {WHO[k]} só aparece em {v} da cena.', medida=v, proposta='Conferir no vídeo se a cena precisa mesmo do rosto.')
    F = list(F.values()); return dict(portao='falhou' if any(f['nivel'] == 'bloqueia' for f in F) else 'passou', falhas=F)


if __name__ == '__main__':
    ep, src = sys.argv[1:3]; G = json.load(open(f'{ROOT}/episodes/v2/{ep}.guide.json')); C = {}
    for s, n in G['cenas']:
        p = f'{src}/{s}.gate'; r = read(p) if os.path.exists(p) else None
        if r: C[s] = dict(r, quadros=n)
    json.dump(dict(ep=ep, cenas=C), open(f'{ROOT}/episodes/v2/{ep}.qa.json', 'w'), ensure_ascii=False, indent=1); print(ep, {s: (c['portao'], len(c['falhas'])) for s, c in C.items()}, 'missing:', [s for s, _ in G['cenas'] if s not in C])
