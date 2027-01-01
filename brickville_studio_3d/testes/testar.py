"""Testes do estúdio, sem rede e sem gastar nada:   python testes/testar.py
Usa uma pasta de dados temporária: não mexe no plano, nas aprovações nem na memória do estúdio."""
import json, os, re, sys, tempfile
from pathlib import Path
AQUI = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(AQUI / 'backend')); TMP = Path(tempfile.mkdtemp())
import projeto as P
P.MIDIA, P.SAIDA = TMP / 'midia', TMP / 'saida'; P.DADOS = TMP / 'dados'; P.DADOS.mkdir()
for n in ('wiki_memory.json', 'problemas_antigos.json'): (P.DADOS / n).write_bytes((AQUI / 'dados' / n).read_bytes())
import memoria, qa_guard as Q, editor, evolucao as E, medidas as M
ruim = []
def vale(nome, ok): print(('  ok    ' if ok else '  FALHA ') + nome); ok or ruim.append(nome)

vale('os quatro documentos do projeto foram lidos', all(P.texto(n) for n in P.DOCS))
vale('os três pilotos têm guia', all(P.guia(e) for e in ('ep01', 'ep02', 'ep05')))
for t in ('CRUNCH!', 'PLOFT!', 'POC!', 'crunch', 'Ploft'): vale(f'barulho escrito é barrado: {t}', bool(Q.onomatopeia(t)))
for t in ('Eu cheguei primeiro.', 'Siiiiu!', 'Doutora, é grave?'): vale(f'fala normal passa: {t}', not Q.onomatopeia(t))
for e in ('ep01', 'ep02', 'ep05'): vale(f'{e}: nenhuma legenda do guia é barulho', not any(Q.onomatopeia(q['texto']) for q in P.linha_do_tempo(e)['legendas']))

ep = 'ep02'; L = P.linha_do_tempo(ep)
S = editor.segmentos(100, [dict(tipo='corte', ini=10, fim=20), dict(tipo='zoom', ini=40, fim=60, fator=1.5)]); g, n = editor.novo_quadro(S)
vale('corte tira os quadros certos', n == 90 and g(15) is None and g(20) == 10); vale('zoom nunca passa de 112 %', max(s[2] for s in S) == 1.12)
for q in L['legendas']:
    x0, y0, x1, y1 = editor.caixa(q, dict(estilo='viral', idioma='pt'))
    if x0 < .04 or x1 > .96 or y0 < .1 or y1 > .82: vale(f'legenda fora da zona segura: {q["texto"]}', False)

d = P.MIDIA / ep; d.mkdir(parents=True); v = d / 'mudo_teste.mp4'
P.rodar([P.FFMPEG, '-y', '-f', 'lavfi', '-i', 'testsrc2=s=270x480:r=24:d=6', '-f', 'lavfi', '-i', 'sine=f=300:d=6', '-shortest', '-pix_fmt', 'yuv420p', v]); V = next(x for x in P.videos(ep) if x['arquivo'].endswith('mudo_teste.mp4'))
out = editor.editar(ep, V, [dict(tipo='corte', ini=24, fim=48), dict(tipo='zoom', ini=60, fim=90, fator=1.1), dict(tipo='legenda', estilo='viral', idioma='pt')], altura=960); f = P.ficha(out)
vale('FFmpeg monta corte, zoom e legenda', abs(f['duracao'] - 5) < .15 and (f['largura'], f['altura']) == (540, 960)); vale('som em −14 LUFS', abs((M.medir(out)['som'] or {}).get('lufs', 0) + 14) < 2.5)
sb = P.storyboard(ep, V, P.cenas_de(ep, M.medir(P.caminho(ep, V['tipo'], V['arquivo'])), V)); vale('o mural recebe um quadro de cada cena', bool(sb) and (P.DADOS / 'quadros' / Path(sb['url']).name).stat().st_size > 3000)
for n, r in (('v3_mudo', 'Versão 3, muda'), ('v3_legendas_guia', 'Versão 3, com legendas guia'), ('antes_v2', 'Versão 2, anterior')): vale(f'nome da versão: {r}', P.rotulo(n) == r)
E.resumo_na_biblia = lambda e: None; N = E.atualizar(); vale('primeira passada solta uma ideia por área', {x['area'] for x in N if x['estado'] == 'ideia'} == set(E.AREAS)); vale('sem novidade, nada é registrado', E.atualizar() == [])
P.rodar([P.FFMPEG, '-y', '-f', 'lavfi', '-i', 'testsrc2=s=270x480:r=24:d=4', '-f', 'lavfi', '-i', 'color=red:s=270x480:r=24:d=4', '-filter_complex', 'concat=n=2', '-pix_fmt', 'yuv420p', d / 'mudo_teste2.mp4']); N = E.atualizar(); vale('versão nova de vídeo entra sozinha no painel, com medida', any(x['ep'] == ep and 'medida contra' in x['titulo'] for x in N if x.get('ep')))
vale('toda ideia espera aprovação', all(x['estado'] == 'ideia' for x in E.ler()['registros'] if x['fonte'] == 'Banco de ideias')); B = P.ler_json(E.BANCO, {}); vale('o banco cobre as 5 estruturas', {q['estrutura'] for q in B['roteiro']} == set(E.ESTRUTURAS)); d_ = E.painel(); vale('a próxima estrutura é uma que ainda não foi usada', not next(s for s in d_['estruturas'] if s['vez'])['episodios'])
vale('nenhuma ideia do banco usa barulho escrito', not any(Q.onomatopeia(str(v)) for L_ in B.values() for q in L_ for v in q.values()))
# motor de auto-evolução: só marcos reais fazem o estúdio crescer
import auto_evolucao as AE
v = AE.painel(); vale('o nível sai dos marcos, nunca de simulação', v['numero'] == (1 if v['feitos'] < v['total'] else v['numero']) and v['total'] > 0)
vale('o XP é a soma do registro', v['xp'] == sum(x['pts'] for x in v['registro'])); vale('nenhum ganho de XP conta duas vezes', len({x['id'] for x in v['registro']}) == len(v['registro']))
vale('todo XP diz de onde veio', all(x['fonte'] and x['texto'] for x in v['registro'])); vale('toda regra aprendida tem erro e correção', all(r['regra'] and r['exemplo'] and r['correcao'] for r in v['regras'] if r['exige']))
vale('ninguém aprovou no lugar de você', not any(m['feito'] for m in v['marcos'] if 'aprovado por você' in m['texto'])); vale('#1 é de noite, #2 e #5 são de dia', [AE.clima(x) for x in ('ep01', 'ep02', 'ep05')] == ['noite', 'dia', 'dia'])
fonte = '\n'.join(p.read_text('utf8') for p in (AQUI / 'backend').glob('*.py')); vale('sem chat e sem debate no servidor', '/chat' not in fonte and 'def debate' not in fonte); vale('nenhum endereço da internet no servidor', not [u for u in re.findall(r'https?://([\w.\-]+)', fonte) if u not in ('127.0.0.1', 'localhost')])
print(f'\n{"TUDO CERTO" if not ruim else str(len(ruim)) + " FALHA(S)"}'); sys.exit(bool(ruim))
