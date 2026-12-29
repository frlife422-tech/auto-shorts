import { Suspense, useEffect, useMemo, useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { CameraControls, Environment, Html, Lightformer } from '@react-three/drei'
import { Bloom, EffectComposer, N8AO, SMAA, ToneMapping } from '@react-three/postprocessing'
import * as T from 'three'
import Sala from './Sala.jsx'
import Telao from './Telao.jsx'
import Boneco, { posicoes, pegar } from './Boneco.jsx'
import { CAMERAS } from './planta.js'
import { EQUIPE, corDe, nomeDe } from '../equipe.js'
import { usar } from '../loja.js'

const NIVEL = { leve: { dpr: 1, sombra: 0, pos: false }, medio: { dpr: [1, 1.5], sombra: 1536, pos: false }, alto: { dpr: [1, 2], sombra: 3072, pos: true } }

function Luzes({ n }) {
  const s = useRef(); useEffect(() => { const l = s.current; if (l) { l.target.position.set(1.5, 0, 0); l.target.updateMatrixWorld(); l.shadow.needsUpdate = true } }, [n])
  return <>
    <hemisphereLight args={['#ffe6c4', '#3b4a44', 1.05]} />
    <directionalLight key={n.sombra} ref={s} position={[-15, 9.2, 1.5]} color="#ffb871" intensity={3.4} castShadow={!!n.sombra} shadow-mapSize={[n.sombra || 512, n.sombra || 512]} shadow-bias={-.0004} shadow-normalBias={.03} shadow-camera-left={-10} shadow-camera-right={10} shadow-camera-top={9} shadow-camera-bottom={-9} shadow-camera-near={2} shadow-camera-far={34} />
    <spotLight position={[-3.6, 5.6, 6.2]} angle={.95} penumbra={1} intensity={95} distance={20} decay={1.7} color="#fff0d8"><object3D attach="target" position={[2.6, -4.6, -8]} /></spotLight>
    <spotLight position={[3.8, 5.6, 6.2]} angle={.95} penumbra={1} intensity={85} distance={20} decay={1.7} color="#ffe9cf"><object3D attach="target" position={[-2.6, -4.6, -8]} /></spotLight>
    <pointLight position={[0, 4.6, 1]} intensity={16} distance={9} decay={1.8} color="#ffd9a0" />
    <Environment resolution={64} frames={1}><color attach="background" args={['#6d6a5e']} /><Lightformer intensity={3} color="#ffc78a" position={[-6, 2, 0]} rotation-y={Math.PI / 2} scale={[8, 4, 1]} /><Lightformer intensity={1.6} color="#dff1f5" position={[4, 5, 3]} rotation-x={Math.PI / 2} scale={[8, 6, 1]} /></Environment>
  </>
}

function Camera() {
  const c = useRef(), { size } = useThree(), alvo = usar(s => s.camera), a = size.width / size.height, antes = useRef('')
  useEffect(() => {
    const k = CAMERAS[alvo.nome] ? alvo.nome : 'geral', C = CAMERAS[k], cam = c.current; if (!cam) return
    const fov = cam.camera.fov * Math.PI / 180, de = new T.Vector3(...C.de), para = new T.Vector3(...C.para), dir = de.clone().sub(para), d = Math.max(dir.length() * (k === 'telao' ? 0 : a < 1.1 ? .86 : 1), C.larg / (2 * Math.tan(fov / 2) * a)), p = para.clone().add(dir.normalize().multiplyScalar(d)); p.x = T.MathUtils.clamp(p.x, -8.1, 8.1); p.y = Math.min(p.y, k === 'geral' ? 5.6 : 5.9)
    cam.setLookAt(p.x, p.y, p.z, para.x, para.y, para.z, antes.current !== ''); antes.current = k
  }, [alvo, Math.round(a * 12)])
  return <CameraControls ref={c} makeDefault smoothTime={.42} draggingSmoothTime={.12} minDistance={1.2} maxDistance={24} maxPolarAngle={1.62} minPolarAngle={.35} onStart={() => usar.setState({ auto: false })} />
}

// O balão segue a cabeça de quem fala e nunca sai da tela.
function Balao() {
  const f = usar(s => s.fala), g = useRef(), h = useRef(2), { size } = useThree(), v = useMemo(() => new T.Vector3(), [])
  useEffect(() => { if (f) pegar(f.quem).then(j => { h.current = j.height }) }, [f])
  useFrame(() => { const p = f && posicoes[f.quem]; if (p && g.current) g.current.position.set(p.x, h.current + .2, p.z) })
  if (!f || !EQUIPE[f.quem]) return null
  const larg = Math.min(330, size.width - 24)
  const calc = (o, cam) => { v.setFromMatrixPosition(o.matrixWorld); const atras = v.clone().sub(cam.position).dot(cam.getWorldDirection(new T.Vector3())) < 0; v.project(cam); const m = larg / 2 + 12; return [T.MathUtils.clamp((atras ? 0 : v.x) * size.width / 2 + size.width / 2, m, Math.max(m, size.width - m)), T.MathUtils.clamp(-v.y * size.height / 2 + size.height / 2, Math.min(150, size.height * .5), size.height - 58)] }
  return <group ref={g}><Html calculatePosition={calc} zIndexRange={[20, 10]} style={{ pointerEvents: 'none' }}><div className="balao" style={{ width: larg, '--c': corDe(f.quem) }}><b>{nomeDe(f.quem)}{f.tempo ? <i>{f.tempo}</i> : null}</b><p>{f.texto}</p></div></Html></group>
}

function Placas() {                                                            // nome embaixo de cada um, só na visão geral
  const cam = usar(s => s.camera.nome), auto = usar(s => s.fala); if (cam !== 'geral' || auto) return null
  return Object.entries(EQUIPE).map(([k, e]) => <Placa key={k} k={k} e={e} />)
}
function Placa({ k, e }) {
  const g = useRef(), h = useRef(1.8), { size } = useThree(); useEffect(() => { pegar(k).then(j => { h.current = j.height }) }, [k]); useFrame(() => { const p = posicoes[k]; if (p && g.current) g.current.position.set(p.x, h.current + .12, p.z) })
  if (size.width < 620) return null
  return <group ref={g}><Html center zIndexRange={[8, 1]}><button className="placa" style={{ '--c': e.cor }} onClick={() => usar.getState().olhar(k)}>{e.nome}</button></Html></group>
}

export default function Estudio() {
  const q = usar(s => s.qualidade), n = NIVEL[q] || NIVEL.medio
  return <Canvas className="tela3d" dpr={n.dpr} shadows={n.sombra ? 'soft' : false} gl={{ antialias: !n.pos, powerPreference: 'high-performance', toneMapping: T.AgXToneMapping, toneMappingExposure: 1.28 }} camera={{ fov: 40, near: .1, far: 80, position: [0, 4.3, 12.2] }} onCreated={({ gl }) => { gl.toneMapping = T.AgXToneMapping }}>
    <color attach="background" args={['#1a2f34']} />
    <Suspense fallback={null}>
      <Luzes n={n} /><Sala /><Telao />{Object.keys(EQUIPE).map(k => <Boneco key={k} k={k} />)}<Balao /><Placas /><Camera />
      {n.pos && <EffectComposer multisampling={0}><N8AO aoRadius={.55} intensity={2.4} distanceFalloff={.8} halfRes /><Bloom mipmapBlur intensity={.45} luminanceThreshold={1} luminanceSmoothing={.2} /><ToneMapping mode={6} /><SMAA /></EffectComposer>}
    </Suspense>
  </Canvas>
}
