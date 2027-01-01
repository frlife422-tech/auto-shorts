import { useEffect, useMemo, useRef, useState } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { useFBO } from '@react-three/drei'
import * as T from 'three'
import { Obra, tela, escrever, caixa } from './bloco.js'
import { SET, TRILHO, QUADRO, GIRO, PROVA, MURAL, PALCO, ENSAIO } from './planta.js'
import { CARTAO, ganchoPos, LIXO, MESA_IDEIAS } from './lugares.js'
import { ALAVANCA, PEDESTAL } from './rotinas.js'
import { mundo } from './mundo.js'
import { pegar, montar, rostoEm, fita, EMO } from './Boneco.jsx'
import { PROVADOR } from '../equipe.js'
import { usar, video } from '../loja.js'

const obra = f => { const o = new Obra(); f(o); return o.grupo() }, lim = T.MathUtils.clamp, sm = T.MathUtils.damp, v = new T.Vector3(), w = new T.Vector3(), q = new T.Quaternion()
const AREA_NOME = { roteiro: 'Roteiro', camera: '3D e câmera', personagens: 'Personagens' }, AREA_COR = { roteiro: '#c8322a', camera: '#2f7f78', personagens: '#b8741a' }

// ---------------------------------------------------------------- câmera no trilho, com a imagem dela nos monitores
export function Dolly() {
  const g = useRef(), cab = useRef(), cam = useMemo(() => { const c = new T.PerspectiveCamera(38, 16 / 11, .3, 40); return c }, []), alvo = useFBO(352, 242, { samples: 0 }), rel = useRef(0), mon = useRef(), { gl, scene } = useThree()
  const corpo = useMemo(() => obra(o => { o.cx('#e2633a', 0, .12, 0, 1.0, .12, .78, { m: 'liso' }); for (const a of [-1, 1]) for (const b of [-1, 1]) o.cil('#15191c', a * .38, .10, b * .28, .09, .07, { rx: Math.PI / 2, n: 14 }); o.cil('#2b3236', 0, .24, 0, .10, .9, { r2: .07, n: 14, m: 'metal' }); for (const s of [-1, 1]) o.cx('#aeb8bc', -.56, .22, s * .28, .04, .80, .04, { m: 'metal', rz: .08 }); o.cx('#aeb8bc', -.62, .98, 0, .05, .05, .70, { m: 'metal' }) }), [])
  const cabeca = useMemo(() => obra(o => { o.cx('#22282b', 0, -.18, 0, .30, .36, .56); o.cx('#e2633a', .155, -.08, 0, .01, .16, .3, { r: 0 }); o.cil('#15191c', 0, -.02, .34, .12, .22, { rx: Math.PI / 2, n: 18 }); o.cil('#6fc3d9', 0, .0, .455, .095, .02, { rx: Math.PI / 2, n: 18, m: 'luz' }); o.cx('#15191c', 0, .13, .42, .30, .02, .16); for (const s of [-.12, .14]) { o.cil('#2b3236', 0, .26, s, .15, .09, { rz: Math.PI / 2, n: 20 }); o.cil('#aeb8bc', .05, .26, s, .05, .02, { rz: Math.PI / 2, n: 10, m: 'metal' }) } o.cx('#101a1d', -.22, .08, -.16, .10, .18, .26) }), [])
  useFrame((st, dt) => {
    const D = mundo.dolly, S = mundo.set, a = mundo.atores[S.ator]; dt = Math.min(dt, .06)
    const n = S.fase === 'gravando' ? (S.k * .5 + (S.parte ? .5 : 0)) * (S.ator === 'sombrio' ? 2 : 1) : 0, e = lim(n, 0, 1), alvoX = S.fase === 'gravando' || S.fase === 'corta' && D.x > TRILHO.a + .5 ? T.MathUtils.lerp(TRILHO.a, TRILHO.b, e * e * (3 - 2 * e)) : TRILHO.a
    if (S.fase !== 'corta') D.x = sm(D.x, alvoX, S.fase === 'gravando' ? 3 : .9, dt)
    g.current.position.x = D.x; if (a) { w.set(a.x, a.y + 1.25, a.z); D.foco.lerp(w, 1 - Math.exp(-4 * dt)) } cab.current.lookAt(D.foco)
    rel.current -= dt; const c = usar.getState().camera.nome
    if (rel.current <= 0 && (c === 'set' || c === 'cidade' || c === 'livre')) {
      rel.current = usar.getState().nivel === 'leve' ? .5 : .1; cab.current.getWorldPosition(cam.position); cam.position.addScaledVector(v.copy(D.foco).sub(cam.position).normalize(), .6); cam.lookAt(D.foco); cam.updateMatrixWorld()
      const s = gl.shadowMap.autoUpdate, t = gl.toneMapping; gl.shadowMap.autoUpdate = false; mon.current.visible = false; gl.setRenderTarget(alvo); gl.clear(); gl.render(scene, cam); gl.setRenderTarget(null); mon.current.visible = true; gl.shadowMap.autoUpdate = s; gl.toneMapping = t
    }
  })
  const V = useMemo(() => { const t = new T.VideoTexture(video); t.colorSpace = T.SRGBColorSpace; return t }, [])
  return <>
    <group ref={g} position={[TRILHO.a, 0, TRILHO.z]}><primitive object={corpo} /><group ref={cab} position={[0, 1.42, 0]}><primitive object={cabeca} /></group></group>
    <group ref={mon} position={[-12.9, 0, -.85]} rotation-y={1.95}>
      <mesh position={[-.48, 1.25, .045]}><planeGeometry args={[.80, .55]} /><meshBasicMaterial map={alvo.texture} toneMapped={false} /></mesh>
      <mesh position={[.48, 1.25, .044]}><planeGeometry args={[.80, .55]} /><meshBasicMaterial color="#0f2328" /></mesh><mesh position={[.48, 1.25, .047]}><planeGeometry args={[.309, .55]} /><meshBasicMaterial map={V} toneMapped={false} /></mesh>
    </group>
  </>
}

// Luz de "gravando", acesa só durante a tomada.
export function Sinal() {
  const t = useMemo(() => tela(768, 200), []), ult = useRef('')
  useFrame(() => {
    const S = mundo.set, k = S.fase + S.tomada + S.ator; if (k === ult.current) return; ult.current = k; const x = t.x, on = S.fase === 'gravando'; caixa(x, 0, 0, 768, 200, 0, '#14191b'); caixa(x, 12, 12, 744, 176, 22, on ? '#ff3b2f' : '#3a2523')
    escrever(x, on ? 'GRAVANDO' : S.fase === 'claquete' ? 'ATENÇÃO' : S.fase === 'corta' ? 'CORTA!' : 'PREPARAR', 384, 108, 84, on ? '#fff' : '#f0b7a8', 900, 0, 1, 'center'); escrever(x, `tomada ${S.tomada}`, 384, 162, 42, on ? '#ffe2dc' : '#c98d80', 600, 0, 1, 'center'); t.t.needsUpdate = true
  })
  return <group position={[2.6, 4.2, -13.2]}><mesh position={[0, 0, -.07]}><boxGeometry args={[3.1, .88, .12]} /><meshStandardMaterial color="#22343a" /></mesh><mesh><planeGeometry args={[2.95, .77]} /><meshBasicMaterial map={t.t} toneMapped={false} /></mesh></group>
}

// ---------------------------------------------------------------- objetos de cada set
function TelaoCinema() {
  const u = useMemo(() => ({ t: { value: 0 }, c: { value: new T.Vector2(.5, .4) }, f: { value: 0 } }), []), z = SET.z - 3.15, x = (PALCO.x0 + PALCO.x1) / 2
  useFrame(() => {
    u.t.value = mundo.t; const a = mundo.atores.sombrio, d = a ? Math.abs(a.z - z) : 9, on = a?.clipe && d < 1.1 ? 1 - d / 1.1 : 0; u.f.value = sm(u.f.value, on, 5, .03); if (a && d < 1.6) u.c.value.set((a.x - x) / 5.9 + .5, .36)
  })
  return <mesh position={[x, 2.8, z]}><planeGeometry args={[5.9, 3.7]} /><shaderMaterial side={T.DoubleSide} uniforms={u} vertexShader="varying vec2 p; void main(){p=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}" fragmentShader={`
    varying vec2 p; uniform float t,f; uniform vec2 c;
    float h(vec2 a){return fract(sin(dot(a,vec2(12.9,78.2)))*43758.5);}
    void main(){ vec2 a=(p-c)*vec2(1.6,1.); float d=length(a), o=sin(d*46.-t*9.)*exp(-d*5.)*f; vec2 q=p+normalize(a+1e-4)*o*.035;
      vec3 k=mix(vec3(.10,.05,.17),vec3(.40,.12,.16),smoothstep(.75,.1,q.y)); float m=length((q-vec2(.76,.72))*vec2(1.6,1.)); k=mix(vec3(1.,.86,.62),k,smoothstep(.12,.13,m)); k+=vec3(.5,.25,.12)*exp(-m*5.)*.6;
      vec2 g=floor(q*vec2(22.,14.)); float al=.18+.42*h(vec2(g.x,3.))*step(.3,h(vec2(g.x,9.))); if(q.y<al){k=vec3(.055,.035,.09); vec2 r=fract(q*vec2(44.,28.)); if(h(floor(q*vec2(44.,28.)))>.78&&r.x>.25&&r.x<.75&&r.y>.2&&r.y<.8) k=vec3(1.,.72,.32);} vec2 s=floor(q*vec2(120.,75.)); if(q.y>.55&&h(s)>.992) k+=.5*(.6+.4*sin(t*2.+h(s+3.)*20.));
      k+=vec3(1.,.55,.4)*max(0.,o)*.9+vec3(1.,.4,.35)*f*exp(-d*7.)*.8; k*=.94+.06*sin(p.y*420.); gl_FragColor=vec4(k,1.); }`} /></mesh>
}
function Bola() {
  const g = useRef(), m = useMemo(() => obra(o => { o.esf('#fbfbf6', 0, 0, 0, .14, { n: 20 }); for (let i = 0; i < 12; i++) { const a = i * 2.399, y = 1 - (i + .5) / 6, r = Math.sqrt(1 - y * y); o.esf('#22282b', Math.cos(a) * r * .105, y * .105, Math.sin(a) * r * .105, .045, { n: 8 }) } }), []), pos = useRef(new T.Vector3(SET.x, .16, SET.z + 1.4)), gira = useRef(0)
  useFrame((_, dt) => {
    const S = mundo.set, f = S.fita, P = pos.current; dt = Math.min(dt, .06)
    if (S.fase === 'gravando' && S.parte === 1 && f?.cena === 'penalty') { const p = f.props[0].pos, i = Math.min(f.quadros - 2, Math.floor(S.quadro)), k = S.quadro - i; w.set(...[0, 1, 2].map(c => p[i * 3 + c] * (1 - k) + p[i * 3 + 3 + c] * k)); w.x += SET.x; w.z = Math.max(w.z + SET.z, SET.z - 4.35); w.y = Math.max(.16, w.y); gira.current += w.distanceTo(P) / .14; P.copy(w) }
    else if (S.fase === 'preparar') { w.set(SET.x, .16, SET.z + 1.4); const d = P.distanceTo(w); if (d > .01) { const a = Math.min(d, 2.3 * dt); P.addScaledVector(v.copy(w).sub(P).normalize(), a); P.y = .16; gira.current -= a / .14 } }
    g.current.position.copy(P); g.current.rotation.x = -gira.current
  })
  return <group ref={g}><primitive object={m} /></group>
}
// O sabre que carrega célula por célula, nas mãos do Lorde Sombrio quando ele treina.
function Sabre() {
  const g = useRef(), mat = useRef(), f = useRef(null); useEffect(() => { fita('cinema_sabre').then(x => { f.current = x }) }, [])
  useFrame(() => {
    const a = mundo.atores.sombrio, p = a?.clipe, G = g.current; G.visible = !!(p && p.clipe === 'cinema_sabre' && f.current); if (!G.visible) return
    const F = f.current, d = F.props[0], n = Math.min(F.quadros - 2, (p.u || 0) * F.fps), i = Math.floor(n), k = n - i, an = p.ancora, c = Math.cos(an.yaw), s = Math.sin(an.yaw)
    v.set(d.pos[i * 3], d.pos[i * 3 + 1], d.pos[i * 3 + 2]).lerp(w.set(d.pos[i * 3 + 3], d.pos[i * 3 + 4], d.pos[i * 3 + 5]), k); G.position.set(an.x + v.x * c + v.z * s, v.y, an.z - v.x * s + v.z * c); G.visible = v.y > -2
    G.quaternion.setFromAxisAngle(w.set(0, 1, 0), an.yaw).multiply(q.set(d.rot[i * 4], d.rot[i * 4 + 1], d.rot[i * 4 + 2], d.rot[i * 4 + 3])); mat.current.emissiveIntensity = 1.6 + Math.sin(mundo.t * 30) * .25
  })
  const [dim, setD] = useState([.08, 1.2, .08]); useEffect(() => { fita('cinema_sabre').then(x => { const [a, b, c] = x.props[0].dims; setD([a, c, b]) }) }, [])
  return <group ref={g} visible={false}><mesh><boxGeometry args={dim} /><meshStandardMaterial ref={mat} color="#ff5a4d" emissive="#ff2a1c" /></mesh></group>
}
export function Objetos() { const ep = usar(s => s.ep); return <>{ep === 'ep01' && <TelaoCinema />}{!['ep01', 'ep05'].includes(ep) && <Bola />}<Sabre /></> }

// ---------------------------------------------------------------- mural de roteiro
function pintarIdeia(x, d) {
  const cor = ['#c8322a', '#e2a23c', '#2f7f78', '#7a57b8', '#3f7fb8'][(d.estrutura || 1) - 1]; caixa(x, 0, 0, 460, 310, 0, '#fffaf0'); caixa(x, 0, 0, 460, 62, 0, cor); escrever(x, `${d.lugar || 'Ideia'}`, 20, 45, 36, '#fff', 800, 340, 1); escrever(x, `E${d.estrutura || 1}`, 442, 45, 34, '#ffffffcc', 800, 0, 1, 'right'); const y = escrever(x, d.titulo, 20, 118, 48, '#22282b', 800, 420, 2); escrever(x, d.texto, 20, y + 46, 27, '#4a4038', 500, 422, 4)
}
export function Mural() {
  const at = usar(s => s.d?.quadros), cenas = usar(s => s.d?.linha.cenas), ev = usar(s => s.evolucao), [tx, setTx] = useState(null), Q = QUADRO
  useEffect(() => { if (!at) return setTx(null); let ok = true; new T.TextureLoader().load(at.url, t => { t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; ok ? setTx(t) : t.dispose() }); return () => { ok = false } }, [at?.url])
  const n = at?.n || 0, passo = Math.min(.86, (Q.w - .3) / Math.max(1, n)), larg = passo * n, cw = Math.min(.72, passo - .06), cartoes = useMemo(() => { if (!tx || !cenas) return []; return Array.from({ length: n }, (_, i) => { const g = new T.PlaneGeometry(cw, cw * 16 / 9), uv = g.attributes.uv, c = i % at.cols, l = Math.floor(i / at.cols), R = Math.ceil(n / at.cols); for (let k = 0; k < 4; k++) uv.setXY(k, (c + uv.getX(k)) / at.cols, 1 - (l + 1 - uv.getY(k)) / R); return g }) }, [tx, n, cenas])
  const nomes = useMemo(() => { const t = tela(2048, 100); (cenas || []).forEach((c, i) => { const p = 2048 / Math.max(1, n), x = p * i + p / 2; escrever(t.x, String(i + 1), x, 44, 40, '#c8322a', 800, 0, 1, 'center'); let s = 26; t.x.font = `600 ${s}px "Rubik Variable"`; while (s > 14 && t.x.measureText(c.rotulo || c.nome).width > p - 8) { s--; t.x.font = `600 ${s}px "Rubik Variable"` } escrever(t.x, c.rotulo || c.nome, x, 84, s, '#22282b', 600, 0, 1, 'center') }); return t.t }, [cenas, n])
  // fileira de ganchos: cinco presos e um viajando de mão em mão
  const I = useMemo(() => (ev?.registros || []).filter(r => r.estado !== 'aplicado' && r.area === 'roteiro').slice(0, 12), [ev]), T_ = useMemo(() => I.map(d => { const t = tela(460, 310); pintarIdeia(t.x, d); t.t.needsUpdate = true; return t.t }), [I]), S = useRef([0, 1, 2, 3, 4, 5]), pl = useRef([]), mv = useRef(), ant = useRef({ alvo: 0, onde: '' }), qa = useMemo(() => new T.Quaternion(), []), e = useMemo(() => new T.Euler(), [])
  useFrame((_, dt) => {
    const C = mundo.carta, G = mv.current; if (!G || !T_.length) return; dt = Math.min(dt, .06)
    if (C.alvo !== ant.current.alvo) { S.current[ant.current.alvo] = (C.n + 5) % T_.length; ant.current.alvo = C.alvo; C.onde = 'mesa' }
    pl.current.forEach((m, i) => { if (!m) return; m.visible = !(i === C.alvo && C.n > 0); const t = T_[S.current[i] % T_.length]; if (m.children[0].material.map !== t) { m.children[0].material.map = t; m.children[0].material.needsUpdate = true } })
    const nt = T_[(C.n + 5) % T_.length], fr = G.children[0]; if (fr.material.map !== nt) { fr.material.map = nt; fr.material.needsUpdate = true }
    let k = 18; const quem = C.onde === 'bix' || C.onde === 'tony' ? mundo.atores[C.onde] : null; G.visible = C.n > 0 && !(C.onde === 'lixo' && mundo.t - C.cai > 1.2)
    if (quem?.pronto) { w.copy(quem.mao.l).add(quem.mao.r).multiplyScalar(.5); w.x += Math.sin(quem.yaw) * .05; w.z += Math.cos(quem.yaw) * .05; w.y += .10; qa.setFromEuler(e.set(-.10, quem.yaw, 0)); k = 40; if (quem.passo?.faz === 'colar') { w.copy(quem.mao.r); w.z -= .05; qa.setFromEuler(e.set(0, 0, 0)) } }
    else if (C.onde === 'quadro') { w.set(...ganchoPos(C.alvo)); w.z = Q.z + .09; qa.setFromEuler(e.set(0, 0, 0)) }
    else if (C.onde === 'lixo') { w.set(LIXO[0], .45, LIXO[1]); qa.setFromEuler(e.set(1.2, 2, .8)); k = 5 }
    else { w.set(MESA_IDEIAS[0] + .3, .84, MESA_IDEIAS[1] - .3); qa.setFromEuler(e.set(-Math.PI / 2, 0, .3)) }
    G.position.lerp(w, 1 - Math.exp(-k * dt)); G.quaternion.slerp(qa, 1 - Math.exp(-k * .7 * dt)); G.scale.setScalar(sm(G.scale.x, C.onde === 'lixo' ? .35 : 1, 5, dt))
  })
  const cartao = <><mesh><planeGeometry args={[CARTAO.w, CARTAO.h]} /><meshStandardMaterial roughness={.9} color="#fff" /></mesh><mesh position={[0, 0, -.006]}><boxGeometry args={[CARTAO.w, CARTAO.h, .008]} /><meshStandardMaterial color="#e9dfc8" /></mesh></>
  return <group>
    {tx && cartoes.map((g, i) => <group key={i} position={[Q.x - larg / 2 + passo * (i + .5), Q.y + 1.23 + cw * 8 / 9, Q.z + .085]} rotation-z={((i * 7) % 5 - 2) * .008}><mesh geometry={g}><meshStandardMaterial map={tx} roughness={.85} emissiveMap={tx} emissive="#fff" emissiveIntensity={.25} /></mesh><mesh position={[0, cw * 8 / 9 - .03, .012]}><boxGeometry args={[.05, .05, .02]} /><meshStandardMaterial color={['#d8473f', '#e2a23c', '#2f7f78'][i % 3]} /></mesh></group>)}
    {n > 0 && <mesh position={[Q.x, Q.y + 1.06, Q.z + .072]}><planeGeometry args={[larg, larg * 100 / 2048]} /><meshBasicMaterial map={nomes} transparent toneMapped={false} /></mesh>}
    {[0, 1, 2, 3, 4, 5].map(i => <group key={i} ref={o => { pl.current[i] = o }} position={[ganchoPos(i)[0], ganchoPos(i)[1], Q.z + .085]} rotation-z={((i * 5) % 4 - 1.5) * .015}>{cartao}</group>)}
    <group ref={mv} position={[MESA_IDEIAS[0] + .3, .84, MESA_IDEIAS[1] - .3]}>{cartao}</group>
  </group>
}

// Mural de evolução, na passagem central: o que entrou no canal e o que está na fila.
export function pintarEvolucao(x, W, H, ev) {
  caixa(x, 0, 0, W, H, 0, '#fff8e8'); caixa(x, 0, 0, W, 150, 0, '#c8322a'); escrever(x, 'EVOLUÇÃO DO CANAL', 48, 104, 78, '#fff', 900); escrever(x, ev ? `${ev.registros.filter(r => r.estado === 'aplicado').length} melhorias aplicadas` : '', W - 48, 100, 46, '#ffe2c4', 700, 0, 1, 'right')
  if (!ev) return; const cw = (W - 48 * 2 - 40) / 3
  Object.keys(AREA_NOME).forEach((a, i) => {
    const X = 48 + i * (cw + 20), L = ev.registros.filter(r => r.area === a), ap = L.filter(r => r.estado === 'aplicado').slice(0, 4), id = L.filter(r => r.estado !== 'aplicado').slice(0, 2); caixa(x, X, 182, cw, H - 220, 20, '#f3e6c8'); caixa(x, X, 182, cw, 74, 20, AREA_COR[a]); escrever(x, AREA_NOME[a], X + 24, 234, 46, '#fff', 800)
    let y = 306; for (const r of [...ap, ...id]) { const f = r.estado === 'aplicado'; caixa(x, X + 20, y - 30, 12, 62, 5, f ? '#3f8f5a' : '#e2a23c'); const b = escrever(x, r.titulo, X + 46, y, 32, '#2a2320', 700, cw - 62, 2); escrever(x, f ? (r.versao?.startsWith('Vers') ? r.versao.split(',')[0] : 'aplicado') : 'ideia, espera aprovação', X + 46, b + 32, 25, f ? '#3f7f58' : '#9a6414', 650, cw - 76, 1); y = b + 80 }
  })
}
export function MuralEvolucao() {
  const ev = usar(s => s.evolucao), t = useMemo(() => tela(1580, 1020), []), b = useMemo(() => obra(o => { const M = MURAL; o.cx('#7a4a2b', 0, M.y - .1, -.09, M.w + .24, M.h + .2, .12); for (const s of [-1, 1]) { o.cx('#5a3520', s * (M.w / 2 - .3), 0, -.12, .16, M.y + .3, .16); o.cx('#5a3520', s * (M.w / 2 - .3), 0, .1, .14, .08, 1.1) } o.cx('#e2a23c', 0, M.y + M.h + .1, -.09, M.w + .34, .08, .22, { m: 'liso' }) }), [])
  useEffect(() => { document.fonts.ready.then(() => { pintarEvolucao(t.x, 1580, 1020, ev); t.t.needsUpdate = true }) }, [ev])
  return <group position={[MURAL.x, 0, MURAL.z]}><primitive object={b} /><mesh position={[0, MURAL.y + MURAL.h / 2, 0]}><planeGeometry args={[MURAL.w, MURAL.h]} /><meshStandardMaterial map={t.t} emissiveMap={t.t} emissive="#fff" emissiveIntensity={.45} roughness={.9} /></mesh></group>
}

// ---------------------------------------------------------------- oficina
const EMOS = Object.keys(EMO), NOME_EMO = { neutro: 'neutro', feliz: 'feliz', bravo: 'bravo', surpreso: 'surpreso', desconfiado: 'desconfiado', cansado: 'cansado', convencido: 'convencido', panico: 'pânico' }
const ARAME = new T.MeshBasicMaterial({ color: '#7fe3ea', wireframe: true, transparent: true, opacity: .5 })
export function Giratoria() {
  const L = Object.keys(PROVADOR), [i, setI] = useState(0), [m, setM] = useState(null), g = useRef(), disco = useRef(), rel = useRef({ t: 0, e: 0, ph: 0 }), t = useMemo(() => tela(1120, 700), [])
  useEffect(() => { let ok = true; pegar(L[i]).then(j => { if (!ok) return; const a = montar(j), fio = montar(j, ARAME); fio.raiz.traverse(o => { o.castShadow = false }); rel.current = { t: 0, e: -1, ph: 0 }; setM({ j, a, fio }) }); return () => { ok = false } }, [i])
  useFrame((_, dt) => {
    dt = Math.min(dt, .06); disco.current.rotation.y += dt * .55; if (!m) return; const r = rel.current; r.t += dt; const T0 = 1.7, fim = 15.5, { a, fio, j } = m, O = a.O
    fio.raiz.visible = r.t < T0 + .5; a.raiz.visible = r.t > T0 * .6; const s = Math.min(1, r.t / .5) * Math.min(1, Math.max(0, (fim - r.t) / .3)); g.current.scale.setScalar(Math.max(.001, s * (1 + .08 * Math.sin(Math.min(1, r.t / .5) * Math.PI))))
    const e = Math.max(0, Math.floor((r.t - T0) / 1.7)) % EMOS.length, k = (r.t - T0) / 1.7 % 1, emo = r.t < T0 ? 'neutro' : EMOS[e]; rostoEm(a, j, emo, r.t % 2.9 < .12 ? 3 : 0)
    // cada expressão vem com uma atitude do corpo
    const P = { neutro: [.05, .08, .2], feliz: [1.2, .5, 1.0], bravo: [.35, .35, 1.5], surpreso: [1.5, .45, .9], desconfiado: [.6, .02, 1.5], cansado: [.12, .02, .1], convencido: [.2, .5, 1.75], panico: [2.0, .35, .8] }[emo], kk = 1 - Math.exp(-9 * dt), bal = emo === 'panico' ? Math.sin(r.t * 22) * .12 : Math.sin(r.t * 3) * .03
    r.p = (r.p || [0, 0, 0]).map((x, n) => x + (P[n] - x) * kk); for (const M of [a, fio]) for (const [sd, sg] of [['l', 1], ['r', -1]]) { M.O['upperarm_' + sd].rotation.set(-r.p[0] - bal, 0, sg * r.p[1]); M.O['lowerarm_' + sd].rotation.x = -r.p[2] }
    const inc = { cansado: .3, bravo: .12, surpreso: -.14, convencido: -.12, panico: -.06 }[emo] || 0; r.i = (r.i || 0) + (inc - (r.i || 0)) * kk; for (const M of [a, fio]) { M.O.spine_02.rotation.x = r.i * .6; M.O.Head.rotation.set(r.i * .8, 0, emo === 'desconfiado' ? .14 : 0); M.O.pelvis.position.y = M.O.pelvis.userData.p0.y }
    if (r.e !== emo) { r.e = emo; const x = t.x; caixa(x, 0, 0, 1120, 700, 0, '#0f2328'); escrever(x, 'EM TESTE', 48, 84, 44, '#6fc3d9', 700); escrever(x, PROVADOR[L[i]], 48, 176, 84, '#fbf1dd', 900, 1020, 1); escrever(x, `Malha: ${Math.round(j.parts.reduce((n, p) => n + p.i, 0) / 3).toLocaleString('pt-BR')} triângulos em 15 ossos`, 48, 244, 38, '#9fb7b4', 500); escrever(x, 'Expressões', 48, 336, 40, '#fbf1dd', 700); EMOS.forEach((n, z) => { const X = 48 + (z % 4) * 258, Y = 366 + Math.floor(z / 4) * 104, on = n === emo; caixa(x, X, Y, 242, 86, 14, on ? '#e2633a' : '#1a383e'); escrever(x, NOME_EMO[n], X + 121, Y + 56, 36, on ? '#fff' : '#b3c4bf', on ? 800 : 500, 0, 1, 'center') }); escrever(x, `Altura ${j.height.toFixed(2).replace('.', ',')} m`, 48, 640, 40, '#f4b942', 700); t.t.needsUpdate = true }
    if (r.t > fim || mundo.giro.pede && r.t > 7) { mundo.giro.pede = false; r.t = 0; setM(null); setI((i + 1) % L.length) }
  })
  return <>
    <mesh position={[GIRO.x, 2.1, 2.165]}><planeGeometry args={[3.36, 2.1]} /><meshBasicMaterial map={t.t} toneMapped={false} /></mesh>
    <group ref={disco} position={[GIRO.x, .12, GIRO.z]}><mesh position={[0, .03, 0]} receiveShadow><cylinderGeometry args={[GIRO.r, GIRO.r, .06, 40]} /><meshStandardMaterial color="#3d6f74" roughness={.5} /></mesh>{[0, 1, 2, 3].map(k => <mesh key={k} position={[Math.sin(k * 1.571) * .95, .064, Math.cos(k * 1.571) * .95]} rotation-y={k * 1.571}><boxGeometry args={[.1, .01, .4]} /><meshStandardMaterial color="#f4b942" /></mesh>)}<group ref={g} position={[0, .06, 0]}>{m && <><primitive object={m.a.raiz} /><primitive object={m.fio.raiz} /></>}</group></group>
  </>
}

// Teste de física: o halter sobe, a trava solta, ele cai com gravidade de verdade, afunda a areia e quica.
export function Fisica() {
  const h = useRef(), areia = useRef(), cabo = useRef(), alav = useRef(), s = useRef({ y: .45, vy: 0, a: 0, va: 0, amassa: 0, solto: false }), pts = useRef(), N = 40
  const halter = useMemo(() => obra(o => { o.cil('#c0c8cb', 0, -.35, 0, .035, .70, { rz: 0, n: 12, m: 'metal' }); for (const k of [-1, 1]) { o.cil('#39464c', 0, k * .30 - .05, 0, .20, .10, { n: 8 }); o.cil('#e2633a', 0, k * .40 - .035, 0, .15, .07, { n: 8 }) } }), []), P = useMemo(() => Array.from({ length: N }, () => ({ p: new T.Vector3(0, -5, 0), v: new T.Vector3() })), []), M = useMemo(() => new T.Matrix4(), [])
  useFrame((_, dt) => {
    dt = Math.min(dt, .05); const p = mundo.prova, S = s.current, chaoY = .42
    if (p.fase === 'sobe') { S.solto = false; S.y = Math.min(2.45, S.y + dt * .95); S.vy = 0; S.a = sm(S.a, 0, 6, dt); S.amassa = sm(S.amassa, 0, 2, dt); if (S.y >= 2.44) p.fase = 'pronto' }
    else if (p.fase === 'pronto') { S.y = 2.45 }
    else { if (!S.solto) { S.solto = true; S.va = .8 } const passo = dt / 4; for (let i = 0; i < 4; i++) { S.vy -= 9.8 * passo; S.y += S.vy * passo; S.a += S.va * passo; const baixo = chaoY - S.amassa * .16; if (S.y < baixo) { S.y = baixo; if (S.vy < -1) { S.amassa = Math.min(1, S.amassa + -S.vy / 7); P.forEach((g, n) => { const a = n * 2.4, f = .6 + (n % 7) * .22; g.p.set(PROVA.x + Math.cos(a) * .25, .34, PROVA.z + Math.sin(a) * .2); g.v.set(Math.cos(a) * f, 1.1 + (n % 5) * .45, Math.sin(a) * f).multiplyScalar(-S.vy / 6) }) } S.vy = S.vy < -1 ? -S.vy * .26 : 0; S.va *= .5 } } }
    h.current.position.set(PROVA.x, S.y, PROVA.z); h.current.rotation.set(0, S.a * .6, Math.PI / 2 + S.a * .10); p.y = S.y; areia.current.scale.set(1 + S.amassa * .06, 1 - S.amassa * .42, 1 + S.amassa * .06)
    const topo = 2.96, fio = S.solto ? 2.62 : S.y + .04; cabo.current.scale.y = Math.max(.05, topo - fio); cabo.current.position.set(PROVA.x, (topo + fio) / 2, PROVA.z); alav.current.rotation.x = sm(alav.current.rotation.x, p.fase === 'solta' ? .55 : -.45, 14, dt)
    P.forEach((g, n) => { if (g.p.y > .03) { g.v.y -= 9.8 * dt; g.p.addScaledVector(g.v, dt); if (g.p.y < .03) g.p.y = .03 } M.makeTranslation(g.p.x, g.p.y, g.p.z); pts.current.setMatrixAt(n, M) }); pts.current.instanceMatrix.needsUpdate = true
  })
  return <>
    <group ref={h}><primitive object={halter} /></group><mesh ref={cabo}><boxGeometry args={[.025, 1, .025]} /><meshStandardMaterial color="#22282b" /></mesh>
    <group position={[PROVA.x, .10, PROVA.z]} ref={areia}><mesh position={[0, .15, 0]} castShadow receiveShadow><boxGeometry args={[1.25, .30, .95]} /><meshStandardMaterial color="#d9b36a" roughness={1} /></mesh><mesh position={[0, .15, 0]}><boxGeometry args={[1.27, .08, .97]} /><meshStandardMaterial color="#c8583a" /></mesh></group>
    <instancedMesh ref={pts} args={[undefined, undefined, N]} frustumCulled={false}><boxGeometry args={[.05, .05, .05]} /><meshStandardMaterial color="#e3c07d" /></instancedMesh>
    <group ref={alav} position={[ALAVANCA[0], .92, ALAVANCA[2]]}><mesh position={[0, .11, 0]}><boxGeometry args={[.04, .26, .04]} /><meshStandardMaterial color="#aeb8bc" metalness={.7} roughness={.35} /></mesh><mesh position={[0, .26, 0]}><sphereGeometry args={[.06, 14, 10]} /><meshStandardMaterial color="#d8473f" /></mesh></group>
  </>
}

// ---------------------------------------------------------------- ilha: monitores das mesas, caixas de som e selo
export function Ilha() {
  const a = useMemo(() => tela(512, 288), []), b = useMemo(() => tela(512, 288), []), r = useRef(0), cones = useRef([]), selo = useRef(), nivel = useRef(0)
  useFrame((_, dt) => {
    const d = usar.getState().d, E = d?.medidas?.energia || [], q = (video.currentTime || 0) * 24, n = d?.linha.quadros || 1, e = E.length ? Math.min(1, E[Math.min(E.length - 1, Math.floor(q / (d.medidas.passo || 1)))] / 8) : .3; nivel.current = sm(nivel.current, e, 8, dt)
    cones.current.forEach((o, i) => o && o.scale.setScalar(1 + Math.max(0, Math.sin(mundo.t * 26 + i)) * .07 * nivel.current)); const k = mundo.t - mundo.selo; if (selo.current) { selo.current.visible = mundo.selo > 0 && k < 9; selo.current.position.y = .935 }
    r.current -= dt; if (r.current > 0) return; r.current = .14
    let x = a.x; caixa(x, 0, 0, 512, 288, 0, '#14262a'); const c = d?.linha.cenas || [], i = c.findIndex(z => q >= z.ini && q < z.fim); caixa(x, 8, 8, 300, 150, 6, '#0b1719'); for (let l = 0; l < 4; l++) c.forEach((z, j) => { const X = 12 + z.ini / n * 488, w = Math.max(2, (z.fim - z.ini) / n * 488 - 2); if ((j + l) % (l + 1) === 0) caixa(x, X, 174 + l * 27, w, 21, 3, j === i ? '#e2633a' : ['#2f7f78', '#3f7fb8', '#b8741a', '#7a57b8'][l]) }); x.fillStyle = '#fff'; x.fillRect(12 + q / n * 488, 166, 3, 118); E.slice(0, 280).forEach((v_, j) => { x.fillStyle = '#4fb3a5'; const h = Math.min(130, v_ * 9); x.fillRect(14 + j * 290 / Math.min(280, E.length), 152 - h, 1.2, h) }); a.t.needsUpdate = true
    x = b.x; caixa(x, 0, 0, 512, 288, 0, '#14262a'); for (let j = 0; j < 24; j++) { const h = 20 + 230 * nivel.current * (.35 + .65 * Math.abs(Math.sin(mundo.t * (3 + j * .37) + j * 1.7))); for (let z = 0; z < h; z += 14) caixa(x, 16 + j * 20.4, 270 - z, 15, 10, 2, z > 190 ? '#ff5a4d' : z > 130 ? '#f4b942' : '#4fd39a') } b.t.needsUpdate = true
  })
  const mesa = (x, z, g, t, s) => <group position={[x, 0, z]} rotation-y={g * Math.PI / 180}>{[-s, s].map((p, i) => <mesh key={i} position={[p, 1.23, .965]} rotation-y={Math.PI}><planeGeometry args={[.86, .46]} /><meshBasicMaterial map={(i ? b : t).t} toneMapped={false} /></mesh>)}</group>
  return <>{mesa(6.75, -9.3, 52, a, .52)}{mesa(13.35, -9.3, -52, a, .62)}
    {[-1, 1].map((s, i) => <group key={s} position={[10 + s * 4.55, 0, -11.75]} rotation-y={-s * .5}>{[[.42, .26], [1.0, .26], [1.55, .15]].map(([y, r_], j) => <mesh key={j} ref={o => { cones.current[i * 3 + j] = o }} position={[0, y, .335]} rotation-x={Math.PI / 2}><cylinderGeometry args={[r_, r_ * .45, .05, 22]} /><meshStandardMaterial color="#3a4a50" roughness={.6} /></mesh>)}</group>)}
    <mesh ref={selo} visible={false} position={[PEDESTAL[0], .935, PEDESTAL[2]]} rotation-x={-Math.PI / 2}><ringGeometry args={[.07, .10, 24]} /><meshBasicMaterial color="#c8322a" /></mesh></>
}
