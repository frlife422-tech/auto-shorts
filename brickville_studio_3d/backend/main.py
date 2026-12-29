"""Servidor do Brickville Studio 3D. Só atende este computador (127.0.0.1); não usa internet.   python main.py [porta]"""
import asyncio, os, re, sys, threading, time, webbrowser
from contextlib import asynccontextmanager
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import editor, evolucao, medidas as M, memoria, projeto as P, qa_guard as Q

DIST, PORTA = P.AQUI / 'frontend' / 'dist', int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else int(os.environ.get('BRICKVILLE_PORTA', 8765))
REDE, LACO = set(), {}


@asynccontextmanager
async def vida(app): LACO['l'] = asyncio.get_running_loop(); threading.Thread(target=vigiar, daemon=True).start(); yield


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


def vigiar():
    """O motor de evolução trabalha sozinho: percebe vídeo, relatório, regra ou lição nova e avisa a tela."""
    while True:
        try:
            if N := evolucao.atualizar(): avisar_ja(dict(tipo='evolucao', novas=[r['titulo'] for r in N]))
        except Exception as e: print('  evolução:', e)
        time.sleep(20)


@app.get('/api/estado')
def estado(): return dict(episodios=P.episodios(), documentos=P.documentos(), trava=memoria.wiki()['trava_creditos'])


@app.get('/api/evolucao')
def ver_evolucao(): return evolucao.painel()


@app.get('/api/ep/{ep}')
def episodio(ep: str, video: str = ''):
    existe(ep); v = achar(ep, video); L = P.linha_do_tempo(ep, v); feito = P.linhagem(v); m = M.medir(P.caminho(ep, v['tipo'], v['arquivo'])) if v else None; A = Q.auditar(ep, v)
    med = None
    if m: k = max(1, m['quadros'] // 240); med = dict(ficha=m['ficha'], quadros=m['quadros'], cortes=m['cortes'], energia=[round(max(m['movimento'][i:i + k] or [0]), 2) for i in range(0, len(m['movimento']), k)], passo=k, som=m['som'])
    if feito and L:                                                                  # o corte mudou os tempos: a linha do tempo acompanha
        g, _ = editor.novo_quadro([tuple(s) for s in feito['segmentos']]); T = feito['quadros']; pos = lambda q, d: next((g(x) for x in (range(q, L['quadros']) if d > 0 else range(q - 1, -1, -1)) if g(x) is not None), T if d > 0 else 0)
        for q in L['cenas'] + L['legendas'] + L['sons']: q['ini'], q['fim'] = pos(q['ini'], 1), pos(q['fim'], -1) + 1
        L['legendas'] = [q for q in L['legendas'] if q['fim'] - q['ini'] > 3]; L['quadros'] = T
    L = L or dict(titulo=ep.replace('_', ' ').capitalize(), cenas=P.cenas_de(ep, m, v) if m else [], legendas=[], sons=[], quadros=m['quadros'] if m else 0); T_ = m['quadros'] if m else 1e9
    for a in A: a['geral'] = a['fim'] - a['ini'] >= T_ * .9
    return dict(id=ep, video=v, videos=P.videos(ep), linha=L, medidas=med, achados=A, regras=Q.resumo(A, ep), quadros=P.storyboard(ep, v, L['cenas']))


@app.websocket('/ws')
async def ws(w: WebSocket):
    o = w.headers.get('origin')
    if o and not re.fullmatch(r'http://(127\.0\.0\.1|localhost)(:\d+)?', o): await w.close(1008); return
    await w.accept(); REDE.add(w)
    try:
        while True: await w.receive_text()
    except WebSocketDisconnect: pass
    finally: REDE.discard(w)


(P.DADOS / 'quadros').mkdir(exist_ok=True); app.mount('/quadros', StaticFiles(directory=P.DADOS / 'quadros')); app.mount('/midia', StaticFiles(directory=P.MIDIA)); app.mount('/saida', StaticFiles(directory=P.SAIDA))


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
