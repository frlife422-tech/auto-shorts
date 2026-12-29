import { useEffect, useRef, useState } from 'react'
import { usar, video } from '../loja.js'
import { FPS, relogio } from '../api.js'
import { corDe, nomeDe } from '../equipe.js'
const NOME_OP = { corte: 'Corte seco', zoom: 'Zoom seco', velocidade: 'Velocidade', legenda: 'Legenda', audio: 'Som', trilha: 'Trilha' }
const num = (x, n = 2) => x.toFixed(n).replace('.', ',')
const detalhe = o => o.tipo === 'corte' ? `${relogio(o.ini)}, tira ${num((o.fim - o.ini) / FPS)} s` : o.tipo === 'zoom' ? `${relogio(o.ini)}, ${Math.round(o.fator * 100)} %` : o.tipo === 'legenda' ? `estilo ${o.estilo}, ${o.idioma === 'en' ? 'inglês' : 'português'}` : o.tipo === 'velocidade' ? `${relogio(o.ini)}, ${num(o.fator)}×` : o.trilha ? `trilha ${o.trilha}` : '−14 LUFS'

export default function Linha() {
  const s = usar(), { d, cena, render } = s, n = Math.max(1, d.linha.quadros), cenas = d.linha.cenas, c = cenas[cena], [zoom, setZoom] = useState(1), agulha = useRef(), rel = useRef(), faixa = useRef(), [toca, setToca] = useState(!video.paused), [pedido, setPedido] = useState(null)
  const px = f => `${f / n * 100}%`, op = d.plano.filter(o => o.estado === 'aprovada').length, est = c && d.aprovacoes[c.nome], E = d.medidas?.energia || [], mx = Math.max(6, ...E)
  useEffect(() => {
    let v = true, u = -1; const f = () => { if (!v) return; const q = video.currentTime * FPS; if (agulha.current) agulha.current.style.left = px(Math.min(n, q)); if (rel.current) rel.current.textContent = `${relogio(q)} de ${relogio(n)}`; const i = cenas.findIndex(z => q >= z.ini && q < z.fim); if (!video.paused && i >= 0 && i !== u) { u = i; if (!usar.getState().debatendo) usar.setState({ cena: i }) } requestAnimationFrame(f) }
    f(); const p = () => setToca(!video.paused); video.addEventListener('play', p); video.addEventListener('pause', p); return () => { v = false; video.removeEventListener('play', p); video.removeEventListener('pause', p) }
  }, [d])
  useEffect(() => { setPedido(null) }, [cena, d.id])
  const clicar = e => { const r = faixa.current.getBoundingClientRect(); s.ir((e.clientX - r.left) / r.width * n) }
  return <div className="linha">
    <div className="toca"><button onClick={() => video.paused ? video.play() : video.pause()} disabled={!d.video}>{toca ? 'Pausar' : 'Tocar'}</button><button onClick={() => { video.muted = !video.muted; setToca(t => t); s.avisar(video.muted ? 'Som desligado.' : 'Som ligado.') }} disabled={!d.medidas?.som}>Som</button><span ref={rel} className="rel" /><label>Ampliar<select value={zoom} onChange={e => setZoom(+e.target.value)}><option value={1}>1×</option><option value={2}>2×</option><option value={4}>4×</option></select></label></div>
    <div className="trilho" role="region" aria-label="Linha do tempo" tabIndex={0}><div className="faixa" ref={faixa} style={{ width: `${zoom * 100}%` }} onClick={clicar}>
      <div className="fx marcas">{d.achados.filter(a => !a.geral).map(a => <button key={a.id} data-n={a.nivel} style={{ left: px(a.ini) }} aria-label={`${relogio(a.ini)} ${a.regra}: ${a.diagnostico}`} title={a.diagnostico} onClick={e => { e.stopPropagation(); s.ir(a.ini) }} />)}</div>
      <div className="fx cenas">{cenas.map((z, i) => <button key={z.nome + i} aria-pressed={i === cena} data-e={d.aprovacoes[z.nome]} style={{ left: px(z.ini), width: px(z.fim - z.ini) }} title={z.rotulo || z.nome} onClick={e => { e.stopPropagation(); s.ir(z.ini) }}>{i + 1}</button>)}</div>
      <div className="fx falas">{d.linha.legendas.map((q, i) => <i key={i} style={{ left: px(q.ini), width: px(q.fim - q.ini), background: corDe(q.quem) }} title={`${q.quem}: ${q.texto}`} />)}</div>
      <div className="fx sons">{d.linha.sons.map((q, i) => <i key={i} style={{ left: px(q.ini), width: px(q.fim - q.ini) }} title={q.nome} />)}</div>
      <svg className="fx mov" viewBox={`0 0 ${Math.max(1, E.length - 1)} 100`} preserveAspectRatio="none" aria-hidden="true"><path d={`M0 100 ${E.map((v, i) => `L${i} ${100 - Math.min(1, v / mx) * 96}`).join(' ')} L${Math.max(1, E.length - 1)} 100Z`} /></svg>
      <div className="fx ops">{d.plano.filter(o => o.ini != null).map(o => <i key={o.id} data-t={o.tipo} data-e={o.estado} style={{ left: px(o.ini), width: `max(6px, ${px(o.fim - o.ini)})` }} title={`${NOME_OP[o.tipo]}: ${o.porque}`} />)}</div>
      <div className="agulha" ref={agulha} />
    </div></div>
    <p className="chave"><span data-c="b">bloqueio</span><span data-c="a">aviso</span><span data-c="f">fala</span><span data-c="s">barulho</span><span data-c="m">movimento</span><span data-c="k">corte</span><span data-c="z">zoom</span></p>
    {c ? <section className="ficha"><h2>Cena {cena + 1}: {c.rotulo || c.nome} <small>{relogio(c.ini)} a {relogio(c.fim)}{est === 'aprovada' ? ', aprovada' : est === 'ajuste' ? ', ajuste pedido' : ''}</small></h2>{c.resumo ? <p>{c.resumo}.</p> : null}
      {d.achados.filter(a => !a.geral && a.ini >= c.ini && a.ini < c.fim).map(a => <p key={a.id} className="achado" data-n={a.nivel}><b>{String(a.regra).slice(0, 5).replace('_', ' ')}</b> {a.diagnostico} {a.proposta}</p>)}
      <div className="acoes">
        <button className="ok" onClick={() => s.agir({ tipo: est === 'aprovada' ? 'reabrir_cena' : 'aprovar_cena', cena: c.nome }, est === 'aprovada' ? 'Cena reaberta.' : 'Cena aprovada.')}>{est === 'aprovada' ? 'Reabrir Cena' : 'Aprovar Cena'}</button>
        <button onClick={() => setPedido(pedido == null ? '' : null)} aria-expanded={pedido != null}>Pedir Ajuste no Blender</button>
        <button className="forte" disabled={!!render || !op || !d.video} onClick={() => s.gerar()}>Aplicar Corte/Zoom FFmpeg</button>
        <button onClick={() => usar.setState({ aba: 'comparar' })}>Comparar Antes vs. Depois</button>
      </div>
      {pedido != null ? <form className="pedido" onSubmit={e => { e.preventDefault(); s.agir({ tipo: 'pedir_blender', cena: c.nome, texto: pedido }, r => `Pedido ${r.pedido} gravado em dados/pedidos. Ele vai para o próximo render.`); setPedido(null) }}><textarea autoFocus rows={2} value={pedido} onChange={e => setPedido(e.target.value)} aria-label="O que mudar nesta cena" placeholder="O que mudar nesta cena?" /><button className="forte" disabled={!pedido.trim()}>Gravar pedido</button></form> : null}
      {render ? <div className="rend"><progress max="1" value={render.k} aria-label="Montando o corte" /><span>Montando o corte: {Math.round(render.k * 100)} %</span></div> : !op ? <p className="dica">Para liberar o corte, aceite um ajuste do plano abaixo ou <button className="lk" onClick={() => s.agir({ tipo: 'zoom_cena', ini: Math.round((c.ini + c.fim) / 2 - 12), fim: Math.round((c.ini + c.fim) / 2 + 18), fator: 1.1 }, 'Zoom de 110 % no plano.')}>coloque um zoom nesta cena</button>.</p> : null}
    </section> : null}
    <section className="plano"><h2>Plano de edição</h2>
      {!d.plano.length ? <p className="dica">Vazio. O debate e a conversa colocam cortes, zooms e legendas aqui, e você decide o que entra.</p> : <><ul>{d.plano.map(o => <li key={o.id} data-e={o.estado}><b>{NOME_OP[o.tipo] || o.tipo}</b><span>{detalhe(o)}</span><p>{o.porque}, por {nomeDe(o.autor)}</p><div>{o.estado === 'aprovada' ? <button onClick={() => s.agir({ tipo: 'op_rejeitada', id: o.id })}>Tirar</button> : <><button className="ok" onClick={() => s.agir({ tipo: 'op_aprovada', id: o.id })}>Aceitar</button><button onClick={() => s.agir({ tipo: 'op_rejeitada', id: o.id })}>Recusar</button></>}</div></li>)}</ul>
        <div className="barra"><button onClick={() => s.agir({ tipo: 'aprovar_plano' }, 'Plano aceito.')}>Aceitar tudo</button><button onClick={() => s.agir({ tipo: 'limpar' }, 'Plano limpo.')}>Limpar plano</button></div></>}
      {d.pedidos.length ? <><h2>Pedidos ao Blender</h2><ul className="peds">{d.pedidos.slice(0, 6).map(q => <li key={q.id}><b>nº {q.id}</b> <span>{q.cena}</span><p>{q.texto}</p></li>)}</ul></> : null}
    </section>
  </div>
}
