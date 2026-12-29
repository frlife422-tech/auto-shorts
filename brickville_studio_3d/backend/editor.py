"""Motor de edição (FFmpeg): cortes secos, zoom de 105 a 112 %, trechos acelerados, legenda dinâmica PT/EN dentro da zona segura e som em -14 LUFS.
O vídeo original nunca é alterado: cada edição vira um arquivo novo em saida/<ep>/, com o plano ao lado (.plano.json)."""
import json, re, subprocess, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import projeto as P, qa_guard as Q

W, H = 1080, 1920
FONTE = Path(__file__).parent / 'fontes' / 'InterDisplay-Black.otf'
COR = dict(bix='#ffa028', brutus='#ff5c4a', cris='#ffd23c', sombrio='#c496ff', ney='#78e178', enfermeira='#78dce6', plateia='#c8d2e1')
NOME = dict(bix='BIX', brutus='BRUTUS', cris='CRIS R7', sombrio='LORDE SOMBRIO', ney='NEY DESMAIO', enfermeira='ENFERMEIRA', plateia='PLATEIA')
ESTILOS = {'classica': dict(rotulo='Branca clássica', cor='#ffffff', forte='#ffffff', caixa=None), 'viral': dict(rotulo='Amarela viral', cor='#ffffff', forte='#ffe11a', caixa=None), 'faixa': dict(rotulo='Faixa escura', cor='#ffffff', forte='#ffe11a', caixa=(12, 12, 18, 225))}
LINHA_Y, TAM, LARG = 1400, 68, 900                                                # centro do bloco: acima dos botões dos três aplicativos
TOPO_FAIXA, ALT_FAIXA = 1130, 420                                                 # só esta faixa do quadro é redesenhada: rápido


def fonte(n): return ImageFont.truetype(str(FONTE), n)


def quebrar(d, palavras, f):
    L, c = [], []
    for q in palavras:
        if c and d.textlength(' '.join(c + [q]), font=f) > LARG: L.append(c); c = [q]
        else: c = c + [q]
    return L + [c]


def frase(q, idioma): return (q.get('en') or '') if idioma == 'en' else q['texto']


def caixa(q, estilo):
    """Onde a legenda cai no quadro, em frações (x0, y0, x1, y1)."""
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); f = fonte(TAM); L = quebrar(d, (frase(q, estilo.get('idioma', 'pt')) or q['texto']).split(), f); w = max(d.textlength(' '.join(l), font=f) for l in L); a = len(L) * TAM * 1.14; sobe = estilo.get('sobe', 0)
    return ((W - w) / 2 / W, (LINHA_Y - sobe - a / 2 - 60) / H, (W + w) / 2 / W, (LINHA_Y - sobe + a / 2) / H)


def cartao(q, estilo, palavra, k):
    """A faixa da legenda num instante: `palavra` = índice da palavra acesa, k = tamanho (salta ao entrar)."""
    e = ESTILOS[estilo['estilo']]; im = Image.new('RGBA', (W, ALT_FAIXA)); d = ImageDraw.Draw(im); n = int(TAM * k); f = fonte(n); L = quebrar(d, frase(q, estilo.get('idioma', 'pt')).split(), f); y = LINHA_Y - estilo.get('sobe', 0) - TOPO_FAIXA - len(L) * n * 1.14 / 2; g = fonte(int(32 * k)); nome = NOME.get(q['quem'], q['quem'].upper()); w = d.textlength(nome, font=g)
    if e['caixa']: lw = max(d.textlength(' '.join(l), font=f) for l in L); d.rounded_rectangle((W / 2 - lw / 2 - 30, y - 14, W / 2 + lw / 2 + 30, y + len(L) * n * 1.14 + 14), 26, fill=e['caixa'])
    d.rounded_rectangle((W / 2 - w / 2 - 20, y - 68, W / 2 + w / 2 + 20, y - 20), 17, fill=(14, 14, 20, 235)); d.text((W / 2, y - 44), nome, font=g, fill=COR.get(q['quem'], '#ffffff'), anchor='mm'); i = 0
    for r, l in enumerate(L):
        x = W / 2 - d.textlength(' '.join(l), font=f) / 2
        for p in l: d.text((x, y + n * (.58 + 1.14 * r)), p, font=f, fill=e['forte'] if i == palavra else e['cor'], stroke_width=int(n * .12), stroke_fill='#000000', anchor='lm'); x += d.textlength(p + ' ', font=f); i += 1
    return im.tobytes()


def segmentos(n, ops):
    """Plano -> [(quadro inicial, final, zoom, velocidade)] do vídeo original, sem os trechos cortados."""
    B = {0, n}; ok = [o for o in ops if o['tipo'] in ('corte', 'zoom', 'velocidade')]
    for o in ok: B |= {max(0, min(n, int(o['ini']))), max(0, min(n, int(o['fim'])))}
    B = sorted(B); S = []
    for a, b in zip(B, B[1:]):
        on = [o for o in ok if o['ini'] <= a and b <= o['fim']]
        if any(o['tipo'] == 'corte' for o in on) or b - a < 1: continue
        z = max([min(1.12, max(1.0, o.get('fator', 1.1))) for o in on if o['tipo'] == 'zoom'] + [1.0]); v = max([o.get('fator', 1.25) for o in on if o['tipo'] == 'velocidade'] + [1.0]); S.append((a, b, z, min(2.0, v)))
    return S


def novo_quadro(S):
    """Quadro do original -> quadro do vídeo editado (None = foi cortado)."""
    T, t = [], 0
    for a, b, _, v in S: T.append((a, b, t, v)); t += round((b - a) / v)
    def g(q):
        for a, b, t0, v in T:
            if a <= q < b: return t0 + int((q - a) / v)
        return None
    return g, t


def editar(ep, video, ops, aviso=lambda k: None, altura=1920):
    """Aplica o plano. Devolve o caminho do arquivo novo."""
    src = P.caminho(ep, video['tipo'], video['arquivo']); f = P.ficha(src); n = round(f['duracao'] * P.FPS); S = segmentos(n, ops); L = P.linha_do_tempo(ep); leg = next((o for o in ops if o['tipo'] == 'legenda'), None); aud = next((o for o in ops if o['tipo'] == 'audio'), None)
    if not S: raise ValueError('o plano cortaria o vídeo inteiro')
    g, total = novo_quadro(S); w, h = round(altura * 9 / 32) * 2, altura; base = [P.FFMPEG, '-hide_banner', '-nostdin', '-loglevel', 'error', '-y', '-i', src]; fx = [f'[0:v]fps={P.FPS},split={len(S)}' + ''.join(f'[a{i}]' for i in range(len(S)))]
    for i, (a, b, z, v) in enumerate(S): fx.append(f'[a{i}]trim=start_frame={a}:end_frame={b},setpts=(PTS-STARTPTS)/{v},fps={P.FPS},scale={int(w * z / 2) * 2}:{int(h * z / 2) * 2}:flags=lanczos,crop={w}:{h}:(iw-ow)/2:(ih-oh)*.42,setsar=1[v{i}]')
    fx.append(''.join(f'[v{i}]' for i in range(len(S))) + f'concat=n={len(S)}:v=1:a=0[vc]'); ult, ent = '[vc]', 1
    G = []
    if leg and L:
        for q in L['legendas']:
            t = frase(q, leg.get('idioma', 'pt'))
            if not t or Q.onomatopeia(t): continue                                  # trava: barulho nunca vira texto
            a = next((g(x) for x in range(q['ini'], q['fim'] + 1) if g(x) is not None), None); b = next((g(x) for x in range(q['fim'], q['ini'] - 1, -1) if g(x) is not None), None)
            if a is not None and b is not None and b - a >= 6: G.append((a, b, q))
        base += ['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{ALT_FAIXA}', '-r', P.FPS, '-i', 'pipe:0']; fx.append(f'[1:v]scale={w}:{round(ALT_FAIXA * h / H / 2) * 2}[cap];[vc][cap]overlay=0:{round(TOPO_FAIXA * h / H)}:eof_action=pass[vo]'); ult, ent = '[vo]', 2
    mapa = ['-map', ult]; trilha = P.RAIZ / 'assets' / 'music' / f'{(aud or {}).get("trilha", "")}.mp3'
    if f['som']:
        for i, (a, b, z, v) in enumerate(S): fx.append(f'[0:a]atrim=start={a / P.FPS}:end={b / P.FPS},asetpts=PTS-STARTPTS,atempo={v}[s{i}]')
        fx.append(''.join(f'[s{i}]' for i in range(len(S))) + f'concat=n={len(S)}:v=0:a=1[ac]')
    if aud and aud.get('trilha') and trilha.exists():
        base += ['-stream_loop', '-1', '-i', trilha]; fx.append(f'[{ent}:a]atrim=end={total / P.FPS},volume=-9dB,afade=t=out:st={max(0, total / P.FPS - .4)}:d=.4[mu]')
        fx.append('[mu][ac]sidechaincompress=threshold=.04:ratio=8:release=350[md];[ac][md]amix=inputs=2:normalize=0[am]' if False else ('[ac][mu]amix=inputs=2:duration=first:normalize=0[am]' if f['som'] else '[mu]anull[am]')); fx.append('[am]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ao]'); mapa += ['-map', '[ao]']
    elif f['som']: fx.append('[ac]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ao]'); mapa += ['-map', '[ao]']
    d = P.SAIDA / ep; d.mkdir(parents=True, exist_ok=True); k = 1 + max([int(m[1]) for x in d.glob('corte_*.mp4') if (m := re.match(r'corte_(\d+)', x.name))] + [0]); out = d / f'corte_{k:02d}.mp4'
    cmd = [*base, '-filter_complex', ';'.join(fx), *mapa, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '192k', out]; pr = subprocess.Popen([str(x) for x in cmd], stdin=subprocess.PIPE if G or (leg and L) else subprocess.DEVNULL, stderr=subprocess.PIPE, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    try:
        if pr.stdin:
            vazio, guarda = bytes(W * ALT_FAIXA * 4), {}
            for q in range(total):
                c = next((x for x in G if x[0] <= q <= x[1]), None)
                if c is None: pr.stdin.write(vazio)
                else:
                    np_ = len(frase(c[2], leg.get('idioma', 'pt')).split()); u = (q - c[0]) / max(1, (c[1] - c[0]) * .82); pal = min(np_ - 1, int(u * np_)); z = (.72, 1.10, 1.04, 1.0)[min(3, q - c[0])]; ch = (c[0], pal, z)
                    if ch not in guarda: guarda = {ch: cartao(c[2], leg, pal, z)}
                    pr.stdin.write(guarda[ch])
                if q % 24 == 0: aviso(q / total)
            pr.stdin.close()
    except (BrokenPipeError, OSError): pass
    erro = pr.stderr.read().decode('utf8', 'ignore')
    if pr.wait() != 0: out.unlink(missing_ok=True); raise RuntimeError('ffmpeg: ' + erro.strip()[-400:])
    out.with_suffix('.plano.json').write_text(json.dumps(dict(origem=video['arquivo'], ops=ops, segmentos=S, quadros=total, legendas=len(G), quando=time.strftime('%Y-%m-%d %H:%M')), ensure_ascii=False, indent=1), 'utf8'); aviso(1.0); return out
