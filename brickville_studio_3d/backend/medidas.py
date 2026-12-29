"""Mede o vídeo com o ffmpeg: cortes, movimento, escuro, texto claro nas bordas, som. Só números, nada de opinião. Fica guardado em dados/medidas."""
import hashlib, json, math, re
import numpy as np
import projeto as P

L, A = 108, 192                                                                   # quadro reduzido para medir
ZONA = dict(topo=.12, base=.20, lado=.06)                                         # o que os botões do Shorts, Reels e TikTok cobrem (fração do quadro)


def medir(video, forcar=False):
    s = video.stat(); chave = hashlib.sha1(f'{video.name}{s.st_size}{int(s.st_mtime)}v3'.encode()).hexdigest()[:16]; guarda = P.DADOS / 'medidas' / f'{chave}.json'
    if guarda.exists() and not forcar: return json.loads(guarda.read_text('utf8'))
    f = P.ficha(video); r = P.rodar([P.FFMPEG, '-hide_banner', '-nostdin', '-loglevel', 'error', '-i', video, '-vf', f'fps={P.FPS},scale={L}:{A}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    v = np.frombuffer(r.stdout, np.uint8); v = v[:len(v) // (L * A * 3) * (L * A * 3)].reshape(-1, A, L, 3).astype(np.int16); n = len(v)
    luz = v.max(-1); d = np.abs(np.diff(v, axis=0)).mean((1, 2, 3)) if n > 1 else np.zeros(0); H = np.stack([np.histogramdd((q.reshape(-1, 3) // 43).astype(float), bins=(6, 6, 6), range=((0, 6),) * 3)[0].ravel() for q in v]) / (L * A) if n else np.zeros((0, 216)); hd = np.abs(np.diff(H, axis=0)).sum(1) / 2 if n > 1 else np.zeros(0)
    cortes = [i + 1 for i in range(len(d)) if d[i] > 14 and hd[i] > .28 and d[i] > 2.2 * max(1.5, float(np.median(d[max(0, i - 8):i + 9])))]
    cortes = [c for k, c in enumerate(cortes) if k == 0 or c - cortes[k - 1] > 3]
    pisca = [i for i in range(1, n - 1) if luz[i].mean() < 6 and luz[i - 1].mean() > 25 and luz[i + 1].mean() > 25]
    m = dict(ficha=f, quadros=n, cortes=cortes, movimento=[round(float(x), 2) for x in d], preto=[round(float((q < 6).mean()), 4) for q in luz], estouro=[round(float((q.min(-1) > 250).mean()), 4) for q in v], piscadas=pisca, som=som(video) if f['som'] else None)
    guarda.parent.mkdir(exist_ok=True); guarda.write_text(json.dumps(m), 'utf8'); return m


def som(video):
    t = P.rodar([P.FFMPEG, '-hide_banner', '-nostdin', '-i', video, '-af', 'silencedetect=n=-38dB:d=0.35,ebur128=peak=true', '-f', 'null', '-']).stderr.decode('utf8', 'ignore')
    ini = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', t)]; fim = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', t)]; I = re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', t); pk = re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', t); n = lambda x: -99.0 if x == '-inf' else float(x)
    return dict(silencios=[[max(0, a), b] for a, b in zip(ini, fim + [None] * (len(ini) - len(fim)))], lufs=n(I[-1]) if I else None, pico=n(pk[-1]) if pk else None)


def parados(m, limite=2.5, piso=.55):
    """Trechos (em quadros) em que a imagem quase não muda por mais de `limite` segundos dentro do mesmo plano."""
    mov, out, a = m['movimento'], [], 0; c = set(m['cortes'])
    for i in range(len(mov) + 1):
        if i == len(mov) or mov[i] > piso or i + 1 in c:
            if (i - a) / P.FPS >= limite: out.append([a, i])
            a = i + 1
    return out


def planos(m):
    b = [0, *m['cortes'], m['quadros']]; return [[x, y] for x, y in zip(b, b[1:]) if y > x]


def energia(m, a, b):
    q = m['movimento'][a:max(a + 1, b)]; return float(np.mean(q)) if q else 0.0


def tempo(q): s = q / P.FPS; return f'{int(s // 60):02d}:{s % 60:04.1f}'
