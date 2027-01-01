import * as T from 'three'
import { mundo } from './mundo.js'
// Cada pose devolve o que o corpo deve fazer agora. l/r: [ombro para a frente, para fora, cotovelo] ou um ponto do mundo que a mão alcança.
// cor: tronco [inclina, gira, tomba]; cab: cabeça [baixa, gira]; baixo: agachamento 0..1; usa: objeto na mão.
const s = Math.sin, c = Math.cos, lim = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sua = x => (x = lim(x), x * x * (3 - 2 * x)), pool = {}
// Ponto na frente do corpo: x em meias larguras (esquerda +), y em alturas de ombro, z em comprimentos de braço a partir do peito.
export function frente(A, id, x, y, z) { const v = pool[A.k + id] ??= new T.Vector3(), a = A.meia * x, b = A.prof + A.braco * z; return v.set(A.x + a * c(A.yaw) + b * s(A.yaw), A.y + A.ombro * y, A.z - a * s(A.yaw) + b * c(A.yaw)) }
const alvoDe = p => { const q = typeof p.alvo === 'function' ? p.alvo() : p.alvo; return q && (q.isVector3 ? q : (p._v ??= new T.Vector3()).set(...q)) }

export const POSES = {
  livre: t => ({ l: [.03 + s(t * .9) * .03, .07, .22], r: [.03 - s(t * .9) * .03, .07, .22], cor: [0, s(t * .45) * .07, 0], cab: [0, s(t * .37) * .28] }),
  andar: () => ({}),
  digitar: (t, A) => ({ l: frente(A, 'l', .62 + s(t * 3.1) * .10, .70 + Math.max(0, s(t * 9)) * .025, .52), r: frente(A, 'r', -.62 + s(t * 2.7) * .10, .70 + Math.max(0, s(t * 9 + 3)) * .025, .52), cor: [.06, 0, 0], cab: [.12, s(t * .5) * .10] }),
  faders: (t, A) => ({ l: frente(A, 'l', .75 + s(t * .8) * .25, .70, .54 + s(t * 1.9) * .13), r: frente(A, 'r', -.75 + s(t * .6) * .25, .70, .54 + s(t * 2.3 + 1) * .13), cor: [.09 + Math.max(0, s(t * 6.6)) * .03, s(t * .8) * .10, 0], cab: [.12 + s(t * 6.6) * .09, s(t * .7) * .25] }),
  pensar: (t, A) => ({ r: frente(A, 'r', -.12, 1.13, .16), l: frente(A, 'l', -.15, .74, .20), cor: [.02, s(t * .6) * .06, 0], cab: [.05 + s(t * 1.3) * .03, 0], incl: .10 + s(t * .7) * .04, hr: [.5, 0, 0] }),
  segurar: (t, A) => ({ l: frente(A, 'l', .50, .80 + s(t * 1.6) * .012, .44), r: frente(A, 'r', -.50, .80 + s(t * 1.6) * .012, .44), cor: [.02, 0, 0], cab: [.18, 0], rapido: 18 }),
  apresentar: (t, A) => ({ l: frente(A, 'l', .50, 1.02 + s(t * 5) * .03, .55), r: frente(A, 'r', -.50, 1.02 + s(t * 5) * .03, .55), cor: [-.03, s(t * 2.1) * .08, 0], cab: [-.02, s(t * 2.1) * .12], fala: true, emo: 'feliz', pes: { l: [0, Math.max(0, s(t * 5)) * .03], r: [0, Math.max(0, -s(t * 5)) * .03] } }),
  colar: (t, A, p, u) => { const k = sua(u / .5) * (1 - sua((u - (p.s ?? 1.8) + .45) / .4)), a = alvoDe(p); return { r: k > .05 && a ? a : [.3, .06, .8], l: k > .05 && a ? (p._w ??= new T.Vector3()).copy(a).add({ x: .16, y: -.02, z: 0 }) : [.3, .06, .8], cor: [.03, 0, 0], rapido: 11 } },
  bater: (t, A, p, u) => { const b = Math.max(0, s(u * 11)), a = alvoDe(p); return { r: a ? (p._w ??= new T.Vector3()).copy(a).add({ x: 0, y: 0, z: .20 * b }) : [1.3, 0, .3 + b * .6], l: [.1, .1, .3], cor: [.05 - b * .05, 0, 0], emo: 'feliz', rapido: 26 } },
  apontar: (t, A, p, u) => { const a = alvoDe(p), b = s(u * 7) * .03; return { r: a ? (p._w ??= new T.Vector3()).set(A.x, A.y + A.ombro, A.z).lerp(a, lim((A.braco * .94 + b) / Math.max(.5, Math.hypot(a.x - A.x, a.z - A.z, a.y - A.ombro)))) : [1.35, .1, .12], l: [.25, .22, 1.5], cor: [.03, -.10, 0], fala: true, rapido: 12 } },
  joinha: (t, A, p, u) => ({ r: frente(A, 'r', -.95, 1.02 + s(u * 9) * .03 * lim(2 - u), .60), l: [.02, .10, .25], hr: [0, 0, 0], cor: [-.04, 0, 0], emo: 'feliz' }),
  negar: (t, A, p, u) => ({ r: frente(A, 'r', -.4 + s(u * 9) * .55, 1.0, .55), l: [.05, .1, .3], cab: [.05, s(u * 9) * .28], fala: true, emo: 'desconfiado', rapido: 16 }),
  comemorar: (t, A, p, u) => { const h = Math.max(0, s(u * 7.5)); return { l: frente(A, 'l', 1.25, 1.45 + h * .08, .22), r: frente(A, 'r', -1.25, 1.45 + h * .08, .22), baixo: .06 * (1 - h), pulo: h * .13, cab: [-.15, 0], fala: true, emo: 'feliz', polo: [1, -.2, 0], rapido: 18 } },
  descartar: (t, A, p, u) => { const k = sua(u / .5), a = alvoDe(p); return { r: a && k > .1 ? a : [.5, .1, .9], l: [.05, .1, .3], cor: [.12 * k, 0, 0], cab: [.2 * k, 0], emo: 'desconfiado', rapido: 12 } },
  empurrar: (t, A, p) => { const a = alvoDe(p), w = .17; return { l: (p._l ??= new T.Vector3()).copy(a).add({ x: 0, y: 0, z: -w }), r: (p._r ??= new T.Vector3()).copy(a).add({ x: 0, y: 0, z: w }), cor: [.10, 0, 0], rapido: 26 } },
  ajustar: (t, A, p, u) => { const a = alvoDe(p), g = u * 2.2; return { l: (p._l ??= new T.Vector3()).copy(a).add({ x: .20 * c(g * .5), y: s(g) * .05, z: 0 }), r: (p._r ??= new T.Vector3()).copy(a).add({ x: -.20 * c(g * .5), y: -s(g) * .05, z: 0 }), cor: [-.05, 0, 0], cab: [-.2, 0], polo: [.9, -.6, 0], rapido: 12 } },
  claquete: (t, A, p, u) => ({ l: frente(A, 'l', .16, .98, .52), r: frente(A, 'r', -.40, .98, .52), usa: 'claquete', cor: [0, 0, 0], fala: u > .35 && u < 1.3, rapido: 16 }),
  rosca: (t, A, p, u) => { const k = .5 - .5 * c(u * 2.6), f = k > .85; return { r: [.10 + k * .42, .34, .25 + k * 1.42], l: [-.05, .45, 1.15], usa: 'halter', cor: [-.05 * k, 0, -.03], cab: [.10 - k * .12, -.25 * k], baixo: .03 * (1 - k), emo: f ? 'convencido' : 'bravo', rapido: 14 } },
  megafone: (t, A, p, u) => ({ r: frente(A, 'r', -.10, 1.17, .30), l: [.9 + s(u * 3.4) * .25, .35, .7 + s(u * 5) * .3], usa: 'megafone', cor: [-.05, s(u * 1.7) * .12, 0], cab: [-.05, 0], fala: true, hr: [0, 0, 0], rapido: 13 }),
  assistir: (t, A) => ({ r: frente(A, 'r', -.05, 1.12, .17), l: frente(A, 'l', -.2, .75, .20), cor: [.10 + s(t * .5) * .02, 0, 0], cab: [.02, s(t * .8) * .08], hr: [.5, 0, 0] }),
  enquadrar: (t, A) => ({ l: frente(A, 'l', .34, 1.18, .55), r: frente(A, 'r', -.34, 1.18, .55), cor: [.02, s(t * 1.2) * .16, 0], cab: [0, -s(t * 1.2) * .1], incl: s(t * 1.2) * .1, emo: 'convencido' }),
  prancheta: (t, A) => ({ l: frente(A, 'l', .25, .76, .40), r: frente(A, 'r', -.02 + s(t * 7) * .10, .82 + s(t * 13) * .012, .46), usa: 'prancheta', cor: [.03, 0, 0], cab: [.24 + s(t * .7) * .1, s(t * .45) * .15], rapido: 20 }),
  carimbar: (t, A, p, u) => { const k = sua((u - .25) / .45) - sua((u - .85) / .12) * 1.0, a = alvoDe(p); return { r: a ? (p._w ??= new T.Vector3()).copy(a).add({ x: 0, y: .05 + .42 * k, z: 0 }) : [1, 0, .6], l: [.3, .1, .9], cor: [.08 - .10 * k, 0, 0], cab: [.22, 0], usa: 'carimbo', emo: u > .9 ? 'feliz' : 'neutro', rapido: 24 } },
  pintar: (t, A, p) => { const a = alvoDe(p); return { r: a ? (p._w ??= new T.Vector3()).copy(a).add({ x: s(t * 2.6) * .10, y: .10 + s(t * 1.3) * .05, z: -.10 + c(t * 2.6) * .05 }) : [.9, 0, .8], l: a ? (p._l ??= new T.Vector3()).copy(a).add({ x: .28, y: .0, z: -.02 }) : [.6, .1, .9], usa: 'pincel', cor: [.12, 0, 0], cab: [.22, s(t * .6) * .1], emo: 'feliz' } },
  alavanca: (t, A, p) => { const a = alvoDe(p); return { r: a || [.8, 0, .4], l: [.05, .12, .3], cor: [.05, 0, 0], rapido: 22 } },
  susto: (t, A, p, u) => ({ l: frente(A, 'l', 1.05, 1.2, .35), r: frente(A, 'r', -1.05, 1.2, .35), cor: [-.12, 0, 0], cab: [-.05, 0], pulo: Math.max(0, s(lim(u * 4, 0, Math.PI))) * .12, emo: 'surpreso', rapido: 24 }),
  rir: (t, A, p, u) => ({ l: frente(A, 'l', .35, .70, .10), r: frente(A, 'r', -.35, .70, .10), cor: [.10 + s(u * 13) * .05, 0, 0], cab: [-.18 + s(u * 13) * .06, 0], fala: true, emo: 'feliz' }),
  alongar: (t, A, p, u) => { const k = s(u * 1.6); return { l: frente(A, 'l', .7 + k * .5, 1.55, .08), r: frente(A, 'r', -.7 + k * .5, 1.55, .08), cor: [0, 0, -k * .20], polo: [1, -.1, 0], emo: 'convencido' } },
  aquecer: (t, A, p, u) => { const h = s(u * 5); return { l: [.4 + h * .6, .1, 1.5], r: [.4 - h * .6, .1, 1.5], pes: { l: [.10 * Math.max(0, -h), Math.max(0, -h) * .34], r: [.10 * Math.max(0, h), Math.max(0, h) * .34] }, emo: 'convencido', rapido: 20 } },
  sinal: (t, A, p, u) => ({ r: frente(A, 'r', -1.0 + s(u * 6) * .15, 1.35, .30), l: [.02, .1, .25], cor: [-.02, 0, 0], fala: true, emo: 'feliz', polo: [1, -.3, 0] }),
  ombros: (t, A, p, u) => { const k = sua(u / .3) * (1 - sua((u - 1.1) / .4)); return { l: [.25 * k + .05, .30 * k + .06, 1.45 * k + .2, .5 * k], r: [.25 * k + .05, .30 * k + .06, 1.45 * k + .2, .5 * k], incl: .16 * k, fala: true, emo: 'desconfiado' } },
  martelar: (t, A, p) => { const a = alvoDe(p), b = Math.max(0, s(t * 8)); return { r: a ? (p._w ??= new T.Vector3()).copy(a).add({ x: 0, y: .10 + b * .26, z: 0 }) : [.9, 0, .9], l: a ? (p._l ??= new T.Vector3()).copy(a).add({ x: .24, y: .04, z: 0 }) : [.6, .1, .9], usa: 'martelo', cor: [.10, 0, 0], cab: [.25, 0], rapido: 28 } },
  tomada: (t, A) => ({ r: frente(A, 'r', -.65, 1.02, .62), l: frente(A, 'l', .65, 1.02, .62), cor: [.04, 0, 0] }),
}
export const nomes = Object.keys(POSES)
export { sua, lim }
