import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import { api, FPS, relogio } from './api.js'
import { climaAtual, usar, video } from './loja.js'
import { BOTOES, CAMERAS } from './estudio/planta.js'
import Evolucao, { Tempo } from './painel/Evolucao.jsx'
const Estudio = lazy(() => import('./estudio/Estudio.jsx'))

function Episodios() {
  const est = usar(s => s.estado), ep = usar(s => s.ep), escolher = usar(s => s.escolher), L = est?.episodios || []
  return <div className="escolha">
    <div className="grupo" role="group" aria-label="Episódio">{L.slice(0, 4).map(e => <button key={e.id} aria-pressed={e.id === ep} onClick={() => escolher(e.id)}>{e.numero === '+' ? e.titulo : `${e.numero} ${e.lugar}`}</button>)}
      {L.length > 4 && <select aria-label="Outros episódios" value={L.slice(4).some(e => e.id === ep) ? ep : ''} onChange={e => e.target.value && escolher(e.target.value)}><option value="">Outros…</option>{L.slice(4).map(e => <option key={e.id} value={e.id}>{e.titulo}</option>)}</select>}</div>
  </div>
}

const CEU = [['auto', 'Auto'], ['dia', 'Dia'], ['noite', 'Noite'], ['chuva', 'Chuva']]
function Ceu() { const c = usar(s => s.clima), ceu = usar(s => s.ceu), at = usar(climaAtual); return <div className="grupo junto" role="group" aria-label={`Clima da cidade. Agora: ${at}`}>{CEU.map(([k, t]) => <button key={k} aria-pressed={c === k} onClick={() => ceu(k)}>{t}</button>)}</div> }

function Nivel() {
  const n = usar(s => s.evolucao?.nivel), sim = usar(s => s.simulando), v = usar(s => s.nivelVisto); if (!n) return null
  const falta = n.total - n.feitos, txt = n.numero > 2 ? 'Nível máximo' : `${n.feitos} de ${n.total} marcos para o nível ${n.alvo}`
  return <div className="nivel" data-sim={sim || undefined}><b>{sim ? `SIMULAÇÃO: NÍVEL ${v}` : `NÍVEL DO ESTÚDIO ${n.numero}`}</b><progress value={n.feitos} max={n.total || 1} aria-label={txt} title={falta ? txt : undefined} /><span><b>{n.xp}</b> XP DE APRENDIZADO</span></div>
}

function Cameras() {
  const c = usar(s => s.camera.nome), olhar = usar(s => s.olhar)
  return <nav className="cameras" aria-label="Câmeras de passeio">{BOTOES.map(k => <button key={k} aria-pressed={c === k || (k === 'ilha' && c === 'telao')} onClick={() => olhar(k === 'ilha' && c === 'ilha' ? 'telao' : k)}>{k === 'ilha' && c === 'ilha' ? 'Abrir telão cheio' : CAMERAS[k].rotulo}</button>)}</nav>
}

// Só aparece no telão cheio: tocar, avançar e som.
function Projecao() {
  const cam = usar(s => s.camera.nome), toca = usar(s => s.toca), som = usar(s => s.som), amp = usar(s => s.ampliado), d = usar(s => s.d), barra = useRef(), hora = useRef(), on = cam === 'telao' && d?.video
  useEffect(() => { if (!on) return; let f; const t = () => { if (barra.current && document.activeElement !== barra.current) barra.current.value = video.currentTime; if (hora.current) hora.current.textContent = `${relogio(video.currentTime * FPS)} de ${relogio((video.duration || 0) * FPS)}`; f = requestAnimationFrame(t) }; t(); return () => cancelAnimationFrame(f) }, [on])
  if (!on) return null
  return <div className="projecao">{d.videos.length > 1 && <select aria-label="Versão do vídeo" value={d.video.nome} onChange={e => usar.getState().escolher(d.id, e.target.value)}>{d.videos.map(v => <option key={v.nome} value={v.nome}>{v.rotulo}</option>)}</select>}<button onClick={() => toca ? video.pause() : video.play()}>{toca ? 'Pausar' : 'Tocar'}</button>
    <input type="range" ref={barra} min="0" max={d.linha.quadros / FPS || 45} step="0.04" aria-label="Posição do vídeo" onInput={e => { video.currentTime = +e.target.value }} onPointerUp={e => e.target.blur()} /><span ref={hora} />
    <button aria-pressed={amp} onClick={() => usar.setState({ ampliado: !amp })}>{amp ? 'Voltar ao telão' : 'Ampliar vídeo'}</button>
    {d.medidas?.som && <button aria-pressed={som} onClick={() => { video.muted = som; usar.setState({ som: !som }) }}>{som ? 'Som ligado' : 'Ligar som'}</button>}</div>
}

// O mesmo vídeo do telão, do maior tamanho que a janela deixa.
function Ampliado() { const on = usar(s => s.ampliado), r = useRef(); useEffect(() => { if (on) { r.current.append(video); usar.getState().toca && video.play().catch(() => {}) } return () => { const t = !video.paused; video.remove(); if (t) video.play().catch(() => {}) } }, [on]); return on ? <div className="ampliado" ref={r} /> : null }

export default function App() {
  const abrir = usar(s => s.abrir), erro = usar(s => s.erro), painel = usar(s => s.painel), nova = usar(s => s.novidade), abrirPainel = usar(s => s.abrirPainel), [web, setWeb] = useState(true)
  useEffect(() => { abrir(); const fim = api.ouvir(m => usar.getState().aviso(m)); try { setWeb(!!document.createElement('canvas').getContext('webgl2')) } catch { setWeb(false) } return fim }, [])
  const topo = useRef(); useEffect(() => { const o = new ResizeObserver(([e]) => document.documentElement.style.setProperty('--topo', e.target.offsetHeight + 'px')); o.observe(topo.current); return () => o.disconnect() }, [])
  return <main className={'estudio' + (painel ? ' aberto' : '')}>
    {web ? <Suspense fallback={<p className="carrega">Acendendo as luzes do estúdio…</p>}><Estudio /></Suspense> : <p className="carrega">Este navegador está sem WebGL 2, e o estúdio 3D precisa dele. Ligue a aceleração de vídeo nas configurações do navegador e abra de novo.</p>}
    <Ampliado />
    <header className="topo" ref={topo}>
      <h1>Brickville Studio</h1>
      <Episodios /><Ceu /><Nivel />
      <p className="seguro" title="ElevenLabs e Higgsfield bloqueados até você aprovar"><span aria-hidden="true" /><b>MODO SEGURO: R$ 0,00 GASTOS</b></p>
      <button className="evo" aria-expanded={painel} aria-controls="evolucao" onClick={() => abrirPainel(!painel)}>Evolução e aprendizado</button>
    </header>
    {erro && <p className="carrega erro" role="alert">O estúdio não conseguiu abrir os episódios ({erro}). Feche a janela preta e abra o INICIAR_ESTUDIO_BRICKVILLE.bat de novo. <button onClick={abrir}>Tentar de novo</button></p>}
    {painel && <Evolucao />}<Tempo />
    <footer className="base"><Projecao /><Cameras /></footer>
    <p className="nova" role="status" data-on={!!nova}>{nova && <>Novo no mural: <b>{nova}</b></>}</p>
  </main>
}
