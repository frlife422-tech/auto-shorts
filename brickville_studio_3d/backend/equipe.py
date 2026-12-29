"""A equipe debate. Cada fala nasce de um número medido no vídeo, de um achado da auditoria ou de uma regra da bíblia; a personalidade só escolhe as palavras.
debate(ep, video) -> (eventos, propostas). Eventos: estacao, cena, fala, mesa, alerta, plano, progresso, fim. O estúdio 3D toca a lista na ordem."""
import medidas as M, memoria, projeto as P, qa_guard as Q

NOME = dict(bix='Bix', brutus='Brutus', diretor='Diretor', oops='Prof. Oops', confeiteiro='Confeiteiro', pipoqueiro='Pipoqueiro', seguranca='Segurança', policial='Policial', tony='Tony', vo='Vó')
CARGO = dict(bix='Gancho e retenção', brutus='Física e impacto', diretor='História sem som', oops='Blender e câmera', confeiteiro='Legendas', pipoqueiro='Som e ritmo', seguranca='Auditoria de cena', policial='Auditoria de tela', tony='Aprovação final', vo='Memória da equipe')
DONO = {'QA_01_HOOK': 'bix', 'QA_14_RITMO': 'bix', 'QA_03_PROP_LIFECYCLE': 'brutus', 'QA_05_BLOCKING': 'brutus', 'QA_10_CONTINUIDADE': 'diretor', 'QA_09_CAUSA': 'diretor', 'QA_11_OBJETOS': 'diretor', 'QA_12_MUDO': 'diretor', 'QA_13_TELA_LIMPA': 'confeiteiro', 'QA_04_WORD_SYNC': 'pipoqueiro', 'QA_08_CAMERA_LOS': 'oops'}
F = dict(
    gancho_bom=['Pico de movimento {pico} em {s} s. O dedo do povo nem chega perto da tela.', 'Primeiro 1,5 s com ação de verdade. Se o gancho não bater nesse tempo, o público arrasta pra cima.'],
    gancho_fraco=['O maior movimento do começo é {pico}. Isso não segura nem a minha mãe.'],
    ritmo_bom=['Cena {n}: {corte} mudanças de ângulo em {dur} s. Aqui ninguém dorme.', 'Movimento médio {mov} na cena {n}. Está pago, próximo.', 'Cena {n} anda sozinha. Eu não mexo, e olha que eu mexo em tudo.', 'Na cena {n} eu tentei sentir tédio e não deu tempo.'],
    corte=['De {a} a {b} a imagem esfria: movimento {mov}. Corta {x} s disso.', 'Tem {x} s de nada em {a}. Nada não paga aluguel.', 'Entre {a} e {b} eu quase abri outro vídeo. Tira {x} s.'],
    defesa=['Em {a} ele está reagindo. Sem 0,4 s de rosto, a piada chega antes de o público entender.', 'Essa pausa é a causa olhando para a consequência. Fica 0,4 s, o resto pode ir.', 'Quem vê sem som lê a cara dele. Eu preciso de 0,4 s de cara.'],
    acordo=['Fechado: ficam 0,4 s da reação e saem {x} s de sobra em {a}.', 'Meio a meio. Reação fica, sobra sai: {x} s a menos em {a}.'],
    impacto=['Impacto forte em {t}: {pico} de movimento. Tem {ant} s de preparo antes. Bom peso.', 'Em {t} bate de verdade. Preparo de {ant} s. Chão sentiu.'],
    impacto_seco=['Em {t} bate sem preparo: só {ant} s. Sem antecipação de 0,2 s antes do golpe, parece boneco de papel.'],
    elo=['Batida {n}: {resumo}. Dá para entender sem som.', 'Batida {n}. {resumo}. Causa e consequência estão na imagem.'],
    camera=['Preto puro em {preto}. Abaixo de 1 %, luz aprovada.', 'Conferi {q} quadros: nenhum preto no meio da cena.'],
    camera_escura=['Preto puro em {preto} no pior quadro. O teto é 1 %: abro mais a luz de preenchimento.'],
    legenda=['A legenda mais rápida é "{frase}": {v} letras por segundo. O teto é {teto}.'],
    fala=['Fala em {fala} do vídeo. O teto é 40 %. A imagem está trabalhando mais do que a boca.'],
    som=['{n} barulhos marcados, todos no som, nenhum escrito. Palavra de pipoqueiro.'],
    mudo=['Este vídeo ainda não tem som. Normal: a voz só entra depois da aprovação.'])
REACAO = dict(
    bix=['Isso mata a piada. Resolve isso hoje.', 'É aqui que o público vai embora.', 'Se eu notei, a internet inteira nota.'], brutus=['Corpo não atravessa corpo. Eu testei.', 'Precisa de espaço. Eu ocupo muito espaço.', 'Peso sem apoio não é peso.'],
    diretor=['Quem vê sem som se perde neste ponto.', 'A consequência precisa aparecer inteira na tela.', 'O objeto tem que estar onde a cena anterior deixou.'], oops=['Eu conserto no script. Provavelmente.', 'A câmera obedece. Eu é que preciso pedir direito.', 'Abro o arquivo da cena e meço de novo.'],
    confeiteiro=['Legenda é cobertura: pouca, lisa e no lugar certo.', 'Barulho escrito não entra na minha vitrine.'], pipoqueiro=['Silêncio só antes da piada. O resto eu preencho.', 'Volume certo não assusta ninguém.'])
CURTA = {'aviso': ['Aviso', 'Anotei'], 'bloqueia': ['Parado aí', 'Bloqueado']}


class Falas:
    """Escolhe a variação menos usada: a mesma frase não volta enquanto houver outra."""
    def __init__(self): self.n = {}
    def __call__(self, k, banco=F, **v):
        L = banco[k]; i = self.n.get((id(banco), k), 0); self.n[(id(banco), k)] = i + 1; return L[i % len(L)].format(**v)


def n_(x, d=1): return f'{x:.{d}f}'.replace('.', ',')
def pct(x, d=0): return f'{x * 100:.{d}f}'.replace('.', ',') + ' %'
def seg(q): return f'{int(q / P.FPS // 60)}:{int(q / P.FPS % 60):02d}'


def livre(L, a, b):
    """O trecho [a, b] sem tocar em nenhuma legenda: nenhum corte come fala."""
    for q in (L or {}).get('legendas', []):
        if q['ini'] - 2 < b and q['fim'] + 2 > a:
            esq, dirr = q['ini'] - 2 - a, b - (q['fim'] + 2)
            if esq >= dirr: b = q['ini'] - 2
            else: a = q['fim'] + 2
    return (a, b) if b > a else (a, a)


def sobra(m, a, b, piso=.9, minimo=16):
    """O maior trecho frio da cena: movimento baixo por pelo menos `minimo` quadros."""
    mov, melhor, i = m['movimento'], None, a
    while i < min(b, len(mov)):
        j = i
        while j < min(b, len(mov)) and mov[j] < piso: j += 1
        if j - i >= minimo and (melhor is None or j - i > melhor[1] - melhor[0]): melhor = (i, j)
        i = max(j, i + 1)
    return melhor


def pancada(m, a, b):
    """O maior impacto da cena (fora dos cortes) e quanto de calma existe logo antes."""
    c = {x + d for x in m['cortes'] for d in (-2, -1, 0)}; R = [(m['movimento'][i], i) for i in range(a, min(b, len(m['movimento']))) if i not in c]
    if not R: return None
    v, i = max(R); j = i
    while j > a and m['movimento'][j - 1] < v * .55 and j - 1 not in c: j -= 1
    return v, i, (i - j) / P.FPS


def cenas_de(ep, m, video=None):
    """As cenas do guia; vídeo sem guia é dividido pelos cortes medidos."""
    L = P.linha_do_tempo(ep, video)
    if L and abs(L['quadros'] - m['quadros']) <= 48: return L, L['cenas']
    B = [0]; [B.append(c) for c in m['cortes'] if c - B[-1] >= 60]; B.append(m['quadros']); return None, [dict(nome=f'plano {i + 1}', ini=a, fim=b, resumo='') for i, (a, b) in enumerate(zip(B, B[1:]))]


def debate(ep, video):
    E, props, f, r = [], [], Falas(), Falas(); m = M.medir(P.caminho(ep, video['tipo'], video['arquivo'])); L, cenas = cenas_de(ep, m, video); A = Q.auditar(ep, video); N = len(cenas); antigo = 'antes' in video['nome']
    def fala(quem, t, q=None, humor='neutro', **k): E.append(dict(tipo='fala', quem=quem, texto=t, quadro=q, tempo=M.tempo(q) if q is not None else '', humor=humor, dur=round(1.1 + len(t) * .036, 2), **k))
    def propor(tipo, d, autor, porque):
        i = memoria.propor(ep, tipo, dict(d, porque=porque), autor); props.append(i); E.append(dict(tipo='plano', id=i))
    mesa = 0; fala('diretor', f'Equipe, na tela: {P.PILOTOS.get(ep, ("", ep))[0]} {L["titulo"] if L else ep}, versão "{video["nome"].replace("_", " ")}". {N} {"cenas" if L else "planos"}, {n_(m["quadros"] / P.FPS)} s.', 0)
    pico = max(m['movimento'][:36] or [0]); E.append(dict(tipo='estacao', quem='bix', cena=cenas[0]['nome'])); i0 = m['movimento'].index(pico) if m['movimento'] else 0; fala('bix', f('gancho_bom' if pico >= 1.2 else 'gancho_fraco', pico=n_(pico), s=n_(i0 / P.FPS)), i0, 'feliz' if pico >= 1.2 else 'bravo')
    geral = [a for a in A if a['fim'] - a['ini'] >= m['quadros'] * .9]
    for k, c in enumerate(cenas):
        a, b = c['ini'], min(c['fim'], m['quadros']); E.append(dict(tipo='cena', nome=c['nome'], indice=k, quadro=a)); E.append(dict(tipo='progresso', k=round(k / N, 3))); do = [x for x in A if x not in geral and a <= x['ini'] < b]
        for x in ([q for q in do if q['nivel'] == 'bloqueia'] if antigo else do)[:4]:
            grave = x['nivel'] == 'bloqueia'; E.append(dict(tipo='alerta', ligado=grave, quadro=x['ini'], regra=x['regra'])); E.append(dict(tipo='estacao', quem=x['quem'], cena=c['nome']))
            fala(x['quem'], f'{r("bloqueia" if grave else "aviso", CURTA)}, {x["regra"][:5]}. {x["diagnostico"]}' + (f' Medida: {x["medida"]}.' if x['medida'] and not antigo else ''), x['ini'], 'bravo' if grave else 'desconfiado', achado=x['id'])
            d = DONO.get(x['regra'], 'diretor'); rg = x.get('reage'); d, tx = (rg['quem'], rg['texto']) if rg else (d, r(d, REACAO)); fala(d, tx, x['ini'], 'surpreso' if grave else 'neutro')
            ac = x['acao'] or {}
            if ac.get('tipo') in ('corte', 'zoom'):
                ia, ib = (int(ac['ini']), int(ac['fim'])) if ac['tipo'] == 'zoom' else livre(L, int(ac['ini']), int(ac['fim']))
                if ib - ia >= 6: propor(ac['tipo'], dict(ini=ia, fim=ib, **({'fator': ac['fator']} if 'fator' in ac else {})), 'bix' if ac['tipo'] == 'corte' else 'oops', x['diagnostico']); fala('oops', x['proposta'] + ' Já está no plano.', x['ini'], 'feliz')
            elif ac.get('tipo') == 'resolvido': fala('oops', f'Na versão nova, {ac["nota"]}', x['ini'], 'feliz')
            elif ac.get('tipo') == 'audio': propor('audio', dict(), 'pipoqueiro', x['diagnostico']); fala('pipoqueiro', x['proposta'], x['ini'])
            elif ac.get('tipo') == 'blender': fala('oops', f'{x["proposta"]} Isso é no Blender: aperte "Pedir ajuste no Blender" e eu abro o pedido.', x['ini'], pedido=ac.get('pedido', ''), cena=c['nome'])
            else: fala('oops', x['proposta'], x['ini'])
        if antigo: continue
        fr = sobra(m, a + 4, b - 4)
        if fr and mesa < 3 and not any((x['acao'] or {}).get('tipo') == 'corte' for x in do):
            i, j = livre(L, fr[0] + 10, fr[1])                                       # 0,4 s de reação ficam
            if j - i >= 7:
                mesa += 1; x = n_((j - i) / P.FPS, 2); E.append(dict(tipo='mesa', quem=['bix', 'diretor', 'oops'], tema=f'Pausa em {seg(fr[0])}')); fala('bix', f('corte', a=M.tempo(fr[0]), b=M.tempo(fr[1]), mov=n_(M.energia(m, *fr), 2), x=n_((fr[1] - fr[0]) / P.FPS, 2)), fr[0], 'bravo', mesa=True)
                fala('diretor', f('defesa', a=M.tempo(fr[0])), fr[0], 'desconfiado', mesa=True); fala('oops', f('acordo', x=x, a=M.tempo(i)), i, 'feliz', mesa=True); propor('corte', dict(ini=i, fim=j), 'bix', f'Imagem fria em {M.tempo(fr[0])}; ficam 0,4 s da reação'); E.append(dict(tipo='mesa', quem=[], tema='')); continue
        cort = sum(a < q < b for q in m['cortes']); p = pancada(m, a, b)
        if k % 3 == 1 and p and p[0] > 6: E.append(dict(tipo='estacao', quem='brutus', cena=c['nome'])); fala('brutus', f('impacto' if p[2] >= .2 else 'impacto_seco', t=M.tempo(p[1]), pico=n_(p[0]), ant=n_(p[2], 2)), p[1], 'feliz' if p[2] >= .2 else 'desconfiado')
        elif c['resumo'] and k % 3 != 2: E.append(dict(tipo='estacao', quem='diretor', cena=c['nome'])); fala('diretor', f('elo', n=k + 1, resumo=c['resumo']), a)
        else: E.append(dict(tipo='estacao', quem='bix', cena=c['nome'])); fala('bix', f('ritmo_bom', n=k + 1, corte=cort + 1, dur=n_((b - a) / P.FPS), mov=n_(M.energia(m, a, b))), a, 'feliz')
    E.append(dict(tipo='estacao', quem='oops', cena='')); pr = max(m['preto'] or [0]); fala('oops', f('camera' if pr < .01 else 'camera_escura', preto=pct(pr, 1), q=m['quadros']), None, 'feliz' if pr < .01 else 'surpreso')
    if L and not antigo:
        v, q = max(((len(q['texto']) / max(.2, (q['fim'] - q['ini']) / P.FPS), q) for q in L['legendas']), key=lambda z: z[0]); E.append(dict(tipo='estacao', quem='confeiteiro', cena='')); fala('confeiteiro', f('legenda', frase=q['texto'], v=round(v), teto=Q.CARACT_S), q['ini']); fala('diretor', f('fala', fala=pct(sum(q['fim'] - q['ini'] for q in L['legendas']) / L['quadros'])), None)
        E.append(dict(tipo='estacao', quem='pipoqueiro', cena='')); fala('pipoqueiro', f('som', n=len(L['sons'])) if m['som'] else f('mudo'), None)
    for x in geral[:4]: E.append(dict(tipo='estacao', quem=x['quem'], cena='')); fala(x['quem'], f'{x["diagnostico"]} {x["proposta"]}', None, 'desconfiado', achado=x['id'])
    G = sum(a['nivel'] == 'bloqueia' for a in A); E.append(dict(tipo='alerta', ligado=False)); E.append(dict(tipo='estacao', quem='tony', cena='')); E.append(dict(tipo='mesa', quem=['tony', 'vo'], tema='Aprovação final'))
    if antigo: fala('vo', f'Eu guardei tudo no caderno: {len(P.ler_json(P.DADOS / "problemas_antigos.json", {}).get(ep, []))} erros desta versão velha. Nenhum volta.', None, 'feliz', mesa=True); fala('tony', 'Esta é a versão velha. Compare com a nova antes de decidir.', None, mesa=True)
    else:
        fala('tony', (f'{G} {"ponto bloqueia" if G == 1 else "pontos bloqueiam"} a aprovação. Primeiro resolve, depois a gente come.' if G else 'Nada bloqueado pela máquina. Agora falta o olho do dono do canal, cena por cena.'), None, 'bravo' if G else 'feliz', mesa=True)
        fala('vo', f'{len(props)} {"ideia" if len(props) == 1 else "ideias"} no plano. E o cofre da voz continua trancado, meu bem: gasto zero.' if props else 'Nenhum corte proposto. E o cofre da voz continua trancado, meu bem: gasto zero.', None, mesa=True)
    E.append(dict(tipo='mesa', quem=[], tema='')); E.append(dict(tipo='progresso', k=1)); E.append(dict(tipo='fim', bloqueiam=G, avisos=len(A) - G, propostas=len(props))); return E, props
