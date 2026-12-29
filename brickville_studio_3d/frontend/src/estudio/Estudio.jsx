import { Suspense, useEffect, useMemo, useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { CameraControls, Environment, Lightformer } from '@react-three/drei'
import { Bloom, EffectComposer, N8AO, SMAA, ToneMapping } from '@react-three/postprocessing'
import * as T from 'three'
import Sala from './Sala.jsx'
import Telao from './Telao.jsx'
import Boneco, { posicoes, pegar } from './Boneco.jsx'
import { CAMERAS } from './planta.js'
import { EQUIPE } from '../equipe.js'
import { marcas } from '../marcas.jsx'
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

// Leva o balão e os nomes até a cabeça de cada um, sem sair da tela.
function Projetor() {
  const alt = useRef({}), v = useMemo(() => new T.Vector3(), []), w = useMemo(() => new T.Vector3(), [])
  useEffect(() => { Object.keys(EQUIPE).forEach(k => pegar(k).then(j => { alt.current[k] = j.height })) }, [])
  useFrame(({ camera, size }) => {
    const onde = (k, dy) => { const p = posicoes[k]; if (!p) return null; v.set(p.x, (alt.current[k] || 1.8) + dy, p.z); const frente = w.copy(v).sub(camera.position).dot(camera.getWorldDirection(w.clone())) > 0; v.project(camera); return [(v.x + 1) * size.width / 2, (1 - v.y) * size.height / 2, frente] }
    for (const k in marcas.placas) { const o = marcas.placas[k]; if (!o) continue; const q = size.width < 620 ? null : onde(k, .12), m = o.offsetWidth / 2 + 6, ok = q && q[2] && q[0] > -30 && q[0] < size.width + 30; o.style.visibility = ok ? 'visible' : 'hidden'; if (ok) o.style.transform = `translate(${T.MathUtils.clamp(q[0], m, size.width - m).toFixed(1)}px, ${q[1].toFixed(1)}px) translate(-50%, -50%)` }
    const o = marcas.balao, f = usar.getState().fala; if (!o || !f || o.hidden) return
    const q = onde(f.quem, .2); if (!q) return
    const m = o.offsetWidth / 2 + 12, x = T.MathUtils.clamp(q[2] ? q[0] : size.width / 2, m, Math.max(m, size.width - m)), y = T.MathUtils.clamp(q[1], Math.min(o.offsetHeight + 12, size.height * .6), size.height - 58)
    o.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) translate(-50%, -100%)`; o.style.setProperty('--bico', `${T.MathUtils.clamp(q[0] - x, -o.offsetWidth / 2 + 20, o.offsetWidth / 2 - 20).toFixed(1)}px`)
  })
  return null
}

export default function Estudio() {
  const q = usar(s => s.qualidade), n = NIVEL[q] || NIVEL.medio
  return <Canvas className="tela3d" dpr={n.dpr} shadows={n.sombra ? 'soft' : false} gl={{ antialias: !n.pos, powerPreference: 'high-performance', toneMapping: T.AgXToneMapping, toneMappingExposure: 1.28 }} camera={{ fov: 40, near: .1, far: 80, position: [0, 4.3, 12.2] }} onCreated={({ gl }) => { gl.toneMapping = T.AgXToneMapping }}>
    <color attach="background" args={['#1a2f34']} />
    <Suspense fallback={null}>
      <Luzes n={n} /><Sala /><Telao />{Object.keys(EQUIPE).map(k => <Boneco key={k} k={k} />)}<Projetor /><Camera />
      {n.pos && <EffectComposer multisampling={0}><N8AO aoRadius={.55} intensity={2.4} distanceFalloff={.8} halfRes /><Bloom mipmapBlur intensity={.45} luminanceThreshold={1} luminanceSmoothing={.2} /><ToneMapping mode={6} /><SMAA /></EffectComposer>}
    </Suspense>
  </Canvas>
}
