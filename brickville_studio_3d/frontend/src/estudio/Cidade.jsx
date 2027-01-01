import { useEffect, useMemo, useRef, useState } from 'react'
import { useFrame } from '@react-three/fiber'
import { MeshReflectorMaterial } from '@react-three/drei'
import * as T from 'three'
import { Obra, tela, escrever, caixa } from './bloco.js'
import { LOTES, lote, daFachada, LX, Z0, Z1, RX, RZ0, RZ1, SX, SZ0, SZ1, FX, FZ0, FZ1, CALC, RUA, FAIXAS, FAIXA, PISTA, transito } from './cidade.js'
import { MAT, U, peca, erguer, poca, contato, feixe, cone } from './materiais.js'
import { mundo } from './mundo.js'
import { usar } from '../loja.js'

const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647, M = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), um = new T.Vector3(1, 1, 1), cor = new T.Color()
export const abre = (l, nivel) => !l.nivel || nivel >= l.nivel
const fixos = LOTES.filter(l => l.fundo || !l.nivel)

// ---------------------------------------------------------------- chão: miolo, calçadas, ruas e faixas
const asfalto = new T.MeshStandardMaterial({ color: '#4a5459', roughness: .92 })
asfalto.onBeforeCompile = s => { s.uniforms.uC = U.chuva; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 pW;').replace('#include <begin_vertex>', '#include <begin_vertex>\n pW = (modelMatrix * vec4(position, 1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 pW; uniform float uC; float ha(vec2 p){ return fract(sin(dot(p, vec2(12.9, 78.2))) * 43758.5); } float na(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(ha(i), ha(i+vec2(1,0)), f.x), mix(ha(i+vec2(0,1)), ha(i+vec2(1,1)), f.x), f.y); }`).replace('#include <color_fragment>', '#include <color_fragment>\n float mo = na(pW.xz * .35) * .6 + na(pW.xz * 1.7) * .4; diffuseColor.rgb *= (.9 + .2 * mo) * mix(1., .58, uC);').replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = mix(roughnessFactor, mix(.10, .42, smoothstep(.35, .62, mo)), uC);') }
function chaos(o) {
  const y = CALC, H = .3, anel = (c, x0, x1, z0, z1, l) => { o.cx(c, 0, y - H, (z0 + z1) / 2 * 0 + z0 + l / 2, x1 - x0, H, l, { r: 0 }); o.cx(c, 0, y - H, z1 - l / 2, x1 - x0, H, l, { r: 0 }); for (const s of [-1, 1]) o.cx(c, s * (x1 - l / 2), y - H, (z0 + z1) / 2, l, H, z1 - z0 - 2 * l, { r: 0 }) }
  // miolo: gramado, caminho até o portão e dois bolsões de estacionamento
  o.cx('#6f9a55', 0, y - H, (Z0 + Z1) / 2, 2 * LX, H, Z1 - Z0, { r: 0 }); o.cx('#8f9a98', 0, y, -1.1, 32.4, .012, 26.4, { r: 0 })
  const lajota = (x0, x1, z0, z1, t, C, sem) => { const r = rnd(sem); for (let x = x0; x < x1 - .01; x += t) for (let z = z0; z < z1 - .01; z += t) { const w = Math.min(t, x1 - x), d = Math.min(t, z1 - z); o.cx(C[Math.floor(r() * C.length)], x + w / 2, y, z + d / 2, w - .035, .012, d - .035, { r: 0 }) } }
  lajota(-3.6, 3.6, 12.1, 24, 1.2, ['#d9c29a', '#cfb78e', '#e0cba6'], 3); for (const s of [-1, 1]) { o.cx('#5c676b', s * 10.5, y, 18.3, 13.4, .014, 7.4, { r: 0 }); for (let i = 0; i < 5; i++) o.cx('#e9e4d3', s * (5.1 + i * 2.95), y + .014, 17.4, .12, .004, 5.4, { r: 0 }) }
  // calçadas
  anel('#bdb5a4', -RX, RX, RZ0, RZ1, RX - LX); for (const [x0, x1, z0, z1] of [[-RX + .25, RX - .25, RZ0 + .25, Z0], [-RX + .25, RX - .25, Z1, RZ1 - .25], [-RX + .25, -LX, Z0, Z1], [LX, RX - .25, Z0, Z1]]) lajota(x0, x1, z0, z1, 1.35, ['#cfc7b5', '#c8c0ae', '#d5cdbc'], 5)
  for (const [x, z, w, d] of [[0, (SZ0 + FZ0) / 2, 210, 5], [-(SX + FX) / 2, (SZ0 + FZ1) / 2 + 3.5, 5, FZ1 - SZ0 + 7], [(SX + FX) / 2, (SZ0 + FZ1) / 2 + 3.5, 5, FZ1 - SZ0 + 7], [0, (SZ1 + FZ1) / 2, 2 * SX, 5]]) { const noN = z === (SZ0 + FZ0) / 2; if (!noN && Math.abs(x) > 1) { o.cx('#bdb5a4', x, y - H, z + 3.5, w, H, d - 7, { r: 0 }); lajota(x - w / 2 + (x < 0 ? 0 : .25), x + w / 2 - (x < 0 ? .25 : 0), RZ0, FZ1 + 7, 1.35, ['#cfc7b5', '#c8c0ae', '#d5cdbc'], 9) } else { o.cx('#bdb5a4', x, y - H, z, w, H, d, { r: 0 }); lajota(x - w / 2, x + w / 2, z - d / 2 + (noN ? 0 : .25), z + d / 2 - (noN ? .25 : 0), 1.35, ['#cfc7b5', '#c8c0ae', '#d5cdbc'], 11) } }
  // gramado e terra além das fachadas
  o.cx('#7d9a68', 0, y - .42, FZ0 - 60, 420, .3, 120, { r: 0 }); for (const s of [-1, 1]) o.cx('#7d9a68', s * (FX + 84), y - .42, 62, 168, .3, 2 * (62 - RZ0) + .02, { r: 0 }); o.cx('#6f9a55', 0, y - .31, FZ1 + 50, 2 * FX, .3, 100, { r: 0 })
  // bueiros e sarjeta
  for (const [x, z] of [[-22, SZ0 + .3], [9, SZ0 + .3], [26, RZ0 - .3], [-SX + .3, 9], [SX - .3, 2], [RX + .3, 12], [-12, RZ1 + .3]]) o.cx('#2b3236', x, RUA, z, .9, .012, .42, { r: 0 })
}
function pintura(o) {
  const y = RUA + .004, B = '#e9e4d3', A = '#e8b23a', hz = (RZ0 + SZ0) / 2, hs = (RZ1 + SZ1) / 2, hx = (RX + SX) / 2, livre = (x, z) => FAIXAS.every(f => Math.hypot(x - f[0], z - f[1]) > 3.6)
  for (const z of [hz, hs]) for (let x = z === hz ? -100 : -RX; x < (z === hz ? 100 : RX); x += 3.2) if (livre(x + .9, z) && (Math.abs(x + .9) < RX - 1 || Math.abs(x + .9) > SX + 1)) for (const d of [-.09, .09]) o.cx(A, x + .9, y, z + d, 1.9, .004, .07, { r: 0 })
  for (const s of [-1, 1]) for (let z = RZ0 + 1; z < RZ1 - 1; z += 3.2) if (livre(s * hx, z + .9)) for (const d of [-.09, .09]) o.cx(A, s * hx + d, y, z + .9, .07, .004, 1.9, { r: 0 })
  for (const [x, z, g] of FAIXAS) for (let i = 0; i < 9; i++) { const u = -3.1 + i * .775; g ? o.cx(B, x + u, y, z, .44, .004, 2.5, { r: 0 }) : o.cx(B, x, y, z + u, 2.5, .004, .44, { r: 0 }) }
  for (const [x, z, w, d] of [[FAIXA.x + 2.3, SZ0 + 1.8, .28, 3.1], [FAIXA.x - 2.3, RZ0 - 1.8, .28, 3.1]]) o.cx(B, x, y, z, w, .004, d, { r: 0 })
}

// ---------------------------------------------------------------- postes, árvores, bancos, sinal
const postes = (() => { const L = []; for (const x of [-46, -24.5, -5.5, 15, 29, 47]) L.push([x, SZ0 - .5, 0]); for (const z of [-15, 0, 14.5, 29]) { L.push([-SX - .5, z, Math.PI / 2]); L.push([SX + .5, z, -Math.PI / 2]) } for (const x of [-21, 7, 20]) L.push([x, RZ0 + .45, Math.PI]); for (const x of [-20, -7, 7, 20]) L.push([x, RZ1 - .45, 0]); for (const s of [-1, 1]) for (const z of [-9, 8]) L.push([s * (RX - .45), z, s > 0 ? Math.PI / 2 : -Math.PI / 2]); return L })()   // [x, z, para onde o braço aponta]
const arvores = (() => { const L = []; for (const x of [-51.5, -40, -29.5, -10.3, 9.8, 23.5, 42.5, 62, -66]) L.push([x, SZ0 - .75, .95]); for (const z of [-19, -5.6, 9.5, 26, 34]) L.push([-SX - .75, z, .9]); for (const z of [-18.6, -6.6, 7, 22, 34]) L.push([SX + .75, z, .9]); for (const [x, z, h] of [[-24.2, 17.5, 1.1], [-21, 20.8, .9], [-20.2, 13.2, .9], [21, 20.6, 1], [23.8, 15.6, 1.1], [20, 10.2, .85], [24.3, 6.4, .95], [-24.4, 7.2, 1], [-19.6, 6.2, .8], [-22, -18.3, 1], [-15.5, -18.5, .9], [7.5, -18.4, 1], [14, -18.5, .9], [-30, 48, 1.3], [-18, 46, 1.2], [-6, 50, 1.4], [8, 47, 1.2], [20, 49, 1.3], [32, 47, 1.2]]) L.push([x, z, h]); return L })()
function mobiliario(o) {
  for (const [x, z, g] of postes) o.em(x, CALC, z, g, p => { p.cil('#1f2a2e', 0, 0, 0, .17, .16, { n: 10, m: 'metal' }); p.cil('#1f2a2e', 0, .16, 0, .075, 4.7, { r2: .055, n: 8, m: 'metal' }); p.cx('#1f2a2e', 0, 4.78, .62, .07, .07, 1.35, { r: 0, m: 'metal' }); p.cx('#1f2a2e', 0, 4.68, 1.22, .34, .1, .5, { r: .03, m: 'metal' }); p.cx('#e2633a', 0, 2.9, .42, .03, .95, .5, { r: 0 }); p.cx('#1f2a2e', 0, 3.86, .36, .03, .03, .7, { r: 0, m: 'metal' }) })
  // canteiros, cercas vivas, bancos e estacionamento do pátio
  for (const s of [-1, 1]) { for (const [x, z, w, d] of [[s * 11.2, 12.75, 14.4, .8], [s * 26.4, 2, .8, 43], [s * 15.5, 23.1, 21, .8]]) { o.cx('#3f7a3e', x, CALC, z, w, .85, d, { r: .08 }); o.cx('#5fa556', x, .72, z, w - .1, .14, d - .1, { r: .05 }) } for (let i = 0; i < 14; i++) { const x = s * (25.45 - (i % 2) * .34), z = 3.2 + i * 1.3; o.cx('#3f7a3e', x, CALC, z, .3, .2, .3, { r: .04 }); o.cx('#5fa556', x, CALC + .12, z, .2, .16, .2, { r: .03 }); o.esf(['#e2633a', '#f4b942', '#f2a0b5'][i % 3], x, CALC + .33, z, .11, { n: 6 }) } }
  for (const [x, z, a] of [[-4.35, 21.6, Math.PI / 2], [4.35, 21.6, -Math.PI / 2], [-22, SZ0 - 3.2, 0], [20.2, SZ0 - 3.0, 0], [-FX + 1.4, 1, Math.PI / 2]]) o.em(x, CALC, z, a, p => { for (let i = 0; i < 3; i++) { p.cx('#9a5f38', 0, .44, -.16 + i * .17, 1.7, .05, .13); if (i < 2) p.cx('#9a5f38', 0, .62 + i * .2, -.27, 1.7, .14, .05) } for (const s of [-1, 1]) { p.cx('#1f2a2e', s * .7, 0, 0, .07, .46, .42, { m: 'metal' }); p.cx('#1f2a2e', s * .7, .4, -.26, .06, .55, .06, { m: 'metal' }) } })
  for (const [x, z] of [[-27.4, SZ0 - .6], [17, SZ0 - .6], [-SX - .6, 6.5], [SX + .6, -9.6], [5.3, 13.9]]) { o.cil('#2f6a70', x, CALC, z, .26, .85, { n: 12 }); o.cil('#1f2a2e', x, .78, z, .29, .1, { n: 12 }) }
  // portal da entrada
  for (const s of [-1, 1]) { o.cx('#c8583a', s * 3.95, CALC, 14.4, .6, 3.5, .6); o.cx('#e2a23c', s * 3.95, 3.45, 14.4, .74, .14, .74, { m: 'liso' }) } o.cx('#22343a', 0, 3.5, 14.4, 9.3, 1.3, .34); o.cx('#e2a23c', 0, 4.8, 14.4, 9.5, .12, .46, { m: 'liso' }); o.cx('#e2a23c', 0, 3.42, 14.4, 9.5, .1, .46, { m: 'liso' })
  // caixa-d'água
  o.em(23.6, CALC, -17.6, 0, p => { for (const a of [-1, 1]) for (const b of [-1, 1]) p.cx('#8f9aa0', a * .95, 0, b * .95, .16, 7, .16, { m: 'metal' }); for (const y of [2.2, 4.6]) for (const s of [-1, 1]) { p.cx('#8f9aa0', 0, y, s * .95, 1.9, .1, .1, { m: 'metal' }); p.cx('#8f9aa0', s * .95, y, 0, .1, .1, 1.9, { m: 'metal' }) } p.cil('#e2633a', 0, 6.9, 0, 1.65, 2.4, { n: 20 }); p.cil('#fbf1dd', 0, 7.7, 0, 1.67, .8, { n: 20 }); p.cil('#b34c31', 0, 9.3, 0, 1.8, 1.0, { r2: .1, n: 20 }) })
}
function Arvores() {
  const a = useRef(), b = useRef(), F = 5
  useEffect(() => {
    const r = rnd(31); arvores.forEach(([x, z, h], i) => { M.compose(v.set(x, CALC, z), q.identity(), new T.Vector3(h, h, h)); a.current.setMatrixAt(i, M); for (let k = 0; k < F; k++) { const t = 2.6 - k * .34; e.set(0, r() * .9, 0); M.compose(v.set(x + (r() - .5) * .8 * h, CALC + (3.0 + k * .52) * h, z + (r() - .5) * .8 * h), q.setFromEuler(e), new T.Vector3(t * h * .82, .95 * h, t * h * .82)); b.current.setMatrixAt(i * F + k, M); b.current.setColorAt(i * F + k, cor.set(['#4f8f4a', '#5fa556', '#437f41', '#6bb05c'][Math.floor(r() * 4)])) } })
    a.current.instanceMatrix.needsUpdate = b.current.instanceMatrix.needsUpdate = b.current.instanceColor.needsUpdate = true; a.current.computeBoundingSphere(); b.current.computeBoundingSphere()
  }, [])
  const tr = useMemo(() => new T.BoxGeometry(.3, 2.9, .3).translate(0, 1.45, 0), [])
  return <><instancedMesh ref={a} args={[tr, null, arvores.length]} castShadow receiveShadow><meshStandardMaterial color="#6b4a30" roughness={.9} /></instancedMesh><instancedMesh ref={b} args={[null, null, arvores.length * F]} castShadow receiveShadow><boxGeometry /><meshStandardMaterial roughness={.9} /></instancedMesh></>
}
// Lâmpadas, poças de luz no chão e sombra de contato: três malhas para a cidade inteira.
function Luminarias() {
  const l = useRef(), p = useRef(), s = useRef(), vivos = useMemo(() => [...fixos.map(f => [f, 15]), ...[]], [])
  useEffect(() => {
    postes.forEach(([x, z, g], i) => { const px = x + Math.sin(g) * 1.24, pz = z + Math.cos(g) * 1.24; e.set(0, g, 0); M.compose(v.set(px, CALC + 4.655, pz), q.setFromEuler(e), um); l.current.setMatrixAt(i, M); M.compose(v.set(px, CALC + .03, pz), q.setFromEuler(e.set(-Math.PI / 2, 0, 0)), new T.Vector3(8.4, 8.4, 1)); p.current.setMatrixAt(i, M) })
    let i = 0; const poe = (x, z, w, d, g = 0) => { M.compose(v.set(x, CALC + .022, z), q.setFromEuler(e.set(-Math.PI / 2, 0, g)), new T.Vector3(w * 1.5, d * 1.5, 1)); s.current.setMatrixAt(i++, M) }
    for (const [x, z, h] of arvores) poe(x, z, 1.5 * h, 1.5 * h); for (const [x, z] of postes) poe(x, z, .75, .75); for (const f of fixos) { const [x, z] = daFachada(f, 0, -5); Math.abs(f.giro) > .1 ? poe(x, z, 12, f.w + .6) : poe(x, z, f.w + .6, 12) } s.current.count = i
    for (const m of [l, p, s]) { m.current.instanceMatrix.needsUpdate = true; m.current.computeBoundingSphere() }
  }, [])
  return <><instancedMesh ref={l} args={[null, LAMPADA, postes.length]}><boxGeometry args={[.24, .03, .36]} /></instancedMesh><instancedMesh ref={p} args={[null, poca, postes.length]} renderOrder={3}><planeGeometry /></instancedMesh><instancedMesh ref={s} args={[null, contato, arvores.length + postes.length + fixos.length]} renderOrder={1}><planeGeometry /></instancedMesh></>
}
const LAMPADA = new T.MeshStandardMaterial({ color: '#fff0d0', emissive: '#ffcf8a' })

// Sinal da faixa do cinema: as lâmpadas acompanham o trânsito de verdade.
function Sinaleira() {
  const L = useRef([]), g = useMemo(() => { const o = new Obra(); for (const [x, z, s] of [[FAIXA.x + 1.9, SZ0 - .45, 1], [FAIXA.x - 1.9, RZ0 + .45, -1]]) o.em(x, CALC, z, s > 0 ? Math.PI / 2 : -Math.PI / 2, p => { p.cil('#1f2a2e', 0, 0, 0, .07, 3.3, { n: 8, m: 'metal' }); p.cx('#22282b', 0, 2.5, .1, .34, 1.0, .26, { r: .04 }); p.cx('#e8b23a', 0, 1.05, .09, .16, .22, .08) }); return o.grupo() }, [])
  useFrame(() => { LAMPADA.emissiveIntensity = .15 + 3 * (mundo.noite || 0); const T_ = transito(mundo.t), on = T_.pare ? 0 : T_.u > -1.8 ? 1 : 2; L.current.forEach((m, i) => { if (m) m.emissiveIntensity = i % 3 === on ? 2.4 : .04 }) })
  return <><primitive object={g} />{[[FAIXA.x + 1.9, SZ0 - .45, 1], [FAIXA.x - 1.9, RZ0 + .45, -1]].map(([x, z, s], a) => ['#ff4b36', '#ffc23a', '#5fe08a'].map((c, i) => <mesh key={a + '' + i} position={[x + s * .235, CALC + 3.28 - i * .29, z]} rotation-y={s * Math.PI / 2}><circleGeometry args={[.1, 14]} /><meshStandardMaterial ref={m => { L.current[a * 3 + i] = m }} color="#241f1c" emissive={c} /></mesh>))}</>
}

// ---------------------------------------------------------------- prédios
// Térreo por dentro: sem isso, a vitrine mostrava o vazio do outro lado do prédio.
const TERREO = { hospital: [17.4, 3.3, '#dff1ee', '#4fb3a5', '#eef3f0'], apartamento: [12, 3.4, '#c98a5a', '#7a4a2b', '#d9c199'], tony: [14, 3.4, '#f0d9a8', '#a02a33', '#d9a066'], academia: [10, 3.3, '#3d4a50', '#f4b942', '#59656b'], escola: [19.4, 3.3, '#f0e4c6', '#2f6fb0', '#d0b98e'], banco: [14, 3.5, '#e6dcc4', '#8a6a3a', '#cfc4aa'], shopping: [40, 3.8, '#f2e6cf', '#4fb3a5', '#e9dcc2'] }
function terreo(k) {
  const q = TERREO[k]; if (!q && k !== 'estadio') return null; const o = new Obra()
  if (k === 'estadio') { for (let i = 0; i < 5; i++) { o.cil('#d8a84a', -16.9 + i * 1.6, .1, 1.2, .17, .05, { n: 14, m: 'metal' }); if (i) o.cx('#a02a33', -17.7 + i * 1.6, .98, 1.2, 1.56, .06, .04, { r: 0 }) } return o.grupo() }
  const [w, h, par, det, chao] = q, F = 3.7; o.cx(chao, 0, .14, -F / 2 - .45, w, .03, F, { r: 0 }); o.cx(par, 0, .15, -F - .5, w, h - .15, .1, { r: 0 }); o.cx(det, 0, .15, -F - .43, w, .8, .06, { r: 0 }); for (const s of [-1, 1]) o.cx(par, s * w / 2, .15, -F / 2 - .45, .1, h - .15, F, { r: 0 }); o.cx('#f4efe2', 0, h, -F / 2 - .45, w, .06, F, { r: 0 })
  const n = Math.round(w / 3); for (let i = 0; i < n; i++) { const x = -w / 2 + w * (i + .5) / n; o.cx('#fff0cc', x, h - .05, -1.9, 1.1, .05, .3, { r: 0, m: 'luz' }); if (i % 2) { o.cil('#a5683f', x, .17, -F + .1, .2, .4, { r2: .26, n: 10 }); o.esf('#3f8f3a', x, .95, -F + .1, .42, { n: 7 }) } else { o.cx(det, x, 1.45, -F - .42, 1.1, .8, .05, { r: 0 }); o.cx('#fbf1dd', x, 1.53, -F - .39, .94, .64, .05, { r: 0 }) } }
  o.cx(det, w * .2, .17, -F + .6, 2.6, .95, .7); o.cx('#fbf1dd', w * .2, 1.12, -F + .6, 2.8, .06, .85); return o.grupo()
}
function Predio({ l, sombra, sobe }) {
  const [j, setJ] = useState(null), g = useRef(), t0 = useRef(null); useEffect(() => { let on = true; peca(l.k).then(x => on && setJ(x)); return () => { on = false } }, [l.k])
  const o = useMemo(() => { if (!j) return null; const G = erguer(j, sombra), d = terreo(l.k); if (d) G.add(d); return G }, [j, sombra])
  useFrame(() => { if (!g.current) return; t0.current ??= mundo.t; const k = sobe ? Math.min(1, (mundo.t - t0.current) / 1.5) : 1, s = k >= 1 ? 1 : 1 - Math.pow(1 - k, 3) + Math.sin(k * Math.PI) * .05; g.current.scale.set(1, Math.max(.001, s), 1) })
  return o && <group ref={g} position={[l.x, RUA, l.z]} rotation-y={l.giro}><primitive object={o} /></group>
}
// Lote que ainda não abriu: tapume pintado, com placa; no nível 2, fundação e guindaste.
function Tapume({ l, obra }) {
  const g = useMemo(() => {
    const o = new Obra(), w = l.w, d = l.d, n = Math.round(w / 1.5), r = rnd(Math.round(l.w * 10)); o.cx('#a88d66', 0, .02, -d / 2, w, .1, d, { r: 0 })
    for (let i = 0; i < n; i++) { const p = w / n; o.cx(['#2f6a70', '#2b6167'][i % 2], -w / 2 + p * (i + .5), .12, -.15, p - .03, 2.0, .07); if (i % 2) o.cx('#f4b942', -w / 2 + p * (i + .5), 1.72, -.11, p - .03, .18, .03, { r: 0 }) } for (const s of [-1, 1]) { const m = Math.round(d / 1.5); for (let i = 0; i < m; i++) o.cx(['#2f6a70', '#2b6167'][i % 2], s * (w / 2 - .04), .12, -.15 - d / m * (i + .5), .07, 2.0, d / m - .03) }
    for (let i = 0; i < 4; i++) { const x = (r() - .5) * (w - 5), z = -3 - r() * (d - 6); for (let k = 0; k < 7; k++) o.cx(k % 2 ? '#8f7552' : '#9b8160', x + (r() - .5) * 1.1, .1, z + (r() - .5) * 1.1, .9 - k * .07, .25 + k * .09, .8 - k * .06, { ry: r() * 3 }) }
    if (obra) {
      for (let x = -w / 2 + 2.2; x < w / 2 - 1; x += 4.2) for (const z of [-3.5, -d + 3]) { o.cx('#b9b3a6', x, .1, z, .5, 3.4, .5); for (const a of [-.16, .16]) for (const b of [-.16, .16]) o.cx('#8f5a3c', x + a, 3.5, z + b, .05, .9, .05, { r: 0 }) } for (const z of [-3.5, -d + 3]) o.cx('#aaa497', 0, 3.3, z, w - 3.6, .3, .6); o.cx('#b9b3a6', 0, .1, -d / 2, w - 3.6, .28, d - 5)
      o.em(w / 2 - 3.2, .1, -d + 2.2, 0, p => { p.cx('#8f8a80', 0, 0, 0, 2.2, .5, 2.2); for (let k = 0; k < 11; k++) { for (const a of [-1, 1]) for (const b of [-1, 1]) p.cx('#f4b942', a * .42, .5 + k * 1.5, b * .42, .1, 1.5, .1, { r: 0 }); for (const a of [-1, 1]) { p.cx('#e0a52f', 0, 1.1 + k * 1.5, a * .42, 1.3, .07, .06, { r: 0, rz: (k % 2 ? 1 : -1) * .95 }); p.cx('#e0a52f', a * .42, 1.1 + k * 1.5, 0, .06, .07, 1.3, { r: 0, rx: (k % 2 ? 1 : -1) * .95 }) } } })
    }
    return o.grupo()
  }, [l, obra])
  const t = useMemo(() => { const t = tela(1024, 300), x = t.x; caixa(x, 0, 0, 1024, 300, 0, '#fbf1dd'); caixa(x, 0, 0, 1024, 74, 0, '#c8322a'); escrever(x, obra ? 'EM OBRAS' : 'PRÓXIMO CENÁRIO', 512, 54, 46, '#fff', 800, 0, 1, 'center'); escrever(x, l.nome.toUpperCase(), 512, 200, 118, '#22343a', 900, 0, 1, 'center'); escrever(x, 'Abre no nível 3', 512, 268, 46, '#7a5412', 650, 0, 1, 'center'); t.t.needsUpdate = true; return t.t }, [obra]), L = useRef()
  useFrame(() => { if (L.current) L.current.rotation.y = Math.sin(mundo.t * .13 + l.x) * .9 + .4 })
  const Y = .1 + .5 + 16.5
  return <group position={[l.x, RUA, l.z]} rotation-y={l.giro}><primitive object={g} /><mesh position={[0, 2.95, -.1]}><boxGeometry args={[5.3, 1.66, .1]} /><meshStandardMaterial color="#22343a" /></mesh><mesh position={[0, 2.95, -.045]}><planeGeometry args={[5.1, 1.49]} /><meshStandardMaterial map={t} roughness={.8} /></mesh>
    {obra && <group position={[l.w / 2 - 3.2, Y, -l.d + 2.2]}><group ref={L}><Lanca /></group></group>}</group>
}
function Lanca() { const g = useMemo(() => { const o = new Obra(); o.cx('#e2633a', .2, 0, .75, .9, 1.1, .9); o.cx('#bfe6ea', .2, .45, 1.21, .7, .5, .03, { r: 0 }); o.cx('#f4b942', 0, 1.1, 0, .9, .3, .9); for (let i = 0; i < 9; i++) { o.cx('#f4b942', 0, 1.35, 1 + i * 1.3, .1, .1, 1.3, { r: 0 }); o.cx('#f4b942', 0, 1.9, 1 + i * 1.3, .08, .08, 1.3, { r: 0 }); o.cx('#e0a52f', 0, 1.62, 1 + i * 1.3, .06, .07, 1.35, { r: 0, rx: i % 2 ? .42 : -.42 }) } for (let i = 0; i < 3; i++) o.cx('#f4b942', 0, 1.4, -1 - i * 1.1, .5, .12, 1.1, { r: 0 }); o.cx('#8f8a80', 0, .7, -3.3, 1.0, 1.0, 1.0); o.cx('#22282b', 0, -5.2, 9, .035, 6.6, .035, { r: 0 }); o.cx('#c0c8cb', 0, -5.6, 9, .3, .45, .2, { m: 'metal' }); return o.grupo() }, []); return <primitive object={g} /> }

// Parque do nível 3: lago, coreto, balanço, bancos e árvores.
function Parque({ l }) {
  const g = useMemo(() => {
    const o = new Obra(), w = l.w, d = l.d; o.cx('#6fa85a', 0, .02, -d / 2, w, .16, d, { r: 0 }); o.cx('#d9c29a', 0, .18, -d / 2, 1.8, .012, d, { r: 0 }); o.cx('#d9c29a', 0, .18, -9, w - 2, .012, 1.5, { r: 0 }); o.cil('#c9bba0', -6.4, .16, -14.2, 3.5, .2, { n: 26 }); o.cil('#4f9fb5', -6.4, .3, -14.2, 3.2, .08, { n: 26, m: 'liso' })
    for (const s of [-1, 1]) { o.cx('#2f9aa0', s * (w / 4 + .9), .18, -.2, w / 2 - 1.9, .9, .1); o.cx('#e0489a', s * 1.5, .18, -.2, .4, 2.6, .4) } o.cx('#f4b942', 0, 2.75, -.2, 4.2, .7, .3)
    o.em(6.2, .18, -4.8, 0, p => { for (const s of [-1, 1]) { p.cx('#e0489a', s * 1.7, 0, -.5, .12, 2.5, .12, { rx: -.2 }); p.cx('#e0489a', s * 1.7, 0, .5, .12, 2.5, .12, { rx: .2 }) } p.cx('#e0489a', 0, 2.4, 0, 3.6, .13, .13); for (const s of [-.8, .8]) { for (const a of [-.22, .22]) p.cx('#8f9aa0', s + a, .5, 0, .03, 1.95, .03, { r: 0 }); p.cx('#f4b942', s, .46, 0, .55, .06, .26) } })
    o.em(7, .18, -14, 0, p => { p.cil('#e9dfc8', 0, 0, 0, 2.6, .35, { n: 8 }); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 + .39; p.cil('#fbf1dd', Math.sin(a) * 2.2, .35, Math.cos(a) * 2.2, .09, 2.4, { n: 8 }) } p.cil('#2f9aa0', 0, 2.75, 0, 2.9, 1.3, { r2: .15, n: 8 }) })
    for (const [x, z, h] of [[-9, -4, 1], [-3.4, -5.5, .85], [3, -12.4, .9], [-9.6, -10, 1], [9.7, -9.6, .9], [1.9, -18, 1.1], [-2.4, -18.4, 1]]) { o.cx('#6b4a30', x, .16, z, .3, 2.5 * h, .3); for (let k = 0; k < 4; k++) o.cx(['#4f8f4a', '#5fa556', '#6bb05c'][(k + Math.round(Math.abs(x) * 3)) % 3], x + (k % 2 - .5) * .5, .16 + (2.1 + k * .5) * h, z + ((k >> 1) - .5) * .5, (2.1 - k * .35) * h, .85 * h, (2.1 - k * .35) * h, { r: .08 }) }
    return o.grupo()
  }, [])
  const t = useMemo(() => { const t = tela(1024, 170); caixa(t.x, 0, 0, 1024, 170, 0, '#f4b942'); escrever(t.x, 'PARQUE BRICKVILLE', 512, 118, 84, '#17343a', 900, 0, 1, 'center'); t.t.needsUpdate = true; return t.t }, [])
  return <group position={[l.x, RUA, l.z]} rotation-y={l.giro}><primitive object={g} /><mesh position={[0, 3.1, -.04]}><planeGeometry args={[4.0, .62]} /><meshStandardMaterial map={t} emissiveMap={t} emissive="#fff" emissiveIntensity={.35} /></mesh></group>
}
// Skyline ao longe: blocos com janelas que acendem à noite.
function Horizonte() {
  const r = useRef(), n = 64, t = useMemo(() => { const a = tela(128, 256), b = tela(128, 256), R = rnd(77); caixa(a.x, 0, 0, 128, 256, 0, '#fff'); caixa(b.x, 0, 0, 128, 256, 0, '#000'); for (let y = 0; y < 8; y++) for (let x = 0; x < 4; x++) { caixa(a.x, 9 + x * 30, 10 + y * 31, 19, 20, 2, '#566a74'); if (R() > .42) caixa(b.x, 9 + x * 30, 10 + y * 31, 19, 20, 2, ['#ffcf8a', '#ffb765', '#bfe0ff'][Math.floor(R() * 3)]) } a.t.needsUpdate = b.t.needsUpdate = true; return [a.t, b.t] }, []), m = useRef()
  useEffect(() => { const R = rnd(12); for (let i = 0; i < n; i++) { const fundo = i < 34, lado = i % 2 ? 1 : -1, x = fundo ? -150 + i * 9 + R() * 4 : lado * (78 + R() * 60), z = fundo ? -122 - R() * 45 : -75 + R() * 130, h = 13 + R() * 20; M.compose(v.set(x, h / 2 - .4, z), q.setFromEuler(e.set(0, fundo ? 0 : Math.PI / 2, 0)), new T.Vector3(9 + R() * 7, h, 9 + R() * 5)); r.current.setMatrixAt(i, M); r.current.setColorAt(i, cor.set(['#c98a6a', '#d8b98c', '#a9b7b2', '#b5695a', '#cbb9a0', '#8fa5ad'][Math.floor(R() * 6)])) } r.current.instanceMatrix.needsUpdate = r.current.instanceColor.needsUpdate = true; r.current.computeBoundingSphere() }, [])
  useFrame(() => { m.current.emissiveIntensity = .9 * (mundo.noite || 0) })
  return <instancedMesh ref={r} args={[null, null, n]}><boxGeometry /><meshStandardMaterial ref={m} map={t[0]} emissiveMap={t[1]} emissive="#fff" emissiveIntensity={0} roughness={.9} /></instancedMesh>
}

// ---------------------------------------------------------------- fachada do episódio: holofotes, luz na rua, cavalete e furgão da equipe
function Locacao({ ep }) {
  const l = LOTES.find(x => x.ep === ep), a = useRef([]), p = useRef([]), c = useMemo(() => cone(.35, 4.2, 44), []), m = useMemo(() => [feixe('#ffe2a8', .4), feixe('#bfe6ff', .36)], [])
  const placa = useMemo(() => { const t = tela(512, 400), x = t.x; caixa(x, 0, 0, 512, 400, 0, '#f4b942'); escrever(x, 'EM CENA', 256, 108, 92, '#17343a', 900, 0, 1, 'center'); escrever(x, 'BRICKVILLE', 256, 232, 76, '#c8322a', 900, 0, 1, 'center'); escrever(x, 'STUDIOS', 256, 318, 76, '#c8322a', 900, 0, 1, 'center'); t.t.needsUpdate = true; return t.t }, [])
  useFrame(() => { const n = mundo.noite || 0; a.current.forEach((g, i) => { if (!g) return; g.rotation.z = (i ? -1 : 1) * (.30 + Math.sin(mundo.t * .5 + i * 1.7) * .16); g.rotation.x = Math.PI - .12 + Math.sin(mundo.t * .33 + i) * .1; m[i].uniforms.f.value = .10 + .42 * n + .2 * (mundo.chuva || 0) }); p.current.forEach((q, i) => { if (q) q.intensity = (22 + 150 * n) * (.92 + .08 * Math.sin(mundo.t * 3 + i)) }) })
  if (!l) return null; const meio = l.w / 2
  return <group position={[l.x, 0, l.z]} rotation-y={l.giro}>
    {[-1, 1].map((s, i) => <group key={i} position={[s * (meio * .5), { cinema: 13, estadio: 9.4, hospital: 16.4 }[l.k] || 14, l.k === 'estadio' ? -2 : -3]} ref={g => { a.current[i] = g }}><mesh geometry={c} material={m[i]} renderOrder={6} /></group>)}
    {[-1, 1].map((s, i) => <pointLight key={i} ref={x => { p.current[i] = x }} position={[s * meio * .42, 4.6, 4.6]} distance={17} decay={1.7} color="#ffd79a" />)}
    <group position={[{ estadio: -8.9, cinema: -5.2 }[l.k] || -2.3, CALC, 1.9]} rotation-y={.25}>{[-1, 1].map(s => <mesh key={s} position={[0, .56, s * .2]} rotation-x={-s * .22} castShadow><boxGeometry args={[.86, 1.12, .04]} /><meshStandardMaterial color="#e2a23c" /></mesh>)}<mesh position={[0, .62, .24]} rotation-x={-.22}><planeGeometry args={[.78, .61]} /><meshStandardMaterial map={placa} emissiveMap={placa} emissive="#fff" emissiveIntensity={.35} /></mesh></group>
  </group>
}

// ---------------------------------------------------------------- carros
const CARROS = [['fora', 0, 'taxi'], ['fora', 1, 'suv'], ['fora', 2, 'onibus'], ['fora', 3, 'hatch'], ['dentro', 0, 'pickup'], ['dentro', 1, 'van'], ['dentro', 2, 'hatch'], ['dentro', 3, 'taxi']], S0 = { fora: 46.5 - 8.2, dentro: 184.5 - 8.2 }
function Carro({ faixa, i, k, poste }) {
  const [j, setJ] = useState(null), g = useRef(), rodas = useRef([]), farol = useRef(), P = PISTA[faixa]; useEffect(() => { let on = true; Promise.all([peca(k), peca(k + '_roda')]).then(x => on && setJ(x)); return () => { on = false } }, [k])
  const o = useMemo(() => j && { c: erguer(j[0]), r: j[0].rodas.map(() => erguer(j[1])) }, [j])
  useFrame(() => { if (!g.current) return; const T_ = transito(mundo.t), s = S0[faixa] + (i + T_.avanco) * P.L / 4, [x, z, y] = P.em(s); g.current.position.set(x, RUA, z); g.current.rotation.y = y; for (const r of rodas.current) if (r) r.rotation.x = s / j[0].raio % (2 * Math.PI); if (farol.current) { farol.current.visible = mundo.noite > .15; } })
  const f = j?.[0].caixa[1][2] || 2
  return o && <group ref={g}><primitive object={o.c} />{o.r.map((r, n) => <group key={n} position={j[0].rodas[n]} ref={x => { rodas.current[n] = x }}><primitive object={r} /></group>)}<mesh position={[0, .03, 0]} rotation-x={-Math.PI / 2} material={contato} scale={[3.6, f * 2.9, 1]} renderOrder={1}><planeGeometry /></mesh>
    <group ref={farol}>{[-1, 1].map(s => <mesh key={s} position={[s * .75, .05, f + 3]} rotation-x={-Math.PI / 2} material={poca} scale={[2.6, 7, 1]} renderOrder={3}><planeGeometry /></mesh>)}{[-1, 1].map(s => <mesh key={'f' + s} position={[s * .78, .82, f + .02]}><planeGeometry args={[.26, .16]} /><meshBasicMaterial color="#fff4d6" toneMapped={false} /></mesh>)}{[-1, 1].map(s => <mesh key={'t' + s} position={[s * .78, .85, j[0].caixa[0][2] - .02]} rotation-y={Math.PI}><planeGeometry args={[.24, .14]} /><meshBasicMaterial color="#ff3b2a" toneMapped={false} /></mesh>)}</group></group>
}
// Furgão da equipe, estacionado no pátio, e carros parados.
function Parado({ k, x, z, giro, marca }) {
  const [j, setJ] = useState(null); useEffect(() => { let on = true; Promise.all([peca(k), peca(k + '_roda')]).then(a => on && setJ(a)); return () => { on = false } }, [k]); const o = useMemo(() => j && { c: erguer(j[0]), r: j[0].rodas.map(() => erguer(j[1])) }, [j])
  const t = useMemo(() => { if (!marca) return; const t = tela(1024, 300); caixa(t.x, 0, 0, 1024, 300, 40, '#c8322a'); escrever(t.x, 'BRICKVILLE', 512, 150, 130, '#fff', 900, 0, 1, 'center'); escrever(t.x, 'STUDIOS', 512, 262, 100, '#f4b942', 900, 0, 1, 'center'); t.t.needsUpdate = true; return t.t }, [])
  return o && <group position={[x, CALC + .01, z]} rotation-y={giro}><primitive object={o.c} />{o.r.map((r, n) => <group key={n} position={j[0].rodas[n]}><primitive object={r} /></group>)}<mesh position={[0, .03, 0]} rotation-x={-Math.PI / 2} material={contato} scale={[3.6, 7.2, 1]} renderOrder={1}><planeGeometry /></mesh>
    {marca && [-1, 1].map(s => <mesh key={s} position={[s * marca, 1.55, -.95]} rotation-y={s * Math.PI / 2}><planeGeometry args={[2.1, .62]} /><meshStandardMaterial map={t} roughness={.5} transparent /></mesh>)}</group>
}

// Espelho de água no asfalto molhado, só com chuva e fora do modo leve.
function Molhado() {
  const [on, setOn] = useState(false), g = useMemo(() => { const s = new T.Shape(); s.moveTo(-95, -SZ0); s.lineTo(95, -SZ0); s.lineTo(95, -RZ0); s.lineTo(SX, -RZ0); s.lineTo(SX, -SZ1); s.lineTo(-SX, -SZ1); s.lineTo(-SX, -RZ0); s.lineTo(-95, -RZ0); const h = new T.Path(); h.moveTo(-RX, -RZ0); h.lineTo(-RX, -RZ1); h.lineTo(RX, -RZ1); h.lineTo(RX, -RZ0); s.holes.push(h); return new T.ShapeGeometry(s) }, [])
  useFrame(() => { const v = mundo.chuva > .25; if (v !== on) setOn(v) })
  return on && <mesh geometry={g} rotation-x={-Math.PI / 2} position-y={RUA + .012} renderOrder={1}><MeshReflectorMaterial resolution={512} mixBlur={1.2} mixStrength={2.2} blur={[180, 60]} mirror={.55} depthScale={0} color="#39444a" roughness={.55} metalness={.1} transparent opacity={.72} /></mesh>
}
function Portal() {
  const t = useMemo(() => { const t = tela(1600, 230); caixa(t.x, 0, 0, 1600, 230, 0, '#22343a'); escrever(t.x, 'BRICKVILLE STUDIOS', 800, 160, 138, '#f4b942', 900, 0, 1, 'center'); t.t.needsUpdate = true; return t.t }, []), b = useMemo(() => { const t = tela(1024, 256); caixa(t.x, 0, 0, 1024, 256, 0, '#fbf1dd'); escrever(t.x, 'BRICKVILLE', 512, 178, 150, '#c8322a', 900, 0, 1, 'center'); t.t.needsUpdate = true; return t.t }, [])
  return <><mesh position={[0, 4.15, 14.58]}><planeGeometry args={[7.9, 1.13]} /><meshStandardMaterial map={t} emissiveMap={t} emissive="#fff" emissiveIntensity={.6} /></mesh><mesh position={[23.6, CALC + 8.1, -15.94]}><planeGeometry args={[2.4, .62]} /><meshStandardMaterial map={b} emissiveMap={b} emissive="#fff" emissiveIntensity={.3} transparent /></mesh></>
}

export default function Cidade({ n }) {
  const nivel = usar(s => s.nivelVisto), ep = usar(s => s.ep), leve = usar(s => s.nivel === 'leve')
  const chao = useMemo(() => { const o = new Obra(); chaos(o); return o.grupo() }, []), tinta = useMemo(() => { const o = new Obra(); pintura(o); const g = o.grupo(); g.children.forEach(m => { m.castShadow = false }); return g }, []), rua = useMemo(() => { const o = new Obra(); mobiliario(o); return o.grupo() }, [])
  useEffect(() => { chao.children.forEach(m => { m.castShadow = false }) }, [chao])
  return <>
    <mesh position={[0, RUA - .1, (RZ0 + SZ1) / 2]} receiveShadow material={asfalto}><boxGeometry args={[2 * SX, .2, SZ1 - RZ0]} /></mesh><mesh position={[0, RUA - .1, (SZ0 + RZ0) / 2]} receiveShadow material={asfalto}><boxGeometry args={[210, .2, RZ0 - SZ0]} /></mesh>
    <primitive object={chao} /><primitive object={tinta} /><primitive object={rua} /><Arvores /><Luminarias /><Sinaleira /><Portal /><Horizonte />{!leve && <Molhado />}
    {LOTES.map(l => l.k === 'parque' ? (abre(l, nivel) ? <Parque key="parque" l={l} /> : <Tapume key={'t' + l.k} l={l} obra={nivel > 1} />) : abre(l, nivel) ? (leve && l.fundo ? null : <Predio key={l.k} l={l} sombra={!l.fundo} sobe={!!l.nivel} />) : <Tapume key={'t' + l.k + nivel} l={l} obra={nivel > 1} />)}
    <Locacao key={ep} ep={ep} />
    {(leve ? CARROS.filter((_, i) => i % 2 === 0) : CARROS).map(([f, i, k]) => <Carro key={f + i} faixa={f} i={i} k={k} />)}
    <Parado k="van" x={-9.55} z={17.5} giro={0} marca={1.37} /><Parado k="pickup" x={12.5} z={17.5} giro={Math.PI} /><Parado k="hatch" x={6.6} z={17.4} giro={0} />
  </>
}
