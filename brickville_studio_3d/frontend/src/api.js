// Conversa com o servidor local. Sem servidor (página de demonstração), lê a fotografia gravada em demo/dados.json.
const DEMO = import.meta.env.MODE === 'demo'
let foto = null
async function ir(url) { const r = await fetch(url); if (r.ok) return r.json(); let m = r.statusText; try { m = (await r.json()).detail || m } catch {} throw new Error(m) }
async function demo(url) {
  foto ??= await ir('demo/dados.json'); const [, , a, ep] = url.split('?')[0].split('/'), v = new URLSearchParams(url.split('?')[1] || '').get('video')
  if (a !== 'ep') return structuredClone(foto[a]); const E = foto.eps[ep]; return structuredClone(E.versoes[E.versoes[v] ? v : E.padrao])
}
const chamar = DEMO ? demo : ir
export const api = {
  demo: DEMO,
  estado: () => chamar('/api/estado'), evolucao: () => chamar('/api/evolucao'),
  ep: (id, video = '') => chamar(`/api/ep/${id}?video=${encodeURIComponent(video)}`),
  ouvir(f) {
    if (DEMO) return () => {}
    let w, vivo = true
    const abrir = () => { w = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws`); w.onmessage = e => f(JSON.parse(e.data)); w.onclose = () => vivo && setTimeout(abrir, 2000) }
    abrir(); return () => { vivo = false; w?.close() }
  },
}
export const FPS = 24
export const relogio = q => { const s = Math.max(0, q) / FPS; return `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}` }
