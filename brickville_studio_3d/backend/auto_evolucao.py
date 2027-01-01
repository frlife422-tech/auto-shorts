"""Auto-evolução do estúdio. Lê o repositório a cada passada, aprende com o que foi corrigido e devolve duas coisas que mudam de verdade:
o nível do estúdio 3D (com XP, sempre com a fonte) e as próximas propostas de episódio. Não usa rede e não gasta nada.
    python backend/auto_evolucao.py                        uma passada, com resumo
    python backend/auto_evolucao.py aprovar ep01 v3        grava a aprovação do dono do canal (só depois do sim por escrito)
    python backend/auto_evolucao.py publicar ep01          grava que o episódio foi ao ar"""
import json, re, sys, time
from functools import lru_cache
import memoria, projeto as P, qa_guard as Q

ARQ, BLENDER = P.DADOS / 'evolucao_state.json', P.RAIZ / 'tools' / 'blender' / 'pro'
NIVEIS = {1: 'Galpão Piloto', 2: 'Estúdio Profissional', 3: 'Complexo Brickville Studios'}
PONTOS = dict(regra=20, prova=5, versao=10, cena=3, roteiro=50, personagem=10, estrela=15, objeto=5, lugar=15, expressao=2, aprovado=100, publicado=200)
NOVOS = {'school': 'Escola', 'bank': 'Banco', 'park': 'Parque', 'mall': 'Shopping'}
LUGAR = {'cinema': 'Cinema', 'stadium': 'Estádio', 'hospital': 'Hospital', 'gym': 'Academia', 'apartment': 'Apartamento', 'tonys': 'Pizzaria do Tony', 'pizzeria': 'Pizzaria do Tony', **NOVOS}
ESTRELA = dict(cris='Cris R7', leo='Léo 10', ney='Ney Desmaio', ferro='Capitão Ferro', aranha='Garoto Aranha', morcego='Morcego', verde='Brutamontes Verde', bruxo='Bruxo Harry', sombrio='Lorde Sombrio', kaka='Kakareko')
ALIAS = dict(sombrio='lorde|sombrio|vader', cris='cris', ney='ney', leo='leo', ferro='ferro', aranha='aranha', morcego='morcego', verde='verde', bruxo='bruxo', kaka='kaka(?:reko)?')
FIXO = dict(bix='Bix', brutus='Brutus', tony='Tony', vo='Vó', policial='Policial', seguranca='Segurança', oops='Prof. Oops', confeiteiro='Confeiteiro', pipoqueiro='Pipoqueiro', diretor='Diretor', vizinha='Vizinha', sindico='Síndico', gerente='Gerente')
OBJETO = dict(sabre=('Sabre de luz', r'sab(?:er|re)|blade'), pipoca=('Balde de pipoca', r'bucket|kernels?|popcorn'), bola=('Bola', r'\bgoal\b.*\bball\b|\bball\b.*\bgoal\b|def .*ball'), bandeira=('Bandeirinha de escanteio', r'\bflag\b|bandeira'), apito=('Apito', r'whistle'), halter=('Halter', r'dumbbell|halter'), cadeira=('Cadeira de rodas', r'wheelchair|\bchair\b.*wheel|cadeira'), telefone=('Celular', r"'phone\w*'"), pizza=('Pizza', r"'pizza\w*'"))
# A regra geral que cada tipo de erro ensina, e o que ela passa a exigir das próximas propostas.
ENSINA = {
    'QA_03': ('Objeto que entra em cena tem de terminar em algum lugar que a câmera mostra.', 'Dizer onde cada objeto termina'), 'QA_08': ('Nada pode ficar entre a câmera e o rosto de quem reage.', 'Rosto livre na hora da reação'),
    'QA_09': ('Cada batida nasce da anterior, com "por isso" ou "mas". Batida que não muda nada sai.', 'Ligar as batidas com "por isso" e "mas"'), 'QA_10': ('Mudou de lugar ou de pose? A câmera mostra o caminho. Ninguém aparece pronto no corte.', 'Mostrar o caminho entre uma pose e outra'),
    'QA_11': ('Tudo que a história cita precisa existir na tela, com quem usa encostando de verdade.', 'Pôr na tela tudo que a história cita'), 'QA_12': ('Se a cena não funciona sem som, a piada ainda é de texto. Trocar fala por ação.', 'Contar a piada sem som'),
    'QA_13': ('Tela limpa: nenhum barulho escrito, nenhuma marca de trabalho.', 'Tela sem barulho escrito'), 'QA_14': ('Imagem nova a cada 2 ou 3 segundos. Plano parado além de 2,5 s perde gente.', 'Imagem nova a cada 2 ou 3 segundos'),
    'QA_15': ('O que o primeiro segundo promete, a virada entrega.', 'Entregar o que o gancho promete'), 'QA_16': ('A história muda a vida de alguém no fim, e a última imagem emenda na primeira.', 'Fim com consequência, emendado no começo')}

# ------------------------------------------------------------------ o que cada lugar e cada estrela já oferecem de piada (base: plano_cidade.md e fichas aprovadas)
CENARIO = {
    'Academia': dict(cresce='o peso da barra', pede='só mais uma repetição', trapaca='enche a barra de pesos de isopor para impressionar', castigo='o ventilador liga e a barra sai voando com ele', tarefa='esperar a vez no aparelho', missao='tirar o celular de baixo de uma barra que ninguém levanta', guarda='o Segurança', detalhe='os pesos dele são de verdade, e os do campeão, não'),
    'Pizzaria do Tony': dict(cresce='a massa no forno', pede='uma borda extra', trapaca='troca o próprio pedido pelo da mesa ao lado', castigo='a pizza trocada é a de pimenta', tarefa='esperar a pizza sem dormir', missao='devolver a última fatia antes que notem', guarda='o Tony', detalhe='o recheio anda sozinho embaixo do queijo'),
    'Escola': dict(cresce='a redação de castigo', pede='um minuto a mais de prova', trapaca='escreve a cola na sola do tênis', castigo='alguém pede para todos tirarem os sapatos', tarefa='responder a chamada', missao='trocar a bola presa no telhado por outra igual', guarda='o Diretor', detalhe='o ponteiro do relógio anda para trás sempre que o Bix olha'),
    'Banco': dict(cresce='a fila de senhas', pede='trocar uma nota', trapaca='finge um pé quebrado para usar a fila rápida', castigo='a fila rápida exige pular num pé só até o caixa', tarefa='passar na porta com detector', missao='recuperar o cartão engolido pela máquina', guarda='o Gerente', detalhe='a planta do saguão segura a senha premiada'),
    'Parque': dict(cresce='o bando de pombos', pede='um pedaço de pipoca', trapaca='guarda lugar no balanço com um casaco', castigo='um pombo adota o casaco como ninho', tarefa='alimentar os patos', missao='tirar o boné do meio do lago', guarda='a Vó', detalhe='o banco que todos evitam está com a tinta fresca'),
    'Shopping': dict(cresce='a pilha de caixas', pede='só um par de tênis', trapaca='fica parado na vitrine para não pagar', castigo='alguém compra o manequim', tarefa='descer a escada rolante que sobe', missao='devolver um presente antes de ele ser aberto', guarda='o Segurança', detalhe='o manequim troca de pose toda vez que alguém vira'),
    'Apartamento': dict(cresce='a montanha de louça', pede='cinco minutos de sofá', trapaca='esconde a louça dentro do forno', castigo='o Brutus liga o forno para esquentar a pizza', tarefa='trocar uma lâmpada', missao='levar o sofá para fora sem acordar a Vizinha', guarda='o Síndico', detalhe='o sofá fica um pouco mais perto da porta a cada corte'),
}
EXPR = dict(angry='brava', happy='feliz', panic='de pânico', rage='de fúria', shocked='de choque', suspicious='desconfiada', tired='cansada', scheming='de quem trama', smug='convencida', sad='triste')
MANIA = {'cris': 'comemora qualquer coisa com um pulo e um giro', 'leo': 'resolve tudo com um toque e vai embora quieto', 'ney': 'desmaia se alguém chega perto', 'ferro': 'tem uma máquina de pipoca dentro do peito', 'aranha': 'só anda pelo teto', 'morcego': 'entra sempre pela sombra mais próxima', 'verde': 'é delicado, mas quebra o que toca', 'bruxo': 'lança um feitiço que acerta o objeto errado', 'sombrio': 'trata tudo como batalha final', 'kaka': 'passa meia hora carregando energia'}


def ler():
    e = P.ler_json(ARQ, {}); [e.setdefault(k, v) for k, v in dict(passadas=0, xp=[], regras=[], propostas=0, aprovados={}, publicados={}, nivel=1, marcos_em={}, abertos={}).items()]; return e
def gravar(e): e['atualizado'] = time.strftime('%Y-%m-%d %H:%M'); p = ARQ.with_suffix('.tmp'); p.write_text(json.dumps(e, ensure_ascii=False, indent=1), 'utf8'); p.replace(ARQ)
def _fonte(nome): p = BLENDER / nome; return p.read_text('utf8', 'replace') if p.exists() else ''


def _sem_nota(t): return re.sub(r'"""(?:.|\n)*?"""|(?m:#.*$)', '', t)
@lru_cache(64)
def _elenco(carimbo): return set(re.findall(r"^C\('(\w+)'", _fonte('cast.py'), re.M)), {n.rstrip('_') for n in re.findall(r'@ob\([^\n]*\)\ndef (\w+)', _fonte('objects.py'))}, set(re.findall(r"^\s*'(\w+)': (?:dict|\()", _fonte('faces.py'), re.M)) - set(ESTRELA) - set(FIXO) - {'neutral'}
def _data(nome): p = BLENDER / nome; return int(p.stat().st_mtime) if p.exists() else 0


def roteiro(ep):
    """O que o roteiro em Blender de um episódio usa de verdade: lugar, hora, elenco, estrelas, objetos, expressões."""
    t = _sem_nota(_fonte(f'{ep}.py'))
    if not t: return None
    F, _, X = _elenco((_data('cast.py'), _data('objects.py'), _data('faces.py'))); nomes = set(re.findall(r"'(\w+)'", t)); cenas = re.findall(r"@shot\('(\w+)',\s*(\d+)(?:,\s*'(\w+)')?\)\s*\ndef (\w+)", t); horas = [h or 'day' for _, _, h, _ in cenas]
    hora = max(set(horas), key=horas.count) if horas else 'day'
    return dict(cenas=[c[3] for c in cenas], lugares=sorted({c[0] for c in cenas}), clima='chuva' if hora == 'rain' else 'noite' if hora == 'night' else 'dia', elenco=sorted(nomes & F), estrelas=[k for k, a in ALIAS.items() if re.search(rf"'(?:{a})'", t, re.I)], objetos=[k for k, (_, r) in OBJETO.items() if re.search(r, t, re.I)], expressoes=sorted(x for x in nomes & X if len(x) > 2))
def todos(): return {p.stem: r for p in sorted(BLENDER.glob('ep[0-9][0-9].py')) if (r := roteiro(p.stem))}
def clima(ep): r = roteiro(ep); return r['clima'] if r else 'dia'


def oito_testes(ep):
    """QA_09 a QA_16 na versão atual. 'olho' = a máquina não mede, depende de gente."""
    v = P.principal(ep); A = Q.resumo(Q.auditar(ep, v), ep); L = [r for r in A if 9 <= int(r['id'][3:5]) <= 16]; return dict(versao=v['nome'] if v else '', passou=bool(v) and 'antes' not in v['nome'] and not any(r['estado'] == 'bloqueia' for r in L), bloqueia=[r['id'][:5] for r in A if r['estado'] == 'bloqueia'], olho=sum(r['estado'] == 'olho' for r in L))


def aprender(e, R, testes):
    """Erro corrigido vira regra geral. A mesma lição, aprendida em mais lugares, fica mais forte."""
    G = {}
    for l in memoria.wiki()['licoes']:
        if (k := l['qa'][:5]) in ENSINA: G.setdefault(k, []).append(dict(ep=l['ep'], erro=l['erro'], correcao=l['como_evitar'].replace('Na versão nova: ', ''), data=l['quando']))
    novas = []
    for k, L in G.items():
        r = next((x for x in e['regras'] if x['qa'] == k), None); n = len(L); ult = max(L, key=lambda q: q['data'])
        if r and r['forca'] == n: continue
        if not r: r = dict(qa=k, data=time.strftime('%Y-%m-%d')); e['regras'].append(r); novas.append(r)
        r.update(regra=ENSINA[k][0], exige=ENSINA[k][1], forca=n, episodios=sorted({P.PILOTOS.get(q['ep'], (q['ep'],))[0] for q in L}), exemplo=ult['erro'], correcao=ult['correcao'], mudou=time.strftime('%Y-%m-%d'))
    for ep, t in testes.items():                                                       # roteiro que passou: a fórmula dele vira referência
        k = f'passou_{ep}'
        if t['passou'] and not any(x['qa'] == k for x in e['regras']):
            r = R[ep]; num = P.PILOTOS.get(ep, (ep,))[0]; d = P.linha_do_tempo(ep); s = d['quadros'] / P.FPS if d else 0
            q = dict(qa=k, data=time.strftime('%Y-%m-%d'), mudou=time.strftime('%Y-%m-%d'), regra=f'O {num} não tem bloqueio nos testes 9 a 16 ({t["olho"]} deles só gente confere): {len(r["cenas"])} batidas em {s:.0f} s, com {len(r["objetos"])} objetos que empurram a história.', exige='', forca=1, episodios=[num], exemplo='', correcao=''); e['regras'].append(q); novas.append(q)
    e['regras'].sort(key=lambda r: (-r['forca'], r['qa'])); return novas


def corrigidos(e, testes):
    """Bloqueio que estava na auditoria e sumiu na medição seguinte: foi corrigido, então vira lição. É aqui que o ciclo fecha."""
    for ep, t in testes.items():
        if not t['versao'] or 'antes' in t['versao']: continue
        agora = {a['cena'] + '|' + a['regra']: a for a in Q.auditar(ep, P.principal(ep)) if a['nivel'] == 'bloqueia'}; antes = e['abertos'].get(ep, {})
        for k, a in antes.items():
            if k not in agora: memoria.licao(ep, a['erro'], a['proposta'], a['regra'], 'seguranca')
        e['abertos'][ep] = {k: dict(erro=a['diagnostico'], proposta=a['proposta'], regra=a['regra']) for k, a in agora.items()}


def contar(e, R, testes, ev):
    """XP: só entra o que existe no repositório, uma vez cada, com a fonte."""
    ja = {x['id'] for x in e['xp']}; novo = []
    def mais(i, tipo, texto, fonte, area, data=None):
        if i not in ja: ja.add(i); x = dict(id=i, pts=PONTOS[tipo], texto=texto, fonte=fonte, area=area, data=data or time.strftime('%Y-%m-%d')); e['xp'].append(x); novo.append(x)
    for r in e['regras']:
        if not r['qa'].startswith('passou'): mais('regra_' + r['qa'], 'regra', r['regra'], f'{r["forca"]} erro(s) corrigido(s) em {", ".join(r["episodios"])}', 'roteiro', r['data'])
    for l in memoria.wiki()['licoes']: mais(f'licao_{l["id"]}', 'prova', 'Corrigido: ' + l['erro'], 'wiki_memory.json, ' + P.PILOTOS.get(l['ep'], (l['ep'],))[0], 'roteiro', l['quando'])
    for ep, r in R.items():
        num = P.PILOTOS.get(ep, (ep,))[0]; B = P.blender(ep).get('cenas', {}); arq = f'tools/blender/pro/{ep}.py'
        for c in r['cenas']:
            if c in B and not [f for f in B[c].get('falhas', []) if f.get('nivel', 'bloqueia') == 'bloqueia']: mais(f'cena_{ep}_{c}', 'cena', f'{num}: a cena "{P.ROTULO.get(ep, {}).get(c, c)}" passou no teste de corpo e objeto', f'episodes/v2/{ep}.qa.json', '3d')
        for k in r['elenco']: mais('pers_' + k, 'personagem', f'{FIXO.get(k, k.capitalize())} entrou em cena', arq, 'personagens')
        for k in r['estrelas']: mais('est_' + k, 'estrela', f'{ESTRELA[k]} estreou num roteiro', arq, 'personagens')
        for k in r['objetos']: mais('obj_' + k, 'objeto', f'{OBJETO[k][0]} virou objeto de cena', arq, '3d')
        for k in r['lugares']: mais('lug_' + k, 'lugar', f'{LUGAR.get(k, k.capitalize())} virou cenário de episódio', arq, 'cidade')
        for k in r['expressoes']: mais('exp_' + k, 'expressao', f'Cara {EXPR.get(k, k)} usada em cena', arq, 'personagens')
        if testes.get(ep, {}).get('passou'): mais('rot_' + ep, 'roteiro', f'{num}: roteiro sem bloqueio nos testes 9 a 16', 'qa_guard.py', 'roteiro')
    for r in ev:
        if r['estado'] == 'aplicado' and 'medida contra' in r['titulo']: mais(f'ver_{r.get("ep")}_{r.get("versao")}', 'versao', r['titulo'], 'Medição do vídeo', '3d', r['data'])
    for ep, d in e['aprovados'].items(): mais('apr_' + ep, 'aprovado', f'{P.PILOTOS.get(ep, (ep,))[0]}: aprovado pelo dono do canal', 'Registro de aprovação', 'roteiro', d['data'])
    for ep, d in e['publicados'].items(): mais('pub_' + ep, 'publicado', f'{P.PILOTOS.get(ep, (ep,))[0]}: no ar', 'Registro de publicação', 'roteiro', d['data'])
    return novo


def marcos(e, R, testes):
    M = []
    for ep, (num, lugar, _) in P.PILOTOS.items():
        t = testes.get(ep, {}); M += [dict(nivel=2, texto=f'{num} {lugar}: versão 3 montada', feito='v3' in t.get('versao', '')), dict(nivel=2, texto=f'{num} {lugar}: nenhum bloqueio na auditoria', feito='v3' in t.get('versao', '') and not t.get('bloqueia')), dict(nivel=2, texto=f'{num} {lugar}: aprovado por você', feito=ep in e['aprovados'])]
    usados = {l for r in R.values() for l in r['lugares']}; return M + [dict(nivel=3, texto=f'3 primeiros episódios no ar ({len(e["publicados"])} de 3)', feito=len(e['publicados']) >= 3), dict(nivel=3, texto='Um cenário novo num roteiro: Escola, Banco, Parque ou Shopping', feito=bool(usados & set(NOVOS)))]


def propor(e, R, evo, quantas=1):
    """Ideia nova montada com o que foi aprendido: estrutura menos usada, lugar e estrela que ainda não apareceram, e as regras mais fortes como exigência."""
    usados = {LUGAR.get(l) for r in R.values() for l in r['lugares']}; reg = evo['registros']; ja = [r.get('lugar') for r in reg if r.get('lugar')]; estr = {k for r in R.values() for k in r['estrelas']}; dito = ' '.join(r.get('elenco', '') + ' ' + r.get('texto', '') for r in reg); S = [r for r in e['regras'] if r.get('exige')][:3]; out = []
    for _ in range(quantas):
        import evolucao as E
        s = E.estrutura_da_vez(evo); n = e['propostas']; L = sorted(CENARIO, key=lambda l: (l in usados, ja.count(l), list(CENARIO).index(l))); lug = L[n % min(3, len(L))]; c = CENARIO[lug]; K = sorted(ESTRELA, key=lambda k: (k in estr, dito.count(ESTRELA[k]), list(ESTRELA).index(k))); k = K[0]; g = c['guarda']; em = {'Escola': 'na Escola', 'Academia': 'na Academia', 'Pizzaria do Tony': 'na Pizzaria do Tony'}.get(lug, 'no ' + lug)
        cap = lambda t: t[:1].upper() + t[1:]; nomeg = g.split(' ', 1)[1]; gx = nomeg if nomeg not in ('Bix', 'Brutus') else 'Policial'
        T = {1: dict(titulo=f'Só Mais Um Pouco, {em}', elenco=f'Bix, Brutus, {gx}', texto=f'{cap(c["cresce"])} já está do tamanho do Bix quando o vídeo abre, e ele está embaixo.', virada=f'O Bix tinha pedido {c["pede"]}. O Brutus entende "mais" ao pé da letra, e {c["cresce"]} não para: pega também {g}.', loop=f'Alguém pede {c["pede"]} de novo, e {c["cresce"]} cresce outra vez.'),
             2: dict(titulo=f'Esperto Demais, {em}', elenco=f'Bix, Brutus, {gx}', texto=f'O Bix {c["trapaca"]}, olhando para os lados.', virada=f'Dá certo por 3 segundos. Aí {c["castigo"]}, e o Brutus aplaude achando que era o plano.', loop='O Bix escapa, vê outra chance de trapaça e faz tudo de novo.'),
             3: dict(titulo=f'{ESTRELA[k]} {em}', elenco=f'{ESTRELA[k]}, Bix, Brutus', texto=f'{ESTRELA[k]} já está tentando {c["tarefa"]}, e dando errado.', virada=f'{ESTRELA[k]} {MANIA[k]}. Por isso a tarefa mais simples do lugar vira confusão, mas é o jeito dele que salva o Bix no fim.', loop='Ele termina, olha em volta e volta para o começo da fila.'),
             4: dict(titulo=f'Ninguém Pode Ver, {em}', elenco=f'Bix, Brutus, {gx}', texto=f'O Bix e o Brutus estão parados como estátuas enquanto {g} passa a um palmo deles.', virada=f'Eles precisam {c["missao"]}. O Brutus se esconde atrás de coisas menores que ele, mas é o Bix que entrega os dois.', loop=f'A missão dá certo, e {g} volta. Os dois viram estátua de novo.'),
             5: dict(titulo=f'Você Viu?, {em}', elenco=f'Bix, Brutus, {gx}', texto=f'O Bix jura que está tudo normal, e atrás dele {c["detalhe"]}.', virada=f'Cada vez que o Bix vira, tudo para. O Brutus vê, tenta avisar por mímica, e {g} entende outra coisa.', loop='Na última imagem o detalhe está de volta ao lugar do começo.')}[s]
        if Q.onomatopeia(' '.join(T.values())): e['propostas'] += 1; continue
        r = E.anotar(evo, 'roteiro', T['titulo'], T['texto'], 'ideia', fonte='Motor de auto-evolução', estrutura=s, lugar=lug, elenco=T['elenco'], virada=T['virada'], loop=T['loop'], exige=[x['exige'] for x in S]); e['propostas'] += 1
        if r: out.append(r); ja.append(lug)
    return out


def passada(evo):
    """Chamada pelo motor de evolução a cada volta. Devolve as novidades em texto."""
    e = ler(); antes = json.dumps([e['xp'], e['regras'], e['nivel'], e['abertos']], sort_keys=True); R = todos(); testes = {ep: oito_testes(ep) for ep in R if ep in P.PILOTOS}; corrigidos(e, testes); regras = aprender(e, R, testes); xp = contar(e, R, testes, evo['registros']); M = marcos(e, R, testes)
    n = 1 + all(m['feito'] for m in M if m['nivel'] == 2); n += n == 2 and all(m['feito'] for m in M if m['nivel'] == 3); N = []
    for m in M:
        if m['feito']: e['marcos_em'].setdefault(m['texto'], time.strftime('%Y-%m-%d'))
    if n != e['nivel']: N.append(f'O estúdio chegou ao nível {n}: {NIVEIS[n]}'); e['nivel'] = n
    N += [f'{r["episodios"][0]} sem bloqueio nos testes 9 a 16|{r["regra"]}' if r['qa'].startswith('passou') else f'Regra nova: {r["exige"][0].lower() + r["exige"][1:]}|{r["regra"]} Já entrou no estúdio, na bíblia e nas próximas propostas.' for r in regras]
    if regras and evo['visto'].get('partida'): N += ['Nova proposta: ' + r['titulo'] for r in propor(e, R, evo)]   # cada coisa aprendida rende uma ideia nova
    if N or xp or antes != json.dumps([e['xp'], e['regras'], e['nivel'], e['abertos']], sort_keys=True): e['passadas'] += 1; gravar(e)
    return N


def painel():
    e = ler(); R = todos(); testes = {ep: oito_testes(ep) for ep in R if ep in P.PILOTOS}; M = marcos(e, R, testes); [m.update(data=e['marcos_em'].get(m['texto'], '')) for m in M]; n = e['nivel']; hoje = time.strftime('%Y-%m-%d'); alvo = min(3, n + 1); L = [m for m in M if m['nivel'] == alvo]; obj = [k for k in OBJETO if any(k in r['objetos'] for r in R.values())]
    dias = sorted({x['data'] for x in e['xp']}, reverse=True); usados = {l for r in R.values() for l in r['lugares']}
    return dict(numero=n, nome=NIVEIS[n], nomes=NIVEIS, xp=sum(x['pts'] for x in e['xp']), hoje=sum(x['pts'] for x in e['xp'] if x['data'] == hoje), registro=sorted(e['xp'], key=lambda x: (x['data'], x['pts']), reverse=True), dias=dias, marcos=M, alvo=alvo, feitos=sum(m['feito'] for m in L), total=len(L), regras=e['regras'], props=obj, nomes_props={k: OBJETO[k][0] for k in obj},
                estrelas=[k for k in ESTRELA if any(k in r['estrelas'] for r in R.values())], lugares=sorted(LUGAR.get(l, l) for l in usados), catalogo=len(_elenco((_data('cast.py'), _data('objects.py'), _data('faces.py')))[1]), testes=testes, atualizado=e.get('atualizado', ''))


def na_biblia(e):
    """Linhas do histórico que vão para a bíblia, entre as marcas da evolução."""
    L = ['**Regras aprendidas com erros corrigidos:**'] + [f'- {r["regra"]} ({r["forca"]}× em {", ".join(r["episodios"])}; última: {r["exemplo"].rstrip(".")})' if r['exemplo'] else f'- {r["regra"]}' for r in e['regras']]
    return L + ['', f'**Estúdio:** nível {e["nivel"]}, {NIVEIS[e["nivel"]]}, com {sum(x["pts"] for x in e["xp"])} XP. Fontes em `brickville_studio_3d/dados/evolucao_state.json`.', '']


if __name__ == '__main__':
    import evolucao as E
    a = sys.argv[1:]
    if a and a[0] in ('aprovar', 'publicar') and len(a) > 1 and a[1] in P.PILOTOS: e = ler(); e['aprovados' if a[0] == 'aprovar' else 'publicados'][a[1]] = dict(data=time.strftime('%Y-%m-%d'), versao=(a + [''])[2]); gravar(e)
    N = E.atualizar(); d = painel(); print(f'Nível {d["numero"]} ({d["nome"]}), {d["xp"]} XP; {d["feitos"]} de {d["total"]} marcos para o nível {d["alvo"]}; {len(d["regras"])} regras; {len(N)} novidade(s)'); [print('  ', r['titulo']) for r in N]
