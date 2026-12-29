import { useEffect, useMemo, useRef, useState } from 'react'
import { useFrame } from '@react-three/fiber'
import * as T from 'three'
import { EQUIPE } from '../equipe.js'
import { usar } from '../loja.js'
import { ESTACAO, lugarNaMesa, caminho } from './planta.js'

// Personagens de verdade da série, exportados do Blender (tools/blender/pro/studio_export.py).
const EMO = { neutro: 'neutral', feliz: 'happy', bravo: 'angry', surpreso: 'shocked', desconfiado: 'suspicious', cansado: 'tired', convencido: 'smug', panico: 'panic' }
const cofre = {}
export const pegar = k => cofre[k] ??= (async () => {
  const b = import.meta.env.BASE_URL + 'elenco/' + k, [j, bin, tex] = await Promise.all([fetch(b + '.json').then(r => r.json()), fetch(b + '.bin').then(r => r.arrayBuffer()), new T.TextureLoader().loadAsync(b + '.webp')])
  tex.colorSpace = T.SRGBColorSpace; tex.repeat.set(1 / j.cols, 1 / j.emo.length); tex.anisotropy = 4
  const p4 = n => (n + 3) & ~3, cor = new T.Color()
  j.geo = j.parts.map(p => {
    let o = p.at; const pos = new Float32Array(new Int16Array(bin, o, p.n * 3)).map(v => v * j.scale); o += p4(p.n * 6)
    const nor = new Int8Array(bin, o, p.n * 3); o += p4(p.n * 3); const c8 = new Uint8Array(bin, o, p.n * 3); o += p4(p.n * 3)
    const lin = new Float32Array(p.n * 3); for (let i = 0; i < p.n; i++) { cor.setRGB(c8[i * 3] / 255, c8[i * 3 + 1] / 255, c8[i * 3 + 2] / 255, T.SRGBColorSpace); cor.toArray(lin, i * 3) }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.BufferAttribute(nor, 3, true)); g.setAttribute('color', new T.BufferAttribute(lin, 3))
    g.setIndex(new T.BufferAttribute(p.n > 65535 ? new Uint32Array(bin, o, p.i) : new Uint16Array(bin, o, p.i), 1)); return { bone: p.bone, glow: p.glow, g }
  })
  const f = new T.BufferGeometry(); f.setAttribute('position', new T.Float32BufferAttribute(j.face.pos, 3)); f.setAttribute('uv', new T.Float32BufferAttribute(j.face.uv, 2)); f.computeVertexNormals(); j.rosto = f; j.tex = tex; return j
})()

const LISO = new T.MeshStandardMaterial({ vertexColors: true, roughness: .72 }), BRILHO = new T.MeshStandardMaterial({ vertexColors: true, emissive: '#ffffff', emissiveIntensity: .35, roughness: .5 })
const clamp = T.MathUtils.clamp, suave = (a, b, v, dt) => T.MathUtils.damp(a, b, v, dt), volta = a => Math.atan2(Math.sin(a), Math.cos(a))

function montar(j) {
  const O = {}, raiz = new T.Group(), P = Object.fromEntries(j.bones.map(b => [b.name, b]))
  for (const b of j.bones) { const g = O[b.name] = new T.Group(), p = b.parent ? P[b.parent].pivot : [0, 0, 0]; g.position.set(b.pivot[0] - p[0], b.pivot[1] - p[1], b.pivot[2] - p[2]); g.rotation.order = 'YXZ'; g.userData.p0 = g.position.clone(); (b.parent ? O[b.parent] : raiz).add(g) }
  for (const p of j.geo) { const m = new T.Mesh(p.g, p.glow ? BRILHO : LISO); m.castShadow = m.receiveShadow = true; O[p.bone].add(m) }
  const tex = j.tex.clone(); tex.needsUpdate = true; const rosto = new T.Mesh(j.rosto, new T.MeshStandardMaterial({ map: tex, transparent: true, roughness: .7, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false })); O.Head.add(rosto)
  return { raiz, O, tex, P }
}

// Gestos de fala: ombro para a frente, ombro para fora e cotovelo, para cada braço [frente, fora, cotovelo].
const GESTOS = {
  agitado: [[[.95, .10, 1.15], [.35, .05, .9]], [[.5, .28, 1.5], [.9, .12, 1.0]], [[1.05, .2, .8], [1.0, .2, .85]], [[.3, .05, .8], [1.25, .05, .55]]],
  forte: [[[.75, .10, 1.2], [.1, .1, .3]], [[.55, .15, 1.45], [.55, .15, 1.45]], [[1.15, .05, .35], [.1, .1, .35]]],
  largo: [[[.6, .42, .9], [.6, .42, .9]], [[1.0, .15, .7], [.3, .15, .7]], [[.4, .2, 1.6], [.7, .38, .8]]],
  calmo: [[[.45, .05, 1.2], [.45, .05, 1.2]], [[.8, .10, .9], [.35, .05, 1.0]]],
}
const DIGITAR = [.42, -.02, 1.18], DESCANSO = [.02, .03, .12], MESA = [.4, .04, 1.05]

export function maoDigitando(j) {                                             // altura e alcance da mão no teclado: a mesa é feita sob medida
  const P = Object.fromEntries(j.bones.map(b => [b.name, new T.Vector3(...b.pivot)])), g = (v, a) => v.applyAxisAngle(new T.Vector3(1, 0, 0), -a)
  const e = g(P.lowerarm_l.clone().sub(P.upperarm_l), DIGITAR[0]).add(P.upperarm_l); return g(P.hand_l.clone().sub(P.lowerarm_l), DIGITAR[0] + DIGITAR[2]).add(e)
}

export default function Boneco({ k }) {
  const [j, setJ] = useState(null), M = useRef(null), grupo = useRef(), casa = ESTACAO[k]
  const A = useRef({ x: casa.x, z: casa.z, yaw: casa.yaw, rota: [], fase: 0, anda: 0, pisca: 1 + Math.random() * 3, cab: 0, inc: 0, gesto: 0, troca: 0, br: { l: [...DIGITAR], r: [...DIGITAR] }, semente: Math.random() * 9, alvo: '', mola: 0 }).current
  useEffect(() => { let v = true; pegar(k).then(q => v && setJ(q)); return () => { v = false } }, [k])
  const m = useMemo(() => j && (M.current = montar(j)), [j])
  useFrame((st, dt0) => {
    if (!m || !grupo.current) return
    const dt = Math.min(dt0, .05), t = st.clock.elapsedTime + A.semente, s = usar.getState(), i = s.mesa.quem.indexOf(k), alvo = i >= 0 ? `m${s.mesa.quem.join()}` : 'casa', O = m.O, L = O.thigh_l.userData.p0.y + O.pelvis.userData.p0.y
    if (alvo !== A.alvo) { if (A.alvo || i >= 0) A.rota = caminho(A, i >= 0 ? lugarNaMesa(s.mesa.quem, k) : casa, k, i >= 0); A.alvo = alvo }
    // andar: a passada é calculada pela perna, e o pé de apoio fica parado no chão
    const vel = 1.15 + L * .75; let destYaw = i >= 0 && !A.rota.length ? Math.atan2(-A.x * .8, 1.6 - A.z) : casa.yaw, andando = false
    if (A.rota.length) {
      const [px, pz] = A.rota[0], dx = px - A.x, dz = pz - A.z, d = Math.hypot(dx, dz); destYaw = Math.atan2(dx, dz); const vira = Math.abs(volta(destYaw - A.yaw)), v = vel * clamp(1 - (vira - .5) / .9, 0, 1) * (A.rota.length === 1 ? clamp(d / .35 + .25, .3, 1) : 1)
      if (d < .04) { A.x = px; A.z = pz; A.rota.shift() } else { const a = Math.min(d, v * dt); A.x += dx / d * a; A.z += dz / d * a; A.andou = a; andando = v > .05 }
    } else if (i >= 0) s.chegou(k)
    A.anda = suave(A.anda, andando ? 1 : 0, 11, dt); A.yaw += volta(destYaw - A.yaw) * (1 - Math.exp(-(andando ? 9 : 6) * dt))
    const passada = L * .92; if (andando) A.fase += A.andou / (passada * 2)
    // quem está falando manda na sala: os outros olham para ele
    const falando = s.fala?.quem === k, naMesa = i >= 0, foco = s.fala && !falando ? posicoes[s.fala.quem] : null; posicoes[k] = A
    if (falando && s.fala.n !== A.n) { A.n = s.fala.n; A.gesto = (A.gesto + 1 + Math.floor(Math.random() * 2)) % GESTOS[EQUIPE[k].gesto].length; A.troca = t + 1.5; A.mola = 1 }
    if (falando && t > A.troca) { A.gesto = (A.gesto + 1) % GESTOS[EQUIPE[k].gesto].length; A.troca = t + 1.1 + Math.random() * .9; A.mola = .6 }
    A.mola = suave(A.mola, 0, 5, dt)
    let cab = 0, inc = 0
    if (foco) cab = clamp(volta(Math.atan2(foco.x - A.x, foco.z - A.z) - A.yaw), -1.05, 1.05)
    else if (falando && !naMesa) cab = clamp(volta(Math.atan2(st.camera.position.x - A.x, st.camera.position.z - A.z) - A.yaw), -.8, .8)
    else if (!naMesa && !andando) { cab = Math.sin(t * .37) > .72 ? Math.sin(t * .9) * .5 : 0; inc = .20 }
    if (falando) inc = -.05 + Math.sin(t * 6.3) * .035
    A.cab = suave(A.cab, cab, 7, dt); A.inc = suave(A.inc, inc, 7, dt)
    grupo.current.position.set(A.x, casa.piso && !A.rota.length && i < 0 ? 0 : 0, A.z); grupo.current.rotation.y = A.yaw
    const resp = Math.sin(t * 1.7) * .006 * (1 - A.anda), w = A.anda, f1 = A.fase * Math.PI * 2
    O.spine_02.rotation.set(A.inc * .18 + w * .06 - A.mola * .05, clamp(A.cab, -.9, .9) * .22 + Math.sin(f1) * .10 * w, Math.sin(t * .8) * .010 * (1 - w)); O.spine_02.scale.set(1 - resp, 1 + resp * 1.4, 1 - resp)
    O.Head.rotation.set(A.inc * .8 - (falando ? .02 : 0), A.cab * .74, falando ? Math.sin(t * 3.1) * .05 : 0)
    // pernas por cinemática inversa
    const p0 = O.pelvis.userData.p0; let baixo = 0; const pes = {}
    for (const [sd, fz] of [['l', 0], ['r', .5]]) { const u = ((A.fase + fz) % 1 + 1) % 1, z = u < .5 ? passada * (.5 - 2 * u) : passada * (-.5 + 2 * (u - .5)), y = u < .5 ? 0 : Math.sin((u - .5) * 2 * Math.PI) * L * .16; pes[sd] = [z * w, y * w] }
    const l1 = -O.calf_l.userData.p0.y, l2 = -O.foot_l.userData.p0.y, H0 = l1 + l2; for (const q of [pes.l, pes.r]) baixo = Math.max(baixo, H0 + q[1] * 0 - Math.sqrt(Math.max(.01, (H0 * .998) ** 2 - q[0] ** 2)) - q[1])
    O.pelvis.position.set(p0.x, p0.y - baixo + Math.max(0, resp), p0.z)
    for (const sd of ['l', 'r']) {
      const [z, y] = pes[sd], h = H0 - baixo - y, d = clamp(Math.hypot(z, h), .05, H0 * .999), a = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)), c = Math.PI - Math.acos(clamp((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2), -1, 1)), q = Math.atan2(z, h) + a
      O['thigh_' + sd].rotation.x = -q; O['calf_' + sd].rotation.x = c; O['foot_' + sd].rotation.x = q - c
    }
    // braços
    const g = GESTOS[EQUIPE[k].gesto][A.gesto]
    for (const [sd, sg, n] of [['l', 1, 0], ['r', -1, 1]]) {
      const par = sd === 'l' ? 0 : Math.PI; let q = naMesa ? MESA : DIGITAR
      if (andando) { const b = Math.sin(f1 + par) * .55; q = [.05 - b, .05, .45] } else if (falando) { const b = Math.sin(t * 5.2 + n) * .06; q = [g[n][0] + b, g[n][1], g[n][2] - b * 1.4] } else if (A.rota.length) q = DESCANSO
      const alvoB = [...q]; if (!naMesa && !andando && !falando) { const ativo = s.estacao === k ? 1 : .55; alvoB[2] += Math.max(0, Math.sin(t * 9 + par)) * .09 * ativo }
      for (let e = 0; e < 3; e++) A.br[sd][e] = suave(A.br[sd][e], alvoB[e], 9, dt)
      const b = A.br[sd]; O['upperarm_' + sd].rotation.set(-b[0], 0, sg * b[1]); O['lowerarm_' + sd].rotation.x = -b[2]; O['hand_' + sd].rotation.x = falando ? Math.sin(t * 4 + n) * .12 : 0
    }
    // rosto: humor da fala, boca e piscada
    A.pisca -= dt; if (A.pisca < -.13) A.pisca = 1.8 + Math.random() * 3.5
    const humor = falando ? s.fala.humor : s.alerta && (k === 'seguranca' || k === 'policial') ? 'bravo' : 'neutro', lin = Math.max(0, j.emo.indexOf(EMO[humor] || humor)), bo = Math.sin(t * 17) + Math.sin(t * 11.3) * .7, col = A.pisca < 0 ? 3 : falando && !s.pausado ? (bo > .55 ? 1 : bo > -.5 ? 2 : 0) : 0
    m.tex.offset.set(col / j.cols, 1 - (lin + 1) / j.emo.length)
  })
  return <group ref={grupo}>{m && <primitive object={m.raiz} />}</group>
}
export const posicoes = {}
export const alturas = {}
