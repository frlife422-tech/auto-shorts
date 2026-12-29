import { useEffect, useRef, useState } from 'react'
import { usar } from '../loja.js'
const AREAS = [['roteiro', 'Roteiro'], ['camera', '3D e câmera'], ['personagens', 'Personagens']], dia = d => d.split('-').reverse().slice(0, 2).join('/'), n = (x, s = '') => x == null ? '–' : String(x).replace('.', ',') + s

function Item({ r }) {
  const ideia = r.estado !== 'aplicado'
  return <li className={ideia ? 'ideia' : ''}>
    <h3>{r.titulo}</h3>
    {ideia && r.virada ? <dl><dt>Primeiro 1,5 s</dt><dd>{r.texto}</dd><dt>Virada</dt><dd>{r.virada}</dd><dt>Emenda</dt><dd>{r.loop}</dd></dl> : <p>{r.texto}</p>}
    <small>{ideia ? <>Ideia, espera sua aprovação{r.lugar && `. ${r.lugar}, com ${r.elenco}`}{r.estrutura && `. Estrutura ${r.estrutura}`}</> : <>{r.versao?.startsWith('Vers') ? r.versao : 'Aplicado'} em {dia(r.data)}{r.fonte && `. Fonte: ${r.fonte}`}</>}</small>
  </li>
}
function Numeros({ ev, ep }) {
  const H = ev.numeros[ep] || []; if (!H.length) return null
  const b = H.at(-1), a = H.length > 1 ? H.at(-2) : null, L = [['Bloqueios na auditoria', 'bloqueios', ''], ['Novo enquadramento a cada', 'plano', ' s'], ['Batidas visuais', 'cenas', ''], ['Maior trecho parado', 'parado', ' s'], ['Duração', 'segundos', ' s']]
  return <table><caption>Este episódio, medido no vídeo</caption><thead><tr><th scope="col">Medida</th>{a && <th scope="col">{a.versao.split(',')[0]}</th>}<th scope="col">{b.versao.split(',')[0]}</th></tr></thead><tbody>{L.map(([t, k, s]) => <tr key={k}><th scope="row">{t}</th>{a && <td>{n(a[k], s)}</td>}<td>{n(b[k], s)}</td></tr>)}</tbody></table>
}
export default function Evolucao() {
  const ev = usar(s => s.evolucao), ep = usar(s => s.ep), q = usar(s => s.qualidade), [area, setArea] = useState('roteiro'), titulo = useRef()
  useEffect(() => { titulo.current?.focus({ preventScroll: true }) }, [])
  const R = (ev?.registros || []).filter(r => r.area === area), ap = R.filter(r => r.estado === 'aplicado'), id = R.filter(r => r.estado !== 'aplicado')
  return <aside className="painel" id="evolucao" aria-labelledby="tit-evo" onKeyDown={e => e.key === 'Escape' && usar.getState().abrirPainel(false)}>
    <div className="cab"><h2 id="tit-evo" tabIndex={-1} ref={titulo}>Evolução do canal</h2><button onClick={() => usar.getState().abrirPainel(false)}>Fechar</button></div>
    <div className="areas" role="group" aria-label="Área">{AREAS.map(([k, t]) => <button key={k} aria-pressed={area === k} onClick={() => setArea(k)}>{t}</button>)}</div>
    <div className="lista" key={area}>
      {area === 'roteiro' && ev && <section><h4>Rodízio das 5 estruturas</h4><ol className="rodizio">{ev.estruturas.map(s => <li key={s.id} data-vez={s.vez || undefined}><b>{s.nome}</b><span>{s.episodios.length ? s.episodios.join(', ') : 'nenhum episódio ainda'}{s.ideias ? `, ${s.ideias} na fila` : ''}{s.vez ? '. É a próxima' : ''}</span></li>)}</ol></section>}
      {area === 'camera' && ev && <Numeros ev={ev} ep={ep} />}
      <section><h4>Já aplicado</h4><ul>{ap.map(r => <Item key={r.id} r={r} />)}</ul></section>
      <section><h4>Na fila, esperando aprovação</h4><ul>{id.map(r => <Item key={r.id} r={r} />)}</ul></section>
      <label className="imagem">Qualidade da imagem 3D <select value={q} onChange={e => usar.getState().imagem(e.target.value)}><option value="auto">Automática</option><option value="leve">Leve</option><option value="medio">Média</option><option value="alto">Alta</option></select></label>
    </div>
  </aside>
}
