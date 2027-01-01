"""Lê os arquivos de verdade do projeto: bíblia, plano da cidade, vozes, guias dos episódios, relatórios do Blender e vídeos."""
import json, os, re, shutil, subprocess
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
RAIZ = Path(os.environ.get('BRICKVILLE_PROJETO') or AQUI.parent).resolve()
MIDIA, DADOS, SAIDA = AQUI / 'midia', AQUI / 'dados', AQUI / 'saida'
for _p in (MIDIA, DADOS, SAIDA): _p.mkdir(exist_ok=True)
DOCS = {'biblia_producao.md': 'Bíblia de produção', 'plano_cidade.md': 'Plano da cidade', 'vozes_elenco.md': 'Elenco de vozes', 'beats/etapa8.md': 'Batidas dos pilotos'}
PILOTOS = {'ep01': ('#1', 'Cinema', 'cinema'), 'ep02': ('#2', 'Estádio', 'estadio'), 'ep05': ('#5', 'Hospital', 'hospital')}
VIDEO = ('.mp4', '.mov', '.webm', '.mkv')
FPS = 24
ROTULO = {'ep01': dict(mastiga='Mastigada', sai='Sai do telão', sabre='Saca o sabre', senta='Senta e espera', sozinho='Volta ao palco', cem='100 %', prova='Prova a pipoca', shhh='Shhh'),
          'ep02': dict(vibra='Comemoração', aponta='Bix aponta', bandeira='Bandeirinha', carrega='Debaixo do braço', abraco='Segura o Cris', explode='Escapou', rola='A bola rola', mania='Siiiiu e gol', levanta='Árbitro levanta', apita='Gol validado', confuso='Quem chutou?', volta='Volta'),
          'ep05': dict(rolando='Ney chega', vaga='Vaga única', desmaio='Desmaios', rolam='Rolam no chão', olha='O halter', passa='Emergência', descobre='Brutus descobre', tomba='O tombo', cadeira='A vaga é dele')}


def achar(prog):
    """ffmpeg/ffprobe: o do sistema ou, no Windows sem instalação, o que vem com o imageio-ffmpeg."""
    p = shutil.which(prog)
    if p: return p
    if prog == 'ffmpeg':
        try: import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
        except Exception: pass
    return None


FFMPEG, FFPROBE = achar('ffmpeg'), achar('ffprobe')


def rodar(args, entrada=None, limite=600):
    return subprocess.run([str(a) for a in args], input=entrada, capture_output=True, timeout=limite, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))


def ficha(video):
    """Largura, altura, duração, quadros por segundo e se tem som. Usa só o ffmpeg (o ffprobe não é obrigatório)."""
    if not FFMPEG: raise RuntimeError('ffmpeg não encontrado: rode "pip install imageio-ffmpeg" ou instale o ffmpeg')
    t = rodar([FFMPEG, '-hide_banner', '-nostdin', '-i', video]).stderr.decode('utf8', 'ignore'); d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', t); v = re.search(r'Video:.*?(\d{2,5})x(\d{2,5})', t); f = re.search(r'([\d.]+) fps', t)
    if not (d and v): raise ValueError(f'{Path(video).name}: não é um vídeo que o ffmpeg abre')
    return dict(largura=int(v[1]), altura=int(v[2]), duracao=int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]), fps=float(f[1]) if f else FPS, som='Audio:' in t)


def ler_json(p, padrao=None):
    try: return json.loads(Path(p).read_text('utf8'))
    except (OSError, ValueError): return padrao


def texto(nome):
    p = RAIZ / 'docs' / nome; return p.read_text('utf8') if p.exists() else ''


def documentos():
    out = []
    for n, titulo in DOCS.items():
        t = texto(n); out.append(dict(arquivo=n, titulo=titulo, existe=bool(t), linhas=t.count('\n') + 1 if t else 0, secoes=re.findall(r'^#{1,2} (.+)$', t, re.M)))
    return out


def regras_qa():
    """A tabela QA_xx da bíblia, na versão que está no disco agora."""
    return [dict(id=a, regra=b.strip()) for a, b in re.findall(r'^\| `(QA_\d+_\w+)` \| (.+?) \|', texto('biblia_producao.md'), re.M)]


def vozes():
    linhas = re.findall(r'^\| ([^|]+) \| ([^|]+) \| `(\w+)` \| ([^|]+) \| `(\w+)` \|', texto('vozes_elenco.md'), re.M); return [dict(personagem=p.strip(), en=e.strip(), pt=q.strip()) for p, e, _, q, _ in linhas]


def guia(ep):
    return ler_json(RAIZ / 'episodes' / 'v2' / f'{ep}.guide.json')


def linha_do_tempo(ep, video=None):
    """Cenas e legendas em quadros do vídeo inteiro. Versão antiga ("antes" no nome) usa o guia antigo."""
    g = (ler_json(DADOS / 'guias_antigos' / f'{ep}.json') if video and 'antes' in video['nome'] else None) or guia(ep)
    if not g: return None
    cenas, legendas, t, t0 = [], [], 0, {}
    nota = g.get('batidas', {})
    for nome, n in g['cenas']: t0[nome] = t; cenas.append(dict(nome=nome, rotulo=ROTULO.get(ep, {}).get(nome, nome), ini=t, fim=t + n, resumo=nota.get(nome, ''))); t += n
    for c, a, b, quem, frase in g['legendas']: legendas.append(dict(cena=c, ini=t0[c] + a, fim=t0[c] + b, quem=quem, texto=frase, en=g.get('en', {}).get(frase, '')))
    return dict(titulo=g['titulo'], cenas=cenas, legendas=sorted(legendas, key=lambda q: q['ini']), sons=[dict(ini=t0[c] + a, fim=t0[c] + b, nome=s) for c, a, b, s in g.get('sons', [])], quadros=t)


def blender(ep):
    """Relatório quadro a quadro do Blender (episodes/v2/<ep>.qa.json), gerado por tools/blender/pro/qa_export.py."""
    return ler_json(RAIZ / 'episodes' / 'v2' / f'{ep}.qa.json', {})


def rotulo(nome):
    """'v3_mudo' -> 'Versão 3, muda'; 'antes_v2' -> 'Versão 2, anterior'."""
    n = nome.lower(); v = re.search(r'v(\d+)', n); a = f'Versão {v[1]}' if v else nome.replace('_', ' ').capitalize()
    return a + (', com legendas guia' if 'legenda' in n and 'sem' not in n else ', muda' if 'mudo' in n or 'sem_legenda' in n else ', anterior' if 'antes' in n else '')


def videos(ep):
    """Todas as versões de um episódio: midia/<ep>/*.mp4 e os cortes já feitos aqui em saida/<ep>/."""
    out = []
    for base, tipo in ((MIDIA / ep, 'midia'), (SAIDA / ep, 'saida')):
        if base.is_dir():
            for p in sorted(base.iterdir(), key=lambda q: q.stat().st_mtime):
                if p.suffix.lower() in VIDEO: out.append(dict(nome=p.stem, rotulo=rotulo(p.stem), arquivo=p.name, tipo=tipo, url=f'/{tipo}/{ep}/{p.name}', mb=round(p.stat().st_size / 1e6, 1), feito=p.stat().st_mtime))
    return out


def caminho(ep, tipo, arquivo):
    base = (MIDIA if tipo == 'midia' else SAIDA) / ep; p = (base / arquivo).resolve()
    if base.resolve() not in p.parents or not p.is_file(): raise FileNotFoundError(arquivo)
    return p


def principal(ep):
    """O vídeo que o estúdio abre: a versão mais nova sem legenda; se não houver, a mais nova."""
    v = [q for q in videos(ep) if q['tipo'] == 'midia']; atual = [q for q in v if 'antes' not in q['nome']] or v
    mudo = [q for q in atual if 'mudo' in q['nome'] or 'sem_legenda' in q['nome']]; return (mudo or atual or [None])[-1]


def linhagem(video):
    """O plano de edição que gerou este corte (None = vídeo que veio do Blender)."""
    return ler_json(SAIDA / Path(video['url']).parent.name / (video['nome'] + '.plano.json')) if video and video['tipo'] == 'saida' else None


def episodios():
    ids = list(PILOTOS) + sorted({p.name for p in MIDIA.iterdir() if p.is_dir()} - set(PILOTOS)); out = []
    for ep in ids:
        num, lugar, chave = PILOTOS.get(ep, ('+', ep, 'novo')); L = linha_do_tempo(ep); v = videos(ep)
        if not (L or v): continue
        import auto_evolucao as AE; out.append(dict(id=ep, clima=AE.clima(ep), numero=num, lugar=lugar, chave=chave, titulo=L['titulo'] if L else ep, segundos=round(L['quadros'] / FPS, 1) if L else None, videos=len(v)))
    return out


def soltos():
    """Vídeos e roteiros espalhados pelo projeto que podem ser carregados no estúdio."""
    pula = {'node_modules', '.git', 'saida', 'dist', 'assets', '__pycache__'}; out = []
    for d, ds, fs in os.walk(RAIZ):
        ds[:] = [x for x in ds if x not in pula and not x.startswith('.')]
        for f in fs:
            p = Path(d) / f
            if MIDIA in p.parents: continue
            if p.suffix.lower() in VIDEO or f.endswith('.guide.json') or (p.parent.name == 'v2' and re.fullmatch(r'P\d+\.json', f)): out.append(dict(arquivo=str(p.relative_to(RAIZ)).replace('\\', '/'), tipo='video' if p.suffix.lower() in VIDEO else 'roteiro', mb=round(p.stat().st_size / 1e6, 2)))
        if len(out) > 400: break
    return out[:400]


def cenas_de(ep, m, video=None):
    """As cenas do guia; vídeo sem guia é dividido pelos cortes medidos."""
    L = linha_do_tempo(ep, video)
    if L and abs(L['quadros'] - m['quadros']) <= 48: return L['cenas']
    B = [0]; [B.append(c) for c in m['cortes'] if c - B[-1] >= 60]; B.append(m['quadros']); return [dict(nome=f'plano {i + 1}', rotulo=f'Plano {i + 1}', ini=a, fim=b, resumo='') for i, (a, b) in enumerate(zip(B, B[1:]))]


def storyboard(ep, v, cenas):
    """Um quadro de cada cena, tirado do vídeo, numa folha só: é o que fica preso no mural da sala de roteiro."""
    cenas = cenas[:18]
    if not (v and cenas and FFMPEG): return None
    pasta = DADOS / 'quadros'; pasta.mkdir(exist_ok=True); p = pasta / f'{ep}_{v["nome"]}_{int(v["mb"] * 10)}_{len(cenas)}.jpg'; cols = 6; W, H = 288, 512
    if not p.exists():
        from PIL import Image
        import io
        f = caminho(ep, v['tipo'], v['arquivo']); S = Image.new('RGB', (W * cols, H * -(-len(cenas) // cols)), (30, 40, 44))
        for i, c in enumerate(cenas):
            r = rodar([FFMPEG, '-hide_banner', '-nostdin', '-loglevel', 'error', '-ss', f'{(c["ini"] + (c["fim"] - c["ini"]) * .6) / FPS:.3f}', '-i', f, '-frames:v', '1', '-vf', f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:-1:-1', '-f', 'image2pipe', '-c:v', 'png', '-'])
            if r.stdout: S.paste(Image.open(io.BytesIO(r.stdout)).convert('RGB'), (i % cols * W, i // cols * H))
        S.save(p, quality=86)
    return dict(url=f'/quadros/{p.name}', cols=cols, n=len(cenas))
