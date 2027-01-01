import { create } from 'zustand'
import { api } from './api.js'

// O vídeo é um só: aparece no telão, nos monitores da ilha e no Video Village.
export const video = document.createElement('video')
Object.assign(video, { muted: true, playsInline: true, loop: true, preload: 'auto' }); video.setAttribute('playsinline', '')

const guardado = (k, p) => { try { return localStorage.getItem('bk_' + k) ?? p } catch { return p } }
const guardar = (k, v) => { try { localStorage.setItem('bk_' + k, v) } catch {} }
const parametro = new URLSearchParams(location.search), fraco = (navigator.hardwareConcurrency || 4) <= 4 || matchMedia('(pointer: coarse)').matches
const filmes = {}
const local = u => api.demo ? u.replace(/^\//, '') : u

export const usar = create((set, get) => ({
  estado: null, evolucao: null, ep: parametro.get('ep') || guardado('ep', 'ep02'), d: null, erro: '', novidade: '', carregando: true,
  camera: { nome: parametro.get('camera') || 'cidade', n: 0 }, painel: false, toca: true, som: false, ampliado: false,
  clima: parametro.get('clima') || guardado('clima', 'auto'), nivelVisto: +(parametro.get('nivel') || 1), simulando: false, tempo: false,
  qualidade: parametro.get('qualidade') || guardado('imagem', 'auto'), nivel: fraco ? 'leve' : 'medio',

  ceu(c) { guardar('clima', c); set({ clima: c }) },
  // linha do tempo: mostra outro nível sem mexer no nível de verdade
  verNivel(n) { const real = get().evolucao?.nivel?.numero || 1; set({ nivelVisto: n, simulando: n !== real }) },
  // Linha do tempo: a câmera sobe para a cidade e o estúdio cresce de nível em nível.
  linhaDoTempo(on) {
    clearTimeout(get()._l); const real = get().evolucao?.nivel?.numero || 1; if (!on) { set({ tempo: false, nivelVisto: real, simulando: false }); return }
    set(s => ({ tempo: true, painel: false, camera: { nome: 'cidade', n: s.camera.n + 1 } })); get().verNivel(1); const sobe = n => { if (!get().tempo) return; get().verNivel(n); if (n < 3) set({ _l: setTimeout(() => sobe(n + 1), 7000) }) }; set({ _l: setTimeout(() => sobe(2), 4000) })
  },
  irAoNivel(n) { clearTimeout(get()._l); set({ tempo: true }); get().verNivel(n) },
  imagem(q) { guardar('imagem', q); set({ qualidade: q, ...(q !== 'auto' && { nivel: q }) }) },
  olhar(nome) { set(s => ({ ampliado: false, camera: { nome, n: s.camera.n + 1 }, painel: nome === 'mural' ? true : s.painel })) },
  abrirPainel(on) { set(s => ({ painel: on, camera: on ? { nome: 'mural', n: s.camera.n + 1 } : s.camera.nome === 'mural' ? { nome: 'cidade', n: s.camera.n + 1 } : s.camera })) },

  async abrir() {
    if (get().qualidade !== 'auto') set({ nivel: get().qualidade })
    try { const [estado, evolucao] = await Promise.all([api.estado(), api.evolucao()]), ep = estado.episodios.some(e => e.id === get().ep) ? get().ep : estado.episodios[0].id; set({ estado, evolucao, erro: '', ...(!parametro.get('nivel') && { nivelVisto: evolucao.nivel?.numero || 1 }) }); await get().escolher(ep) }
    catch (e) { set({ erro: e.message, carregando: false }) }
  },
  async escolher(ep, qual = '') {
    set({ carregando: true, ep }); guardar('ep', ep)
    try {
      const d = await api.ep(ep, qual); if (get().ep !== ep) return
      if (d.quadros) d.quadros.url = local(d.quadros.url); set({ d, carregando: false }); const url = d.video ? local(d.video.url) : ''
      if (url && video.dataset.url !== url) {
        video.dataset.url = url; let src = url
        if (api.demo) { src = filmes[url] ??= URL.createObjectURL(await (await fetch(url)).blob()); if (get().d !== d) return } // página estática: o filme inteiro na memória, para poder avançar e voltar
        video.src = src; video.load()
      }
      if (url) video.play().catch(() => {}); else { video.removeAttribute('src'); delete video.dataset.url }
    } catch (e) { set({ carregando: false, erro: e.message }) }
  },
  async aviso(m) {
    if (m.tipo !== 'evolucao') return
    set({ evolucao: await api.evolucao(), estado: await api.estado(), novidade: m.novas[0] }); clearTimeout(get()._t); set({ _t: setTimeout(() => set({ novidade: '' }), 9000) })
  },
}))
for (const e of ['play', 'pause']) video.addEventListener(e, () => usar.setState({ toca: !video.paused }))
// Clima do episódio: a hora do dia que o próprio roteiro em Blender usa (backend/auto_evolucao.py lê tools/blender/pro/epNN.py).
export const climaAtual = s => s.clima !== 'auto' ? s.clima : s.estado?.episodios.find(e => e.id === s.ep)?.clima || (s.ep === 'ep01' ? 'noite' : 'dia')
export const bloqueios = d => (d?.achados || []).filter(a => a.nivel === 'bloqueia').length
