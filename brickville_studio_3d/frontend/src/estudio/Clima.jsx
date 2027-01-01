import { useEffect, useMemo, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { Environment, Lightformer } from '@react-three/drei'
import * as T from 'three'
import { U, poca } from './materiais.js'
import { SET } from './planta.js'
import { mundo } from './mundo.js'
import { usar, climaAtual } from '../loja.js'

// Sol, lua, céu, névoa e chuva. As cores vêm da paleta de docs/plano_cidade.md: noite azulada, iluminada por postes e letreiros, sem preto chapado.
const C = h => new T.Color(h), E = {
  dia: { alto: C('#5fa8cf'), baixo: C('#cfe3e4'), nevoa: C('#b9d3d6'), hemi: [C('#fff1dc'), C('#5d6a64'), 1.15], sol: [C('#ffdcae'), 2.7], amb: 1, noite: 0, chuva: 0, longe: 1 },
  noite: { alto: C('#0b1a3a'), baixo: C('#2c4674'), nevoa: C('#1f3358'), hemi: [C('#8fa9e0'), C('#3a4260'), .82], sol: [C('#a9c0ff'), .85], amb: .34, noite: 1, chuva: 0, longe: .9 },
  chuva: { alto: C('#5c6d78'), baixo: C('#93a2a8'), nevoa: C('#84949b'), hemi: [C('#cfdde4'), C('#4d5a60'), 1.05], sol: [C('#dfe8ee'), .75], amb: .62, noite: .5, chuva: 1, longe: .78 },
}
export function Clima({ n }) {
  const hemi = useRef(), sol = useRef(), quente = useRef([]), { scene } = useThree(), v = useMemo(() => { const a = E[climaAtual(usar.getState())]; return { alto: a.alto.clone(), baixo: a.baixo.clone(), nevoa: a.nevoa.clone(), h0: a.hemi[0].clone(), h1: a.hemi[1].clone(), hi: a.hemi[2], sc: a.sol[0].clone(), si: a.sol[1], amb: a.amb, noite: a.noite, chuva: a.chuva, longe: a.longe } }, [])
  const ceu = useMemo(() => new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, depthTest: false, fog: false, uniforms: { a: { value: v.alto }, b: { value: v.baixo }, n: U.noite, t: U.t }, vertexShader: 'varying vec3 d; void main(){ d = normalize(position); vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }', fragmentShader: `varying vec3 d; uniform vec3 a, b; uniform float n, t; float h(vec3 q){ return fract(sin(dot(q, vec3(12.9, 78.2, 37.7))) * 43758.5); }
    void main(){ vec3 q = normalize(d); vec3 c = mix(b, a, smoothstep(-.02, .55, q.y)); vec3 g = floor(q * 90.); float s = step(.9965, h(g)) * smoothstep(.05, .35, q.y); c += s * n * (.55 + .45 * sin(t * 1.5 + h(g + 4.) * 30.)); gl_FragColor = vec4(c, 1.);
#include <colorspace_fragment>
}` }), [])
  useEffect(() => { const s = sol.current; s.target.position.set(0, 0, -2); scene.add(s.target); return () => { scene.remove(s.target) } }, [n.sombra])
  useFrame((st, dt) => {
    dt = Math.min(dt, .06); const a = E[climaAtual(usar.getState())], k = mundo.jaClima ? 1 - Math.exp(-1.9 * dt) : 1, L = (x, y) => x + (y - x) * k; mundo.jaClima = true
    v.alto.lerp(a.alto, k); v.baixo.lerp(a.baixo, k); v.nevoa.lerp(a.nevoa, k); v.h0.lerp(a.hemi[0], k); v.h1.lerp(a.hemi[1], k); v.hi = L(v.hi, a.hemi[2]); v.sc.lerp(a.sol[0], k); v.si = L(v.si, a.sol[1]); v.amb = L(v.amb, a.amb); v.noite = L(v.noite, a.noite); v.chuva = L(v.chuva, a.chuva); v.longe = L(v.longe, a.longe)
    U.noite.value = v.noite; U.chuva.value = v.chuva; U.t.value = mundo.t; mundo.noite = v.noite; mundo.chuva = v.chuva
    hemi.current.color.copy(v.h0); hemi.current.groundColor.copy(v.h1); hemi.current.intensity = v.hi; const s = sol.current; s.color.copy(v.sc); s.intensity = v.si; scene.environmentIntensity = v.amb
    if (scene.fog) { scene.fog.color.copy(v.nevoa); scene.fog.near = 95 * v.longe; scene.fog.far = 235 * v.longe }
    poca.opacity = .62 * Math.max(0, v.noite - .1); quente.current.forEach((l, i) => { if (l) l.intensity = [64, 64, 40][i] * v.noite })
    // a sombra acompanha a câmera: larga na vista aérea, fina dentro do estúdio
    if (n.sombra) { const d = st.camera.position.length(), larga = d > 42, R = larga ? 56 : 22; if (s.userData.R !== R) { const c = s.shadow.camera; c.left = -R; c.right = R; c.top = larga ? 50 : 19; c.bottom = larga ? -44 : -19; c.near = 4; c.far = larga ? 170 : 70; s.position.set(-13, 22, 15).multiplyScalar(larga ? 3.2 : 1); c.updateProjectionMatrix(); s.userData.R = R; s.shadow.normalBias = larga ? .12 : .04 } }
  })
  return <>
    <mesh frustumCulled={false} renderOrder={-10} material={ceu}><sphereGeometry args={[200, 32, 16]} /></mesh>
    <hemisphereLight ref={hemi} />
    <directionalLight key={n.sombra} ref={sol} position={[-13, 22, 15]} castShadow={!!n.sombra} shadow-mapSize={[n.sombra || 512, n.sombra || 512]} shadow-bias={-.0004} shadow-normalBias={.04} />
    <spotLight position={[-1.6, 5.6, -2.6]} angle={.62} penumbra={.9} intensity={120} distance={14} decay={1.8} color="#fff0d0"><object3D attach="target" position={[-3.6, -4.8, -4.2]} /></spotLight>
    <pointLight position={[SET.x, 4.4, SET.z + .5]} intensity={26} distance={9} decay={1.9} color="#ffe0b0" />
    {[[-8, 4.6, 6.6], [8.6, 4.6, 6.8], [10, 4.8, -6]].map((p, i) => <pointLight key={i} ref={l => { quente.current[i] = l }} position={p} intensity={0} distance={15} decay={1.7} color="#ffd29a" />)}
    <Environment resolution={64} frames={1}><color attach="background" args={['#8b9a96']} /><Lightformer intensity={2.4} color="#ffdcb0" position={[-6, 4, 3]} rotation-y={Math.PI / 2} scale={[8, 5, 1]} /><Lightformer intensity={1.8} color="#dff1f5" position={[4, 6, 2]} rotation-x={Math.PI / 2} scale={[9, 7, 1]} /></Environment>
    <Chuva leve={n.dpr === 1} />
  </>
}

// Chuva em riscos finos ao redor do alvo da câmera, mais os respingos no asfalto. Dentro do estúdio não chove: o telhado de vidro não aparece, mas segura a água.
function Chuva({ leve }) {
  const q = leve ? 900 : 2200, r = useRef(), g = useMemo(() => { const g = new T.InstancedBufferGeometry(), b = new T.PlaneGeometry(.022, .95); g.index = b.index; g.attributes.position = b.attributes.position; const a = new Float32Array(q * 3); for (let i = 0; i < q * 3; i++) a[i] = Math.random(); g.setAttribute('s', new T.InstancedBufferAttribute(a, 3)); g.instanceCount = q; return g }, [q])
  const m = useMemo(() => new T.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, uniforms: { t: U.t, c: U.chuva }, vertexShader: `attribute vec3 s; uniform float t, c; varying float a; void main(){ vec3 p = vec3((s.x - .5) * 104., 0., (s.y - .5) * 92. + 2.); p.y = 30. * (1. - fract(s.z + t * (.85 + s.x * .25)));
      bool dentro = abs(p.x) < 15.6 && p.z > -19.6 && p.z < 11.6 && p.y < 8.; a = (dentro ? 0. : c) * .42; vec3 d = cameraPosition - p; d.y = 0.; d = normalize(d); vec3 l = vec3(d.z, 0., -d.x); gl_Position = projectionMatrix * viewMatrix * vec4(p + l * position.x * (1. + length(cameraPosition - p) * .035) + vec3(.06, 1., 0.) * position.y, 1.); }`, fragmentShader: 'varying float a; void main(){ if (a < .01) discard; gl_FragColor = vec4(.82, .9, .95, a); }' }), [])
  useFrame(() => { r.current.visible = mundo.chuva > .02 })
  return <mesh ref={r} geometry={g} material={m} frustumCulled={false} renderOrder={5} />
}
