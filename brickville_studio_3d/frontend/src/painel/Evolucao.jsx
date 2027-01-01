import { useEffect, useRef, useState } from 'react'
import { usar } from '../loja.js'
const ABAS = [['hoje', 'Aprendido'], ['proximas', 'Próximas ideias'], ['historia', 'Histórico']], dia = d => d.split('-').reverse().slice(0, 2).join('/'), n = (x, s = '') => x == null ? '–' : String(x).replace('.', ',') + s
const GRUPOS = [['cidade', 'Cidade'], ['personagens', 'Personagens'], ['3d', 'Cenas e objetos 3D'], ['roteiro', 'Roteiros']], AREA = { roteiro: 'Roteiro', camera: '3D e câmera', personagens: 'Personagem' }

function Ideia({ r }) {
  return <li className="ideia"><h3>{r.titulo}</h3>
    {r.virada ? <dl><dt>Primeiro 1,5 s</dt><dd>{r.texto}</dd><dt>Virada</dt><dd>{r.virada}</dd><dt>Emenda</dt><dd>{r.loop}</dd>{r.exige?.length > 0 && <><dt>O que aprendemos e esta ideia precisa cumprir</dt><dd>{r.exige.join('. ')}.</dd></>}</dl> : <p>{r.texto}</p>}
    <small>{AREA[r.area]}. Espera sua aprovação{r.lugar && `. ${r.lugar}, com ${r.elenco}`}</small></li>
}
function Numeros({ ev, ep }) {
  const H = ev.numeros[ep] || []; if (!H.length) return null
  const b = H.at(-1), a = H.length > 1 ? H.at(-2) : null, L = [['Bloqueios na auditoria', 'bloqueios', ''], ['Novo enquadramento a cada', 'plano', ' s'], ['Batidas visuais', 'cenas', ''], ['Maior trecho parado', 'parado', ' s'], ['Duração', 'segundos', ' s']]
  return <section><table><caption>Este episódio, medido no vídeo</caption><thead><tr><th scope="col">Medida</th>{a && <th scope="col">{a.versao.split(',')[0]}</th>}<th scope="col">{b.versao.split(',')[0]}</th></tr></thead><tbody>{L.map(([t, k, s]) => <tr key={k}><th scope="row">{t}</th>{a && <td>{n(a[k], s)}</td>}<td>{n(b[k], s)}</td></tr>)}</tbody></table></section>
}
function Marcos({ v }) {
  return <section><h4>Árvore do estúdio</h4><ol className="arvore">{[1, 2, 3].map(k => { const L = v.marcos.filter(m => m.nivel === k), ok = v.numero >= k; return <li key={k} data-ok={ok || undefined} data-agora={v.numero === k || undefined}><h3>Nível {k}: {v.nomes[k]}</h3>{v.numero === k && <p>O estúdio está aqui.</p>}{!ok && <ul>{L.map(m => <li key={m.texto} data-ok={m.feito || undefined}><span className="marca">{m.feito ? 'Feito' : 'Falta'}</span>{m.texto}</li>)}</ul>}</li> })}</ol>
    <button className="simular" onClick={() => usar.getState().linhaDoTempo(true)}>Simular evolução / Ver linha do tempo</button></section>
}
function Aprendido({ ev, ep }) {
  const v = ev.nivel, d = v.dias[0], H = v.registro.filter(x => x.data === d), R = v.regras.filter(r => r.exige), pts = H.reduce((a, x) => a + x.pts, 0)
  return <><Marcos v={v} />
    <section><h4>Regras aprendidas com erros corrigidos</h4><ul className="regras">{R.map(r => <li key={r.qa}><h3>{r.regra}</h3><p>{r.exemplo} <b>Correção:</b> {r.correcao}</p><small>{r.forca > 1 ? `Aprendida ${r.forca} vezes` : 'Aprendida uma vez'}, em {r.episodios.join(', ')}</small></li>)}</ul></section>
    <section><h4>XP do último dia, {dia(d)}: {pts}</h4><Xp L={H.slice(0, 12)} />{H.length > 12 && <details><summary>Ver mais {H.length - 12}</summary><Xp L={H.slice(12)} /></details>}</section>
    <Numeros ev={ev} ep={ep} /></>
}
const Xp = ({ L }) => <ul className="xp">{L.map(x => <li key={x.id}><b>+{x.pts}</b><span>{x.texto}<small>{x.fonte}</small></span></li>)}</ul>
function Proximas({ ev }) {
  const F = ev.registros.filter(r => r.estado !== 'aplicado'), R = F.filter(r => r.area === 'roteiro'), O = F.filter(r => r.area !== 'roteiro')
  return <><section><h4>Rodízio das 5 estruturas</h4><ol className="rodizio">{ev.estruturas.map(s => <li key={s.id} data-vez={s.vez || undefined}><b>{s.nome}</b><span>{s.episodios.length ? s.episodios.join(', ') : 'nenhum episódio ainda'}{s.ideias ? `, ${s.ideias} na fila` : ''}{s.vez ? '. É a próxima' : ''}</span></li>)}</ol></section>
    <section><h4>Roteiros na fila</h4><ul>{R.map(r => <Ideia key={r.id} r={r} />)}</ul></section><section><h4>Melhorias de 3D e personagens na fila</h4><ul>{O.map(r => <Ideia key={r.id} r={r} />)}</ul></section></>
}
function Historia({ ev }) {
  const v = ev.nivel, A = ev.registros.filter(r => r.estado === 'aplicado' && r.fonte !== 'Motor de auto-evolução')
  return <><section className="soma"><p><b>{v.xp}</b> XP no total</p><p><b>{v.lugares.length}</b> cenários em roteiro</p><p><b>{v.estrelas.length} de 10</b> estrelas estrearam</p><p><b>{v.props.length}</b> objetos principais em cena, de {v.catalogo} modelados</p></section>
    {GRUPOS.map(([k, t]) => { const L = v.registro.filter(x => x.area === k); return L.length > 0 && <section key={k}><h4>{t}</h4><Xp L={L.slice(0, 6)} />{L.length > 6 && <details><summary>Ver mais {L.length - 6}</summary><Xp L={L.slice(6)} /></details>}</section> })}
    <section><h4>Melhorias já aplicadas nos vídeos</h4><ul>{A.map(r => <li key={r.id}><h3>{r.titulo}</h3><p>{r.texto}</p><small>Aplicado em {dia(r.data)}{r.fonte && `. Fonte: ${r.fonte}`}</small></li>)}</ul></section></>
}
export default function Evolucao() {
  const ev = usar(s => s.evolucao), ep = usar(s => s.ep), q = usar(s => s.qualidade), [aba, setAba] = useState('hoje'), titulo = useRef()
  useEffect(() => { titulo.current?.focus({ preventScroll: true }) }, [])
  return <aside className="painel" id="evolucao" aria-labelledby="tit-evo" onKeyDown={e => e.key === 'Escape' && usar.getState().abrirPainel(false)}>
    <div className="cab"><h2 id="tit-evo" tabIndex={-1} ref={titulo}>Árvore de Evolução do Canal</h2><button onClick={() => usar.getState().abrirPainel(false)}>Fechar</button></div>
    <div className="areas" role="group" aria-label="Parte da árvore">{ABAS.map(([k, t]) => <button key={k} aria-pressed={aba === k} onClick={() => setAba(k)}>{t}</button>)}</div>
    <div className="lista" key={aba}>{ev?.nivel && (aba === 'hoje' ? <Aprendido ev={ev} ep={ep} /> : aba === 'proximas' ? <Proximas ev={ev} /> : <Historia ev={ev} />)}
      <label className="imagem">Qualidade da imagem 3D <select value={q} onChange={e => usar.getState().imagem(e.target.value)}><option value="auto">Automática</option><option value="leve">Leve</option><option value="medio">Média</option><option value="alto">Alta</option></select></label></div>
  </aside>
}

// Linha do tempo na própria cidade: os três níveis, sempre dizendo o que é simulação.
const GANHA = { 1: 'Quatro setores, câmeras simples e as primeiras luzes.', 2: 'Sala de Direção de vidro no segundo andar, grua motorizada, telão panorâmico, feixes de luz e a estante dos objetos em cena.', 3: 'Captura Facial e VFX, Hall da Fama com as 10 estrelas, e Escola, Banco, Parque e Shopping abertos na cidade.' }
export function Tempo() {
  const on = usar(s => s.tempo), v = usar(s => s.nivelVisto), ev = usar(s => s.evolucao?.nivel); if (!on || !ev) return null
  return <section className="tempo" aria-label="Linha do tempo do estúdio"><div className="grupo junto" role="group" aria-label="Nível mostrado">{[1, 2, 3].map(k => <button key={k} aria-pressed={v === k} onClick={() => usar.getState().irAoNivel(k)}>Nível {k}{k === ev.numero ? ' (atual)' : ''}</button>)}</div>
    <p role="status"><b>{ev.nomes[v]}.</b> {GANHA[v]} {v > ev.numero && 'Isto é uma simulação: abre de verdade quando os marcos forem cumpridos.'}</p><button onClick={() => usar.getState().linhaDoTempo(false)}>Voltar ao estúdio de hoje</button></section>
}
