import * as T from 'three'
// Materiais da cidade que obedecem ao clima. U.noite 0..1 acende janelas, letreiros e postes; U.chuva 0..1 molha o chão.
export const U = { noite: { value: 0 }, chuva: { value: 0 }, t: { value: 0 } }
const luz = (m, dia, noite, base = 1) => { m.onBeforeCompile = s => { s.uniforms.uN = U.noite; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uN;').replace('#include <color_fragment>', `#include <color_fragment>\n diffuseColor.rgb *= ${base.toFixed(2)};`).replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n totalEmissiveRadiance *= ${m.vertexColors ? 'vColor' : '1.'} * mix(${dia.toFixed(2)}, ${noite.toFixed(2)}, uN);`) }; m.customProgramCacheKey = () => `luz${dia}${noite}${base}${m.vertexColors}`; return m }
const P = { vertexColors: true, flatShading: true }
// tijolo: rejunte desenhado pela posição, sem textura
const tijolo = new T.MeshStandardMaterial({ ...P, roughness: .9 })
tijolo.onBeforeCompile = s => {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 pT;').replace('#include <begin_vertex>', '#include <begin_vertex>\n pT = position;')
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 pT;').replace('#include <color_fragment>', `#include <color_fragment>
    { vec3 n = abs(normalize(cross(dFdx(pT), dFdy(pT)))); vec2 q = n.x > .6 ? pT.zy : pT.xy; if (n.y < .6) { q /= vec2(.62, .24); q.x += .5 * mod(floor(q.y), 2.); vec2 c = floor(q), f = fract(q); float w = fwidth(q.y) * 1.2, k = clamp(1. - w * 1.6, 0., 1.);
      float j = max(smoothstep(.10 + w, .10, f.y), smoothstep(.05 + w * .5, .05, f.x)); diffuseColor.rgb *= mix(1., mix(.92 + .16 * fract(sin(dot(c, vec2(12.9, 78.2))) * 43758.5), 1.28, j * .55), k); } }`)
}
export const MAT = {
  solido: new T.MeshStandardMaterial({ ...P, roughness: .84 }), tijolo, metal: new T.MeshStandardMaterial({ ...P, roughness: .38, metalness: .55 }),
  vidro: new T.MeshStandardMaterial({ ...P, roughness: .08, metalness: .1, transparent: true, opacity: .3, depthWrite: false }),
  janela: luz(new T.MeshStandardMaterial({ ...P, roughness: .5, emissive: '#fff' }), .05, 1.25, .55), neon: luz(new T.MeshStandardMaterial({ ...P, roughness: .45, emissive: '#fff' }), .28, 1.7),
}
export const foto = (map, lit) => luz(new T.MeshStandardMaterial({ map, emissiveMap: map, emissive: '#fff', roughness: .7, side: T.DoubleSide }), lit ? .25 : .08, lit ? 1.15 : .22)
// Brilho de mancha no chão, feixes e riscos: desenhados por cima, somando luz.
export const MANCHA = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 2, 64, 64, 64); g.addColorStop(0, '#fff'); g.addColorStop(.35, 'rgba(255,255,255,.45)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new T.CanvasTexture(c) })()
export const SOMBRA = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.filter = 'blur(9px)'; x.fillStyle = '#000'; x.fillRect(20, 20, 88, 88); return new T.CanvasTexture(c) })()
export const poca = new T.MeshBasicMaterial({ map: MANCHA, color: '#ffc983', transparent: true, blending: T.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, fog: false })
export const contato = new T.MeshBasicMaterial({ map: SOMBRA, color: '#0d1719', transparent: true, opacity: .55, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })
// Feixe de luz: cone aberto que some no comprimento e nas bordas.
export const feixe = (cor, forca) => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { cor: { value: new T.Color(cor) }, f: { value: forca } }, vertexShader: 'varying float h; varying vec3 n, v; void main(){ h = uv.y; n = normalize(normalMatrix * normal); vec4 p = modelViewMatrix * vec4(position, 1.); v = normalize(-p.xyz); gl_Position = projectionMatrix * p; }', fragmentShader: 'varying float h; varying vec3 n, v; uniform vec3 cor; uniform float f; void main(){ float b = pow(abs(dot(normalize(n), normalize(v))), 1.6); gl_FragColor = vec4(cor, b * h * h * f); }' })
export const cone = (r0, r1, L) => { const g = new T.CylinderGeometry(r0, r1, L, 28, 1, true); g.translate(0, -L / 2, 0); return g }   // ponta na origem, abre para baixo; uv.y 1 na ponta

const cofre = {}, BASE = import.meta.env.BASE_URL + 'cidade/', carr = new T.TextureLoader()
// Peça exportada do Blender: uma malha por acabamento.
export const peca = k => cofre[k] ??= (async () => {
  const [j, bin] = await Promise.all([fetch(BASE + k + '.json').then(r => r.json()), fetch(BASE + k + '.bin').then(r => r.arrayBuffer())]), p4 = n => (n + 3) & ~3, c = new T.Color(), G = {}
  for (const p of j.partes) {
    let o = p.at; const pos = new Float32Array(new Int16Array(bin, o, p.n * 3)).map(v => v * j.escala); o += p4(p.n * 6); const c8 = new Uint8Array(bin, o, p.n * 3); o += p4(p.n * 3); const cor = new Float32Array(p.n * 3)
    for (let i = 0; i < p.n; i++) c.setRGB(c8[i * 3] / 255, c8[i * 3 + 1] / 255, c8[i * 3 + 2] / 255, T.SRGBColorSpace).toArray(cor, i * 3)
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('color', new T.BufferAttribute(cor, 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(p.n * 3).fill(.577), 3)); g.setIndex(new T.BufferAttribute(p.n > 65535 ? new Uint32Array(bin, o, p.i) : new Uint16Array(bin, o, p.i), 1)); G[p.acabamento] = g
  }
  j.fotos = (j.fotos || []).map(f => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(f.pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(f.uv, 2)); g.computeVertexNormals(); const t = carr.load(BASE + f.img); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return { g, m: foto(t, f.luz) } })
  j.geo = G; return j
})()
export function erguer(j, sombra = true) {
  const G = new T.Group()
  for (const [k, g] of Object.entries(j.geo)) { const m = new T.Mesh(g, MAT[k]); m.castShadow = sombra && k !== 'vidro' && k !== 'neon' && k !== 'janela'; m.receiveShadow = k !== 'vidro'; if (k === 'vidro') m.renderOrder = 2; G.add(m) }
  for (const f of j.fotos) G.add(new T.Mesh(f.g, f.m)); return G
}
