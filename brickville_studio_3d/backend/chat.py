"""O chat: português livre -> uma ação do estúdio. Primeiro as regras locais (exatas, sempre iguais). Só o que elas não entendem vai para o Ollama (qwen2.5:7b), se estiver ligado.
Nada aqui chama serviço pago: esse caminho não existe no código."""
import json, os, re, unicodedata, urllib.request
import editor, equipe as T, medidas as M, memoria, projeto as P, qa_guard as Q

OLLAMA, MODELO = os.environ.get('OLLAMA_HOST', 'http://127.0.0.1:11434'), os.environ.get('BRICKVILLE_MODELO', 'qwen2.5:7b')
if '://' not in OLLAMA: OLLAMA = 'http://' + OLLAMA
ACOES = ('ritmo', 'corte', 'zoom', 'velocidade', 'legenda', 'trilha', 'blender', 'auditar', 'gerar', 'mostrar', 'desfazer', 'limpar', 'regra', 'conversa')
NUM = dict(um=1, uma=1, primeira=1, dois=2, duas=2, segunda=2, tres=3, terceira=3, quatro=4, quarta=4, cinco=5, quinta=5, seis=6, sexta=6, sete=7, setima=7, oito=8, oitava=8, nove=9, nona=9, dez=10, decima=10, onze=11, doze=12)


def liso(t): return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if unicodedata.category(c) != 'Mn')


def ollama_vivo():
    try:
        with urllib.request.urlopen(OLLAMA + '/api/tags', timeout=.6) as r: return any(q['name'].startswith(MODELO.split(':')[0]) for q in json.load(r).get('models', []))
    except Exception: return False


def cenas_no_texto(t, cenas):
    N = [int(x) for x in re.findall(r'(?:cenas?|batidas?|planos?)\s*(?:n[ouº°]?\s*)?(\d{1,2})', t)]
    if N: N += [int(x) for x in re.findall(r'(?:cenas?|batidas?|planos?)\s*\d{1,2}\s*(?:e|a|ate|,|para|pra)\s*(?:a\s+)?(?:cena\s+)?(\d{1,2})\b', t)]
    N += [NUM[x] for x in re.findall(r'(?:cena|batida)s?\s+(\w+)', t) + re.findall(r'(\w+)\s+(?:cena|batida)', t) if x in NUM]
    if 'ultima cena' in t or 'cena final' in t: N.append(len(cenas))
    N = [n - 1 for n in dict.fromkeys(N) if 1 <= n <= len(cenas)]
    return N or [i for i, c in enumerate(cenas) if re.search(rf'\b{re.escape(liso(c["nome"]))}\b', t)]


def cena_por_assunto(t, cenas):
    """A cena cujo resumo divide mais palavras com o pedido ("o Lorde atravessando o telão" -> cena 2)."""
    raiz = lambda s: {w[:5] for w in re.findall(r'\w{4,}', liso(s))} - {'cena', 'refac', 'camer', 'coloc', 'para', 'quero', 'mais', 'ajust', 'blend', 'faca', 'fazer', 'troqu', 'mude'}; q = raiz(t); S = [(len(q & raiz(c['resumo'])), -i) for i, c in enumerate(cenas)]; v, i = max(S, default=(0, 0)); return -i if v else None


def tempos(t): return [round((int(a) * 60 + float(b.replace(',', '.'))) * P.FPS) for a, b in re.findall(r'(\d{1,2}):(\d{2}(?:[.,]\d+)?)', t)] or [round(float(a.replace(',', '.')) * P.FPS) for a in re.findall(r'(\d{1,3}(?:[.,]\d+)?)\s*(?:s\b|seg)', t)]


def entender(texto, cenas):
    t = liso(texto); C = cenas_no_texto(t, cenas); Z = tempos(t); r = lambda acao, **k: dict(acao=acao, cenas=C, tempos=Z, **k)
    if re.search(r'eleven|higgs|gera\w*.{0,20}\bvoz|\bvoz(es)?\b.{0,25}(gera|libera|paga)|credito|destrava|libera.{0,20}(verba|orcamento|cofre|trava)', t): return r('pago')
    if re.match(r'\s*(nunca|jamais|sempre|a partir de agora|de agora em diante|regra( nova)?\b|proibido|anota|anote|lembre)', t): return r('regra')
    if re.search(r'\bdesfa[zc]|\bvolta(r)? atras|desfazer', t): return r('desfazer')
    if re.search(r'(limpa|zera|apaga)\w*.{0,15}plano|comecar de novo', t): return r('limpar')
    if re.search(r'legenda', t) and not re.search(r'blender', t):
        if re.search(r'(sem|tira|remov|apaga|desliga)\w*.{0,14}legenda', t): return r('legenda', estilo=None)
        return r('legenda', estilo='viral' if re.search(r'amarel|viral|hormozi|destaque', t) else 'faixa' if re.search(r'caixa|faixa|fundo|tarja', t) else 'classica' if re.search(r'branc|classic|simples', t) else 'viral', idioma='en' if re.search(r'ingles|english|\ben\b', t) else 'pt', sobe=90 if re.search(r'mais (para|pra) cima|\bsub[ai]|mais alt', t) else 0)
    if re.search(r'musica|trilha', t): return r('trilha', trilha=None if re.search(r'(sem|tira|remov|desliga)', t) else next((v for k, v in dict(suspens='suspense', tens='suspense', terror='suspense', dinheir='money', treino='gym', energi='gym', anima='gym', calm='chill', relax='chill', vida='life', alegr='life').items() if k in t), 'life'))
    if re.search(r'blender|refac|refaz|camera|enquadra|angulo|animac|pose|ilumina|\bluz\b|\bbraco|\bperna|atravess|trajetoria|expressao', t) and not re.search(r'\bzoom|\bcort', t): return r('blender')
    if re.search(r'zoom|punch|aproxima', t): f = re.search(r'1[01]\d(?=\s*%)', t); return r('zoom', fator=int(f[0]) / 100 if f else 1.10)
    if re.search(r'acel|aperta|encurt|enxug|mais rapid|ritmo|arrasta|lent[ao]|pausa|silencio', t): return r('ritmo' if len(C) != 1 or re.search(r'corte|pausa|silencio|aperta|enxug|encurt', t) else 'velocidade')
    if re.search(r'\bcort[ae]\w*|\btira\b|remov', t): return r('corte' if len(Z) >= 2 else 'ritmo')
    if re.search(r'audit|confer|verific|revis|checa|debat|analis', t): return r('auditar')
    if re.search(r'\baplica|\bgera\w*\b|\brender|\bexport|faz o video|monta o video', t): return r('gerar')
    if re.search(r'\bmostra|\bvai (para|pra)|\bir (para|pra)|\bpula|\bve(r|ja)?\b.{0,12}cena', t) and (C or Z): return r('mostrar')
    return r('conversa')


def perguntar_ollama(texto, ep, cenas):
    """Pede ao modelo local uma ação da lista, em JSON. Tudo que volta é conferido; o que não servir é jogado fora."""
    try:
        sis = f'Você é o assistente de edição de um estúdio de animação. Responda só com JSON: {{"acao": uma de {list(ACOES)}, "cenas": [números], "fator": número, "estilo": "classica|viral|faixa", "idioma": "pt|en", "quem": "bix|brutus|diretor|oops|confeiteiro|pipoqueiro|seguranca|policial|tony|vo", "resposta": "uma frase curta em português do Brasil, na voz do personagem"}}. Regras da casa: nenhum barulho escrito na tela; história clara sem som; nenhum gasto pago. Cenas de {ep}: ' + '; '.join(f'{i + 1} {c["nome"]}: {c["resumo"]}' for i, c in enumerate(cenas))
        q = urllib.request.Request(OLLAMA + '/api/chat', json.dumps(dict(model=MODELO, stream=False, format='json', options=dict(temperature=0, seed=7), messages=[dict(role='system', content=sis), dict(role='user', content=texto)])).encode(), {'Content-Type': 'application/json'})
        with urllib.request.urlopen(q, timeout=40) as r: d = json.loads(json.load(r)['message']['content'])
        if d.get('acao') not in ACOES: return None
        out = dict(acao=d['acao'], cenas=[int(n) - 1 for n in d.get('cenas') or [] if str(n).isdigit() and 1 <= int(n) <= len(cenas)], tempos=[], resposta=str(d.get('resposta') or '')[:260], quem=d.get('quem') if d.get('quem') in T.NOME else 'diretor')
        if d.get('estilo') in editor.ESTILOS: out['estilo'] = d['estilo']
        out['idioma'] = 'en' if d.get('idioma') == 'en' else 'pt'
        try: out['fator'] = min(1.12, max(1.05, float(d.get('fator') or 1.1)))
        except (TypeError, ValueError): out['fator'] = 1.1
        return None if Q.onomatopeia(out['resposta']) else out
    except Exception: return None


def achar_na_biblia(texto):
    """Sem modelo de linguagem: responde com a linha dos documentos que mais combina com a pergunta."""
    q = {w[:6] for w in re.findall(r'\w{4,}', liso(texto))} - {'regra', 'regras', 'como', 'qual', 'quais', 'onde', 'quando', 'porque', 'quanto', 'para', 'esta', 'esse', 'essa', 'fazer', 'pode'}; melhor = (0, '', '')
    for n in P.DOCS:
        for l in P.texto(n).splitlines():
            s = re.sub(r'[|*`#>]+', ' ', l).strip(' -'); w = {x[:6] for x in re.findall(r'\w{4,}', liso(s))}; v = len(q & w) - len(s) / 900
            if 30 < len(s) and len(q & w) >= min(2, len(q)) and v > melhor[0]: melhor = (v, s, n)
    return melhor[1:] if melhor[0] else None


def responder(ep, video, texto, agora=0):
    """-> (eventos para o 3D, comando para o servidor ou None)"""
    m = M.medir(P.caminho(ep, video['tipo'], video['arquivo'])) if video else dict(movimento=[], cortes=[], quadros=0); L, cenas = T.cenas_de(ep, m, video); E = []; memoria.disse(ep, 'voce', texto); I = entender(texto, cenas); fonte = 'regras'
    if I['acao'] == 'conversa':
        o = perguntar_ollama(texto, ep, cenas) if ollama_vivo() else None
        if o: I, fonte = o, 'ollama'
    def fala(quem, t, q=None, humor='neutro', **k): E.append(dict(tipo='fala', quem=quem, texto=t, quadro=q, tempo=M.tempo(q) if q is not None else '', humor=humor, dur=round(1.1 + len(t) * .036, 2), **k)); memoria.disse(ep, quem, t)
    def mesa(quem, tema): E.append(dict(tipo='mesa', quem=quem, tema=tema))
    def propor(tipo, d, autor, porque): i = memoria.propor(ep, tipo, dict(d, porque=porque), autor, 'aprovada'); E.append(dict(tipo='plano', id=i)); return i
    a, C, Z, cmd = I['acao'], I['cenas'], I['tempos'], None; aqui = next((i for i, c in enumerate(cenas) if c['ini'] <= agora < c['fim']), 0); nome = lambda i: f'{i + 1} ({cenas[i].get("rotulo") or cenas[i]["nome"]})'
    if a == 'pago':
        mesa(['tony', 'vo', 'policial'], 'Cofre da voz'); E.append(dict(tipo='alerta', ligado=True, regra='TRAVA')); fala('policial', 'Pedido de gasto pago detectado. Parado aí.', None, 'bravo', mesa=True); fala('tony', 'O estúdio não tem botão que gaste. ElevenLabs e Higgsfield só depois de você aprovar os animatics e ver o orçamento.', None, 'desconfiado', mesa=True); fala('vo', 'Gasto até agora: R$ 0,00. O cofre fica comigo.', None, 'feliz', mesa=True); E.append(dict(tipo='alerta', ligado=False)); mesa([], '')
    elif a == 'ritmo':
        if len(C) >= 2: i, j = sorted(C)[:2]; junta = [cenas[k]['fim'] for k in range(i, j)]; alvo = f'da cena {i + 1} para a {j + 1}'
        else: i = C[0] if C else aqui; junta = []; alvo = f'na cena {nome(i)}'
        feito = 0; mesa(['bix', 'diretor', 'oops'], f'Ritmo {alvo}'); fala('bix', f'Finalmente alguém com pressa. Vou caçar sobra {alvo}.', cenas[i]['ini'], 'feliz', mesa=True)
        for q in junta:
            x, y = T.livre(L, q - 11, q); u, v = T.livre(L, q, q + 7)
            for s0, s1 in ((x, y), (u, v)):
                if s1 - s0 >= 3: propor('corte', dict(ini=s0, fim=s1), 'bix', f'Acelerar a passagem {alvo}'); feito += s1 - s0
        if not junta:
            fr = T.sobra(m, cenas[i]['ini'] + 3, cenas[i]['fim'] - 3, 1.6, 10); s0, s1 = T.livre(L, fr[0] + 7, fr[1]) if fr else (0, 0)
            if s1 - s0 >= 4: propor('corte', dict(ini=s0, fim=s1), 'bix', f'Tirar a sobra {alvo}'); feito = s1 - s0
        if feito: fala('diretor', 'Pode, desde que a reação e a fala fiquem inteiras. Conferi: nenhuma legenda foi cortada.', cenas[i]['ini'], mesa=True); fala('oops', f'Saem {T.n_(feito / P.FPS, 2)} s. Está no plano, já aprovado por você.', cenas[i]['ini'], 'feliz', mesa=True)
        else: fala('diretor', f'Não achei sobra {alvo} sem cortar fala ou reação. Posso acelerar 1,15 vez, se você pedir "acelere a cena {i + 1}".', cenas[i]['ini'], 'desconfiado', mesa=True)
        mesa([], '')
    elif a == 'corte':
        s0, s1 = sorted(Z[:2]); s1 = min(s1, m['quadros']); u, v = T.livre(L, s0, s1)
        if v - u < 2: fala('confeiteiro', f'De {M.tempo(s0)} a {M.tempo(s1)} tem fala na tela. Cortar aí come a frase.', s0, 'bravo')
        else: propor('corte', dict(ini=u, fim=v), 'bix', 'Pedido seu no chat'); fala('bix', f'Corte seco de {M.tempo(u)} a {M.tempo(v)}.' + (' Encolhi um pouco para não comer a fala.' if (u, v) != (s0, s1) else ''), u, 'feliz')
    elif a in ('zoom', 'velocidade'):
        i = C[0] if C else next((k for k, c in enumerate(cenas) if Z and c['ini'] <= Z[0] < c['fim']), aqui); c = cenas[i]
        if a == 'zoom': p = T.pancada(m, c['ini'] + 2, c['fim']); s0 = Z[0] if Z else max(c['ini'], (p[1] if p else c['ini']) - 2); s1 = min(c['fim'], Z[1] if len(Z) > 1 else s0 + 30); propor('zoom', dict(ini=s0, fim=max(s1, s0 + 8), fator=I.get('fator', 1.1)), 'oops', 'Pedido seu no chat'); fala('oops', f'Zoom seco de {round(I.get("fator", 1.1) * 100)} % em {M.tempo(s0)}, na cena {nome(i)}, bem no ponto de maior impacto.' if not Z else f'Zoom seco de {round(I.get("fator", 1.1) * 100)} % em {M.tempo(s0)}.', s0, 'feliz'); fala('brutus', 'Zoom junto com a pancada. Aprovo. Antes da pancada, não.', s0)
        else: propor('velocidade', dict(ini=c['ini'], fim=c['fim'], fator=1.15), 'bix', 'Pedido seu no chat'); fala('bix', f'Cena {nome(i)} 15 % mais rápida.', c['ini'], 'feliz'); fala('brutus', 'Mais que isso o peso some e eu viro balão.', c['ini'], 'desconfiado')
    elif a == 'legenda':
        if I.get('estilo') is None: [memoria.mudar(q['id'], 'rejeitada') for q in memoria.plano(ep) if q['tipo'] == 'legenda']; fala('confeiteiro', 'Legenda fora. O bolo sem cobertura também é bolo.', None)
        elif not L: fala('confeiteiro', 'Este vídeo não tem guia de falas. Sem texto eu não tenho o que escrever.', None, 'desconfiado')
        else:
            d = dict(estilo=I['estilo'], idioma=I.get('idioma', 'pt'), sobe=I.get('sobe', 0)); propor('legenda', d, 'confeiteiro', 'Pedido seu no chat'); r = [q for q in Q.auditar(ep, None, d) if q['regra'] == 'QA_13_TELA_LIMPA']
            fala('confeiteiro', f'Legenda {editor.ESTILOS[d["estilo"]]["rotulo"].lower()} em {"inglês" if d["idioma"] == "en" else "português"}, palavra por palavra.', L['legendas'][0]['ini'], 'feliz'); fala('policial', f'Medi as {len(L["legendas"])} legendas: ' + ('todas dentro da zona segura e nenhum barulho escrito.' if not r else f'{len(r)} com problema. {r[0]["diagnostico"]}'), None, 'neutro' if not r else 'bravo')
            if P.linhagem(video) is None and video and 'legenda' in video['nome'] and 'sem_legenda' not in video['nome']: fala('oops', 'Atenção: este vídeo já tem legenda queimada. Para testar o estilo, abra a versão muda.', None, 'surpreso')
    elif a == 'trilha':
        if I['trilha'] is None: [memoria.mudar(q['id'], 'rejeitada') for q in memoria.plano(ep) if q['tipo'] == 'audio']; fala('pipoqueiro', 'Música fora. Fico só com os barulhos.', None)
        else: propor('audio', dict(trilha=I['trilha']), 'pipoqueiro', 'Pedido seu no chat'); fala('pipoqueiro', f'Trilha "{I["trilha"]}" da nossa pasta, sem custo, nivelada em −14 LUFS.', None, 'feliz')
    elif a == 'blender':
        i = C[0] if C else cena_por_assunto(texto, cenas); i = aqui if i is None else i; q = memoria.pedir(ep, cenas[i]['nome'], texto); mesa(['oops', 'brutus', 'diretor'], f'Cena {nome(i)}'); fala('oops', f'Isso não se resolve no corte: é cena {nome(i)}, script {q["script"]}. Abri o pedido nº {q["id"]}.', cenas[i]['ini'], mesa=True); fala('brutus', 'Quando refizer, 0,2 s de preparo antes do movimento forte.', cenas[i]['ini'], mesa=True); fala('diretor', 'E a cena nova tem que começar com tudo onde a anterior deixou. O vídeo daqui só muda depois do novo render.', cenas[i]['ini'], 'desconfiado', mesa=True); mesa([], ''); E.append(dict(tipo='pedido', id=q['id']))
    elif a == 'auditar': cmd = 'debate'; fala('seguranca', 'Todo mundo no lugar. Vou conferir do primeiro ao último quadro.', None)
    elif a == 'gerar':
        n = sum(q['estado'] == 'aprovada' for q in memoria.plano(ep)); fala('oops', f'{n} {"ajuste aprovado" if n == 1 else "ajustes aprovados"}. Montando.' if n else 'O plano não tem ajuste aprovado. Aprove algum no painel ou peça aqui.', None, 'feliz' if n else 'desconfiado'); cmd = 'gerar' if n else None
    elif a == 'mostrar': q = Z[0] if Z else cenas[C[0]]['ini']; E.append(dict(tipo='cena', nome='', indice=C[0] if C else -1, quadro=q)); fala('oops', f'Na tela: {"cena " + nome(C[0]) if C else M.tempo(q)}.', q)
    elif a == 'desfazer': memoria.limpar(ep, True); E.append(dict(tipo='plano', id=0)); fala('bix', 'Desfeito. Finge que eu não vi.', None)
    elif a == 'limpar': memoria.limpar(ep); E.append(dict(tipo='plano', id=0)); fala('vo', 'Plano limpinho.', None, 'feliz')
    elif a == 'regra': q = memoria.regra(texto.strip()); fala('vo', f'Anotei no caderno: "{texto.strip()}". Para virar regra oficial, aperte "Levar para a bíblia".', None, 'feliz', regra=q['id'])
    elif I.get('resposta'): fala(I['quem'], I['resposta'], None)
    else:
        b = achar_na_biblia(texto)
        if b: fala('diretor', f'Está em {b[1]}: "{b[0][:240]}"', None)
        else: fala('vo', 'Não entendi direito, meu bem. Tente: "acelere entre a cena 3 e 4", "legenda amarela", "zoom na cena 2", "corta de 0:12 a 0:13" ou "refaça a câmera da cena 5".', None)
    E.append(dict(tipo='fim_chat', acao=a, fonte=fonte)); return E, cmd
