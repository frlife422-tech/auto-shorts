import { useEffect, useMemo, useRef, useState } from 'react'
import { useFrame } from '@react-three/fiber'
import * as T from 'three'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import { Obra, tela, escrever, caixa } from './bloco.js'
import { AREA, TELAO, SET } from './planta.js'
import { CALC, TEMPO } from './cidade.js'
import { feixe, cone, contato } from './materiais.js'
import { pegar, montar, rostoEm, LISO, EMO } from './Boneco.jsx'
import { Morador } from './Moradores.jsx'
import { mundo } from './mundo.js'
import { ESTRELAS } from '../equipe.js'
import { usar, video } from '../loja.js'

const obra = f => { const o = new Obra(); f(o); return o.grupo() }, SOL = '#e2a23c', ESC = '#22343a', CREME = '#fbf1dd'
const placa = (w, h, f) => { const t = tela(w, h); f(t.x, w, h); t.t.needsUpdate = true; return t.t }
const Placa = ({ t, w, h, brilho = .55, ...p }) => <mesh {...p}><planeGeometry args={[w, h]} /><meshStandardMaterial map={t} emissiveMap={t} emissive="#fff" emissiveIntensity={brilho} roughness={.7} /></mesh>
// Construção que sobe do chão quando o nível abre.
function Sobe({ children, atraso = 0 }) { const g = useRef(), t0 = useRef(null); useFrame(() => { t0.current ??= mundo.t; const k = Math.min(1, Math.max(0, (mundo.t - t0.current - atraso) / 1.1)), s = 1 - (1 - k) ** 3 + Math.sin(k * Math.PI) * .06; g.current.scale.y = Math.max(.001, k >= 1 ? 1 : s); g.current.visible = k > 0 }); return <group ref={g} visible={false}>{children}</group> }

// ---------------------------------------------------------------- nível 2
const SD = { x0: -11, x1: 1, z0: -19.4, z1: -13.95, y: 6.7 }                     // sala de direção, atrás e acima do set
function SalaDirecao() {
  const g = useMemo(() => obra(o => {
    const { x0, x1, z0, z1, y } = SD, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, w = x1 - x0, d = z1 - z0
    for (const x of [x0 + .3, cx, x1 - .3]) for (const z of [z0 + .3, z1 - .3]) { o.cx('#39464c', x, CALC, z, .3, y - CALC, .3, { m: 'metal' }); o.cx('#8f9aa0', x, CALC, z, .7, .12, .7) } o.cx('#2b3a40', cx, y - .34, cz, w + .3, .34, d + .3); o.cx(SOL, cx, y - .2, z1 + .16, w + .36, .12, .06, { m: 'liso' })
    for (let i = 0; i < 16; i++) o.cx(['#a5683f', '#9a5f38', '#b07246'][i % 3], x0 + w * (i + .5) / 16, y, cz, w / 16 - .012, .02, d - .1, { r: 0 })
    o.cx('#31474e', cx, y, z0 + .06, w, 2.9, .12); for (let i = 0; i < 6; i++) o.cx(['#3d6f74', '#d9653b', '#28474d'][i % 3], x0 + 1 + i * 2, y + .9, z0 + .15, 1.7, 1.5, .08, { r: .05 })
    for (let i = 0; i <= 6; i++) o.cx('#1f2a2e', x0 + w * i / 6, y, z1 - .04, .09, 2.9, .09, { m: 'metal' }); for (const s of [x0 + .04, x1 - .04]) for (const z of [z0 + .1, cz, z1 - .1]) o.cx('#1f2a2e', s, y, z, .09, 2.9, .09, { m: 'metal' }); for (const yy of [y, y + 2.82]) { o.cx('#1f2a2e', cx, yy, z1 - .04, w, .09, .1, { m: 'metal' }); for (const s of [x0 + .04, x1 - .04]) o.cx('#1f2a2e', s, yy, cz, .1, .09, d, { m: 'metal' }) }
    o.cx('#bfe6ea', cx, y + .1, z1 - .04, w - .1, 2.7, .03, { m: 'vidro', r: 0 }); for (const s of [x0 + .04, x1 - .04]) o.cx('#bfe6ea', s, y + .1, cz, .03, 2.7, d - .1, { m: 'vidro', r: 0 })
    for (let i = 0; i < 7; i++) o.cx('#e2633a', cx, y + 2.94, z0 + .3 + i * (d - .6) / 6, w + .5, .14, .12)                  // cobertura em ripas: dá para ver dentro
    o.cx('#a9713f', -5, y, -14.75, 7.2, .78, .7); o.cx(SOL, -5, y + .78, -14.75, 7.4, .05, .8, { m: 'liso' }); for (const x of [-7.9, -6.2, -4.4, -2.4]) { o.cx('#15191c', x, y + .83, -14.62, .1, .1, .1); o.cx('#101a1d', x, y + .92, -14.6, 1.05, .6, .07) } for (const x of [-7.0, -3.2]) { o.cil('#22282b', x, y + .02, -16.5, .26, .08, { n: 14 }); o.cil('#8f9aa0', x, y + .1, -16.5, .04, .36, { n: 8, m: 'metal' }); o.cx('#c8583a', x, y + .46, -16.5, .6, .1, .56, { r: .05 }); o.cx('#c8583a', x, y + .5, -16.78, .6, .6, .1, { r: .05 }) }
    // escada externa
    for (let i = 0; i < 20; i++) o.cx(i % 2 ? '#8f9aa0' : '#7b868c', x1 + .75, CALC + (i + 1) * (y - CALC) / 20 - .09, z0 + .2 + i * .26, 1.1, .09, .3, { r: 0, m: 'metal' }); for (const s of [.18, 1.32]) { const L = Math.hypot(5.0, y); o.cx('#1f2a2e', x1 + s, y / 2 + .55, z0 + 2.7, .07, .07, L, { rx: -Math.atan2(y, 5.0), r: 0, m: 'metal' }); o.cx('#1f2a2e', x1 + s, y / 2 - .25, z0 + 2.7, .07, .22, L, { rx: -Math.atan2(y, 5.0), r: 0, m: 'metal' }) }
  }), [])
  const t = useMemo(() => placa(1400, 170, (x, w, h) => { caixa(x, 0, 0, w, h, 0, '#c8322a'); escrever(x, 'SALA DE DIREÇÃO', w / 2, 124, 116, CREME, 900, 0, 1, 'center') }), []), V = useMemo(() => { const v = new T.VideoTexture(video); v.colorSpace = T.SRGBColorSpace; return v }, [])
  return <><primitive object={g} /><Placa t={t} w={4.6} h={.56} position={[-5, SD.y + 2.55, SD.z1 + .04]} />{[-7.9, -6.2, -4.4, -2.4].map((x, i) => <group key={x}><mesh position={[x, SD.y + 1.22, -14.64]} rotation-y={Math.PI}><planeGeometry args={[.98, .53]} /><meshBasicMaterial color={['#2f6a70', '#e2633a', '#4fb3a5', '#f4b942'][i]} toneMapped={false} /></mesh><mesh position={[x, SD.y + 1.22, -14.645]} rotation-y={Math.PI}><planeGeometry args={[.29, .51]} /><meshBasicMaterial map={V} toneMapped={false} /></mesh></group>)}<pointLight position={[-5, SD.y + 2.4, -16.6]} intensity={22} distance={9} decay={1.7} color="#ffdcae" /></>
}
// Grua motorizada: a base fica fora do caminho de todo mundo e o braço acompanha o ator por cima.
function Grua() {
  const giro = useRef(), braco = useRef(), cab = useRef(), alvo = useRef(new T.Vector3(-5, 1.2, -5)), B = [2.55, 0, -7.4], V = useMemo(() => new T.Vector3(), [])
  const base = useMemo(() => obra(o => { o.cx('#22282b', 0, .1, 0, 1.3, .22, 1.3); for (const a of [-1, 1]) for (const b of [-1, 1]) o.cil('#15191c', a * .52, .1, b * .5, .14, .1, { rz: Math.PI / 2, n: 14 }); o.cil('#e2633a', 0, .3, 0, .26, .3, { n: 18 }); o.cil('#39464c', 0, .5, 0, .14, 3.0, { n: 14, m: 'metal' }); o.cil(SOL, 0, 3.45, 0, .22, .16, { n: 18, m: 'liso' }) }), [])
  const arm = useMemo(() => obra(o => { for (const s of [-.13, .13]) { o.cx('#e2633a', s, -.05, 1.9, .05, .1, 6.6, { r: 0 }); o.cx('#e2633a', s, .25, 1.9, .05, .07, 6.6, { r: 0 }) } for (let i = 0; i < 11; i++) { o.cx('#c9552f', 0, -.03, -1.2 + i * .62, .3, .05, .05, { r: 0 }); for (const s of [-.13, .13]) o.cx('#c9552f', s, 0, -1.2 + i * .62, .045, .3, .05, { r: 0 }) }; o.cx('#22282b', 0, -.3, -1.35, .55, .6, .5); o.cx('#39464c', 0, -.36, -1.7, .6, .5, .25, { m: 'metal' }) }), [])
  const cam = useMemo(() => obra(o => { o.cx('#15191c', 0, -.12, 0, .1, .3, .1); o.cx('#22282b', 0, -.52, 0, .32, .36, .58); o.cil('#15191c', 0, -.36, .38, .12, .2, { rx: Math.PI / 2, n: 16 }); o.cil('#6fc3d9', 0, -.33, .49, .09, .02, { rx: Math.PI / 2, n: 16, m: 'luz' }); o.cx('#ff3b2f', .17, -.24, .1, .01, .05, .05, { m: 'luz', r: 0 }) }), [])
  useFrame((_, dt) => {
    dt = Math.min(dt, .06); const a = mundo.atores[mundo.set.ator]; if (a) alvo.current.lerp(V.set(a.x, a.y + 1.2, a.z), 1 - Math.exp(-1.6 * dt)); const t = mundo.t, g = Math.atan2(-6 - B[0], -4.3 + Math.sin(t * .17) * 2.2 - B[2])
    giro.current.rotation.y = g; const e = .10 + Math.sin(t * .23) * .07; braco.current.rotation.x = -e; cab.current.rotation.x = e; cab.current.parent.updateWorldMatrix(true, false); V.copy(alvo.current); cab.current.parent.worldToLocal(V); cab.current.rotation.y = 0; cab.current.children[0].rotation.set(0, 0, 0); cab.current.children[0].lookAt(alvo.current.x, alvo.current.y + .0, alvo.current.z)
  })
  return <group position={B}><primitive object={base} /><group ref={giro} position={[0, 3.6, 0]}><group ref={braco}><primitive object={arm} /><group position={[0, -.05, 5.15]}><group ref={cab}><primitive object={cam} /></group></group></group></group></group>
}
// Asas do telão: com elas a parede da ilha vira uma tela panorâmica.
function Panorama() {
  const d = usar(s => s.d), at = d?.quadros, [tx, setTx] = useState(null), L = useMemo(() => tela(1280, 760), []), R = useMemo(() => tela(1280, 760), [])
  useEffect(() => { if (!at) return; let on = true; const i = new Image(); i.onload = () => on && setTx(i); i.src = at.url; return () => { on = false } }, [at?.url])
  useEffect(() => {
    for (const t of [L, R]) caixa(t.x, 0, 0, 1280, 760, 0, '#0f2328'); if (!d) return; const x = L.x; escrever(x, 'CENAS', 40, 84, 58, '#f4b942', 900)
    if (tx && at) { const n = at.n, W = tx.width / at.cols, H = tx.height / Math.ceil(n / at.cols), c = Math.ceil(n / 2), w = Math.min(190, 1200 / c - 14), h = w * H / W, hh = Math.min(h, 300), ww = hh * W / H; for (let i = 0; i < n; i++) { const X = 40 + (i % c) * (1200 / c), Y = 120 + Math.floor(i / c) * 318; x.drawImage(tx, (i % at.cols) * W, Math.floor(i / at.cols) * H, W, H, X, Y, ww, hh); caixa(x, X, Y, 42, 42, 8, '#e2633a'); escrever(x, String(i + 1), X + 21, Y + 31, 28, '#fff', 800, 0, 1, 'center') } }
    const y = R.x, E = d.medidas?.energia || [], mx = Math.max(6, ...E); escrever(y, 'RITMO DA EDIÇÃO', 40, 84, 58, '#f4b942', 900); y.beginPath(); y.moveTo(40, 420); E.forEach((v, k) => y.lineTo(40 + k / Math.max(1, E.length - 1) * 1200, 420 - Math.min(1, v / mx) * 290)); y.lineTo(1240, 420); y.fillStyle = '#4fb3a5'; y.fill()
    const N = [['cenas', d.linha.cenas.length], ['segundos', Math.round((d.linha.quadros || 0) / 24)], ['gastos', 'R$ 0']]; N.forEach(([a, b], i) => { caixa(y, 40 + i * 406, 480, 388, 230, 18, '#1a383e'); escrever(y, String(b), 234 + i * 406, 606, 100, '#fbf1dd', 900, 0, 1, 'center'); escrever(y, a, 234 + i * 406, 672, 44, '#b9cac5', 650, 0, 1, 'center') }); L.t.needsUpdate = R.t.needsUpdate = true
  }, [d, tx])
  const m = useMemo(() => obra(o => { for (const s of [-1, 1]) { const x = s < 0 ? 5.24 : 14.9; o.cx('#141f22', x, 2.0, -10.95, .1, 2.6, 4.2, { r: .03 }); o.cx(SOL, x - s * .02, 4.6, -10.95, .16, .07, 4.3, { m: 'liso' }); o.cx(SOL, x - s * .02, 1.94, -10.95, .16, .06, 4.3, { m: 'liso' }) } }), [])
  return <><primitive object={m} />{[[5.30, L, 1], [14.84, R, -1]].map(([x, t, s]) => <mesh key={x} position={[x, 3.3, -10.95]} rotation-y={s * Math.PI / 2}><planeGeometry args={[4.1, 2.43]} /><meshBasicMaterial map={t.t} toneMapped={false} /></mesh>)}</>
}
function LuzCinema() {
  const c = useMemo(() => cone(.13, 1.15, 5.4), []), m = useMemo(() => ['#ffe2b0', '#bfe0ff', '#ffc98a'].map(x => feixe(x, .3)), []), R = useRef([]), P = [[-11, -7.6, 0], [-7.4, -3.8, 1], [-2.6, -3.8, 0], [1.5, -7.6, 1], [-5, -11.4, 2]]
  useFrame(() => { const g = mundo.set.fase === 'gravando' ? 1 : .55; m.forEach(x => { x.uniforms.f.value += ((.16 + .16 * (mundo.noite || 0)) * g - x.uniforms.f.value) * .05 }); R.current.forEach((o, i) => { if (!o) return; const [x, z] = P[i]; o.rotation.set((-6.6 - z) * -.055 + Math.sin(mundo.t * .4 + i) * .03, 0, (-5 - x) * .055 + Math.cos(mundo.t * .33 + i) * .03) }) })
  return P.map(([x, z, k], i) => <mesh key={i} ref={o => { R.current[i] = o }} geometry={c} material={m[k]} position={[x, 5.58, z]} renderOrder={6} />)
}
// Estante dos objetos em cena: só entra o que os roteiros em Blender usam de verdade.
const PROPS = {
  sabre: p => { p.cil('#39464c', 0, .02, 0, .05, .24, { n: 10, m: 'metal' }); p.cil('#ff5a4d', 0, .26, 0, .035, .5, { n: 10, m: 'luz' }) }, pipoca: p => { p.cil('#d8473f', 0, .02, 0, .14, .34, { r2: .19, n: 14 }); for (let i = 0; i < 12; i++) p.esf('#fff3cf', Math.sin(i * 2.4) * .11, .37 + (i % 3) * .03, Math.cos(i * 2.4) * .11, .05, { n: 6 }) },
  bola: p => { p.esf('#f8f8f4', 0, .18, 0, .17, { n: 18 }); for (let i = 0; i < 10; i++) { const a = i * 2.4, y = 1 - (i + .5) / 5, r = Math.sqrt(Math.max(0, 1 - y * y)); p.esf('#22282b', Math.cos(a) * r * .125, .18 + y * .125, Math.sin(a) * r * .125, .055, { n: 6 }) } }, bandeira: p => { p.cil('#f8f8f4', -.15, .02, 0, .018, .62, { n: 8 }); p.cx('#d8473f', .02, .40, 0, .32, .22, .02, { r: 0 }); p.cx('#8f9aa0', -.15, 0, 0, .2, .04, .2) },
  halter: p => { p.cil('#c0c8cb', 0, .13 - .25 + .0, 0, .03, .5, { rz: Math.PI / 2, n: 10, m: 'metal' }); for (const s of [-1, 1]) p.cil('#2b3236', s * .2, .13 - .07, 0, .13, .14, { rz: Math.PI / 2, n: 6 }) }, cadeira: p => { for (const s of [-1, 1]) { p.cil('#22282b', s * .17, .165, 0, .17, .03, { rz: Math.PI / 2, n: 16 }); p.cx('#c0c8cb', s * .14, .2, -.14, .02, .36, .02, { m: 'metal' }) } p.cx('#2f7fb8', 0, .22, .02, .28, .04, .26); p.cx('#2f7fb8', 0, .25, -.13, .28, .28, .03) },
  telefone: p => { p.cx('#22282b', 0, .02, 0, .2, .4, .04, { rx: -.2 }); p.cx('#9fd4e8', 0, .05, .03, .17, .33, .02, { rx: -.2, m: 'luz', r: 0 }) }, pizza: p => { p.cx('#d9b98a', 0, .02, 0, .5, .06, .5); p.cil('#f2c14e', 0, .08, 0, .2, .03, { n: 16 }) }, apito: p => { p.cil(SOL, 0, .07, 0, .09, .07, { rx: Math.PI / 2, n: 12, m: 'metal' }); p.cx(SOL, .13, .1, 0, .18, .06, .07, { m: 'metal' }) },
}
function Estante() {
  const usados = usar(s => s.evolucao?.nivel?.props) || [], L = usados.filter(k => PROPS[k]).slice(0, 9), g = useMemo(() => obra(o => {
    o.cx('#5a3520', 14.9, 0, 4.95, .08, 2.3, 3.5); for (let k = 0; k < 4; k++) o.cx('#a9713f', 14.68, .1 + k * .7, 4.95, .5, .06, 3.5); for (const z of [3.2, 6.7]) o.cx('#7a4a2b', 14.68, 0, z, .52, 2.3, .07); for (let k = 0; k < 3; k++) o.cx('#ffe2a8', 14.5, .06 + (k + 1) * .7, 4.95, .03, .02, 3.3, { m: 'luz', r: 0 })
    L.forEach((k, i) => o.em(14.66, .16 + (2 - Math.floor(i / 3)) * .7, 3.85 + (i % 3) * 1.1, -Math.PI / 2, PROPS[k]))
  }), [L.join()])
  const t = useMemo(() => placa(900, 120, (x, w, h) => { caixa(x, 0, 0, w, h, 20, '#f4b942'); escrever(x, 'OBJETOS EM CENA', w / 2, 86, 76, '#17343a', 900, 0, 1, 'center') }), []); return <><primitive object={g} /><Placa t={t} w={2.4} h={.32} position={[14.83, 2.5, 4.95]} rotation-y={-Math.PI / 2} /></>
}

// ---------------------------------------------------------------- nível 3: dois anexos ao lado do galpão
const AN = { z0: -12.4, z1: 2.6, w: 10 }, lado = s => s * (15.35 + AN.w / 2)
function Casca({ s, chao, parede, faixa, obras }) {
  const g = useMemo(() => obra(o => {
    const cx = lado(s), cz = (AN.z0 + AN.z1) / 2, d = AN.z1 - AN.z0, w = AN.w, fora = s * (15.35 + w)
    if (obras) { o.cx('#aaa497', cx, CALC, cz, w, .16, d, { r: 0 }); for (let i = 0; i < 4; i++) for (const x of [-4.5, 0, 4.5]) { o.cx('#b9b3a6', cx + x, .1, AN.z0 + .5 + i * (d - 1) / 3, .36, 1.4 + (i + x + 9) % 3 * .5, .36); } for (const x of [-4.5, 4.5]) for (let k = 0; k < 2; k++) o.cx('#8f9aa0', cx + x, .1 + k * 1.1, cz, .06, .06, d, { r: 0, m: 'metal' }); for (let i = 0; i < 6; i++) o.cx('#c98a5a', cx - 2 + (i % 3) * .5, .11 + Math.floor(i / 3) * .2, 0, .44, .19, .9); for (let i = 0; i < 7; i++) { o.cil('#e2633a', cx - 4 + i * 1.33, CALC, AN.z1 + .5, .16, .5, { r2: .03, n: 10 }); o.cil('#fbf1dd', cx - 4 + i * 1.33, .15, AN.z1 + .5, .105, .1, { r2: .08, n: 10 }) } return }
    o.cx('#2a3136', cx, CALC - .02, cz, w + .3, .05, d + .3, { r: 0 }); for (let i = 0; i < 10; i++) for (let k = 0; k < 15; k++) o.cx(chao[(i + k) % chao.length], cx - w / 2 + .5 + i, -.03, AN.z0 + .5 + k, .985, .04, .985, { r: 0 })
    o.cx(parede, cx, 0, AN.z0 - .1, w + .3, 5, .25); o.cx(SOL, cx, 5, AN.z0 - .1, w + .5, .12, .35, { m: 'liso' }); o.cx(parede, fora, 0, cz - 2, .25, 3.4, d - 4); o.cx(SOL, fora, 3.4, cz - 2, .33, .1, d - 4, { m: 'liso' }); o.cx(parede, fora, 0, AN.z1 - 2, .25, .9, 4.1); for (const a of [-1, 1]) o.cx(ESC, cx + a * 3.4, 0, AN.z1, 3.2, .5, .2), o.cx(SOL, cx + a * 3.4, .5, AN.z1, 3.2, .06, .26, { m: 'liso' })
    for (let i = 0; i < 7; i++) o.cx(faixa[i % faixa.length], cx - 4.3 + i * 1.43, .5, AN.z0 + .06, 1.3, 3.2, .07, { r: .05 })
  }), [obras]); return <primitive object={g} />
}
// Captura facial e VFX: rostos em holograma lidos do atlas de verdade, e uma bola mostrando amassa e estica.
function CapturaVFX() {
  const cx = lado(-1), holo = useRef([]), bola = useRef(), somb = useRef(), anel = useRef(), N = ['bix', 'brutus', 'sombrio'], [J, setJ] = useState([]), E = Object.keys(EMO), txt = useMemo(() => tela(700, 130), []), ult = useRef('')
  useEffect(() => { let on = true; Promise.all(N.map(pegar)).then(x => on && setJ(x.map(j => { const t = j.tex.clone(); t.needsUpdate = true; return { j, tex: t } }))); return () => { on = false } }, [])
  const g = useMemo(() => obra(o => {
    for (const [i, x] of [-3.1, 0, 3.1].entries()) { const h = .45; o.cil('#2b3236', cx + x, 0, -9.8, 1.05, h, { n: 28 }); o.cil('#6ff0ff', cx + x, h, -9.8, .95, .03, { n: 28, m: 'luz' }); o.cil('#2b3236', cx + x, h + .03, -9.8, .8, .03, { n: 28 }) }
    o.cil('#39464c', cx, 0, -4.6, 1.5, .1, { n: 30 }); o.cx('#e2633a', cx, .1, -4.6, .5, .44, .5, { r: .06 }); for (let i = 0; i < 7; i++) { const a = Math.PI * (.62 + i * .125) * 2 * .5 + Math.PI * .55; } 
    o.cil('#2b3236', cx + 3.3, 0, -3.2, .95, .12, { n: 24 }); o.cil(SOL, cx + 3.3, .12, -3.2, .8, .02, { n: 24, m: 'liso' }); for (let i = 0; i < 9; i++) o.cx(i % 2 ? CREME : '#22282b', cx + 4.35, .12 + i * .25, -3.2, .05, .24, .1, { r: 0 })
    o.cx('#a9713f', cx - 3.2, 0, -2.6, 2.2, .8, .8); o.cx(SOL, cx - 3.2, .8, -2.6, 2.3, .05, .9, { m: 'liso' }); for (const x of [-.5, .5]) { o.cx('#101a1d', cx - 3.2 + x, .98, -2.5, .9, .56, .06); o.cx('#15191c', cx - 3.2 + x, .85, -2.5, .1, .14, .1); o.cx(x < 0 ? '#4fb3a5' : '#6ff0ff', cx - 3.2 + x, 1.02, -2.54, .82, .48, .02, { m: 'luz', r: 0 }) }
  }), [])
  const arco = useMemo(() => obra(o => { for (let i = 0; i < 9; i++) { const a = -Math.PI / 2 - 1.5 + i * 3 / 8, x = Math.cos(a) * 1.75, z = Math.sin(a) * 1.75; o.cil('#1f2a2e', x, 0, z, .035, 2.2, { n: 8, m: 'metal' }); for (const y of [.9, 1.5, 2.1]) { o.cx('#22282b', x, y, z, .16, .12, .16, { ry: -a + Math.PI / 2 }); o.cx('#6ff0ff', x * .945, y + .03, z * .945, .06, .06, .03, { ry: -a + Math.PI / 2, m: 'luz', r: 0 }) } } }), [])
  useFrame(() => {
    const t = mundo.t, e = Math.floor(t / 1.6) % E.length; holo.current.forEach((h, i) => { if (!h || !J[i]) return; h.position.y = 1.95 + Math.sin(t * 1.3 + i) * .05; h.rotation.y = Math.sin(t * .6 + i * 2) * .35; rostoEm(J[i], J[i].j, E[(e + i * 2) % E.length], t % 2.7 < .1 ? 3 : 0); h.children[0].material.opacity = .82 + .08 * Math.sin(t * 23 + i) })
    const nome = { neutro: 'NEUTRO', feliz: 'FELIZ', bravo: 'BRAVO', surpreso: 'SURPRESO', desconfiado: 'DESCONFIADO', cansado: 'CANSADO', convencido: 'CONVENCIDO', panico: 'PÂNICO' }; const q = N.map((_, i) => nome[E[(e + i * 2) % E.length]]).join('|'); if (q !== ult.current) { ult.current = q; const x = txt.x; x.clearRect(0, 0, 700, 130) }
    const T_ = 1.5, u = (t % T_) / T_, y = 4 * u * (1 - u) * 1.7, c = Math.max(0, 1 - Math.min(u, 1 - u) / .07), v = Math.abs(1 - 2 * u), sy = 1 - .42 * c + .22 * v * (1 - c), R = .3; bola.current.scale.set(1 / Math.sqrt(sy), sy, 1 / Math.sqrt(sy)); bola.current.position.y = .14 + R * sy + y; somb.current.scale.setScalar(1.7 - y * .45); 
  })
  const t = useMemo(() => placa(1400, 150, (x, w, h) => { caixa(x, 0, 0, w, h, 24, '#17343a'); escrever(x, 'CAPTURA FACIAL E VFX', w / 2, 108, 98, '#6ff0ff', 900, 0, 1, 'center') }), [])
  return <><primitive object={g} /><group position={[cx, .0, -4.6]}><primitive object={arco} /></group><Placa t={t} w={5.6} h={.6} brilho={.9} position={[cx, 4.35, AN.z0 + .12]} />
    {J.map(({ tex }, i) => <group key={i} ref={h => { holo.current[i] = h }} position={[cx + (i - 1) * 3.1, 1.95, -9.8]}><mesh renderOrder={7}><planeGeometry args={[1.5, 1.5]} /><meshBasicMaterial map={tex} color="#8ff3ff" transparent opacity={.85} depthWrite={false} side={T.DoubleSide} toneMapped={false} /></mesh><lineSegments><edgesGeometry args={[new T.BoxGeometry(1.7, 1.75, 1.0)]} /><lineBasicMaterial color="#6ff0ff" transparent opacity={.75} toneMapped={false} /></lineSegments></group>)}
    <mesh ref={bola} position={[cx + 3.3, 1, -3.2]} castShadow><sphereGeometry args={[.3, 24, 18]} /><meshStandardMaterial color="#f0892f" roughness={.45} /></mesh><mesh ref={somb} position={[cx + 3.3, .15, -3.2]} rotation-x={-Math.PI / 2} material={contato}><planeGeometry args={[.6, .6]} /></mesh>
    <Morador k="r12" i={41} faz="esperar" pos={[cx - 3.2, -3.55, 0, .012]} semChuva /><Morador k="r02" i={42} faz="conversar" pos={[cx + 1.9, -6.5, -.9, .012]} semChuva />{[-9.6, -3.4].map(z => <pointLight key={z} position={[cx, 3.9, z]} intensity={26} distance={10} decay={1.6} color="#bfeaf2" />)}</>
}
// Hall da Fama: as dez estrelas em pose própria, cada uma no seu pedestal.
const POSE = { cris: [[2.6, .5, .2], [2.6, .5, .2], -.12], leo: [[2.9, .12, .1], [2.9, .12, .1], -.2], ney: [[.5, .6, 1.7], [2.3, .3, 1.1], .15], ferro: [[1.5, .1, .05], [.1, .25, .5], 0], aranha: [[1.45, .1, .3], [.3, .35, 1.2], .12], morcego: [[.2, .3, 1.5], [.2, .3, 1.5], .08], verde: [[.55, .22, 1.5], [.55, .22, 1.5], .1], bruxo: [[2.2, .15, .4], [.2, .2, .5], -.05], sombrio: [[1.35, .3, .5], [.15, .25, .3], 0], kaka: [[2.0, .6, 1.2], [2.0, .6, 1.2], -.08] }
function Estatua({ k, nome, x, y, z, i }) {
  const [j, setJ] = useState(null); useEffect(() => { let on = true; pegar(k).then(q => on && setJ(q)); return () => { on = false } }, [k])
  const m = useMemo(() => {
    if (!j) return null; const a = montar(j), O = a.O, [l, r, c] = POSE[k]; for (const [sd, sg, q] of [['l', 1, l], ['r', -1, r]]) { O['upperarm_' + sd].rotation.set(-q[0], 0, sg * q[1]); O['lowerarm_' + sd].rotation.set(-q[2], 0, 0) } O.Head.rotation.x = c; rostoEm(a, j, { ney: 'panico', verde: 'bravo', morcego: 'desconfiado', sombrio: 'bravo' }[k] || 'feliz', 0)
    // junta o corpo todo: estátua custa dois desenhos
    a.raiz.updateMatrixWorld(true); const L = []; a.raiz.traverse(o => { if (o.isMesh && o.geometry !== j.rosto) { const g = o.geometry.clone().applyMatrix4(o.matrixWorld); L.push(g) } }); const G = new T.Group(), c_ = new T.Mesh(mergeGeometries(L.map(g => { const n = g.attributes.normal; if (n.normalized) { const f = new Float32Array(n.count * 3); for (let q = 0; q < n.count; q++) { f[q * 3] = n.getX(q); f[q * 3 + 1] = n.getY(q); f[q * 3 + 2] = n.getZ(q) } g.setAttribute('normal', new T.BufferAttribute(f, 3)) } return g })), LISO); c_.castShadow = c_.receiveShadow = true; const rosto = O.Head.children.find(o => o.geometry === j.rosto); rosto.applyMatrix4(O.Head.matrixWorld); G.add(c_, rosto); return G
  }, [j])
  const t = useMemo(() => placa(640, 110, (q, w, h) => { caixa(q, 0, 0, w, h, 16, '#f4b942'); escrever(q, nome, w / 2, 78, 62, '#17343a', 850, 0, 1, 'center') }), [])
  return <group position={[x, y, z]}>{m && <primitive object={m} rotation-y={((i % 5) - 2) * -.08} />}<Placa t={t} w={1.34} h={.23} brilho={.4} position={[0, -.26, .735]} /></group>
}
function HallFama() {
  const cx = lado(1), P = ESTRELAS.map(([k, n], i) => { const f = i < 5, v = k === 'verde'; return [k, n, cx + ((i % 5) - 2) * 1.86, f ? .55 : v ? 1.75 : 1.25, f ? -5.4 : v ? -11.0 : -9.1, i] })
  const g = useMemo(() => obra(o => { o.cx('#5d1a22', cx, 5.12, AN.z0 - .04, 6.5, 1.2, .22); for (const s of [-1, 1]) o.cil(SOL, cx + s * 3.42, 5.12, AN.z0 - .04, .12, 1.3, { n: 12, m: 'metal' }); for (const [, , x, y, z] of P) { o.cx(ESC, x, 0, z, 1.42, y - .07, 1.42, { r: .04 }); o.cx(SOL, x, y - .08, z, 1.5, .08, 1.5, { m: 'liso' }) } o.cx('#a02a33', cx, .012, -.9, 2.2, .02, 6.6, { r: 0 }); for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { o.cil(SOL, cx + s * 1.5, .01, -3 + i * 2, .16, .05, { n: 14, m: 'metal' }); o.cil(SOL, cx + s * 1.5, .05, -3 + i * 2, .03, .85, { n: 8, m: 'metal' }); o.esf(SOL, cx + s * 1.5, .93, -3 + i * 2, .06, { m: 'metal', n: 8 }); if (i < 2) o.cx('#c8322a', cx + s * 1.5, .72, -2 + i * 2, .05, .07, 1.95, { r: .02 }) } for (let i = 0; i < 9; i++) o.cil('#ffe2a8', cx - 4 + i, 4.72, AN.z0 + .12, .09, .05, { rx: Math.PI / 2, n: 10, m: 'luz' }) }), [])
  const t = useMemo(() => placa(1300, 190, (x, w, h) => { caixa(x, 0, 0, w, h, 26, '#8f2028'); escrever(x, 'HALL DA FAMA', w / 2, 140, 132, '#f4b942', 900, 0, 1, 'center') }), []); const ref = useRef([]); useFrame(() => ref.current.forEach((l, i) => { if (l) l.intensity = 16 + 20 * (mundo.noite || 0) }))
  return <><primitive object={g} /><Placa t={t} w={6.2} h={.91} brilho={.8} position={[cx, 5.72, AN.z0 + .1]} />{P.map(([k, n, x, y, z, i]) => <Estatua key={k} k={k} nome={n} x={x} y={y} z={z} i={i} />)}{[-2.4, 2.4].map((x, i) => <pointLight key={x} ref={l => { ref.current[i] = l }} position={[cx + x, 4.4, -4]} distance={10} decay={1.6} color="#ffdda6" />)}</>
}

export default function Niveis() {
  const n = usar(s => s.nivelVisto)
  return <>{n > 1 && <><Sobe><SalaDirecao /></Sobe><Sobe atraso={.3}><Grua /></Sobe><Panorama /><LuzCinema /><Sobe atraso={.5}><Estante /></Sobe></>}
    {n === 2 && [-1, 1].map(s => <Sobe key={s} atraso={.6}><Casca s={s} obras /></Sobe>)}
    {n > 2 && <><Sobe key="vfx" atraso={.4}><Casca s={-1} chao={['#223238', '#263940']} parede="#26363c" faixa={['#2f5158', '#28474d']} /><CapturaVFX /></Sobe><Sobe key="hall" atraso={.7}><Casca s={1} chao={['#e6d3ae', '#d9c199']} parede="#7a2530" faixa={['#8f2f3a', '#9b3a45']} /><HallFama /></Sobe></>}</>
}
