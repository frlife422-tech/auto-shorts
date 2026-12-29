import { useState } from 'react'
import { usar } from '../loja.js'
export default function Memoria({ estado }) {
  const d = usar(s => s.d), agir = usar(s => s.agir), [erro, setErro] = useState(''), [como, setComo] = useState(''); if (!estado) return null
  return <div className="memoria">
    <section><h2>Trava de créditos pagos</h2><p className="trava"><b>Trancada.</b> Gasto até agora: R$ {estado.trava.gasto.toFixed(2).replace('.', ',')}. {estado.trava.motivo}</p></section>
    <section><h2>Auditoria desta versão</h2><ul className="regras">{d.regras.map(r => <li key={r.id} data-e={r.estado}><b>{r.id.replace(/_/g, ' ')}</b><span>{r.estado === 'ok' ? 'passou' : r.estado === 'aviso' ? 'aviso' : r.estado === 'bloqueia' ? 'bloqueada' : 'confira a olho'}</span><p>{r.nota || r.regra}</p></li>)}</ul></section>
    {estado.regras_estudio.length ? <section><h2>Regras criadas no estúdio</h2><ul className="regras">{estado.regras_estudio.map(r => <li key={r.id}><p>{r.texto}</p>{r.na_biblia ? <span>já está na bíblia</span> : <button onClick={() => agir({ tipo: 'biblia', id: r.id }, 'Regra levada para docs/biblia_producao.md.')}>Levar para a bíblia</button>}</li>)}</ul></section> : null}
    <section><h2>Lições guardadas</h2><form className="pedido" onSubmit={e => { e.preventDefault(); agir({ tipo: 'licao', erro, como_evitar: como }, 'A Vó anotou.'); setErro(''); setComo('') }}><input value={erro} onChange={e => setErro(e.target.value)} placeholder="Erro que não pode voltar" aria-label="Erro que não pode voltar" /><input value={como} onChange={e => setComo(e.target.value)} placeholder="Como evitar" aria-label="Como evitar" /><button disabled={!erro.trim() || !como.trim()}>Guardar lição</button></form>
      <ul className="licoes">{estado.licoes.map(l => <li key={l.id}><b>{l.erro}</b><p>{l.como_evitar}</p><small>{[l.ep, l.qa?.replace(/_/g, ' '), l.quando.split('-').reverse().join('/')].filter(Boolean).join(', ')}</small></li>)}</ul></section>
    <section><h2>Documentos lidos do projeto</h2><ul className="docs">{estado.documentos.map(q => <li key={q.arquivo}><b>{q.titulo}</b> <span>{q.existe ? `${q.linhas} linhas` : 'não encontrado'}</span></li>)}<li><b>Vozes aprovadas</b> <span>{estado.vozes.length} personagens</span></li></ul></section>
  </div>
}
