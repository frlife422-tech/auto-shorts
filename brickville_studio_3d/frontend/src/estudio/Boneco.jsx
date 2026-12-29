import { useEffect, useMemo, useRef, useState } from 'react'
import { useFrame } from '@react-three/fiber'
import * as T from 'three'
import { usar } from '../loja.js'
import { chao } from './planta.js'
import { mundo } from './mundo.js'
import { POSES } from './poses.js'
import { ROTINAS, INICIO } from './rotinas.js'
import { ADERECOS } from './aderecos.js'

// Personagens de verdade da série, exportados do Blender (tools/blender/pro/studio_export.py). As cenas de set são atuações dos episódios (studio_acting.py).
export const EMO = { neutro: 'neutral', feliz: 'happy', bravo: 'angry', surpreso: 'shocked', desconfiado: 'suspicious', cansado: 'tired', convencido: 'smug', panico: 'panic' }
const cofre = {}, fitas = {}, BASE = import.meta.env.BASE_URL
export const pegar = k => cofre[k] ??= (async () => {
  const b = BASE + 'elenco/' + k, [j, bin, tex] = await Promise.all([fetch(b + '.json').then(r => r.json()), fetch(b + '.bin').then(r => r.arrayBuffer()), new T.TextureLoader().loadAsync(b + '.webp')])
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
export const fita = n => fitas[n] ??= fetch(BASE + 'atuacao/' + n + '.json').then(r => r.json())

export const LISO = new T.MeshStandardMaterial({ vertexColors: true, roughness: .72 }), BRILHO = new T.MeshStandardMaterial({ vertexColors: true, emissive: '#ffffff', emissiveIntensity: .35, roughness: .5 })
export function montar(j, mat = LISO) {
  const O = {}, raiz = new T.Group(), P = Object.fromEntries(j.bones.map(b => [b.name, b]))
  for (const b of j.bones) { const g = O[b.name] = new T.Group(), p = b.parent ? P[b.parent].pivot : [0, 0, 0]; g.position.set(b.pivot[0] - p[0], b.pivot[1] - p[1], b.pivot[2] - p[2]); g.rotation.order = 'YXZ'; g.userData.p0 = g.position.clone(); (b.parent ? O[b.parent] : raiz).add(g) }
  for (const p of j.geo) { const m = new T.Mesh(p.g, p.glow ? BRILHO : mat); m.castShadow = m.receiveShadow = true; O[p.bone].add(m) }
  const tex = j.tex.clone(); tex.needsUpdate = true; const rosto = new T.Mesh(j.rosto, new T.MeshStandardMaterial({ map: tex, transparent: true, roughness: .7, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false })); O.Head.add(rosto)
  return { raiz, O, tex, P }
}
export const rostoEm = (m, j, emo, col) => m.tex.offset.set(col / j.cols, 1 - (Math.max(0, j.emo.indexOf(EMO[emo] || emo)) + 1) / j.emo.length)

const clamp = T.MathUtils.clamp, suave = (a, b, v, dt) => T.MathUtils.damp(a, b, v, dt), volta = a => Math.atan2(Math.sin(a), Math.cos(a)), OSSOS = ['pelvis', 'spine_02', 'Head', 'upperarm_l', 'lowerarm_l', 'hand_l', 'thigh_l', 'calf_l', 'foot_l', 'upperarm_r', 'lowerarm_r', 'hand_r', 'thigh_r', 'calf_r', 'foot_r']
const v1 = new T.Vector3(), v2 = new T.Vector3(), v3 = new T.Vector3(), v4 = new T.Vector3(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), e1 = new T.Euler(0, 0, 0, 'YXZ'), EU = new T.Quaternion()

// Braço por cinemática inversa: a mão chega no ponto pedido (mundo) e o cotovelo dobra para baixo e para fora.
function alcancar(O, sd, alvo, polo, u, l) {
  const S = O.spine_02, a = O['upperarm_' + sd].position, e0 = O['lowerarm_' + sd].position, m0 = O['hand_' + sd].position, l1 = e0.length(), l2 = m0.length()
  v1.copy(alvo); S.worldToLocal(v1).sub(a); const d = clamp(v1.length(), Math.abs(l1 - l2) + .02, (l1 + l2) * .995); v1.normalize()
  v2.set((sd === 'l' ? 1 : -1) * polo[0], polo[1], polo[2]); v2.addScaledVector(v1, -v2.dot(v1)).normalize()
  const c = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1); v3.copy(v1).multiplyScalar(c).addScaledVector(v2, Math.sqrt(1 - c * c))       // direção do braço
  v4.copy(v1).multiplyScalar(d).addScaledVector(v3, -l1).normalize()                                                                          // direção do antebraço
  u.setFromUnitVectors(v2.copy(e0).normalize(), v3); l.setFromUnitVectors(v2.copy(m0).normalize(), v4.applyQuaternion(q2.copy(u).invert()))
}

export default function Boneco({ k, papel = k }) {
  const [j, setJ] = useState(null), grupo = useRef(), ep = usar(s => s.ep), leve = usar(s => s.nivel === 'leve')
  const A = useMemo(() => { const [x, z, yaw = 0] = INICIO[papel]; return mundo.atores[k] = { k, x, z, y: 0, yaw, fase: 0, anda: 0, vx: 0, pisca: 1 + Math.random() * 3, cab: [0, 0], cor: [0, 0, 0], baixo: 0, sem: Math.random() * 9, passo: null, mao: { l: new T.Vector3(), r: new T.Vector3() }, qm: new T.Quaternion(), foto: null, mix: 1, L: 1, ombro: 1, meia: .4, prof: .4, bl: [new T.Quaternion(), new T.Quaternion(), new T.Quaternion()], br: [new T.Quaternion(), new T.Quaternion(), new T.Quaternion()] } }, [k])
  useEffect(() => { let v = true; pegar(k).then(q => v && setJ(q)); return () => { v = false } }, [k])
  const m = useMemo(() => {
    if (!j) return null; const m = montar(j), p = m.P; A.L = p.thigh_l.pivot[1]; A.ombro = p.upperarm_l.pivot[1]; A.meia = Math.abs(p.upperarm_l.pivot[0]); A.prof = j.dims[3] / 2; A.alt = j.height; A.braco = m.O.lowerarm_l.position.length() + m.O.hand_l.position.length()
    A.ad = ADERECOS[k]?.(m.O, m.raiz) || {}; return m
  }, [j])
  useEffect(() => { A.gen = null }, [ep])
  useFrame((st, dt0) => {
    if (!m || !grupo.current) return
    const dt = Math.min(dt0, .06), O = m.O, cinema = ep === 'ep01', t = mundo.t + A.sem, R = grupo.current
    if (!A.gen) { if (A.clipe) guardar(A, O, R); A.clipe = null; A.gen = ROTINAS[papel](A, ep, k); A.passo = null }
    let g = 0; while (!A.passo && g++ < 6) { const n = A.gen.next(); if (n.done) A.gen = ROTINAS[papel](A, ep, k); else { A.passo = n.value; A.passo.t0 = mundo.t; if (A.passo.clipe) comecar(A, O, R) } }
    const p = A.passo || { faz: 'livre' }
    if (p.clipe) { tocar(A, p, O, R, m, j, dt); fim(A, O); return }
    // 1. andar
    let andando = false, dy = p.yaw ?? A.yaw, lado = 0; const alvo = p.segue ? p.segue() : p.ir
    if (alvo) {
      const dx = alvo[0] - A.x, dz = alvo[1] - A.z, d = Math.hypot(dx, dz)
      if (p.segue) { const a = Math.min(d, 3 * dt); if (d > 1e-4) { A.x += dx / d * a; A.z += dz / d * a } A.vx = suave(A.vx, a / Math.max(dt, .001), 8, dt); andando = A.vx > .12; A.andou = a * (Math.cos(volta(Math.atan2(dx, dz) - A.yaw)) >= -.01 ? 1 : -1); if (p.ate?.()) A.passo = null }
      else {
        // desvio: quem está no caminho é contornado pelo lado, nunca atravessado
        let ux = dx / (d + 1e-6), uz = dz / (d + 1e-6), perto = null, folga = 9
        for (const o in mundo.atores) { const b = mundo.atores[o]; if (b === A || !b.pronto) continue; const ex = b.x - A.x, ez = b.z - A.z, e = Math.hypot(ex, ez) || .01, s = e - A.meia - b.meia; if (s < .75 && s < folga && (ex * ux + ez * uz) / e > .15 && d > e * .55) { folga = s; perto = [ex / e, ez / e] } }
        if (perto) { const [nx, nz] = perto, c = nx * uz - nz * ux; if (!A.desvia) A.desvia = c < -.12 ? -1 : 1; const w = clamp((.75 - folga) / .45, 0, 1), tx = -nz * A.desvia, tz = nx * A.desvia; ux = ux * (1 - w) + tx * w - nx * clamp(.2 - folga, 0, .2) * 3; uz = uz * (1 - w) + tz * w - nz * clamp(.2 - folga, 0, .2) * 3; const n = Math.hypot(ux, uz) || 1; ux /= n; uz /= n; A.espera = (A.espera || 0) + dt } else if (A.desvia) { A.solto = (A.solto || 0) + dt; if (A.solto > .5) { A.desvia = 0; A.espera = 0; A.solto = 0 } }
        const caminho = Math.atan2(ux, uz), vira = Math.abs(volta(caminho - A.yaw)), vel = (p.vel || 1) * (1.0 + A.L * .75) * clamp(1 - (vira - .5) / .9, 0, 1) * clamp(d / .4 + .25, .3, 1)
        dy = caminho; const a = Math.min(d, vel * dt); if (d < .05 || perto && d < .9 && A.espera > 3) { if (d < .05) { A.x = alvo[0]; A.z = alvo[1] } A.passo = null; A.espera = 0 } else { A.x += ux * a; A.z += uz * a; if (perto && A.z > 2 && A.x < -3) A.z = Math.max(A.z, Math.min(alvo[1], 3.0)) }
        A.andou = a; andando = a / dt > .12
      }
    } else if (p.ate ? p.ate() || mundo.t - p.t0 > (p.max ?? 12) : mundo.t - p.t0 > (p.s ?? 2)) A.passo = null
    A.anda = suave(A.anda, andando ? 1 : 0, 11, dt); A.yaw += volta(dy - A.yaw) * (1 - Math.exp(-(alvo && !p.segue ? 9 : 6) * dt)); A.y = suave(A.y, chao(A.x, A.z, cinema), 14, dt)
    const L = O.thigh_l.userData.p0.y + O.pelvis.userData.p0.y, passada = L * .92; if (andando) A.fase += A.andou / (passada * 2)
    // 2. pose da vez
    const w = A.anda, f1 = A.fase * Math.PI * 2, u = mundo.t - (p.t0 ?? 0), nome = p.faz || (alvo ? 'andar' : 'livre'), Q = POSES[nome](t, A, p, u) || {}, olha = typeof p.olha === 'function' ? p.olha(A) : typeof p.olha === 'string' ? cabeca(p.olha) : p.olha
    let cy = Q.cab?.[1] || 0, cp = Q.cab?.[0] || 0
    if (olha) { const ex = olha[0] - A.x, ez = olha[2] - A.z, D = Math.hypot(ex, ez); cy += clamp(volta(Math.atan2(ex, ez) - A.yaw), -1.15, 1.15); cp += clamp(-Math.atan2(olha[1] - A.y - A.alt + .25, D), -.55, .6) }
    A.cab[0] = suave(A.cab[0], cp, 7, dt); A.cab[1] = suave(A.cab[1], cy, 7, dt); const cor = Q.cor || [0, 0, 0]; for (let i = 0; i < 3; i++) A.cor[i] = suave(A.cor[i], cor[i], 8, dt); A.baixo = suave(A.baixo, Q.baixo || 0, 10, dt); A.pulo = Q.pulo || 0
    const resp = Math.sin(t * 1.7) * .006 * (1 - w)
    R.position.set(A.x, A.y, A.z); R.rotation.y = A.yaw
    O.spine_02.rotation.set(A.cor[0] + w * .05 + A.cab[0] * .18, A.cor[1] + A.cab[1] * .24 + Math.sin(f1) * .09 * w, A.cor[2] + Math.sin(t * .8) * .010 * (1 - w)); O.spine_02.scale.set(1 - resp, 1 + resp * 1.4, 1 - resp)
    O.Head.rotation.set(A.cab[0] * .8, A.cab[1] * .72 - A.cor[1] * .6, (Q.incl || 0) + Math.sin(t * 1.1) * .012)
    // 3. pernas
    const p0 = O.pelvis.userData.p0, l1 = -O.calf_l.userData.p0.y, l2 = -O.foot_l.userData.p0.y, H0 = l1 + l2; let baixo = A.baixo * H0; const pes = {}
    for (const [sd, fz] of [['l', 0], ['r', .5]]) { const uu = ((A.fase + fz) % 1 + 1) % 1, z = uu < .5 ? passada * (.5 - 2 * uu) : passada * (-.5 + 2 * (uu - .5)), y = uu < .5 ? 0 : Math.sin((uu - .5) * 2 * Math.PI) * L * .16, q = Q.pes?.[sd]; pes[sd] = [z * w + (q ? q[0] : 0), y * w + (q ? q[1] : 0)] }
    for (const q of [pes.l, pes.r]) baixo = Math.max(baixo, H0 - Math.sqrt(Math.max(.01, (H0 * .998) ** 2 - q[0] ** 2)) - q[1])
    O.pelvis.position.set(p0.x, p0.y - baixo + Math.max(0, resp) + A.pulo, p0.z); O.pelvis.quaternion.identity()
    for (const sd of ['l', 'r']) {
      const [z, y] = pes[sd], h = H0 - baixo - y, d = clamp(Math.hypot(z, h), .05, H0 * .999), a = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)), c = Math.PI - Math.acos(clamp((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2), -1, 1)), q = Math.atan2(z, h) + a
      O['thigh_' + sd].rotation.set(-q, 0, 0); O['calf_' + sd].rotation.set(c, 0, 0); O['foot_' + sd].rotation.set(q - c, 0, 0)
    }
    // 4. braços: ângulos (gesto livre) ou ponto no mundo (mão que toca de verdade)
    R.updateWorldMatrix(false, false); O.pelvis.updateWorldMatrix(false, false); O.spine_02.updateWorldMatrix(false, false)
    for (const [sd, sg, par, B] of [['l', 1, 0, A.bl], ['r', -1, Math.PI, A.br]]) {
      let q = Q[sd]; const bal = Math.sin(f1 + par) * .55 * w; if (!q) q = [.05 - bal, .06, .16 + .28 * w]
      if (q.isVector3) { alcancar(O, sd, q, Q.polo || [.7, -.75, -.25], q1, EU); B[0].slerp(q1, 1 - Math.exp(-(Q.rapido || 14) * dt)); B[1].slerp(EU, 1 - Math.exp(-(Q.rapido || 14) * dt)) }
      else { q1.setFromEuler(e1.set(-q[0], 0, sg * q[1])); EU.setFromEuler(e1.set(-q[2], sg * -(q[3] || 0), 0)); const kk = 1 - Math.exp(-(Q.rapido || (alvo ? 14 : 10)) * dt); B[0].slerp(q1, kk); B[1].slerp(EU, kk) }
      B[2].slerp(EU.setFromEuler(e1.set(Q['h' + sd]?.[0] || 0, Q['h' + sd]?.[1] || 0, Q['h' + sd]?.[2] || 0)), 1 - Math.exp(-14 * dt))
      O['upperarm_' + sd].quaternion.copy(B[0]); O['lowerarm_' + sd].quaternion.copy(B[1]); O['hand_' + sd].quaternion.copy(B[2])
    }
    misturar(A, O, dt); rostinho(A, m, j, p, Q, t, dt); for (const n in A.ad) A.ad[n].visible = Q.usa === n || p.usa === n; fim(A, O)
  })
  return <><group ref={grupo}>{m && <primitive object={m.raiz} />}</group>{leve && m && <mesh ref={o => { A.mancha = o }} rotation-x={-Math.PI / 2} renderOrder={1}><circleGeometry args={[1, 24]} /><meshBasicMaterial map={MANCHA} transparent depthWrite={false} /></mesh>}</>
}

const cabeca = k => { const a = mundo.atores[k]; return a ? [a.x, a.y + (a.alt || 1.7) - .25, a.z] : null }
const MANCHA = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 4, 32, 32, 32); g.addColorStop(0, 'rgba(10,18,20,.62)'); g.addColorStop(.55, 'rgba(10,18,20,.34)'); g.addColorStop(1, 'rgba(10,18,20,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new T.CanvasTexture(c) })()
function fim(A, O) { A.pronto = true; if (A.mancha) { A.mancha.position.set(A.x, chao(A.x, A.z, usar.getState().ep === 'ep01') + .035, A.z); A.mancha.scale.setScalar(A.meia * 1.75) } O.hand_l.updateWorldMatrix(true, false); O.hand_r.updateWorldMatrix(true, false); O.hand_l.localToWorld(A.mao.l.set(0, -.09, 0)); O.hand_r.localToWorld(A.mao.r.set(0, -.09, 0)); O.hand_r.getWorldQuaternion(A.qm) }
function rostinho(A, m, j, p, Q, t, dt) {
  A.pisca -= dt; if (A.pisca < -.13) A.pisca = 1.8 + Math.random() * 3.5
  const fala = p.fala || Q.fala, bo = Math.sin(t * 17) + Math.sin(t * 11.3) * .7; rostoEm(m, j, p.emo || Q.emo || 'neutro', A.pisca < 0 ? 3 : fala ? (bo > .55 ? 1 : bo > -.5 ? 2 : 0) : 0)
}
// Passagem macia entre o jogo de pernas do estúdio e a atuação gravada no Blender.
function guardar(A, O, R) { R.updateWorldMatrix(false, true); A.foto = { q: OSSOS.map(b => O[b].quaternion.clone()), p: O.pelvis.getWorldPosition(new T.Vector3()), pq: O.pelvis.getWorldQuaternion(new T.Quaternion()) }; A.mix = 0; A.ro = R }
function misturar(A, O, dt) {
  if (!A.foto || A.mix >= 1) return
  A.mix = Math.min(1, A.mix + dt / .45); const w = A.mix * A.mix * (3 - 2 * A.mix), R = O.pelvis.parent.parent; R.updateWorldMatrix(false, false)
  v1.copy(A.foto.p); R.worldToLocal(v1); O.pelvis.position.lerpVectors(v1, v2.copy(O.pelvis.position), w); q1.copy(A.foto.pq).premultiply(R.getWorldQuaternion(q2).invert()); q2.copy(O.pelvis.quaternion); O.pelvis.quaternion.slerpQuaternions(q1, q2, w)
  for (let i = 1; i < OSSOS.length; i++) { q2.copy(O[OSSOS[i]].quaternion); O[OSSOS[i]].quaternion.slerpQuaternions(A.foto.q[i], q2, w) }
}
function comecar(A, O, R) { guardar(A, O, R); const p = A.passo; A.clipe = p; p.u = 0; fita(p.clipe).then(f => { p.fita = f }); O.spine_02.scale.set(1, 1, 1) }
function tocar(A, p, O, R, m, j, dt) {
  if (!p.fita) return; const f = p.fita, a = f.atores[0]; p.u += dt * (p.vel || 1); const n = f.quadros - 1, q = Math.min(p.u * f.fps, n), i = Math.min(n - 1, Math.floor(q)), w = q - i, an = p.ancora
  R.position.set(an.x, an.y || 0, an.z); R.rotation.y = an.yaw || 0; for (const x in A.ad) A.ad[x].visible = p.usa === x
  O.pelvis.position.set(...[0, 1, 2].map(c => a.base[i * 3 + c] * (1 - w) + a.base[i * 3 + 3 + c] * w))
  for (let b = 0; b < OSSOS.length; b++) { const o = (i * 15 + b) * 4, z = o + 60; q1.set(a.rot[o], a.rot[o + 1], a.rot[o + 2], a.rot[o + 3]); q2.set(a.rot[z], a.rot[z + 1], a.rot[z + 2], a.rot[z + 3]); O[OSSOS[b]].quaternion.slerpQuaternions(q1, q2, w) }
  misturar(A, O, dt); R.updateWorldMatrix(false, true); O.pelvis.getWorldPosition(v1); A.x = v1.x; A.z = v1.z; A.y = 0; v2.set(0, 0, 1).applyQuaternion(O.pelvis.getWorldQuaternion(q1)); if (Math.hypot(v2.x, v2.z) > .35) A.yaw = Math.atan2(v2.x, v2.z)
  if (p.noSet) { mundo.set.k = q / n; mundo.set.quadro = q; mundo.set.fita = f }; p.quadro?.(q, f)
  const fala = p.boca?.(q / n); rostinho(A, m, j, { emo: typeof p.emo === 'function' ? p.emo(q / n) : p.emo, fala }, {}, mundo.t, dt)
  if (p.u * f.fps >= n + (p.segura ?? .4) * f.fps) { guardar(A, O, R); A.clipe = null; A.passo = null }
}
