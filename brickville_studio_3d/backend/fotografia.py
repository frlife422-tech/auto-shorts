"""Monta a página de demonstração (sem servidor): os mesmos dados do estúdio, fotografados, com vídeos leves.
    cd frontend && npx vite build --mode demo && cd .. && python backend/fotografia.py"""
import json, shutil
from concurrent.futures import ThreadPoolExecutor
import main, projeto as P

OUT = P.AQUI / 'frontend' / 'dist-demo'; F = dict(estado=main.estado(), evolucao=main.ver_evolucao(), eps={}); filas = []
F['estado']['episodios'] = [e for e in F['estado']['episodios'] if e['id'] in P.PILOTOS]
for e in F['estado']['episodios']:
    V = {}
    for v in P.videos(e['id']):
        d = main.episodio(e['id'], v['nome']); V[v['nome']] = d; filas.append((P.caminho(e['id'], v['tipo'], v['arquivo']), OUT / d['video']['url'].lstrip('/')))
        if d['quadros']: q = OUT / d['quadros']['url'].lstrip('/'); q.parent.mkdir(exist_ok=True); shutil.copy(P.DADOS / d['quadros']['url'].lstrip('/'), q)
    F['eps'][e['id']] = dict(padrao=P.principal(e['id'])['nome'], versoes=V)
def leve(x):
    g = P.DADOS / 'quadros' / f'leve_{x[1].parent.name}_{x[1].stem}_{x[0].stat().st_size}.mp4'
    if not g.exists(): P.rodar([P.FFMPEG, '-hide_banner', '-nostdin', '-loglevel', 'error', '-y', '-threads', '2', '-i', x[0], '-vf', 'scale=720:-2', '-c:v', 'libx264', '-preset', 'medium', '-crf', '27', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', g])
    x[1].parent.mkdir(parents=True, exist_ok=True); shutil.copy(g, x[1])
with ThreadPoolExecutor(2) as T: list(T.map(leve, filas))
(OUT / 'demo').mkdir(exist_ok=True); (OUT / 'demo' / 'dados.json').write_text(json.dumps(F, ensure_ascii=False), 'utf8')
p = OUT / 'index.html'; h = p.read_text('utf8')
if 'claude:search' not in h: p.write_text(h.replace('</title>', '</title>\n<meta name="claude:search" content="Estúdio de gravação 3D ao vivo com personagens de bloco trabalhando sozinhos em quatro setores: set de gravação, sala de roteiro, oficina 3D e ilha de montagem. A pessoa troca de câmera, escolhe o episódio, assiste ao vídeo no telão e abre o painel de evolução do canal.">', 1), 'utf8')
print(sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) // 1000, 'kB,', sum(1 for f in OUT.rglob('*') if f.is_file()), 'arquivos')
