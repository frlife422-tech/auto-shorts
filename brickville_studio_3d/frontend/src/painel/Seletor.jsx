import { useRef, useState } from 'react'
import { api } from '../api.js'
import { usar } from '../loja.js'
export default function Seletor() {
  const estado = usar(s => s.estado), ep = usar(s => s.ep), d = usar(s => s.d), escolher = usar(s => s.escolher), arq = useRef(), dlg = useRef(), [L, setL] = useState(null), [para, setPara] = useState('')
  const aviso = usar.getState().avisar
  const depois = async r => { dlg.current.close(); await usar.getState().reler(); await escolher(r.ep, r.video); aviso('Vídeo carregado. Aperte "Iniciar debate" para a equipe analisar.') }
  const mandar = async f => { if (!f) return; aviso('Copiando o vídeo para o estúdio…'); try { await depois(await api.enviar(f, para)) } catch (e) { aviso(e.message) } }
  const abrir = async () => { dlg.current.showModal(); if (!L) try { setL(await api.soltos()) } catch (e) { aviso(e.message) } }
  return <div className="seletor">
    <div className="eps" role="group" aria-label="Episódio">{(estado?.episodios || []).map(e => <button key={e.id} aria-pressed={e.id === ep} onClick={() => escolher(e.id)}><b>{e.numero}</b> {e.lugar}</button>)}<button onClick={abrir} aria-label="Carregar outro vídeo ou roteiro">Carregar</button></div>
    {d?.videos.length ? <label className="versao">Versão<select value={d.video?.nome} onChange={e => escolher(ep, e.target.value)}>{d.videos.map(v => <option key={v.tipo + v.nome} value={v.nome}>{v.nome.replace(/_/g, ' ')}{v.tipo === 'saida' ? ' (corte do estúdio)' : ''}</option>)}</select></label> : null}
    <dialog ref={dlg} aria-labelledby="car-t">
      <h2 id="car-t">Carregar vídeo ou roteiro</h2>
      <label>Colocar em<select value={para} onChange={e => setPara(e.target.value)}><option value="">Episódio novo</option>{(estado?.episodios || []).map(e => <option key={e.id} value={e.id}>{e.numero} {e.titulo}</option>)}</select></label>
      <button className="forte" onClick={() => arq.current.click()}>Escolher um vídeo no computador</button><input ref={arq} type="file" accept="video/mp4,video/webm,video/quicktime,.mkv" hidden onChange={e => mandar(e.target.files[0])} />
      <h3>Já na pasta do projeto</h3>
      {!L ? <p>Procurando…</p> : !L.length ? <p>Nenhum vídeo solto na pasta. Use o botão acima ou copie o arquivo para <code>brickville_studio_3d/midia</code>.</p> : <ul>{L.slice(0, 60).map(q => <li key={q.arquivo}><code>{q.arquivo}</code>{q.tipo === 'video' ? <button onClick={() => api.carregar({ arquivo: q.arquivo, ep: para || undefined }).then(depois).catch(e => aviso(e.message))}>Abrir</button> : <small>roteiro lido pelo estúdio</small>}</li>)}</ul>}
      <form method="dialog"><button>Fechar</button></form>
    </dialog>
  </div>
}
