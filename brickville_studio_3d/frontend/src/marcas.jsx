import { usar } from './loja.js'
import { EQUIPE, corDe, nomeDe } from './equipe.js'
// Balão e nomes são HTML comum por cima da cena. O Projetor (dentro do 3D) só move estes elementos a cada quadro.
export const marcas = { balao: null, placas: {} }

export default function Marcas() {
  const f = usar(s => s.fala), cam = usar(s => s.camera.nome), quem = f && EQUIPE[f.quem] ? f : null
  return <div className="falas3d">
    {cam === 'geral' && !f ? Object.entries(EQUIPE).map(([k, e]) => <button key={k} className="placa" ref={o => { marcas.placas[k] = o }} style={{ '--c': e.cor }} onClick={() => usar.getState().olhar(k)}>{e.nome}</button>) : null}
    <div className="balao" hidden={!quem} ref={o => { marcas.balao = o }} style={{ '--c': quem ? corDe(quem.quem) : 'transparent' }}>{quem ? <><b>{nomeDe(quem.quem)}{quem.tempo ? <i>{quem.tempo}</i> : null}</b><p>{quem.texto}</p></> : null}</div>
  </div>
}
