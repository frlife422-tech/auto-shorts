"""Servidor do Brickville Studio 3D. Só atende este computador (127.0.0.1); não usa internet.   python main.py [porta]"""
import asyncio, os, re, shutil, sys, threading, time, webbrowser
from contextlib import asynccontextmanager
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import chat, editor, equipe, medidas as M, memoria, projeto as P, qa_guard as Q

DIST, PORTA = P.AQUI / 'frontend' / 'dist', int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else int(os.environ.get('BRICKVILLE_PORTA', 8765))
REDE, LACO, OCUPADO = set(), {}, threading.Lock()


@asynccontextmanager
async def vida(app): LACO['l'] = asyncio.get_running_loop(); yield


app = FastAPI(title='Brickville Studio 3D', lifespan=vida, docs_url=None, redoc_url=None)


@app.middleware('http')
async def so_local(req: Request, seguir):
    """Um site aberto no navegador não pode mandar ordens para o estúdio."""
    h = (req.headers.get('host') or '').rsplit(':', 1)[0]; o = req.headers.get('origin')
    if h not in ('127.0.0.1', 'localhost') or (o and not re.fullmatch(r'http://(127\.0\.0\.1|localhost)(:\d+)?', o)): return JSONResponse({'detail': 'só neste computador'}, 403)
    return await seguir(req)


async def avisar(d):
    for w in list(REDE):
        try: await w.send_json(d)
        except Exception: REDE.discard(w)


def avisar_ja(d): asyncio.run_coroutine_threadsafe(avisar(d), LACO['l'])


def existe(ep):
    if not re.fullmatch(r'[\w-]{1,40}', ep) or not (P.guia(ep) or P.videos(ep)): raise HTTPException(404, 'episódio não encontrado')
    return ep


def achar(ep, nome): return next((v for v in P.videos(ep) if v['nome'] == nome), None) or P.principal(ep)


@app.get('/api/estado')
def estado():
    w = memoria.wiki(); return dict(episodios=P.episodios(), documentos=P.documentos(), regras=P.regras_qa(), vozes=P.vozes(), licoes=w['licoes'][::-1], regras_estudio=w['regras'][::-1], trava=w['trava_creditos'], ollama=chat.ollama_vivo(), modelo=chat.MODELO, ffmpeg=bool(P.FFMPEG), equipe=[dict(id=k, nome=v, cargo=equipe.CARGO[k]) for k, v in equipe.NOME.items()], estilos={k: v['rotulo'] for k, v in editor.ESTILOS.items()})


@app.get('/api/soltos')
def soltos(): return P.soltos()


@app.get('/api/ep/{ep}')
def episodio(ep: str, video: str = ''):
    existe(ep); v = achar(ep, video); L = P.linha_do_tempo(ep, v); feito = P.linhagem(v); m = M.medir(P.caminho(ep, v['tipo'], v['arquivo'])) if v else None; A = Q.auditar(ep, v)
    med = None
    if m: k = max(1, m['quadros'] // 240); med = dict(ficha=m['ficha'], quadros=m['quadros'], cortes=m['cortes'], energia=[round(max(m['movimento'][i:i + k] or [0]), 2) for i in range(0, len(m['movimento']), k)], passo=k, som=m['som'])
    if feito and L:                                                                  # o corte mudou os tempos: a linha do tempo acompanha
        g, _ = editor.novo_quadro([tuple(s) for s in feito['segmentos']]); T = feito['quadros']; pos = lambda q, d: next((g(x) for x in (range(q, L['quadros']) if d > 0 else range(q - 1, -1, -1)) if g(x) is not None), T if d > 0 else 0)
        for q in L['cenas'] + L['legendas'] + L['sons']: q['ini'], q['fim'] = pos(q['ini'], 1), pos(q['fim'], -1) + 1
        L['legendas'] = [q for q in L['legendas'] if q['fim'] - q['ini'] > 3]; L['quadros'] = T
    T_ = m['quadros'] if m else 1e9
    for a in A: a['geral'] = a['fim'] - a['ini'] >= T_ * .9
    return dict(id=ep, video=v, videos=P.videos(ep), linha=L or dict(titulo=ep, cenas=equipe.cenas_de(ep, m, v)[1] if m else [], legendas=[], sons=[], quadros=m['quadros'] if m else 0), medidas=med, achados=A, regras=Q.resumo(A, ep), plano=memoria.plano(ep), aprovacoes=memoria.aprovacoes(ep), pedidos=memoria.pedidos(ep), conversa=memoria.conversa(ep), feito=feito)


@app.post('/api/ep/{ep}/debate')
def debate(ep: str, d: dict):
    existe(ep); v = achar(ep, d.get('video', ''))
    if not v: raise HTTPException(409, 'Este episódio ainda não tem vídeo. Coloque um arquivo em midia/' + ep)
    E, _ = equipe.debate(ep, v); return dict(eventos=E, video=v['nome'])


@app.post('/api/ep/{ep}/chat')
def conversar(ep: str, d: dict):
    existe(ep); t = str(d.get('texto', '')).strip()[:600]
    if not t: raise HTTPException(422, 'mensagem vazia')
    v = achar(ep, d.get('video', '')); E, cmd = chat.responder(ep, v, t, int(d.get('quadro', 0)))
    if cmd == 'debate' and v: E = E[:-1] + equipe.debate(ep, v)[0]
    return dict(eventos=E, comando=cmd)


@app.post('/api/ep/{ep}/acao')
def acao(ep: str, d: dict):
    existe(ep); t, c = d.get('tipo'), str(d.get('cena', ''))[:60]
    if t == 'aprovar_cena': memoria.aprovar(ep, c, 'aprovada')
    elif t == 'reabrir_cena': memoria.aprovar(ep, c, 'aberta')
    elif t == 'pedir_blender': memoria.aprovar(ep, c, 'ajuste'); return dict(ok=True, pedido=memoria.pedir(ep, c, str(d.get('texto') or 'Ajustar a cena')[:600]))
    elif t in ('op_aprovada', 'op_rejeitada', 'op_proposta'): memoria.mudar(int(d['id']), t[3:])
    elif t == 'aprovar_plano': [memoria.mudar(q['id'], 'aprovada') for q in memoria.plano(ep)]
    elif t == 'limpar': memoria.limpar(ep)
    elif t == 'zoom_cena': memoria.propor(ep, 'zoom', dict(ini=int(d['ini']), fim=int(d['fim']), fator=min(1.12, max(1.05, float(d.get('fator', 1.1)))), porque='Botão do painel'), 'oops', 'aprovada')
    elif t == 'licao': memoria.licao(ep, str(d.get('erro', ''))[:400], str(d.get('como_evitar', ''))[:400], str(d.get('qa', ''))[:40])
    elif t == 'biblia': return dict(ok=True, regra=memoria.para_biblia(int(d['id'])))
    else: raise HTTPException(422, 'ação desconhecida')
    return dict(ok=True)


@app.post('/api/ep/{ep}/gerar')
def gerar(ep: str, d: dict):
    """Monta o vídeo com o plano aprovado, em segundo plano; o andamento vai pelo WebSocket."""
    existe(ep); base = achar(ep, d.get('video', '')); ops = [q for q in memoria.plano(ep) if q['estado'] == 'aprovada']; antes = P.linhagem(base)
    if antes: base = next((v for v in P.videos(ep) if v['arquivo'] == antes['origem']), None)     # o plano é sempre contado no vídeo de origem
    if not base: raise HTTPException(409, 'Este episódio ainda não tem vídeo.')
    if not ops: raise HTTPException(409, 'Nenhum ajuste aprovado no plano.')
    if not OCUPADO.acquire(blocking=False): raise HTTPException(409, 'Já existe um vídeo sendo montado.')
    def faz():
        try:
            t = time.time(); out = editor.editar(ep, base, ops, lambda k: avisar_ja(dict(tipo='render', ep=ep, k=round(k, 3)))); v = achar(ep, out.stem); A = [a for a in Q.auditar(ep, v) if a['nivel'] == 'bloqueia']; f = P.ficha(out); m = M.medir(out)
            avisar_ja(dict(tipo='render_pronto', ep=ep, video=out.stem, base=base['nome'], segundos=round(f['duracao'], 2), antes=round(P.ficha(P.caminho(ep, base['tipo'], base['arquivo']))['duracao'], 2), levou=round(time.time() - t, 1), bloqueiam=len(A), lufs=(m['som'] or {}).get('lufs')))
        except Exception as e: avisar_ja(dict(tipo='render_erro', ep=ep, erro=str(e)[-300:]))
        finally: OCUPADO.release()
    threading.Thread(target=faz, daemon=True).start(); return dict(ok=True, ops=len(ops))


@app.post('/api/carregar')
def carregar(d: dict):
    """Traz para o estúdio um vídeo que já está na pasta do projeto."""
    s = next((q for q in P.soltos() if q['arquivo'] == d.get('arquivo') and q['tipo'] == 'video'), None)
    if not s: raise HTTPException(404, 'vídeo não encontrado no projeto')
    p = P.RAIZ / s['arquivo']; ep = d.get('ep') or re.sub(r'[^\w-]+', '_', p.stem)[:40]
    if not re.fullmatch(r'[\w-]{1,40}', ep): raise HTTPException(422, 'nome inválido')
    (P.MIDIA / ep).mkdir(exist_ok=True); shutil.copy2(p, P.MIDIA / ep / p.name); return dict(ep=ep, video=p.stem)


@app.put('/api/enviar')
async def enviar(req: Request, nome: str, ep: str = ''):
    """Vídeo escolhido no painel (qualquer pasta do computador)."""
    p = Path(nome).name; ep = ep or re.sub(r'[^\w-]+', '_', Path(p).stem)[:40]
    if Path(p).suffix.lower() not in P.VIDEO or not re.fullmatch(r'[\w-]{1,40}', ep): raise HTTPException(422, 'mande um vídeo .mp4, .mov, .webm ou .mkv')
    d = P.MIDIA / ep; d.mkdir(exist_ok=True); alvo = d / re.sub(r'[^\w.-]+', '_', p); tmp = alvo.with_suffix('.parte')
    with open(tmp, 'wb') as f:
        async for b in req.stream(): f.write(b)
    try: P.ficha(tmp)
    except Exception as e: tmp.unlink(missing_ok=True); raise HTTPException(422, str(e))
    tmp.replace(alvo); return dict(ep=ep, video=alvo.stem)


@app.websocket('/ws')
async def ws(w: WebSocket):
    o = w.headers.get('origin')
    if o and not re.fullmatch(r'http://(127\.0\.0\.1|localhost)(:\d+)?', o): await w.close(1008); return
    await w.accept(); REDE.add(w)
    try:
        while True: await w.receive_text()
    except WebSocketDisconnect: pass
    finally: REDE.discard(w)


app.mount('/midia', StaticFiles(directory=P.MIDIA)); app.mount('/saida', StaticFiles(directory=P.SAIDA))


@app.get('/{resto:path}')
def pagina(resto: str = ''):
    p = (DIST / resto).resolve()
    if resto.startswith('api/'): raise HTTPException(404)
    if resto and DIST.resolve() in p.parents and p.is_file(): return FileResponse(p)
    if (DIST / 'index.html').exists(): return FileResponse(DIST / 'index.html')
    return JSONResponse(dict(aviso='A interface ainda não foi montada: rode "npm install" e "npm run build" em frontend/.'))


if __name__ == '__main__':
    import uvicorn
    if '--abrir' in sys.argv: threading.Timer(1.5, lambda: webbrowser.open(f'http://127.0.0.1:{PORTA}')).start()
    print(f'\n  Brickville Studio 3D: http://127.0.0.1:{PORTA}\n  Modo seguro: R$ 0,00 gastos (ElevenLabs e Higgsfield bloqueados)\n'); uvicorn.run(app, host='127.0.0.1', port=PORTA, log_level='warning')
