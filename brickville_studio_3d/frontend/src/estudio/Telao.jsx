import { useEffect, useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import * as T from 'three'
import { tela, escrever, caixa } from './bloco.js'
import { TELAO } from './planta.js'
import { usar, video, bloqueios } from '../loja.js'
import { FPS, relogio } from '../api.js'

// Telão da ilha: o render de verdade no meio, as cenas à esquerda, o selo de qualidade à direita e a linha do tempo embaixo.
const W = 2208, H = 1272, u = TELAO.w / W, VH = 1000, VW = VH * 9 / 16, VX = (W - VW) / 2, VY = 26, TY = 1066, TX = 40, TW = W - 80

function selo(x, cx, cy, r, ok, texto) {
  x.save(); x.translate(cx, cy); x.rotate(-.10); const cor = ok ? '#58c98a' : '#f4b942'; x.lineWidth = 12; x.strokeStyle = cor; x.beginPath(); for (let i = 0; i <= 48; i++) { const a = i / 48 * Math.PI * 2, k = r + (i % 2 ? 12 : -4); x.lineTo(Math.cos(a) * k, Math.sin(a) * k) } x.closePath(); x.fillStyle = ok ? '#123f2d' : '#45340f'; x.fill(); x.stroke()
  x.lineWidth = 5; x.beginPath(); x.arc(0, 0, r - 26, 0, 7); x.stroke(); escrever(x, 'AUDITORIA', 0, -r * .34, r * .20, cor, 700, 0, 1, 'center'); escrever(x, texto[0], 0, r * .13, r * .36, '#fff', 900, 0, 1, 'center'); escrever(x, texto[1], 0, r * .44, r * .17, cor, 700, 0, 1, 'center'); x.restore()
}
function pintar(x, s) {
  const d = s.d, c = d?.linha.cenas || [], n = Math.max(1, d?.linha.quadros || 1), q = (video.currentTime || 0) * FPS, i = Math.max(0, c.findIndex(z => q >= z.ini && q < z.fim)), px = f => TX + f / n * TW
  x.fillStyle = '#0f2328'; x.fillRect(0, 0, W, H); if (!d) return
  const e = s.estado?.episodios.find(z => z.id === s.ep), lw = VX - 96; let y = escrever(x, `${e?.numero ?? ''} ${d.linha.titulo}`.trim(), 48, 96, 66, '#fbf1dd', 900, lw, 2); escrever(x, d.video ? d.video.rotulo : 'Sem vídeo ainda', 48, y + 54, 36, '#f4b942', 650, lw, 1); y += 92
  const cabe = Math.floor((TY - 60 - y) / 76), ini = Math.max(0, Math.min(i - 3, c.length - cabe)); c.slice(ini, ini + cabe).forEach((z, k) => { const j = ini + k, Y = y + k * 76, on = j === i; caixa(x, 40, Y, lw, 64, 12, on ? '#e2633a' : '#1a383e'); escrever(x, String(j + 1), 64, Y + 45, 36, on ? '#fff3d6' : '#7fa09d', 800); escrever(x, z.rotulo || z.nome, 124, Y + 45, 36, on ? '#fff' : '#d8ccb0', on ? 750 : 500, lw - 230, 1); escrever(x, relogio(z.ini), lw + 14, Y + 44, 29, on ? '#fff3d6' : '#7fa09d', 600, 0, 1, 'right') })
  const R = VX + VW + 48, rw = W - R - 48, B = bloqueios(d), av = d.achados.length - B; selo(x, R + rw / 2, 260, 196, !B, B ? [String(B), B > 1 ? 'pontos a corrigir' : 'ponto a corrigir'] : ['0', 'bloqueios'])
  escrever(x, av ? `${av} ${av > 1 ? 'avisos pequenos' : 'aviso pequeno'}` : 'Nenhum aviso', R + rw / 2, 540, 36, '#d8ccb0', 600, 0, 1, 'center')
  const G = d.regras || [], cw = rw / 4; G.slice(0, 16).forEach((g, k) => { const X = R + (k % 4) * cw, Y = 580 + Math.floor(k / 4) * 98, cor = g.estado === 'bloqueia' ? '#7a2a2a' : g.estado === 'aviso' ? '#5a4614' : g.estado === 'olho' ? '#24434a' : '#1d5a41'; caixa(x, X + 4, Y, cw - 10, 86, 12, cor); escrever(x, g.id.slice(3, 5), X + cw / 2, Y + 40, 34, '#fff', 800, 0, 1, 'center'); escrever(x, g.estado === 'bloqueia' ? 'corrigir' : g.estado === 'aviso' ? 'aviso' : g.estado === 'olho' ? 'a olho' : 'ok', X + cw / 2, Y + 72, 24, '#ffffffb8', 600, 0, 1, 'center') })
  caixa(x, TX - 14, TY - 26, TW + 28, 210, 16, '#17343a'); c.forEach((z, j) => { const a = px(z.ini) + 1.5, w = Math.max(3, px(z.fim) - a - 1.5); caixa(x, a, TY - 8, w, 62, 7, j === i ? '#e2633a' : j % 2 ? '#2f5d64' : '#28525a'); if (w > 40) escrever(x, String(j + 1), a + 12, TY + 36, 34, '#fbf1dd', 700) })
  const E = d.medidas?.energia || [], mx = Math.max(6, ...E); x.beginPath(); x.moveTo(TX, TY + 128); E.forEach((v, k) => x.lineTo(px(k * d.medidas.passo), TY + 128 - Math.min(1, v / mx) * 60)); x.lineTo(TX + TW, TY + 128); x.fillStyle = '#4fb3a5'; x.fill(); d.linha.legendas.forEach(z => caixa(x, px(z.ini), TY + 138, Math.max(3, px(z.fim) - px(z.ini) - 2), 16, 5, '#f4b942'))
  const p = px(q % n); x.fillStyle = '#fff8e6'; x.fillRect(p - 2.5, TY - 20, 5, 176); caixa(x, p - 50, TY + 148, 100, 34, 8, '#fff8e6'); escrever(x, relogio(q), p, TY + 174, 27, '#17343a', 700, 0, 1, 'center')
}
export default function Telao() {
  const t = useMemo(() => tela(W, H), []), V = useMemo(() => { const v = new T.VideoTexture(video); v.colorSpace = T.SRGBColorSpace; return v }, []), rel = useRef({ t: 0, v: 0 }), pl = useRef(), temV = usar(s => !!s.d?.video), d = usar(s => s.d)
  useEffect(() => { rel.current.t = 0 }, [d])
  useFrame((_, dt) => {
    const r = rel.current; r.t -= dt; if (r.t <= 0) { r.t = video.paused ? 1 : .2; pintar(t.x, usar.getState()); t.t.needsUpdate = true }
    if (video.videoWidth && r.v !== video.videoWidth / video.videoHeight) { r.v = video.videoWidth / video.videoHeight; const a = 9 / 16; pl.current.scale.set(Math.min(1, r.v / a), Math.min(1, a / r.v), 1) }
  })
  const vy = (H / 2 - VY - VH / 2) * u
  return <group position={[TELAO.x, TELAO.y + TELAO.h / 2, TELAO.z]}>
    <mesh><planeGeometry args={[TELAO.w, TELAO.h]} /><meshBasicMaterial map={t.t} toneMapped={false} /></mesh>
    <mesh position={[0, vy, .006]}><planeGeometry args={[VW * u + .05, VH * u + .05]} /><meshBasicMaterial color="#061013" toneMapped={false} /></mesh>
    <mesh ref={pl} visible={temV} position={[0, vy, .012]} onClick={e => { if (usar.getState().camera.nome === 'telao') { e.stopPropagation(); video.paused ? video.play() : video.pause() } }}><planeGeometry args={[VW * u, VH * u]} /><meshBasicMaterial map={V} toneMapped={false} /></mesh>
    <pointLight position={[0, -.6, 2]} color="#bfe6ea" intensity={9} distance={8} decay={2} />
  </group>
}
