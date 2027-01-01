import { Suspense, useEffect, useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { CameraControls, PerformanceMonitor } from '@react-three/drei'
import { Bloom, EffectComposer, N8AO, SMAA, ToneMapping } from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'
import * as T from 'three'
import Complexo from './Complexo.jsx'
import Telao from './Telao.jsx'
import Boneco from './Boneco.jsx'
import { Dolly, Sinal, Objetos, Mural, MuralEvolucao, Giratoria, Fisica, Ilha } from './Vivos.jsx'
import { Clima } from './Clima.jsx'
import Cidade from './Cidade.jsx'
import Moradores from './Moradores.jsx'
import Niveis from './Niveis.jsx'
import { CAMERAS } from './planta.js'
import { mundo } from './mundo.js'
import { EQUIPE } from '../equipe.js'
import { usar } from '../loja.js'

const NIVEL = { leve: { dpr: 1, sombra: 0, pos: false }, medio: { dpr: [1, 1.5], sombra: 2048, pos: false }, alto: { dpr: [1, 2], sombra: 4096, pos: true } }, CEU = '#9fc3c9'
const passeio = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 1

function Relogio() { useFrame((_, dt) => { mundo.t += Math.min(dt, .06) }, -1); return null }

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
  useEffect(() => { if (window.mundo) window.mundo.olhe = (p, q) => { solta.current = true; c.current.minDistance = .5; c.current.maxPolarAngle = Math.PI; c.current.setLookAt(...p, ...q, false) } }, [])
  useFrame((_, dt) => { const cam = c.current, C = CAMERAS[usar.getState().camera.nome]; if (!cam || solta.current || !passeio || !C || C.reto || C.alt) return; giro.current += dt; if (giro.current > 2.5) cam.azimuthAngle += Math.cos((giro.current - 2.5) * .16) * .010 * Math.min(dt, .06) })
  return <CameraControls ref={c} makeDefault smoothTime={.55} draggingSmoothTime={.12} minDistance={1.5} maxDistance={150} maxPolarAngle={1.5} minPolarAngle={.12} onStart={() => { solta.current = true }} />
}

export default function Estudio() {
  const q = usar(s => s.nivel), auto = usar(s => s.qualidade === 'auto'), n = NIVEL[q] || NIVEL.medio
  return <Canvas className="tela3d" dpr={n.dpr} shadows={n.sombra ? 'soft' : false} gl={{ antialias: !n.pos, powerPreference: 'high-performance', toneMapping: T.NeutralToneMapping, toneMappingExposure: 1.0 }} camera={{ fov: 36, near: .3, far: 420, position: [2, 52, 64] }}>
    <color attach="background" args={[CEU]} /><fog attach="fog" args={[CEU, 95, 235]} />
    {auto && <PerformanceMonitor ms={400} iterations={6} threshold={.8} bounds={() => [24, 50]} flipflops={2} onDecline={() => usar.setState(s => ({ nivel: s.nivel === 'alto' ? 'medio' : 'leve' }))} />}
    <Relogio />
    <Suspense fallback={null}>
      <Clima n={n} /><Cidade n={n} /><Moradores /><Niveis /><Complexo /><Telao /><Dolly /><Sinal /><Objetos /><Mural /><MuralEvolucao /><Giratoria /><Fisica /><Ilha />{Object.keys(EQUIPE).map(k => <Boneco key={k} k={k} />)}<Camera />
      {n.pos && <EffectComposer multisampling={0}><N8AO aoRadius={.55} intensity={2.4} distanceFalloff={.8} halfRes /><Bloom mipmapBlur intensity={.4} luminanceThreshold={1} luminanceSmoothing={.2} /><ToneMapping mode={ToneMappingMode.NEUTRAL} /><SMAA /></EffectComposer>}
    </Suspense>
  </Canvas>
}
