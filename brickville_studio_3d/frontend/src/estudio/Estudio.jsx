import { Suspense, useEffect, useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { CameraControls, Environment, Lightformer, PerformanceMonitor } from '@react-three/drei'
import { Bloom, EffectComposer, N8AO, SMAA, ToneMapping } from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'
import * as T from 'three'
import Complexo from './Complexo.jsx'
import Telao from './Telao.jsx'
import Boneco from './Boneco.jsx'
import { Dolly, Sinal, Objetos, Mural, MuralEvolucao, Giratoria, Fisica, Ilha } from './Vivos.jsx'
import { CAMERAS, SET } from './planta.js'
import { mundo } from './mundo.js'
import { EQUIPE } from '../equipe.js'
import { usar } from '../loja.js'

const NIVEL = { leve: { dpr: 1, sombra: 0, pos: false }, medio: { dpr: [1, 1.5], sombra: 2048, pos: false }, alto: { dpr: [1, 2], sombra: 4096, pos: true } }, CEU = '#9fc3c9'
const passeio = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 1

function Relogio() { useFrame((_, dt) => { mundo.t += Math.min(dt, .06) }, -1); return null }

function Luzes({ n }) {
  const s = useRef(); useEffect(() => { const l = s.current; l.target.position.set(0, 0, -2); l.target.updateMatrixWorld() }, [n])
  return <>
    <hemisphereLight args={['#fff1dc', '#5d6a64', 1.15]} />
    <directionalLight key={n.sombra} ref={s} position={[-13, 22, 15]} color="#ffdcae" intensity={2.7} castShadow={!!n.sombra} shadow-mapSize={[n.sombra || 512, n.sombra || 512]} shadow-bias={-.0004} shadow-normalBias={.04} shadow-camera-left={-21} shadow-camera-right={21} shadow-camera-top={18} shadow-camera-bottom={-18} shadow-camera-near={4} shadow-camera-far={60} />
    <spotLight position={[-1.6, 5.6, -2.6]} angle={.62} penumbra={.9} intensity={120} distance={14} decay={1.8} color="#fff0d0"><object3D attach="target" position={[-3.6, -4.8, -4.2]} /></spotLight>
    <pointLight position={[SET.x, 4.4, SET.z + .5]} intensity={26} distance={9} decay={1.9} color="#ffe0b0" />
    <Environment resolution={64} frames={1}><color attach="background" args={['#8b9a96']} /><Lightformer intensity={2.4} color="#ffdcb0" position={[-6, 4, 3]} rotation-y={Math.PI / 2} scale={[8, 5, 1]} /><Lightformer intensity={1.8} color="#dff1f5" position={[4, 6, 2]} rotation-x={Math.PI / 2} scale={[9, 7, 1]} /></Environment>
  </>
}

function Camera() {
  const c = useRef(), { size } = useThree(), alvo = usar(s => s.camera), painel = usar(s => s.painel), a = size.width / size.height, ja = useRef(false), solta = useRef(false), giro = useRef(0)
  useEffect(() => {
    const cam = c.current, C = CAMERAS[alvo.nome]; if (!cam || !C) return
    // o painel aberto cobre a direita: a cena se ajeita no espaço que sobra
    const cobre = painel && size.width >= 760 ? 425 / size.width : 0, baixo = painel && size.width < 760 ? .5 : 0, livre = size.width * (1 - cobre) / (size.height * (1 - baixo)), tan = Math.tan(cam.camera.fov * Math.PI / 360)
    const de = new T.Vector3(...C.de), para = new T.Vector3(...C.para), dir = de.sub(para), larg = T.MathUtils.lerp(C.estreito, C.larg, T.MathUtils.clamp((livre - .5) / 1.1, 0, 1)), d = Math.max(C.reto || C.alt ? 0 : dir.length() * (livre < .8 ? .7 : .82), larg / (2 * tan * a * (1 - cobre)), (C.alt || 0) * 1.06 / (2 * tan * (1 - baixo) * (C.reto ? Math.max(.5, 1 - (size.width < 760 ? 330 : 172) / size.height) : 1))), p = para.clone().add(dir.normalize().multiplyScalar(d))
    cam.setFocalOffset(cobre * d * tan * a, C.reto ? (size.width < 760 ? 0 : 56) / size.height * d * tan : baixo * d * tan * .9, 0, ja.current); cam.setLookAt(p.x, p.y, p.z, para.x, para.y, para.z, ja.current); ja.current = true; solta.current = false; giro.current = 0
  }, [alvo, painel, Math.round(a * 14)])
  // respiração da câmera: um vai e vem bem lento, que para assim que a pessoa mexe
  useFrame((_, dt) => { const cam = c.current, C = CAMERAS[usar.getState().camera.nome]; if (!cam || solta.current || !passeio || !C || C.reto || C.alt) return; giro.current += dt; if (giro.current > 2.5) cam.azimuthAngle += Math.cos((giro.current - 2.5) * .16) * .010 * Math.min(dt, .06) })
  return <CameraControls ref={c} makeDefault smoothTime={.55} draggingSmoothTime={.12} minDistance={1.5} maxDistance={70} maxPolarAngle={1.55} minPolarAngle={.12} onStart={() => { solta.current = true }} />
}

export default function Estudio() {
  const q = usar(s => s.nivel), auto = usar(s => s.qualidade === 'auto'), n = NIVEL[q] || NIVEL.medio
  return <Canvas className="tela3d" dpr={n.dpr} shadows={n.sombra ? 'soft' : false} gl={{ antialias: !n.pos, powerPreference: 'high-performance', toneMapping: T.NeutralToneMapping, toneMappingExposure: 1.0 }} camera={{ fov: 36, near: .2, far: 160, position: [0, 24, 32] }}>
    <color attach="background" args={[CEU]} /><fog attach="fog" args={[CEU, 48, 105]} />
    {auto && <PerformanceMonitor ms={400} iterations={6} threshold={.8} bounds={() => [24, 50]} flipflops={2} onDecline={() => usar.setState(s => ({ nivel: s.nivel === 'alto' ? 'medio' : 'leve' }))} />}
    <Relogio />
    <Suspense fallback={null}>
      <Luzes n={n} /><Complexo /><Telao /><Dolly /><Sinal /><Objetos /><Mural /><MuralEvolucao /><Giratoria /><Fisica /><Ilha />{Object.keys(EQUIPE).map(k => <Boneco key={k} k={k} />)}<Camera />
      {n.pos && <EffectComposer multisampling={0}><N8AO aoRadius={.55} intensity={2.4} distanceFalloff={.8} halfRes /><Bloom mipmapBlur intensity={.4} luminanceThreshold={1} luminanceSmoothing={.2} /><ToneMapping mode={ToneMappingMode.NEUTRAL} /><SMAA /></EffectComposer>}
    </Suspense>
  </Canvas>
}
