// Conversa com o servidor local. Sem servidor (página de demonstração), lê a fotografia gravada em demo/dados.json.
const DEMO = import.meta.env.MODE === 'demo'
let foto = null
const erro = async r => { let m = r.statusText; try { m = (await r.json()).detail || m } catch {} throw new Error(m) }
async function ir(url, corpo) {
  const r = await fetch(url, corpo ? { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(corpo) } : undefined)
  return r.ok ? r.json() : erro(r)
}
const SO_APP = 'Na demonstração isso não grava nada. No aplicativo do seu computador, funciona.'
async function demo(url, corpo) {
  foto ??= await (await fetch('demo/dados.json')).json()
  const [, , a, ep, b] = url.split('?')[0].split('/'), v = new URLSearchParams(url.split('?')[1] || '').get('video') || corpo?.video
  if (a === 'estado') return foto.estado
  if (a === 'soltos') return []
  if (a !== 'ep') throw new Error(SO_APP)
  const E = foto.eps[ep], qual = E.versoes[v] ? v : E.padrao
  if (!b) return structuredClone(E.versoes[qual].dados)
  if (b === 'debate') return { eventos: E.versoes[qual].debate, video: qual }
  if (b === 'chat') {
    const t = corpo.texto.toLowerCase(), c = foto.chat.find(q => new RegExp(q.se).test(t))
    return c ? { eventos: c.eventos, comando: c.comando ?? null } : { eventos: [{ tipo: 'fala', quem: 'vo', texto: 'Aqui na demonstração eu só tenho as respostas dos três exemplos, meu bem. No aplicativo a equipe responde qualquer pedido.', dur: 5, humor: 'feliz', tempo: '' }], comando: null }
  }
  if (b === 'acao') return { ok: true, demo: true, pedido: 0 }
  throw new Error(SO_APP)
}
const chamar = DEMO ? demo : ir
export const api = {
  demo: DEMO,
  estado: () => chamar('/api/estado'),
  soltos: () => chamar('/api/soltos'),
  ep: (id, video = '') => chamar(`/api/ep/${id}?video=${encodeURIComponent(video)}`),
  debate: (id, video) => chamar(`/api/ep/${id}/debate`, { video }),
  chat: (id, d) => chamar(`/api/ep/${id}/chat`, d),
  acao: (id, d) => chamar(`/api/ep/${id}/acao`, d),
  gerar: (id, video) => chamar(`/api/ep/${id}/gerar`, { video }),
  carregar: d => chamar('/api/carregar', d),
  async enviar(arquivo, ep = '') {
    if (DEMO) throw new Error(SO_APP)
    const r = await fetch(`/api/enviar?nome=${encodeURIComponent(arquivo.name)}&ep=${encodeURIComponent(ep)}`, { method: 'PUT', body: arquivo })
    return r.ok ? r.json() : erro(r)
  },
  ouvir(f) {
    if (DEMO) return () => {}
    let w, vivo = true
    const abrir = () => { w = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws`); w.onmessage = e => f(JSON.parse(e.data)); w.onclose = () => vivo && setTimeout(abrir, 2000) }
    abrir(); return () => { vivo = false; w?.close() }
  },
}
export const FPS = 24
export const relogio = q => { const s = Math.max(0, q) / FPS; return `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}` }
