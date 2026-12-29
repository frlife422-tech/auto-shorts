import * as T from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
// Junta centenas de blocos numa malha só (uma por acabamento): sala rica, poucos desenhos por quadro.
const c = new T.Color(), M = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler()
export class Obra {
  constructor() { this.L = {}; this.pilha = [new T.Matrix4()] }
  em(x, y, z, yaw, f) { this.pilha.push(this.pilha.at(-1).clone().multiply(new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(0, yaw, 0)), new T.Vector3(1, 1, 1)))); f(this); this.pilha.pop(); return this }
  _(g, cor, x, y, z, rx = 0, ry = 0, rz = 0, mat = 'fosco') {
    if (g.index) g = g.toNonIndexed(); M.compose(new T.Vector3(x, y, z), Q.setFromEuler(E.set(rx, ry, rz)), new T.Vector3(1, 1, 1)); g.applyMatrix4(M).applyMatrix4(this.pilha.at(-1)); g.deleteAttribute('uv')
    c.set(cor); const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.toArray(a, i * 3); g.setAttribute('color', new T.BufferAttribute(a, 3)); (this.L[mat] ??= []).push(g); return this
  }
  // caixa apoiada em y (base), com quina arredondada
  cx(cor, x, y, z, w, h, d, o = {}) { const r = Math.min(o.r ?? .025, w / 2.1, h / 2.1, d / 2.1); return this._(r > .004 ? new RoundedBoxGeometry(w, h, d, o.s ?? 1, r) : new T.BoxGeometry(w, h, d), cor, x, y + h / 2, z, o.rx, o.ry, o.rz, o.m) }
  cil(cor, x, y, z, r, h, o = {}) { return this._(new T.CylinderGeometry(o.r2 ?? r, r, h, o.n ?? 20), cor, x, y + h / 2, z, o.rx, o.ry, o.rz, o.m) }
  esf(cor, x, y, z, r, o = {}) { return this._(new T.SphereGeometry(r, o.n ?? 14, 10), cor, x, y, z, 0, 0, 0, o.m) }
  grupo() {
    const G = new T.Group(), A = { fosco: { roughness: .82 }, liso: { roughness: .35 }, metal: { roughness: .32, metalness: .75 }, luz: { emissive: '#ffffff', emissiveIntensity: 1 }, vidro: { roughness: .08, transparent: true, opacity: .28 } }
    for (const [k, L] of Object.entries(this.L)) {
      const m = new T.MeshStandardMaterial({ vertexColors: true, ...A[k] }); if (k === 'luz') m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= vColor * 1.6;') }
      const o = new T.Mesh(mergeGeometries(L), m); o.castShadow = k !== 'luz' && k !== 'vidro'; o.receiveShadow = k !== 'luz'; o.name = k; G.add(o)
    }
    this.L = {}; return G
  }
}
export function tela(w, h) { const q = document.createElement('canvas'); q.width = w; q.height = h; const t = new T.CanvasTexture(q); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return { q, x: q.getContext('2d'), t } }
export const FONTE = '"Rubik Variable", system-ui, sans-serif'
export function escrever(x, t, px, py, tam, cor = '#fbf1dd', peso = 600, larg = 0, linhas = 1, alinha = 'left') {
  x.font = `${peso} ${tam}px ${FONTE}`; x.fillStyle = cor; x.textAlign = alinha; x.textBaseline = 'alphabetic'
  if (!larg) { x.fillText(t, px, py); return py }
  const P = String(t).split(' '); let l = '', n = 0
  for (let i = 0; i < P.length; i++) {
    const q = l ? l + ' ' + P[i] : P[i]
    if (x.measureText(q).width > larg && l) { if (++n >= linhas) { while (x.measureText(l + '…').width > larg) l = l.slice(0, -1); x.fillText(l + '…', px, py); return py } x.fillText(l, px, py); py += tam * 1.22; l = P[i] } else l = q
  }
  x.fillText(l, px, py); return py
}
export function caixa(x, a, b, w, h, r, cor) { x.beginPath(); x.roundRect(a, b, w, h, r); x.fillStyle = cor; x.fill() }
