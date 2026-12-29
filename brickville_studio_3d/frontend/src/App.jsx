import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import { api } from './api.js'
import { usar, bloqueios, video } from './loja.js'
import { CAMERAS } from './estudio/planta.js'
import { EQUIPE, nomeDe, corDe } from './equipe.js'
import Debate from './painel/Debate.jsx'
import Linha from './painel/Linha.jsx'
import Comparar from './painel/Comparar.jsx'
import Memoria from './painel/Memoria.jsx'
import Marcas from './marcas.jsx'
import Seletor from './painel/Seletor.jsx'
const Estudio = lazy(() => import('./estudio/Estudio.jsx'))
const ABAS = { debate: 'Debate', linha: 'Cenas e corte', comparar: 'Comparar', memoria: 'Memória' }

function Cameras() {
  const c = usar(s => s.camera.nome), auto = usar(s => s.auto), olhar = usar(s => s.olhar), seguir = usar(s => s.seguir), est = CAMERAS[c]?.rotulo ? '' : c
  return <div className="cameras" role="group" aria-label="Câmeras do estúdio">
    <button aria-pressed={auto} onClick={seguir} title="A câmera acompanha quem está falando">Seguir a conversa</button>
    {['geral', 'telao', 'mesa'].map(k => <button key={k} aria-pressed={!auto && c === k} onClick={() => olhar(k)}>{CAMERAS[k].rotulo}</button>)}
    <select aria-label="Câmera por estação" value={auto ? '' : est} onChange={e => e.target.value && olhar(e.target.value)}><option value="">Estação…</option>{Object.entries(EQUIPE).map(([k, e]) => <option key={k} value={k}>{e.nome}: {e.cargo}</option>)}</select>
  </div>
}

function Alerta() {
  const a = usar(s => s.alerta), n = usar(s => bloqueios(s.d)); if (!a && !n) return null
  return <div className={'alerta' + (a ? ' forte' : '')} role="status">{a ? (a.regra === 'TRAVA' ? 'Trava de créditos: gasto pago bloqueado' : `Erro encontrado: ${String(a.regra).replace(/_/g, ' ')}`) : `${n} ${n > 1 ? 'bloqueios' : 'bloqueio'} nesta versão`}</div>
}

function Legenda() { const f = usar(s => s.fala); return f ? <p className="legenda3d" aria-hidden="true"><b style={{ color: corDe(f.quem) }}>{nomeDe(f.quem)}</b> {f.texto}</p> : null }

export default function App() {
  const abrir = usar(s => s.abrir), aba = usar(s => s.aba), erro = usar(s => s.erro), aviso = usar(s => s.aviso), q = usar(s => s.qualidade), d = usar(s => s.d), estado = usar(s => s.estado), tem = useRef(null), [web, setWeb] = useState(true)
  useEffect(() => { abrir(); const fim = api.ouvir(m => usar.getState().aviso_ws(m)); try { const c = document.createElement('canvas'); setWeb(!!c.getContext('webgl2')) } catch { setWeb(false) } return fim }, [])
  useEffect(() => { tem.current?.append(video); video.controls = false }, [])
  const ab = Object.keys(ABAS), tecla = e => { const i = ab.indexOf(aba), n = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (n) { const k = ab[(i + n + ab.length) % ab.length]; usar.setState({ aba: k }); document.getElementById('aba-' + k)?.focus() } }
  return <main className="estudio">
    <section className="palco" aria-label="Estúdio 3D">
      {web ? <Suspense fallback={<p className="carrega">Montando o estúdio…</p>}><Estudio /></Suspense> : <p className="carrega">Este navegador está sem WebGL. O painel ao lado funciona normalmente.</p>}
      <Marcas /><Alerta /><Cameras /><Legenda />
    </section>
    <aside className="painel">
      <header>
        <div className="marca"><h1>Brickville Studio</h1><label className="qual">Qualidade<select value={q} onChange={e => usar.getState().qual(e.target.value)}><option value="leve">Leve</option><option value="medio">Médio</option><option value="alto">Alto</option></select></label></div>
        <Seletor />
        <p className="seguro"><span aria-hidden="true" />MODO SEGURO: R$ 0,00 GASTOS <small>ElevenLabs e Higgsfield bloqueados{api.demo ? '. Demonstração' : ''}</small></p>
      </header>
      {erro ? <div className="vazio"><p>{erro}</p><p>Feche a janela preta do estúdio e abra o INICIAR_ESTUDIO_BRICKVILLE.bat de novo.</p><button className="forte" onClick={abrir}>Tentar de novo</button></div> : <>
        <div className="abas" role="tablist" aria-label="Partes do painel" onKeyDown={tecla}>{ab.map(k => <button key={k} id={'aba-' + k} role="tab" aria-selected={aba === k} aria-controls="conteudo" tabIndex={aba === k ? 0 : -1} onClick={() => usar.setState({ aba: k })}>{ABAS[k]}{k === 'linha' && d?.plano.length ? <em>{d.plano.length}</em> : null}</button>)}</div>
        <div id="conteudo" role="tabpanel" aria-labelledby={'aba-' + aba} className={'conteudo ' + aba}>
          <div className="fixo" hidden={aba !== 'linha'} ref={tem} />
          {!d ? <p className="vazio">Abrindo o episódio…</p> : aba === 'debate' ? <Debate /> : aba === 'linha' ? <Linha /> : aba === 'comparar' ? <Comparar /> : <Memoria estado={estado} />}
        </div></>}
      <div className="torrada" role="status" aria-live="polite" data-on={!!aviso}>{aviso}</div>
    </aside>
  </main>
}
