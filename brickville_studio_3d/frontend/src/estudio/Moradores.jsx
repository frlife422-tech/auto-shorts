import { useEffect, useMemo, useRef, useState } from 'react'
import { useFrame } from '@react-three/fiber'
import * as T from 'three'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import { pegar, rostoEm, LISO } from './Boneco.jsx'
import { PASSEIO, FAIXA, CALC, RUA, SZ0, RZ0, FZ0, FX, transito, TEMPO } from './cidade.js'
import { contato } from './materiais.js'
import { Obra } from './bloco.js'
import { mundo } from './mundo.js'
import { usar } from '../loja.js'

const clamp = T.MathUtils.clamp, s_ = Math.sin
// Corpo inteiro numa malha só, com esqueleto: cada morador custa dois desenhos, não vinte.
export function encarnar(j) {
  if (!j.uma) {
    const N = j.bones.map(b => b.name), P = Object.fromEntries(j.bones.map(b => [b.name, b.pivot])), L = j.geo.map(p => { const g = p.g.clone(), n = g.attributes.position.count, i = N.indexOf(p.bone), a = new Uint8Array(n * 4), w = new Float32Array(n * 4); for (let k = 0; k < n; k++) { a[k * 4] = i; w[k * 4] = 1 } g.translate(...P[p.bone]); g.setAttribute('skinIndex', new T.Uint8BufferAttribute(a, 4)); g.setAttribute('skinWeight', new T.BufferAttribute(w, 4)); return g })
    j.uma = mergeGeometries(L.map(g => { const q = g.toNonIndexed ? g : g; return q }))
  }
  const O = {}, B = j.bones.map(b => { const o = O[b.name] = new T.Bone(), p = b.parent ? j.bones.find(x => x.name === b.parent).pivot : [0, 0, 0]; o.position.set(b.pivot[0] - p[0], b.pivot[1] - p[1], b.pivot[2] - p[2]); o.userData.p0 = o.position.clone(); o.rotation.order = 'YXZ'; if (b.parent) O[b.parent].add(o); return o })
  const raiz = new T.Group(), m = new T.SkinnedMesh(j.uma, LISO); raiz.add(O.pelvis, m); raiz.updateMatrixWorld(true); m.bind(new T.Skeleton(B)); m.castShadow = m.receiveShadow = true; m.frustumCulled = false
  const tex = j.tex.clone(); tex.needsUpdate = true; const rosto = new T.Mesh(j.rosto, new T.MeshStandardMaterial({ map: tex, transparent: true, roughness: .7, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false })); O.Head.add(rosto); return { raiz, O, tex, j }
}
// Passo: o pé de apoio anda para trás na mesma velocidade em que o corpo vai para a frente, então não desliza.
function pernas(O, fase, w, baixo = 0) {
  const p0 = O.pelvis.userData.p0, l1 = -O.calf_l.userData.p0.y, l2 = -O.foot_l.userData.p0.y, H = l1 + l2, L = O.thigh_l.userData.p0.y + p0.y, pas = L * .92; let b = baixo * H; const pes = {}
  for (const [sd, f] of [['l', 0], ['r', .5]]) { const u = ((fase + f) % 1 + 1) % 1; pes[sd] = [(u < .5 ? pas * (.5 - 2 * u) : pas * (-.5 + 2 * (u - .5))) * w, (u < .5 ? 0 : s_((u - .5) * 2 * Math.PI) * L * .16) * w] }
  for (const q of [pes.l, pes.r]) b = Math.max(b, H - Math.sqrt(Math.max(.01, (H * .998) ** 2 - q[0] ** 2)) - q[1]); O.pelvis.position.set(p0.x, p0.y - b, p0.z)
  for (const sd of ['l', 'r']) { const [z, y] = pes[sd], h = H - b - y, d = clamp(Math.hypot(z, h), .05, H * .999), a = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)), c = Math.PI - Math.acos(clamp((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2), -1, 1)), q = Math.atan2(z, h) + a; O['thigh_' + sd].rotation.set(-q, 0, 0); O['calf_' + sd].rotation.set(c, 0, 0); O['foot_' + sd].rotation.set(q - c, 0, 0) }
}
export const passada = O => (O.thigh_l.userData.p0.y + O.pelvis.userData.p0.y) * .92 * 2
// braço: [para a frente, para fora, cotovelo]
const bracos = (O, l, r) => { for (const [sd, sg, q] of [['l', 1, l], ['r', -1, r]]) { O['upperarm_' + sd].rotation.set(-q[0], 0, sg * q[1]); O['lowerarm_' + sd].rotation.set(-q[2], sg * -(q[3] || 0), 0) } }
const GUARDA = [['#e63946', '#f4b942'], ['#2f6a70', '#bfe0d2'], ['#f4b942', '#e2633a'], ['#4a6fb5', '#dff1f5'], ['#9b6bd3', '#f2a0b5']]
const sombrinha = ([a, b]) => { const g = new T.Group(), c = new T.Color(), cone = new T.ConeGeometry(.74, .34, 8, 1, true), n = cone.attributes.position.count, k = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.set(i % 2 ? a : b).toArray(k, i * 3); cone.setAttribute('color', new T.BufferAttribute(k, 3)); const m = new T.Mesh(cone, new T.MeshStandardMaterial({ vertexColors: true, side: T.DoubleSide, flatShading: true, roughness: .6 })); m.position.y = 1; m.castShadow = true; const h = new T.Mesh(new T.BoxGeometry(.03, 1.05, .03), new T.MeshStandardMaterial({ color: '#2b3236' })); h.position.y = .5; g.add(m, h); return g }

const mao = new T.Vector3()
function Morador({ k, i, faz, pos, rota, s0 = 0, vel = 1.15, fala, semChuva }) {
  const [j, setJ] = useState(null), g = useRef(), R = useRef({ pisca: 1 + i * .37, guarda: 0, ang: null, w: 0, f: i * .3, zx: null }); useEffect(() => { let on = true; pegar(k).then(x => on && setJ(x)); return () => { on = false } }, [k])
  const m = useMemo(() => j && encarnar(j), [j]), gu = useMemo(() => sombrinha(GUARDA[i % GUARDA.length]), [])
  useFrame((_, dt) => {
    if (!m) return; dt = Math.min(dt, .06); const O = m.O, t = mundo.t, r = R.current, G = g.current; let x, y = CALC, z, yaw, anda = 0, and = 0
    if (faz === 'passear') { const P = PASSEIO[rota], s = s0 + t * vel; [x, z, yaw] = P.em(s); and = vel * dt; anda = 1; r.f = s / passada(O); if (rota === 'fora' && Math.abs(x) > 37.2 && z < RZ0 + .2 && z > SZ0 - .2) y = RUA + (Math.max(0, Math.abs(z - (RZ0 + SZ0) / 2) - 3.1) / .6) * (CALC - RUA); y = Math.min(y, CALC) }
    else if (faz === 'atravessar') {                                                  // espera o sinal e cruza a faixa do cinema
      const T_ = transito(t), ida = (T_.n + i) % 2 === 0, a = ida ? RZ0 + .55 : SZ0 - .55, b = ida ? SZ0 - .55 : RZ0 + .55, D = Math.abs(b - a), v = D / 6.3, u = clamp((T_.u - .9) * v, 0, D); x = FAIXA.x + (i % 2 ? .62 : -.62); z = a + Math.sign(b - a) * (T_.pare ? u : 0); const ant = r.zx ?? z; and = Math.min(.3, Math.abs(z - ant)); r.zx = z; anda = T_.pare && u > 0 && u < D ? 1 : 0; if (T_.pare && u >= D) r.chegou = true
      const alvo = T_.pare ? (u >= D ? (b > a ? Math.PI : 0) : b > a ? 0 : Math.PI) : (b > a ? 0 : Math.PI); r.ang ??= alvo; r.ang += Math.atan2(s_(alvo - r.ang), Math.cos(alvo - r.ang)) * (1 - Math.exp(-5 * dt)); yaw = r.ang; r.f += and / passada(O); y = Math.abs(z - (RZ0 + SZ0) / 2) < 3.5 ? RUA : CALC }
    else { [x, z, yaw] = pos; if (pos[3] != null) y = pos[3] }
    r.w += (anda - r.w) * (1 - Math.exp(-10 * dt)); r.y = r.y == null ? y : r.y + (y - r.y) * (1 - Math.exp(-14 * dt)); G.position.set(x, r.y, z); G.rotation.y = yaw
    const w = r.w, f1 = r.f * 2 * Math.PI, ch = semChuva ? 0 : mundo.chuva || 0; r.guarda += ((ch > .35 ? 1 : 0) - r.guarda) * (1 - Math.exp(-5 * dt)); const b = s_(f1) * .5 * w, q = t + i * 1.7
    pernas(O, r.f, w); let L = [.04 - b, .07, .18 + .25 * w], D = [.04 + b, .07, .18 + .25 * w], cab = [0, s_(q * .4) * .3 * (1 - w * .5), 0], cor = [0, s_(f1) * .08 * w, 0], emo = 'neutro', fal = 0
    if (faz === 'conversar') { const vez = s_(q * .45) > 0 === !(i % 2); fal = vez; cab = [s_(q * 2.1) * .05, 0, s_(q * .9) * .05]; if (vez) { D = [.75 + s_(q * 3.1) * .22, .22, 1.35 + s_(q * 2.3) * .3]; L = [.5 + s_(q * 2.7 + 1) * .16, .18, 1.2] } emo = vez ? 'feliz' : 'neutro' }
    else if (faz === 'celular') { D = [.55, -.05, 1.75]; L = [.5, -.02, 1.7 + s_(q * 7) * .02]; cab = [.32, 0, 0]; emo = s_(q * .3) > .3 ? 'surpreso' : 'neutro' }
    else if (faz === 'torcer') { const h = Math.max(0, s_(q * 5.5)); D = [2.35 + h * .25, .28, .55]; L = [2.35 + h * .25, .28, .55]; O.pelvis.position.y += h * .09; pernas(O, 0, 0, .05 * (1 - h)); O.pelvis.position.y += h * .09; emo = 'feliz'; fal = s_(q * 9) > 0 }
    else if (faz === 'dirigir') { D = [1.15 + s_(q * .8) * .18, .15, .35 + s_(q * 1.7) * .12]; L = [.45, .1, 1.5]; fal = s_(q * 1.3) > .1; cab = [.15, s_(q * .6) * .4, 0]; emo = 'convencido' }
    else if (faz === 'esperar') { L = [.55, -.12, 1.55]; D = [.55, -.16, 1.5]; cab = [-.05, s_(q * .5) * .55, 0] }
    if (r.guarda > .02) { const k_ = r.guarda; D = D.map((v, n) => v + ([.62, .05, 1.62][n] - v) * k_) }
    bracos(O, L, [...D]); O.spine_02.rotation.set(cor[0] + w * .05, cor[1], cor[2]); O.Head.rotation.set(cab[0], cab[1] - cor[1] * .6, cab[2])
    gu.visible = r.guarda > .05; if (gu.visible) { G.updateWorldMatrix(false, true); O.hand_r.localToWorld(mao.set(0, -.09, 0)); G.worldToLocal(mao); gu.position.copy(mao); const topo = j.height + .12 - mao.y - .83; gu.scale.set(.2 + .8 * r.guarda, 1, .2 + .8 * r.guarda); gu.children[0].position.y = topo + .83; gu.children[1].scale.y = (topo + .9) / 1.05; gu.children[1].position.y = (topo + .9) / 2; gu.children[0].position.x = -mao.x * .55; gu.children[0].position.z = -mao.z * .5 }
    r.pisca -= dt; if (r.pisca < -.13) r.pisca = 2 + (i * 7 % 5) * .5; rostoEm(m, j, emo, r.pisca < 0 ? 3 : fal ? (s_(q * 15) > .2 ? 1 : 2) : 0)
    if (window.mundo) (mundo.moradores ??= {})[k + i] = { x, z, y: r.y, faz, pe: [0, 1].map(n => { const v = new T.Vector3(); O[n ? 'foot_r' : 'foot_l'].getWorldPosition(v); return v.toArray() }) }
  })
  return m && <group ref={g}><primitive object={m.raiz} /><primitive object={gu} /><mesh rotation-x={-Math.PI / 2} position-y={.026} material={contato} scale={[1.05, 1.0, 1]} renderOrder={1}><planeGeometry /></mesh></group>
}

// Quem mora aqui: as voltas pela calçada têm sentido e ritmo únicos, então ninguém cruza ninguém.
const GENTE = [
  { k: 'r01', faz: 'passear', rota: 'fora', s0: 12 }, { k: 'r07', faz: 'passear', rota: 'fora', s0: 60 }, { k: 'entregador', faz: 'passear', rota: 'fora', s0: 104 }, { k: 'r20', faz: 'passear', rota: 'fora', s0: 150 }, { k: 'r14', faz: 'passear', rota: 'fora', s0: 206 }, { k: 'vizinha', faz: 'passear', rota: 'fora', s0: 252 },
  { k: 'r05', faz: 'passear', rota: 'dentro', s0: 20 }, { k: 'r21', faz: 'passear', rota: 'dentro', s0: 88 }, { k: 'r11', faz: 'passear', rota: 'dentro', s0: 150 },
  { k: 'r02', faz: 'atravessar' }, { k: 'r12', faz: 'atravessar' },
  { k: 'r09', faz: 'conversar', pos: [-FX + 1.1, -4.0, 2.2] }, { k: 'feirante', faz: 'conversar', pos: [-FX + 2.0, -4.75, -.94] },
]
// Público do lugar do episódio.
const PUBLICO = {
  ep01: [{ k: 'r14', faz: 'celular', pos: [-27.6, FZ0 + 1.9, .5] }, { k: 'r01', faz: 'esperar', pos: [-26.3, FZ0 + 1.9, .9] }],
  ep02: [{ k: 'r07', faz: 'torcer', pos: [-2.7, FZ0 + 1.9, .1] }, { k: 'r21', faz: 'torcer', pos: [-1.1, FZ0 + 1.9, -.2] }],
  ep05: [{ k: 'r12', faz: 'esperar', pos: [34.4, FZ0 + 1.9, .6] }, { k: 'r05', faz: 'celular', pos: [41.6, FZ0 + 1.9, -.5] }],
}
export default function Moradores() {
  const leve = usar(s => s.nivel === 'leve'), ep = usar(s => s.ep), nv = usar(s => s.nivelVisto), P = PUBLICO[ep] || [], L = GENTE.filter((g, i) => (!leve || [0, 3, 6, 9, 11, 12].includes(i)) && !P.some(p => p.k === g.k) && !(nv > 1 && ['r11', 'r20'].includes(g.k)))
  return <>{L.map((g, i) => <Morador key={g.k} i={GENTE.indexOf(g)} {...g} />)}{(PUBLICO[ep] || []).map((g, i) => <Morador key={ep + i} i={20 + i} {...g} />)}
    {nv > 1 && <><Morador k="r11" i={31} faz="dirigir" pos={[-7.4, -14.9, .1, 6.82]} semChuva /><Morador k="r20" i={32} faz="conversar" pos={[-2.4, -15.1, -.3, 6.82]} semChuva /></>}</>
}
export { Morador }
