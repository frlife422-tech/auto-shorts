"""Segurança e Policial: auditoria determinística. Cruza o relatório quadro a quadro do Blender com o vídeo final, a linha do tempo e as legendas.
Cada achado: dict(id, regra, quem, nivel 'bloqueia'|'aviso', ini, fim, cena, diagnostico, proposta, acao, medida). Tudo sai de medida; nada é sorteado.
    python qa_guard.py ep02        (também funciona sozinho, no terminal)"""
import re, sys
import medidas as M, projeto as P

ONO = re.compile(r'\b(?:c+r+[aeuo]+n*[ck]+h*|p+l+[oa]+f+t*|p+o+[cwf]+|b+[uo]+m+|t+u+m+|p+a+f+|t+o+i+n+g*|s+p+l+a+[ts]+h*|z+a+p+|w+h+a+m+|b+a+n+g+|t+r+[ae]+c+|c+r+a+c+|p+u+f+f*|b+o+n+k+|t+h+u+d+|s+m+a+s+h+|v+u+p+t*|c+a+t+a+p+[lo]+[aou]*f*t*)\b', re.I)
FALA_MAX, CARACT_S, PALAVRAS = .40, 21, 15


def onomatopeia(t):
    """Barulho escrito é bloqueado (QA_13). Grito de personagem (Siiiiu!, Shhh!) é fala e passa."""
    return [q.group(0) for q in ONO.finditer(t)]


def cena_em(L, q):
    return next((c['nome'] for c in L['cenas'] if c['ini'] <= q < c['fim']), L['cenas'][-1]['nome']) if L else ''


def auditar(ep, video=None, estilo=None):
    A, L = [], P.linha_do_tempo(ep, video)
    def add(regra, quem, nivel, ini, fim, diag, prop, acao=None, medida=''): A.append(dict(id=f'{ep}-{regra}-{int(ini)}', regra=regra, quem=quem, nivel=nivel, ini=int(ini), fim=int(fim), cena=cena_em(L, ini), diagnostico=diag, proposta=prop, acao=acao, medida=medida))
    antigo = bool(video) and 'antes' in video['nome']; feito = P.linhagem(video) if video else None; cortado = bool(feito)
    # 1. Blender, quadro a quadro
    if L and not antigo:
        B = P.blender(ep).get('cenas', {})
        for c in L['cenas']:
            r = B.get(c['nome'])
            if r is None: add('QA_10_CONTINUIDADE', 'seguranca', 'aviso', c['ini'], c['fim'], f'A cena "{c["nome"]}" ainda não tem relatório do Blender.', 'Rodar a conferência quadro a quadro antes de aprovar.', dict(tipo='blender', pedido='conferir'), 'sem relatório'); continue
            for f in r.get('falhas', []): add('QA_08_CAMERA_LOS' if f['tipo'] == 'visao' else 'QA_03_PROP_LIFECYCLE', 'policial' if f['tipo'] == 'visao' else 'seguranca', f.get('nivel', 'bloqueia'), c['ini'] + f.get('quadro', 0), c['ini'] + f.get('quadro', 0) + 6, f['texto'], f.get('proposta', 'Corrigir a pose ou o caminho no script da cena e rodar o portão de novo.'), dict(tipo='blender', pedido=f['texto']), f.get('medida', ''))
    if antigo:
        for q in P.ler_json(P.DADOS / 'problemas_antigos.json', {}).get(ep, []): add(q['regra'], q['quem'], 'bloqueia', q['s'] * P.FPS, (q['s'] + q.get('dur', 1.5)) * P.FPS, q['diagnostico'], q['correcao'], dict(tipo='resolvido', nota=q['correcao']), 'apontado por você em 29/12/2026' if q.get('usuario') else 'achado na folha de provas'); A[-1]['reage'] = q.get('reage')
    # 2. legendas e fala
    if L and not cortado and not antigo:
        G = L['legendas']; fala = sum(q['fim'] - q['ini'] for q in G) / max(1, L['quadros'])
        if fala > FALA_MAX: add('QA_12_MUDO', 'policial', 'aviso', 0, L['quadros'], f'Fala ocupa {fala:.0%} do vídeo; o teto é {FALA_MAX:.0%}.'.replace('%', ' %'), 'Cortar a fala que a imagem já conta.', dict(tipo='roteiro'), f'{fala:.0%}')
        for q, r in zip(G, G[1:] + [None]):
            for b in onomatopeia(q['texto']) + onomatopeia(q.get('en', '')): add('QA_13_TELA_LIMPA', 'seguranca', 'bloqueia', q['ini'], q['fim'], f'Barulho escrito na tela: "{b}".', 'Tirar o texto; o barulho fica só no som.', dict(tipo='legenda_fora', ini=q['ini']), b)
            if len(q['texto'].split()) > PALAVRAS: add('QA_14_RITMO', 'policial', 'aviso', q['ini'], q['fim'], f'Legenda com {len(q["texto"].split())} palavras.', f'Dividir em duas de até {PALAVRAS}.', dict(tipo='roteiro'))
            v = len(q['texto']) / max(.2, (q['fim'] - q['ini']) / P.FPS)
            if v > CARACT_S: add('QA_14_RITMO', 'policial', 'aviso', q['ini'], q['fim'], f'"{q["texto"]}" passa rápido demais para ler.', 'Esticar a legenda ou encurtar a frase.', dict(tipo='roteiro'), f'{v:.0f} letras/s (máx. {CARACT_S})')
            if r and r['ini'] <= q['fim']: add('QA_13_TELA_LIMPA', 'policial', 'bloqueia', r['ini'], q['fim'], 'Duas legendas ao mesmo tempo.', 'Separar por pelo menos 2 quadros.', dict(tipo='roteiro'))
    # 3. o vídeo
    if video:
        m = M.medir(P.caminho(ep, video['tipo'], video['arquivo'])); f = m['ficha']; n = m['quadros']
        if abs(f['largura'] / f['altura'] - 9 / 16) > .01: add('QA_13_TELA_LIMPA', 'policial', 'bloqueia', 0, n, f'Formato {f["largura"]}×{f["altura"]}: não é 9:16.', 'Enquadrar em 1080×1920.', dict(tipo='enquadrar'))
        if f['altura'] < 1280: add('QA_08_CAMERA_LOS', 'policial', 'aviso', 0, n, f'Resolução {f["largura"]}×{f["altura"]}, abaixo de 720×1280.', 'Rascunho serve para revisarr; a versão final sai em 1080×1920.', None)
        for i in m['piscadas']: add('QA_10_CONTINUIDADE', 'seguranca', 'bloqueia', i, i + 1, f'Quadro preto no meio da cena, em {M.tempo(i)}.', 'Renderizar o quadro de novo.', dict(tipo='blender', pedido=f'renderizar o quadro {i}'))
        pr = [i for i, x in enumerate(m['preto']) if x > .01]
        if pr: add('QA_08_CAMERA_LOS', 'policial', 'aviso', pr[0], pr[-1], f'{len(pr)} quadros com mais de 1 % de preto puro.', 'Abrir a luz de preenchimento no Blender (AgX).', dict(tipo='blender', pedido='preto puro acima de 1 %'), f'pior: {max(m["preto"]):.1%}'.replace('%', ' %'))
        for a, b in M.parados(m): add('QA_14_RITMO', 'policial', 'aviso', a, b, f'Imagem quase parada por {(b - a) / P.FPS:.1f} s.', 'Cortar a sobra ou trocar o ângulo.', dict(tipo='corte', ini=a + 14, fim=b - 4), f'limite 2,5 s')
        for a, b in M.planos(m):
            if (b - a) / P.FPS > 5.2: add('QA_14_RITMO', 'policial', 'aviso', a, b, f'Plano de {(b - a) / P.FPS:.1f} s sem corte.', 'Zoom seco de 110 % no meio do plano.', dict(tipo='zoom', ini=(a + b) // 2, fim=b, fator=1.10), 'padrão muda a cada 3 a 5 s')
        g = max(m['movimento'][:36] or [0])
        if g < 1.2: add('QA_01_HOOK', 'policial', 'bloqueia', 0, 36, 'Nada se move com força no primeiro 1,5 s.', 'Começar no meio da ação.', dict(tipo='blender', pedido='gancho com ação no quadro 1'), f'pico {g:.1f}')
        s = m['som']
        if s:
            if s['pico'] is not None and s['pico'] > -1: add('QA_04_WORD_SYNC', 'seguranca', 'bloqueia', 0, n, f'Áudio no limite: pico de {s["pico"]:.1f} dB.', 'Limitar o pico em −1,5 dB.', dict(tipo='audio'), f'{s["pico"]:.1f} dB')
            if s['lufs'] is not None and abs(s['lufs'] + 14) > 1.5: add('QA_04_WORD_SYNC', 'seguranca', 'aviso', 0, n, f'Volume em {s["lufs"]:.1f} LUFS; o alvo é −14.', 'Normalizar em −14 LUFS.', dict(tipo='audio'))
            for a, b in s['silencios']:
                b = b if b is not None else f['duracao']
                if b - a > .9: add('QA_14_RITMO', 'policial', 'aviso', a * P.FPS, b * P.FPS, f'Silêncio de {b - a:.1f} s.', 'Cortar a seco, ou manter só se for a pausa da piada (0,3 a 0,5 s).', dict(tipo='corte', ini=int((a + .4) * P.FPS), fim=int(b * P.FPS)))
        if L and not cortado and not antigo and abs(n - L['quadros']) > 3: add('QA_10_CONTINUIDADE', 'seguranca', 'aviso', 0, n, f'O vídeo tem {n} quadros e o guia tem {L["quadros"]}: são versões diferentes.', 'Atualizar o vídeo ou o guia.', None)
    # 4. legenda desenhada pelo estúdio, sempre dentro da zona segura
    if estilo and L:
        import editor
        for q in L['legendas']:
            x0, y0, x1, y1 = editor.caixa(q, estilo); z = M.ZONA
            if x0 < z['lado'] or x1 > 1 - z['lado'] or y0 < z['topo'] or y1 > 1 - z['base']: add('QA_13_TELA_LIMPA', 'policial', 'bloqueia', q['ini'], q['fim'], f'Legenda "{q["texto"][:28]}" fora da zona segura.', 'Subir ou estreitar a legenda.', dict(tipo='legenda', posicao='sobe'))
    return sorted(A, key=lambda q: (q['nivel'] != 'bloqueia', q['ini']))


def resumo(A, ep):
    """Uma linha por regra da bíblia. 'olho' = precisa de gente: a máquina não mede."""
    olho = {'QA_09_CAUSA', 'QA_11_OBJETOS', 'QA_12_MUDO', 'QA_15_PROMESSA', 'QA_16_ESTRUTURA', 'QA_02_VISUAL_CAST', 'QA_05_BLOCKING', 'QA_06_ANTI_REPEAT', 'QA_07_SCREEN_BAN', 'QA_04_WORD_SYNC'}; out = []
    for r in P.regras_qa():
        q = [a for a in A if a['regra'] == r['id']]; out.append(dict(r, estado='bloqueia' if any(a['nivel'] == 'bloqueia' for a in q) else 'aviso' if q else 'olho' if r['id'] in olho else 'ok', achados=len(q)))
    return out


if __name__ == '__main__':
    ep = sys.argv[1] if len(sys.argv) > 1 else 'ep02'; A = auditar(ep, P.principal(ep)); print(ep, 'achados:', len(A), '| bloqueiam:', sum(a['nivel'] == 'bloqueia' for a in A))
    for a in A: print(f'{M.tempo(a["ini"])} {a["nivel"]:9} {a["regra"]:22} [{a["quem"]}] {a["diagnostico"]} -> {a["proposta"]}')
    sys.exit(any(a['nivel'] == 'bloqueia' for a in A))
