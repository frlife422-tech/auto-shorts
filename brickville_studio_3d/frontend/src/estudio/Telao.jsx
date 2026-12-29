import { useEffect, useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import * as T from 'three'
import { tela, escrever, caixa } from './bloco.js'
import { SALA } from './planta.js'
import { corDe } from '../equipe.js'
import { usar, video, bloqueios } from '../loja.js'
import { FPS, relogio } from '../api.js'

// Telão: o vídeo no meio, cenas à esquerda, auditoria à direita, linha do tempo embaixo.
const LARG = 8.1, ALT = 3.87, W = 2088, H = 998, VH = 706, VW = VH * 9 / 16, VX = (W - VW) / 2, VY = 30, TY = 800, TX = 40, TW = W - 80
const COR_OP = { corte: '#e5675a', zoom: '#6fc3d9', velocidade: '#f4b942' }

function pintar(x, s) {
  const d = s.d, c = d?.linha.cenas || [], n = Math.max(1, d?.linha.quadros || 1), q = (video.currentTime || 0) * FPS, i = Math.max(0, c.findIndex(z => q >= z.ini && q < z.fim)), px = f => TX + f / n * TW
  x.fillStyle = '#0f2328'; x.fillRect(0, 0, W, H); if (!d) return
  // esquerda
  const e = s.estado?.episodios.find(z => z.id === s.ep); escrever(x, `${e?.numero ?? ''} ${d.linha.titulo}`.trim(), 48, 92, 58, '#fbf1dd', 800, VX - 96, 1); escrever(x, d.video ? `Versão: ${d.video.nome.replace(/_/g, ' ')}` : 'Sem vídeo ainda', 48, 146, 32, '#9fb7b4', 500, VX - 96, 1)
  const ini = Math.max(0, Math.min(i - 2, c.length - 7)); c.slice(ini, ini + 7).forEach((z, k) => { const j = ini + k, y = 188 + k * 74, on = j === i, ap = d.aprovacoes[z.nome]; caixa(x, 40, y, VX - 84, 62, 12, on ? '#e2633a' : '#1a383e'); escrever(x, String(j + 1), 66, y + 43, 34, on ? '#fff3d6' : '#7fa09d', 800); escrever(x, z.rotulo || z.nome, 122, y + 43, 34, on ? '#fff3d6' : '#d8ccb0', on ? 700 : 500, VX - 330, 1); escrever(x, ap === 'aprovada' ? 'aprovada' : ap === 'ajuste' ? 'ajuste' : relogio(z.ini), VX - 66, y + 42, 27, ap === 'aprovada' ? '#8fe0a3' : ap === 'ajuste' ? '#ffcf73' : on ? '#fff3d6' : '#7fa09d', 600, 0, 1, 'right') })
  // direita
  const R = VX + VW + 44, rw = W - R - 48, B = bloqueios(d), av = d.achados.length - B; escrever(x, 'Auditoria', R, 92, 58, '#fbf1dd', 800); escrever(x, B ? `${B} ${B > 1 ? 'bloqueios' : 'bloqueio'}, ${av} ${av === 1 ? 'aviso' : 'avisos'}` : av ? `Sem bloqueio, ${av} ${av === 1 ? 'aviso' : 'avisos'}` : 'Tudo aprovado', R, 146, 32, B ? '#ff9b8c' : '#8fe0a3', 600)
  if (!d.achados.length) { caixa(x, R, 188, rw, 120, 14, '#1d4a3c'); escrever(x, 'Nenhuma regra quebrada nesta versão.', R + 26, 258, 34, '#c9f3d5', 600, rw - 50, 1) }
  d.achados.slice(0, 5).forEach((a, k) => { const y = 188 + k * 104, g = a.nivel === 'bloqueia'; caixa(x, R, y, rw, 92, 14, g ? '#5a2529' : '#4a3d1c'); caixa(x, R, y, 10, 92, 4, g ? '#ff5a4d' : '#f4b942'); escrever(x, `${a.geral ? 'vídeo todo' : relogio(a.ini)}  ${String(a.regra).slice(0, 5).replace('_', ' ')}`, R + 28, y + 36, 27, g ? '#ffb5a9' : '#ffdf92', 700); escrever(x, a.diagnostico, R + 28, y + 73, 27, '#fbf1dd', 500, rw - 50, 1) })
  // linha do tempo
  caixa(x, TX - 14, TY - 32, TW + 28, 202, 16, '#17343a'); c.forEach((z, j) => { const a = px(z.ini) + 1.5, w = Math.max(3, px(z.fim) - a - 1.5), ap = d.aprovacoes[z.nome]; caixa(x, a, TY - 14, w, 58, 7, j === i ? '#e2633a' : ap === 'aprovada' ? '#3f7f58' : j % 2 ? '#2f5d64' : '#28525a'); if (w > 40) escrever(x, String(j + 1), a + 12, TY + 27, 32, '#fbf1dd', 700) })
  d.linha.legendas.forEach(z => caixa(x, px(z.ini), TY + 54, Math.max(3, px(z.fim) - px(z.ini) - 2), 20, 5, corDe(z.quem === 'legenda' ? '' : z.quem)))
  const E = d.medidas?.energia || [], mx = Math.max(6, ...E); x.beginPath(); x.moveTo(TX, TY + 120); E.forEach((v, k) => x.lineTo(px(k * d.medidas.passo), TY + 120 - Math.min(1, v / mx) * 38)); x.lineTo(TX + TW, TY + 120); x.fillStyle = '#4fb3a5'; x.fill()
  d.plano.filter(o => o.ini != null).forEach(o => { x.globalAlpha = o.estado === 'aprovada' ? 1 : .55; caixa(x, px(o.ini), TY + 126, Math.max(7, px(o.fim) - px(o.ini)), 14, 4, COR_OP[o.tipo] || '#c58ad6'); x.globalAlpha = 1 })
  d.achados.filter(a => !a.geral && a.ini != null).forEach(a => { const p = px(a.ini); x.beginPath(); x.moveTo(p - 11, TY - 34); x.lineTo(p + 11, TY - 34); x.lineTo(p, TY - 14); x.fillStyle = a.nivel === 'bloqueia' ? '#ff5a4d' : '#f4b942'; x.fill() })
  const p = px(q % n); x.fillStyle = '#fff8e6'; x.fillRect(p - 2.5, TY - 26, 5, 170); caixa(x, p - 46, TY + 134, 92, 32, 8, '#fff8e6'); escrever(x, relogio(q), p, TY + 158, 25, '#17343a', 700, 0, 1, 'center')
  if (s.debatendo && s.progresso > 0 || s.render) { const k = s.render ? s.render.k : s.progresso, bw = VW; caixa(x, VX, 744, bw, 16, 8, '#28474d'); caixa(x, VX, 744, Math.max(16, bw * k), 16, 8, s.render ? '#e2633a' : '#f4b942') }
}

export default function Telao() {
  const t = useMemo(() => tela(W, H), []), V = useMemo(() => { const v = new T.VideoTexture(video); v.colorSpace = T.SRGBColorSpace; return v }, []), rel = useRef({ t: 0, v: 0 }), pl = useRef(), temV = usar(s => !!s.d?.video)
  const mudou = usar(s => [s.d, s.cena, s.progresso, s.render, s.debatendo, s.ep].map(z => typeof z === 'object' ? (z ? 1 : 0) : z).join() + (s.d?.plano.length ?? 0)), d = usar(s => s.d)
  useEffect(() => { rel.current.t = 0 }, [mudou, d])
  useFrame((st, dt) => {
    const r = rel.current; r.t -= dt; if (r.t <= 0) { r.t = video.paused && !usar.getState().render ? .8 : .16; pintar(t.x, usar.getState()); t.t.needsUpdate = true }
    if (video.videoWidth && r.v !== video.videoWidth / video.videoHeight) { r.v = video.videoWidth / video.videoHeight; const a = 9 / 16; pl.current.scale.set(Math.min(1, r.v / a), Math.min(1, a / r.v), 1) }
  })
  const u = LARG / W, z = -SALA.P / 2 + .175
  return <group position={[0, 4.12, z]}>
    <mesh><planeGeometry args={[LARG, ALT]} /><meshBasicMaterial map={t.t} toneMapped={false} /></mesh>
    <mesh position={[0, (H / 2 - VY - VH / 2) * u, .006]}><planeGeometry args={[VW * u + .05, VH * u + .05]} /><meshBasicMaterial color="#061013" toneMapped={false} /></mesh>
    <mesh ref={pl} visible={temV} position={[0, (H / 2 - VY - VH / 2) * u, .012]}><planeGeometry args={[VW * u, VH * u]} /><meshBasicMaterial map={V} toneMapped={false} /></mesh>
    <pointLight position={[0, -.6, 1.6]} color="#bfe6ea" intensity={7} distance={7} decay={2} />
  </group>
}
