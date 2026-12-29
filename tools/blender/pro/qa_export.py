"""Turns the frame-by-frame gate reports into episodes/v2/<ep>.qa.json, which Brickville Studio crosses with the finished video.

    python3 qa_export.py <ep> <dir with scene.gate>"""
import json, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
PART = {'shoulder': 'ombro', 'upperarm': 'braço', 'elbow': 'cotovelo', 'forearm': 'antebraço', 'hand': 'mão', 'head': 'cabeça', 'thigh': 'coxa', 'calf': 'perna', 'foot': 'pé', 'torso': 'tronco'}


def read(p):
    t = open(p, encoding='utf8').read(); done = 'gate ' in t.splitlines()[-1] if t.strip() else False; F = []
    if not done: return None
    if 'LOOSE FAIL' in t:
        for m in re.finditer(r'^   (\w+) (.+?) (\d+) mm, (\d+) frames (\d+)-(\d+), worst (\d+)$', t, re.M): F.append(dict(tipo='corpo', quadro=int(m[7]), texto=f'{m[1]}: {m[2]} encosta demais ({m[3]} mm).', medida=f'{m[3]} mm em {m[4]} quadros', proposta='Afastar os dois no script da cena e repetir a conferência.'))
    if 'SIGHT FAIL' in t:
        for m in re.finditer(r'^   SIGHT (\w+) face hidden by (\S+)\s+(\d+)x frames (\d+)-(\d+)$', t, re.M): F.append(dict(tipo='visao', quadro=int(m[4]), texto=f'O rosto de {m[1]} fica escondido por {m[2]}.', medida=f'{m[3]} amostras', proposta='Mudar a câmera ou abrir espaço.'))
    return dict(portao='passou' if not F else 'falhou', falhas=F)


if __name__ == '__main__':
    ep, src = sys.argv[1:3]; G = json.load(open(f'{ROOT}/episodes/v2/{ep}.guide.json')); C = {}
    for s, n in G['cenas']:
        p = f'{src}/{s}.gate'; r = read(p) if os.path.exists(p) else None
        if r: C[s] = dict(r, quadros=n)
    json.dump(dict(ep=ep, cenas=C), open(f'{ROOT}/episodes/v2/{ep}.qa.json', 'w'), ensure_ascii=False, indent=1); print(ep, {s: (c['portao'], len(c['falhas'])) for s, c in C.items()}, 'missing:', [s for s, _ in G['cenas'] if s not in C])
