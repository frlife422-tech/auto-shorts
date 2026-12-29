import { useEffect, useRef, useState } from 'react'
import { usar } from '../loja.js'
import { api, relogio, FPS } from '../api.js'
export default function Comparar() {
  const d = usar(s => s.d), r = usar(s => s.resultado), base = usar(s => s.base), V = d.videos, acha = n => V.find(v => v.nome === n), depois0 = d.video?.nome, antes0 = [base, d.feito && V.find(v => v.arquivo === d.feito.origem)?.nome, V.find(v => /antes/.test(v.nome))?.nome, V[0]?.nome].find(n => n && acha(n) && (n !== depois0 || V.length < 2))
  const [a, setA] = useState(antes0), [b, setB] = useState(depois0), [k, setK] = useState(50), [toca, setToca] = useState(false), va = useRef(), vb = useRef(), [seg, setSeg] = useState(0)
  useEffect(() => { setA(antes0); setB(depois0) }, [d.id, depois0, base])
  const url = n => { const v = acha(n); return v ? (api.demo ? v.url.replace(/^\//, '') : v.url) : undefined }
  useEffect(() => { let v = true; const f = () => { if (!v) return; const x = va.current, y = vb.current; if (x && y && !y.paused) { setSeg(y.currentTime); if (x.duration && y.currentTime < x.duration && Math.abs(x.currentTime - y.currentTime) > .18) x.currentTime = y.currentTime } setTimeout(f, 120) }; f(); return () => { v = false } }, [])
  if (V.length < 2) return <div className="vazio"><p>Só existe uma versão deste episódio.</p><p>Aceite um ajuste em "Cenas e corte" e aperte "Aplicar Corte/Zoom FFmpeg". A versão nova aparece aqui, lado a lado com esta.</p></div>
  const tocar = () => { const L = [va.current, vb.current]; if (toca) L.forEach(v => v.pause()); else L.forEach(v => v.play().catch(() => {})); setToca(!toca) }, ir = t => { [va.current, vb.current].forEach(v => { if (v?.duration) v.currentTime = Math.min(v.duration - .05, t) }); setSeg(t) }
  return <div className="comparar">
    {r ? <p className="result">Corte pronto: de {String(r.antes).replace('.', ',')} s para {String(r.segundos).replace('.', ',')} s, montado em {String(r.levou).replace('.', ',')} s. {r.bloqueiam ? `Ainda há ${r.bloqueiam} bloqueio${r.bloqueiam > 1 ? 's' : ''}.` : 'Nenhum bloqueio na nova auditoria.'}</p> : null}
    <div className="quais"><label>Antes<select value={a} onChange={e => setA(e.target.value)}>{V.map(v => <option key={v.nome} value={v.nome}>{v.nome.replace(/_/g, ' ')}</option>)}</select></label><label>Depois<select value={b} onChange={e => setB(e.target.value)}>{V.map(v => <option key={v.nome} value={v.nome}>{v.nome.replace(/_/g, ' ')}</option>)}</select></label></div>
    <div className="cortina" style={{ '--k': `${k}%` }}><video ref={vb} src={url(b)} muted playsInline loop preload="auto" aria-label="Depois" /><video ref={va} className="de" src={url(a)} muted playsInline loop preload="auto" aria-label="Antes" /><span className="et e1">Antes</span><span className="et e2">Depois</span><i /><input type="range" min="0" max="100" value={k} onChange={e => setK(+e.target.value)} aria-label="Dividir entre antes e depois" /></div>
    <div className="toca"><button className="forte" onClick={tocar}>{toca ? 'Pausar' : 'Tocar os dois'}</button><input type="range" min="0" max={d.linha.quadros / FPS || 40} step=".04" value={seg} onChange={e => ir(+e.target.value)} aria-label="Posição no vídeo" /><span className="rel">{relogio(seg * FPS)}</span></div>
    <p className="dica">Os dois tocam pelo relógio do "Depois". Se houve corte, as cenas deixam de coincidir a partir dele.</p>
  </div>
}
