"""Testes do estúdio, sem rede e sem gastar nada:   python testes/testar.py
Usa uma pasta de dados temporária: não mexe no plano, nas aprovações nem na memória do estúdio."""
import json, os, re, sys, tempfile
from pathlib import Path
AQUI = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(AQUI / 'backend')); TMP = Path(tempfile.mkdtemp())
import projeto as P
P.MIDIA, P.SAIDA = TMP / 'midia', TMP / 'saida'; P.DADOS = TMP / 'dados'; P.DADOS.mkdir()
for n in ('wiki_memory.json', 'problemas_antigos.json'): (P.DADOS / n).write_bytes((AQUI / 'dados' / n).read_bytes())
import memoria, qa_guard as Q, editor, chat, equipe, medidas as M
ruim = []
def vale(nome, ok): print(('  ok    ' if ok else '  FALHA ') + nome); ok or ruim.append(nome)

vale('os quatro documentos do projeto foram lidos', all(P.texto(n) for n in P.DOCS))
vale('os três pilotos têm guia', all(P.guia(e) for e in ('ep01', 'ep02', 'ep05')))
for t in ('CRUNCH!', 'PLOFT!', 'POC!', 'crunch', 'Ploft'): vale(f'barulho escrito é barrado: {t}', bool(Q.onomatopeia(t)))
for t in ('Eu cheguei primeiro.', 'Siiiiu!', 'Doutora, é grave?'): vale(f'fala normal passa: {t}', not Q.onomatopeia(t))
for e in ('ep01', 'ep02', 'ep05'): vale(f'{e}: nenhuma legenda do guia é barulho', not any(Q.onomatopeia(q['texto']) for q in P.linha_do_tempo(e)['legendas']))

ep = 'ep02'; L = P.linha_do_tempo(ep); C = L['cenas']
for t, a in (('Acelere o corte entre a cena 3 e 4', 'ritmo'), ('Refaça a câmera da cena 2', 'blender'), ('Teste legenda amarela estilo viral', 'legenda'), ('zoom na cena 2', 'zoom'), ('corta de 0:12 a 0:13', 'corte'), ('gera a voz no ElevenLabs', 'pago'), ('desfaz', 'desfazer')):
    vale(f'chat entende "{t}"', chat.entender(t, C)['acao'] == a)
S = editor.segmentos(100, [dict(tipo='corte', ini=10, fim=20), dict(tipo='zoom', ini=40, fim=60, fator=1.5)]); g, n = editor.novo_quadro(S)
vale('corte tira os quadros certos', n == 90 and g(15) is None and g(20) == 10); vale('zoom nunca passa de 112 %', max(s[2] for s in S) == 1.12)
for q in L['legendas']:
    x0, y0, x1, y1 = editor.caixa(q, dict(estilo='viral', idioma='pt'))
    if x0 < .04 or x1 > .96 or y0 < .1 or y1 > .82: vale(f'legenda fora da zona segura: {q["texto"]}', False)

d = P.MIDIA / ep; d.mkdir(parents=True); v = d / 'mudo_teste.mp4'
P.rodar([P.FFMPEG, '-y', '-f', 'lavfi', '-i', 'testsrc2=s=270x480:r=24:d=6', '-f', 'lavfi', '-i', 'sine=f=300:d=6', '-shortest', '-pix_fmt', 'yuv420p', v]); V = next(x for x in P.videos(ep) if x['arquivo'].endswith('mudo_teste.mp4'))
out = editor.editar(ep, V, [dict(tipo='corte', ini=24, fim=48), dict(tipo='zoom', ini=60, fim=90, fator=1.1), dict(tipo='legenda', estilo='viral', idioma='pt')], altura=960); f = P.ficha(out)
vale('FFmpeg monta corte, zoom e legenda', abs(f['duracao'] - 5) < .15 and (f['largura'], f['altura']) == (540, 960)); vale('som em −14 LUFS', abs((M.medir(out)['som'] or {}).get('lufs', 0) + 14) < 2.5)
E, _ = equipe.debate(ep, V); vale('o debate tem mesa, falas e fim', {'mesa', 'fala', 'progresso'} <= {e['tipo'] for e in E})
E, cmd = chat.responder(ep, V, 'pode gerar a voz no ElevenLabs', 0); vale('pedido pago vira trava, nunca comando', cmd is None and any(e['tipo'] == 'alerta' for e in E))
fonte = '\n'.join(p.read_text('utf8') for p in (AQUI / 'backend').glob('*.py')); vale('nenhum endereço da internet no servidor', not [u for u in re.findall(r'https?://([\w.\-]+)', fonte) if u not in ('127.0.0.1', 'localhost')])
print(f'\n{"TUDO CERTO" if not ruim else str(len(ruim)) + " FALHA(S)"}'); sys.exit(bool(ruim))
