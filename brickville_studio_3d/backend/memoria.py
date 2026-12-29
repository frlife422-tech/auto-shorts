"""Tony e a Vó guardam tudo: wiki_memory.json (lições, regras do estúdio, trava de créditos) e studio.db (aprovações, plano de edição, conversa, pedidos ao Blender)."""
import json, sqlite3, threading, time
import projeto as P

WIKI, BANCO, _t = P.DADOS / 'wiki_memory.json', P.DADOS / 'studio.db', threading.Lock()
TRAVA = dict(ligada=True, gasto=0.0, servicos=['ElevenLabs', 'Higgsfield'], motivo='Só o dono do canal destrava, por escrito, depois de aprovar os animatics e ver o orçamento.')


def wiki():
    w = P.ler_json(WIKI, {}); w.setdefault('trava_creditos', dict(TRAVA)); w.setdefault('regras', []); w.setdefault('licoes', []); return w


def gravar(w):
    with _t: p = WIKI.with_suffix('.tmp'); p.write_text(json.dumps(w, ensure_ascii=False, indent=1), 'utf8'); p.replace(WIKI)


def licao(ep, erro, como_evitar, qa='', quem='vo'):
    w = wiki()
    if any(q['erro'] == erro and q['ep'] == ep for q in w['licoes']): return None
    q = dict(id=max([x['id'] for x in w['licoes']] + [0]) + 1, quando=time.strftime('%Y-%m-%d'), ep=ep, erro=erro, como_evitar=como_evitar, qa=qa, quem=quem); w['licoes'].append(q); gravar(w); return q


def regra(texto):
    w = wiki(); r = dict(id=max([x['id'] for x in w['regras']] + [0]) + 1, quando=time.strftime('%Y-%m-%d'), texto=texto, na_biblia=False); w['regras'].append(r); gravar(w); return r


def para_biblia(i):
    """Leva uma regra do estúdio para a bíblia oficial, numa parte própria no fim do arquivo (nunca mexe no resto)."""
    w = wiki(); r = next(x for x in w['regras'] if x['id'] == i); p = P.RAIZ / 'docs' / 'biblia_producao.md'; t = p.read_text('utf8'); tit = '# Regras aprovadas no Brickville Studio'
    if not r['na_biblia']:
        if tit not in t: t = t.rstrip() + f'\n\n{tit}\n'
        p.write_text(t.rstrip() + f'\n- **{r["quando"]}:** {r["texto"]}\n', 'utf8'); r['na_biblia'] = True; gravar(w)
    return r


def con():
    c = sqlite3.connect(BANCO, timeout=10); c.row_factory = sqlite3.Row
    c.executescript('''create table if not exists aprovacoes(ep text, cena text, estado text, quando real, primary key(ep, cena));
    create table if not exists plano(id integer primary key, ep text, tipo text, dados text, autor text, estado text default 'proposta', quando real);
    create table if not exists conversa(id integer primary key, ep text, quem text, texto text, quando real);
    create table if not exists pedidos(id integer primary key, ep text, cena text, texto text, estado text default 'aberto', quando real);''')
    return c


def plano(ep, estados=('proposta', 'aprovada')):
    with con() as c: return [dict(id=r['id'], tipo=r['tipo'], autor=r['autor'], estado=r['estado'], **json.loads(r['dados'])) for r in c.execute('select * from plano where ep=? order by id', (ep,)) if r['estado'] in estados]


def propor(ep, tipo, dados, autor, estado='proposta'):
    igual = json.dumps(dados, sort_keys=True, ensure_ascii=False)
    with con() as c:
        for r in c.execute('select * from plano where ep=? and tipo=?', (ep, tipo)):
            if r['dados'] == igual and r['estado'] != 'rejeitada':
                if estado == 'aprovada': c.execute('update plano set estado=? where id=?', (estado, r['id']))
                return r['id']
        if tipo in ('legenda', 'audio'): c.execute('delete from plano where ep=? and tipo=?', (ep, tipo))      # um estilo por vez
        return c.execute('insert into plano(ep,tipo,dados,autor,estado,quando) values(?,?,?,?,?,?)', (ep, tipo, igual, autor, estado, time.time())).lastrowid


def mudar(i, estado):
    with con() as c: c.execute('update plano set estado=? where id=?', (estado, i))


def limpar(ep, ultimo=False):
    with con() as c:
        if ultimo: c.execute("delete from plano where id=(select max(id) from plano where ep=? and estado!='rejeitada')", (ep,))
        else: c.execute('delete from plano where ep=?', (ep,))


def aprovar(ep, cena, estado):
    with con() as c: c.execute('insert or replace into aprovacoes values(?,?,?,?)', (ep, cena, estado, time.time()))


def aprovacoes(ep):
    with con() as c: return {r['cena']: r['estado'] for r in c.execute('select * from aprovacoes where ep=?', (ep,))}


def pedir(ep, cena, texto):
    """Pedido de ajuste no Blender: fica no banco e num arquivo que o script da cena (e quem anima) lê."""
    with con() as c: i = c.execute('insert into pedidos(ep,cena,texto,quando) values(?,?,?,?)', (ep, cena, texto, time.time())).lastrowid
    d = P.DADOS / 'pedidos'; d.mkdir(exist_ok=True); q = dict(id=i, ep=ep, cena=cena, pedido=texto, script=f'tools/blender/pro/{ep}.py', quando=time.strftime('%Y-%m-%d %H:%M'), estado='aberto'); (d / f'{ep}_{i:03d}_{cena or "geral"}.json').write_text(json.dumps(q, ensure_ascii=False, indent=1), 'utf8'); return q


def pedidos(ep):
    with con() as c: return [dict(r) for r in c.execute('select * from pedidos where ep=? order by id desc limit 50', (ep,))]


def disse(ep, quem, texto):
    with con() as c: c.execute('insert into conversa(ep,quem,texto,quando) values(?,?,?,?)', (ep, quem, texto, time.time()))


def conversa(ep, n=60):
    with con() as c: return [dict(r) for r in c.execute('select quem,texto,quando from conversa where ep=? order by id desc limit ?', (ep, n))][::-1]
