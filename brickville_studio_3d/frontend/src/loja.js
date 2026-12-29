import { create } from 'zustand'
import { api, FPS } from './api.js'

// O vídeo é um só: o mesmo elemento aparece no painel e vira a imagem do telão.
export const video = document.createElement('video')
Object.assign(video, { muted: true, playsInline: true, loop: true, preload: 'auto' }); video.setAttribute('playsinline', '')
video.setAttribute('aria-label', 'Vídeo em análise')

const espera = ms => new Promise(r => setTimeout(r, ms))
const guardado = (k, p) => { try { return localStorage.getItem('bk_' + k) ?? p } catch { return p } }
const guardar = (k, v) => { try { localStorage.setItem('bk_' + k, v) } catch {} }
const fraco = (navigator.hardwareConcurrency || 4) <= 4
let vez = 0, chave = 0                                                        // cada debate novo cancela o anterior

export const usar = create((set, get) => ({
  estado: null, ep: guardado('ep', 'ep02'), d: null, erro: '', aviso: '', carregando: true,
  qualidade: guardado('qualidade', fraco ? 'leve' : 'medio'), camera: { nome: 'geral', n: 0 }, auto: true,
  feed: [], fala: null, estacao: '', mesa: { quem: [], tema: '' }, chegaram: {}, alerta: null, progresso: 0, cena: 0, debatendo: false, pausado: false, veloz: guardado('veloz', '1'), pensando: false,
  aba: 'debate', render: null, resultado: null, base: '',

  avisar(t) { set({ aviso: t }); clearTimeout(get()._t); set({ _t: setTimeout(() => set({ aviso: '' }), 6000) }) },
  qual(q) { guardar('qualidade', q); set({ qualidade: q }) },
  olhar(nome, mao = true) { set(s => ({ camera: { nome, n: s.camera.n + 1 }, auto: mao ? false : s.auto })) },
  seguir() { set({ auto: true }); const s = get(); s.olhar(s.mesa.quem.length ? 'mesa' : 'geral', false) },
  velocidade(v) { guardar('veloz', v); set({ veloz: v }) },

  async abrir() {
    try { const estado = await api.estado(); const ep = estado.episodios.some(e => e.id === get().ep) ? get().ep : estado.episodios[0].id; set({ estado, erro: '' }); await get().escolher(ep) }
    catch (e) { set({ erro: 'O servidor do estúdio não respondeu: ' + e.message, carregando: false }) }
  },
  async escolher(ep, qual = '') {
    get().parar(); set({ carregando: true, ep, feed: ep === get().ep ? get().feed : [], resultado: ep === get().ep ? get().resultado : null }); guardar('ep', ep)
    try {
      const d = await api.ep(ep, qual); if (get().ep !== ep) return
      const antiga = (d.conversa || []).filter(q => q.quem === 'voce' || q.quem).slice(-12).map(q => ({ ...q, id: ++chave, velha: true }))
      set(s => ({ d, carregando: false, cena: 0, progresso: 0, feed: s.feed.length ? s.feed : antiga }))
      const url = d.video ? (api.demo ? d.video.url.replace(/^\//, '') : d.video.url) : ''
      if (url && video.dataset.url !== url) { video.dataset.url = url; video.src = url; video.load() }
      if (url) video.play().catch(() => {}); else video.removeAttribute('src')
    } catch (e) { set({ carregando: false }); get().avisar(e.message) }
  },
  async recarregar() { const { ep, d } = get(); try { const n = await api.ep(ep, d?.video?.nome); set({ d: n }) } catch (e) { get().avisar(e.message) } },
  async reler() { try { set({ estado: await api.estado() }) } catch {} },

  ir(quadro, tocar = false) { if (!video.duration) return; video.currentTime = Math.min(video.duration - .05, Math.max(0, quadro / FPS + .001)); tocar ? video.play().catch(() => {}) : video.pause(); const c = get().d?.linha.cenas || []; const i = c.findIndex(q => quadro >= q.ini && quadro < q.fim); if (i >= 0) set({ cena: i }) },
  parar() { vez++; set({ debatendo: false, pausado: false, fala: null, estacao: '', mesa: { quem: [], tema: '' }, chegaram: {}, alerta: null }) },
  chegou(quem) { if (!get().chegaram[quem]) set(s => ({ chegaram: { ...s.chegaram, [quem]: true } })) },
  dizer(q) { set(s => ({ feed: [...s.feed.slice(-250), { ...q, id: ++chave }] })) },

  async debater() {
    const { ep, d } = get(); if (!d?.video) return get().avisar('Este episódio ainda não tem vídeo. Carregue um no seletor.')
    get().parar(); set({ feed: [], aba: 'debate', progresso: 0, pensando: true })
    try { const r = await api.debate(ep, d.video.nome); set({ pensando: false }); await get().tocar(r.eventos, true); get().recarregar() } catch (e) { set({ pensando: false }); get().avisar(e.message) }
  },
  async conversar(texto) {
    const { ep, d } = get(); texto = texto.trim(); if (!texto) return
    get().parar(); get().dizer({ quem: 'voce', texto }); set({ pensando: true, aba: 'debate' })
    try {
      const r = await api.chat(ep, { texto, video: d?.video?.nome || '', quadro: Math.round(video.currentTime * FPS) || 0 }); set({ pensando: false }); get().recarregar()
      await get().tocar(r.eventos, r.comando === 'debate'); if (r.comando === 'gerar') get().gerar(); get().reler()
    } catch (e) { set({ pensando: false }); get().avisar(e.message) }
  },
  // Toca a lista de eventos na ordem: a pessoa certa acende a estação, quem discute anda até a mesa e só então fala.
  async tocar(eventos, longo) {
    const eu = ++vez, vivo = () => eu === vez, passo = async s => { let t = s * 1000 / +get().veloz, u = performance.now(); while (t > 0 && vivo()) { await espera(Math.min(50, t)); const v = performance.now(); if (!get().pausado) t -= v - u; u = v } }
    set({ debatendo: true, pausado: false })
    for (const e of eventos) {
      while (vivo() && get().pausado) await espera(80)
      if (!vivo()) return
      if (e.tipo === 'estacao') { set({ estacao: e.quem }); if (get().auto && !get().mesa.quem.length) get().olhar(longo ? e.quem : 'geral', false) }
      else if (e.tipo === 'cena') { if (e.indice >= 0) set({ cena: e.indice }); if (e.quadro != null) get().ir(e.quadro, true) }
      else if (e.tipo === 'progresso') set({ progresso: e.k })
      else if (e.tipo === 'alerta') set({ alerta: e.ligado ? e : null })
      else if (e.tipo === 'plano') get().recarregar()
      else if (e.tipo === 'mesa') {
        const antes = get().mesa.quem.join(); if (antes === e.quem.join()) { set({ mesa: { quem: e.quem, tema: e.tema } }); continue }
        set({ fala: null, mesa: { quem: e.quem, tema: e.tema }, chegaram: {} })
        if (get().auto) get().olhar(e.quem.length ? 'mesa' : 'geral', false)
        const lim = performance.now() + 7500; while (e.quem.length && vivo() && performance.now() < lim && !e.quem.every(q => get().chegaram[q])) await espera(80)
      } else if (e.tipo === 'fala') {
        if (get().auto && !get().mesa.quem.length && longo && get().camera.nome !== e.quem) { get().olhar(e.quem, false); await espera(350) }
        get().dizer(e); set({ fala: { ...e, n: ++chave } }); if (e.quadro != null) get().ir(e.quadro, true)
        await passo(e.dur || 2.5); if (vivo()) set({ fala: null }); await passo(.18)
      }
    }
    if (vivo()) set({ debatendo: false, fala: null, estacao: '', mesa: { quem: [], tema: '' }, alerta: null }), get().auto && get().olhar('geral', false)
  },
  // Mostra o resto do debate de uma vez.
  pular(eventos) { get().parar(); eventos?.filter(e => e.tipo === 'fala').forEach(e => get().dizer(e)); set({ progresso: 1 }) },

  async agir(d, dito) { const { ep } = get(); try { const r = await api.acao(ep, d); if (r.demo) get().avisar('Demonstração: no aplicativo isso fica gravado.'); else { await get().recarregar(); get().reler(); dito && get().avisar(typeof dito === 'function' ? dito(r) : dito) } return r } catch (e) { get().avisar(e.message) } },
  async gerar() { const { ep, d } = get(); try { set({ render: { k: 0 }, resultado: null }); await api.gerar(ep, d.video.nome) } catch (e) { set({ render: null }); get().avisar(e.message) } },
  async aviso_ws(m) {
    if (m.tipo === 'render' && m.ep === get().ep) set({ render: { k: m.k } })
    if (m.tipo === 'render_erro') { set({ render: null }); get().avisar('O corte falhou: ' + m.erro) }
    if (m.tipo === 'render_pronto') { set({ render: null, resultado: m }); if (m.ep === get().ep) { await get().escolher(m.ep, m.video); set({ aba: 'comparar', base: m.base }); get().avisar(`Corte pronto em ${String(m.levou).replace('.', ',')} s.`) } }
  },
}))
export const bloqueios = d => (d?.achados || []).filter(a => a.nivel === 'bloqueia').length
