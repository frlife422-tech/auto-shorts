"""Motor de evolução do canal. Guarda em dados/evolucao_continua.json o que já entrou nos episódios e o que está na fila de aprovação, e resume tudo na bíblia.
Registra sozinho: versão nova de vídeo (medida contra a anterior), relatório novo do Blender, regra nova na bíblia, lição nova da memória e uma ideia por área a cada dia.
    python backend/evolucao.py          atualiza e mostra o resumo"""
import hashlib, json, re, threading, time
from pathlib import Path
import auto_evolucao as AE, medidas as M, memoria, projeto as P, qa_guard as Q

ARQ, BANCO, _t = P.DADOS / 'evolucao_continua.json', Path(__file__).with_name('banco_ideias.json'), threading.RLock()
AREAS = {'roteiro': 'Roteiro', 'camera': '3D e câmera', 'personagens': 'Personagens'}
ESTRUTURAS = {1: 'Absurdo que cresce', 2: 'Castigo na hora', 3: 'Choque de mundos', 4: 'Missão secreta', 5: 'Detalhe escondido'}
USADAS = {'ep01': 3, 'ep02': 2, 'ep05': 5}
INI, FIM = '<!-- evolucao:inicio -->', '<!-- evolucao:fim -->'
n_ = lambda x, d=1: f'{x:.{d}f}'.replace('.', ',')


def ler():
    e = P.ler_json(ARQ, {}); e.setdefault('registros', []); e.setdefault('visto', {}); e.setdefault('numeros', {}); return e


def gravar(e):
    e['atualizado'] = time.strftime('%Y-%m-%d %H:%M'); p = ARQ.with_suffix('.tmp'); p.write_text(json.dumps(e, ensure_ascii=False, indent=1), 'utf8'); p.replace(ARQ)


def anotar(e, area, titulo, texto, estado='aplicado', **k):
    if any(r['titulo'] == titulo and r.get('ep') == k.get('ep') and r.get('versao') == k.get('versao') for r in e['registros']): return None
    r = dict(id=max([x['id'] for x in e['registros']] + [0]) + 1, data=k.pop('data', time.strftime('%Y-%m-%d')), area=area, titulo=titulo, texto=texto, estado=estado, **{a: b for a, b in k.items() if b}); e['registros'].insert(0, r); return r


def medir(ep, v):
    """Os números que dizem se uma versão ficou melhor: tempo, troca de plano, trecho parado mais longo, fala, bloqueios da auditoria."""
    m = M.medir(P.caminho(ep, v['tipo'], v['arquivo'])); L = P.linha_do_tempo(ep, v); s = m['quadros'] / P.FPS; pl = M.planos(m); A = Q.auditar(ep, v); mov = m['movimento'][:36]
    fala = sum(q['fim'] - q['ini'] for q in L['legendas']) / m['quadros'] if L else None
    return dict(versao=v['rotulo'], segundos=round(s, 1), plano=round(s / max(1, len(pl)), 2), parado=round(max([b - a for a, b in M.parados(m, .5)] + [0]) / P.FPS, 1), gancho=round((mov.index(max(mov)) + 1) / P.FPS, 1) if mov and max(mov) > 1.2 else None, fala=round(fala, 2) if fala is not None else None, bloqueios=sum(a['nivel'] == 'bloqueia' for a in A), cenas=len(L['cenas']) if L else len(pl))


def comparar(a, b):
    """Texto curto com o que mudou de a para b. Só números que mudaram de verdade."""
    T = []
    if a['bloqueios'] != b['bloqueios']: T.append(f'bloqueios da auditoria: {a["bloqueios"]} para {b["bloqueios"]}')
    if abs(a['plano'] - b['plano']) >= .1: T.append(f'novo enquadramento a cada {n_(b["plano"])} s (antes {n_(a["plano"])} s)')
    if a.get('fala') is not None and b.get('fala') is not None and abs(a['fala'] - b['fala']) >= .02: T.append(f'fala em {b["fala"] * 100:.0f} % do tempo (antes {a["fala"] * 100:.0f} %)')
    if abs(a['parado'] - b['parado']) >= .2: T.append(f'maior trecho parado: {n_(b["parado"])} s (antes {n_(a["parado"])} s)')
    if a['cenas'] != b['cenas']: T.append(f'{b["cenas"]} batidas visuais (antes {a["cenas"]})')
    return T


def estrutura_da_vez(e):
    """A menos usada entre os pilotos e as ideias já soltas; no empate, a que está parada há mais tempo."""
    U = list(USADAS.values()) + [r['estrutura'] for r in reversed(e['registros']) if r.get('estrutura')]; return min(ESTRUTURAS, key=lambda k: (U.count(k), len(U) - 1 - U[::-1].index(k) if k in U else -1))


def soltar(e, area):
    """Tira uma ideia do banco. Ela entra como proposta: só vira episódio se o dono do canal aprovar."""
    ja = {r['titulo'] for r in e['registros']}; L = [q for q in P.ler_json(BANCO, {}).get(area, []) if q['titulo'] not in ja]
    if not L: return None
    if area != 'roteiro': return anotar(e, area, L[0]['titulo'], L[0]['texto'], 'ideia', fonte='Banco de ideias')
    s = estrutura_da_vez(e); q = next((x for x in L if x['estrutura'] == s), L[0]); return anotar(e, area, q['titulo'], q['gancho'], 'ideia', fonte='Banco de ideias', **{k: q[k] for k in ('estrutura', 'lugar', 'elenco', 'virada', 'loop')})


def biblia_sem_bloco(): return re.sub(re.escape(INI) + '.*?' + re.escape(FIM), '', P.texto('biblia_producao.md'), flags=re.S)


def atualizar():
    """Uma passada completa. Devolve as novidades (lista vazia = nada mudou)."""
    with _t:
        e = ler(); antes = {r['id'] for r in e['registros']}; V = e['visto']; sujo = False
        for ep in [q['id'] for q in P.episodios()]:
            num = P.PILOTOS.get(ep, (ep,))[0]
            for v in P.videos(ep):
                k = f'{ep}/{v["nome"]}/{int(v["mb"] * 10)}'
                if k in V.get('videos', []) or 'legenda' in v['nome']: continue
                try: b = medir(ep, v)
                except Exception as x: print('  evolução: não medi', v['arquivo'], x); continue
                H = e['numeros'].setdefault(ep, []); a = next((x for x in reversed(H) if x['versao'] != b['versao']), None); H[:] = [x for x in H if x['versao'] != b['versao']] + [b]; V.setdefault('videos', []).append(k); sujo = True
                if a and (T := comparar(a, b)): anotar(e, 'camera', f'{num}: {v["rotulo"].split(",")[0]} medida contra a {a["versao"].split(",")[0]}', '; '.join(T).capitalize() + '.', ep=ep, versao=v['rotulo'], fonte='Medição do vídeo')
            q = P.RAIZ / 'episodes' / 'v2' / f'{ep}.qa.json'
            if q.exists():
                h = hashlib.sha1(q.read_bytes()).hexdigest()[:12]
                if V.get('blender_' + ep) != h:
                    d = P.ler_json(q, {}); C = d.get('cenas', {}); F = [f for c in C.values() for f in (c.get('achados') or c.get('falhas') or [])] if isinstance(C, dict) else []; ruins = sum(f.get('nivel', 'bloqueia') == 'bloqueia' for f in F)
                    if V.get('blender_' + ep) and not ruins: anotar(e, 'camera', f'{num}: cenas remedidas no Blender', f'{len(C)} cenas passaram pelo teste de corpo e objeto sem bloqueio.', ep=ep, versao=h[:4], fonte='Relatório do Blender')
                    V['blender_' + ep] = h; sujo = True
        R = {r['id']: r['regra'] for r in P.regras_qa()}
        if R != V.get('regras'):
            for i, t in R.items():
                if V.get('regras') and V['regras'].get(i) != t: anotar(e, 'roteiro', f'Regra {i[3:5]} da bíblia ' + ('mudou' if i in V['regras'] else 'entrou'), t, fonte='biblia_producao.md', versao=hashlib.sha1(t.encode()).hexdigest()[:4])
            V['regras'] = R; sujo = True
        for l in memoria.wiki()['licoes']:
            if l['id'] in V.get('licoes', []): continue
            V.setdefault('licoes', []).append(l['id']); sujo = True
            if V.get('partida'): anotar(e, 'camera' if l['qa'] in ('QA_03_PROP_LIFECYCLE', 'QA_05_BLOCKING', 'QA_08_CAMERA_LOCK') else 'roteiro', 'Corrigido: ' + l['erro'].rstrip('.'), l['como_evitar'], ep=l['ep'], fonte='Lição aprendida')
        hoje = time.strftime('%Y-%m-%d')
        if V.get('ideia_do_dia') != hoje:
            for a in AREAS: soltar(e, a)
            V['ideia_do_dia'] = hoje; sujo = True
        n0 = len(e['registros'])
        for x in AE.passada(e):                                                       # o que foi aprendido muda o nível do estúdio e rende proposta nova
            sujo = True
            if not x.startswith('Nova proposta: '): anotar(e, 'personagens' if x.startswith('O estúdio') else 'roteiro', x.split('|')[0], x.split('|')[-1], fonte='Motor de auto-evolução')
        sujo |= len(e['registros']) != n0; V['partida'] = True; novas = [r for r in e['registros'] if r['id'] not in antes]
        if sujo: gravar(e)
        if novas: resumo_na_biblia(e)
        return novas


def resumo_na_biblia(e):
    """Mantém um quadro curto no fim da bíblia. Mexe só no trecho entre as duas marcas."""
    p = P.RAIZ / 'docs' / 'biblia_producao.md'
    if not p.exists(): return
    L = ['', f'Última atualização: {time.strftime("%d/%m/%Y")}. Lista completa em `brickville_studio_3d/dados/evolucao_continua.json`.', '']
    for a, nome in AREAS.items():
        ap = [r for r in e['registros'] if r['area'] == a and r['estado'] == 'aplicado' and r.get('fonte') != 'Motor de auto-evolução'][:4]; fila = [r for r in e['registros'] if r['area'] == a and r['estado'] != 'aplicado'][:3]
        L += [f'**{nome}, aplicado:** ' + '; '.join(r['titulo'] for r in ap) + '.', f'**{nome}, esperando aprovação:** ' + ('; '.join(r['titulo'] for r in fila) or 'nada') + '.', '']
    L += AE.na_biblia(AE.ler())
    t, bloco = p.read_text('utf8'), INI + '\n'.join(L) + FIM
    if INI in t: t = re.sub(re.escape(INI) + '.*?' + re.escape(FIM), lambda _: bloco, t, flags=re.S)
    else: t = t.rstrip() + '\n\n# Evolução contínua\nO estúdio anota aqui o que entrou nos episódios e o que está na fila. Ideia da fila nunca vira episódio sem aprovação escrita do dono do canal.\n\n' + bloco + '\n'
    p.write_text(t, 'utf8')


def painel():
    """O que a tela e o mural 3D mostram."""
    e = ler(); U = {k: [P.PILOTOS[p][0] for p, s in USADAS.items() if s == k] for k in ESTRUTURAS}; F = [r.get('estrutura') for r in e['registros'] if r['estado'] != 'aplicado']; vez = min(ESTRUTURAS, key=lambda k: (len(U[k]), -F.count(k), k))
    return dict(nivel=AE.painel(), atualizado=e.get('atualizado', ''), registros=e['registros'], numeros=e['numeros'], estruturas=[dict(id=k, nome=v, episodios=U[k], ideias=F.count(k), vez=k == vez) for k, v in ESTRUTURAS.items()])


if __name__ == '__main__':
    N = atualizar(); d = painel(); print(f'{len(N)} novidade(s); {len(d["registros"])} registros no total'); [print(f'  [{r["area"]}] {r["titulo"]}') for r in N]
