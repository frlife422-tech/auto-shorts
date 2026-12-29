import { useEffect, useRef, useState } from 'react'
import { usar } from '../loja.js'
import { api } from '../api.js'
import { nomeDe, corDe } from '../equipe.js'
const EXEMPLOS = ['Acelere o corte entre a cena 3 e 4', 'Teste legenda amarela estilo viral', 'Refaça a câmera da cena 2']
export default function Debate() {
  const s = usar(), { feed, debatendo, pausado, pensando, fala, d } = s, fim = useRef(), lista = useRef(), colado = useRef(true), [t, setT] = useState('')
  useEffect(() => { if (colado.current && lista.current) lista.current.scrollTop = lista.current.scrollHeight }, [feed.length, pensando])
  const mandar = e => { e?.preventDefault(); const q = t; setT(''); colado.current = true; s.conversar(q) }
  return <>
    <div className="barra">
      {debatendo ? <><button onClick={() => usar.setState({ pausado: !pausado })}>{pausado ? 'Continuar' : 'Pausar'}</button><button onClick={() => s.parar()}>Parar</button></> : <button className="forte" disabled={pensando || !d.video} onClick={() => s.debater()}>Iniciar debate</button>}
      <label className="vel">Ritmo<select value={s.veloz} onChange={e => s.velocidade(e.target.value)}><option value="1">Normal</option><option value="1.6">Rápido</option><option value="4">Muito rápido</option></select></label>
      <progress max="1" value={s.progresso} aria-label="Andamento da auditoria" />
    </div>
    <ol className="feed" ref={lista} onScroll={e => { const q = e.target; colado.current = q.scrollHeight - q.scrollTop - q.clientHeight < 60 }} tabIndex={0} aria-label="Debate da equipe">
      {!feed.length && !pensando ? <li className="vazio"><p><b>{d.linha.titulo}</b> está na tela{d.video ? '' : ', ainda sem vídeo'}.</p><p>{d.achados.length ? `A auditoria achou ${d.achados.length} ${d.achados.length > 1 ? 'pontos' : 'ponto'} nesta versão.` : 'A auditoria não achou erro nesta versão.'} Aperte "Iniciar debate" para a equipe passar o vídeo inteiro, ou peça um ajuste abaixo.</p></li> : null}
      {feed.map(q => <li key={q.id} className={q.quem === 'voce' ? 'eu' : ''} data-viva={fala?.texto === q.texto && !q.velha} style={{ '--c': corDe(q.quem) }}><b>{nomeDe(q.quem)}</b>{q.quadro != null && q.tempo ? <button className="tempo" onClick={() => s.ir(q.quadro)} aria-label={`Ir para ${q.tempo}`}>{q.tempo}</button> : null}<p>{q.texto}</p></li>)}
      {pensando ? <li className="pensa">A equipe está olhando o vídeo…</li> : null}<li ref={fim} aria-hidden="true" />
    </ol>
    <form className="chat" onSubmit={mandar}>
      <div className="ideias">{EXEMPLOS.map(q => <button type="button" key={q} onClick={() => setT(q)}>{q}</button>)}</div>
      <textarea rows={2} value={t} placeholder="Fale com a equipe: peça um corte, um zoom, uma legenda…" aria-label="Mensagem para a equipe" onChange={e => setT(e.target.value)} onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) mandar(e) }} />
      <button className="forte" disabled={!t.trim() || pensando}>Enviar</button>
      <small>{api.demo ? 'Demonstração: respostas gravadas para os três exemplos.' : s.estado?.ollama ? `Entendendo pedidos com ${s.estado.modelo} neste computador.` : 'Modo local por regras. Com o Ollama ligado, os pedidos livres são entendidos melhor.'}</small>
    </form>
  </>
}
