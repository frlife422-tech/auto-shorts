import { useMemo } from 'react'
import * as T from 'three'
import { Obra, tela, escrever, caixa } from './bloco.js'
import { AREA, SET, TRILHO, ENSAIO, QUADRO, GIRO, PROVA, TELAO, MURAL, PALCO } from './planta.js'
import { LIXO, MESA_IDEIAS } from './lugares.js'
import { PEDESTAL, LUZ, ALAVANCA } from './rotinas.js'
import { usar } from '../loja.js'

const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647
const CREME = '#f1e3c4', ESC = '#22343a', MAD = '#7a4a2b', CLARA = '#a9713f', SOL = '#e2a23c', TIJ = ['#b5553a', '#a94c33', '#bf6143', '#9d452e'], VERM = '#d8473f', AZUL = '#2f6a70'
const { x0, x1, z0, z1 } = AREA, LX = x1 - x0, CZ = (z0 + z1) / 2, LZ = z1 - z0

function piso(o) {
  const r = rnd(7); o.cx('#2a3136', 0, -.34, CZ, LX + .8, .3, LZ + .8, { r: 0 })
  const lajes = (a, b, c, d, t, cores, y = 0) => { for (let x = a; x < b - .01; x += t) for (let z = c; z < d - .01; z += t) o.cx(cores[Math.floor(r() * cores.length)], x + t / 2, -.04 + y, z + t / 2, t - .015, .04, t - .015, { r: 0 }) }
  const tabuas = (a, b, c, d, cores) => { for (let z = c; z < d - .01; z += .45) { let x = a - r() * 1.4; while (x < b) { const w = 1.5 + r() * 1.3, p = Math.max(a, x), q = Math.min(b, x + w); if (q - p > .06) o.cx(cores[Math.floor(r() * cores.length)], (p + q) / 2, -.04, z + .225, q - p - .012, .04, .438, { r: 0 }); x += w } } }
  lajes(-15, 5, -13.4, 1.6, 1, ['#47525a', '#434e55', '#4b565e'])                                                  // set: piso liso de estúdio
  lajes(5, 15, -13.4, 1.6, .5, ['#27474c', '#2a4c52', '#254348'])                                                  // ilha: carpete
  tabuas(-15, -2.5, 1.6, 11, ['#a5683f', '#9a5f38', '#b07246', '#925a35'])                                         // roteiro: madeira
  lajes(2.5, 15, 1.6, 11, 1, ['#7f8a8c', '#788385', '#879294'])                                                    // oficina: cimento
  lajes(-2.5, 2.5, 1.6, 11, .625, ['#d9b98a', '#cfae7e', '#e0c296'])                                               // passagem
  // faixas de segurança entre os setores
  for (let i = 0; i < 25; i++) o.cx(i % 2 ? '#22282b' : '#f4b942', -14.7 + i * 1.2, .001, 1.6, .6, .006, .1, { r: 0 })
  for (let i = 0; i < 12; i++) o.cx(i % 2 ? '#22282b' : '#f4b942', 5, .001, -12.8 + i * 1.2, .1, .006, .6, { r: 0 })
  // estrela da entrada
  for (let i = 0; i < 5; i++) { const a = i * Math.PI * .4; o.cx(VERM, Math.sin(a) * .42, .002, 8.3 + Math.cos(a) * .42, .30, .008, .95, { r: 0, ry: a }) } o.cil(SOL, 0, .003, 8.3, .3, .012, { n: 5 })
}

function paredes(o) {
  const r = rnd(5), H = 6.6
  o.cx('#394a50', 0, -.04, z0 - .15, LX + .6, H, .3, { r: 0 })
  for (let i = 0; i < 38; i++) o.cx(i % 2 ? '#41545b' : '#3c4e55', -14.6 + i * .53, 0, z0 + .02, .5, H - .1, .05, { r: .015 })            // chapa ondulada atrás do set
  for (let y = 0; y < 22; y++) for (let k = 0; k < 20; k++) { const w = .5, x = 5.2 + k * w + (y % 2 ? .25 : 0); if (x > 14.9) continue; o.cx(TIJ[Math.floor(r() * 4)], Math.min(x + w / 2, 14.8), y * .3, z0 + .03, Math.min(w, 15 - x) - .02, .275, .07, { r: .012 }) }
  o.cx(SOL, 0, H - .12, z0 + .02, LX + .5, .14, .36, { m: 'liso' })
  // laterais: altas no fundo, baixas na frente, para a câmera passear
  for (const s of [-1, 1]) {
    o.cx(s < 0 ? '#394a50' : '#2f5158', s * 15.15, -.04, -8, .3, 5.2, 11.1, { r: 0 }); o.cx(s < 0 ? '#c8583a' : AZUL, s * 15.15, -.04, 4.2, .3, 2.9, 13.4, { r: 0 }); o.cx(SOL, s * 15.15, 2.86, 4.2, .36, .1, 13.4, { m: 'liso' }); o.cx(SOL, s * 15.15, 5.16, -8, .36, .1, 11.1, { m: 'liso' })
    for (let k = 0; k < 2; k++) for (let i = 0; i < 6; i++) o.cx(s < 0 ? ['#2d3c41', '#33454b'][i % 2] : ['#3d6f74', '#d9653b', '#28474d'][(i + k) % 3], s * 14.96, 1 + k * 1.35, -12.7 + i * 1.75, .1, 1.2, 1.55, { r: .05 })       // painéis acústicos
  }
  for (const [a, b] of [[-15, -2.6], [2.6, 15]]) o.cx(ESC, (a + b) / 2, 0, 11.1, b - a, .5, .2), o.cx(SOL, (a + b) / 2, .5, 11.1, b - a, .06, .26, { m: 'liso' })
  // divisória entre o set e a ilha
  o.cx('#2d3c41', 5, 0, -10.6, .26, 4.2, 5.4); o.cx(SOL, 5, 4.2, -10.6, .32, .08, 5.4, { m: 'liso' })
  for (let i = 0; i < 5; i++) for (let k = 0; k < 3; k++) o.cx(['#3d6f74', '#28474d', '#d9653b', '#e8b04a'][(i * 2 + k) % 4], 5.17, .35 + k * 1.25, -12.7 + i * 1.05, .1, 1.1, .92, { r: .05 })
  // grade de luz do estúdio
  for (const z of [-11.4, -7.6, -3.8]) o.cx('#15191c', -5, 6.05, z, 19.2, .09, .09, { m: 'metal' }); for (const x of [-14, -9.5, -5, -.5, 4]) o.cx('#15191c', x, 6.16, -7.6, .09, .09, 7.8, { m: 'metal' })
  for (const [x, z, c] of [[-11, -7.6, '#ffd9a0'], [-7.4, -3.8, '#fff0d0'], [-2.6, -3.8, '#fff0d0'], [1.5, -7.6, '#bfe6ea'], [-5, -11.4, '#ffd9a0']]) { o.cil('#15191c', x, 5.62, z, .2, .38, { r2: .14, n: 14, m: 'metal' }); o.cil(c, x, 5.60, z, .17, .03, { n: 14, m: 'luz' }); for (const s of [-1, 1]) o.cx('#2b3236', x + s * .24, 5.5, z, .03, .34, .26, { rz: s * .5 }) }
}

function setBase(o) {
  // trilho da câmera
  for (const s of [-.28, .28]) o.cx('#9aa5a9', (TRILHO.a + TRILHO.b) / 2, .05, TRILHO.z + s, TRILHO.b - TRILHO.a + 1.6, .05, .06, { m: 'metal' }); for (let i = 0; i < 12; i++) o.cx(MAD, TRILHO.a - .5 + i * .64, 0, TRILHO.z, .14, .05, .9)
  // refletor que o Prof. Oops acerta e mais dois
  for (const [x, z, y, a] of [[LUZ[0], LUZ[2], LUZ[1], -2.0], [-9.2, -3.6, 2.5, 2.5], [-.6, -8.8, 2.7, -1.2]]) { for (let i = 0; i < 3; i++) { const b = i * 2.094 + .5; o.cx('#15191c', x + Math.sin(b) * .26, .0, z + Math.cos(b) * .26, .04, .05, .56, { ry: b, m: 'metal' }) } o.cil('#2b3236', x, 0, z, .03, y - .15, { n: 8, m: 'metal' }); o.em(x, y, z, a, q => { q.cx('#15191c', 0, -.24, 0, .5, .5, .26); q.cx('#fff0d0', 0, -.19, .135, .4, .4, .02, { m: 'luz' }); for (const s of [-1, 1]) q.cx('#2b3236', s * .3, -.22, .24, .02, .44, .26, { ry: s * .5 }); q.cx('#2b3236', 0, .3, .22, .44, .02, .26, { rx: -.5 }) }) }
  // Video Village: monitores, cadeiras de diretor e carrinho
  o.em(-12.9, 0, -.85, 1.95, q => {
    q.cx('#2b3236', 0, .78, 0, 2.0, .06, .7); for (const s of [-1, 1]) q.cx('#15191c', s * .9, 0, 0, .06, .78, .6, { m: 'metal' }); q.cx('#3a4348', 0, .25, 0, 1.8, .04, .6)
    for (const s of [-.48, .48]) { q.cx('#15191c', s, .84, 0, .1, .12, .1); q.cx('#101a1d', s, .94, 0, .86, .62, .08) } q.cx('#e2633a', 0, 1.62, 0, 1.94, .05, .75); for (const s of [-1, 1]) for (const z of [-.33, .33]) q.cx('#15191c', s * .95, .8, z, .03, .84, .03)
  })
  for (const [x, z, a, c] of [[-10.95, -.35, 2.5, VERM], [-9.75, .15, 2.8, '#3d6f74']]) o.em(x, 0, z, a, q => { for (const s of [-1, 1]) { q.cx(CLARA, s * .3, 0, 0, .05, .95, .05, { rz: s * .02 }); q.cx(CLARA, s * .3, 0, .2, .05, .72, .05, { rx: -.5 }); q.cx(CLARA, s * .3, 0, -.02, .05, .72, .05, { rx: .5 }); q.cx(CLARA, s * .3, .72, .05, .07, .04, .46) } q.cx(c, 0, .5, .05, .58, .03, .42); q.cx(c, 0, .82, -.12, .62, .22, .03) })
  // colchão de quedas e zona de treino
  for (const [i, e] of ENSAIO.entries()) { o.cx(i ? '#3f7fb8' : '#4f9a4c', e.x + .2, 0, e.z + .2, 3.2, .015, 3.2, { r: 0 }); for (const s of [-1, 1]) { o.cx('#fbf1dd', e.x + .2 + s * 1.6, .001, e.z + .2, .06, .02, 3.2, { r: 0 }); o.cx('#fbf1dd', e.x + .2, .001, e.z + .2 + s * 1.6, 3.2, .02, .06, { r: 0 }) } }
  // cases de equipamento e cabos
  const cs = (x, z, w, h, d, c, a = 0) => o.em(x, 0, z, a, q => { q.cx(c, 0, .08, 0, w, h, d); for (const s of [-1, 1]) { q.cx('#aeb8bc', s * (w / 2 - .02), .08, 0, .05, h + .01, d + .01, { m: 'metal' }); q.cil('#15191c', s * (w / 2 - .1), 0, d / 2 - .1, .05, .08, { n: 8 }) } q.cx('#aeb8bc', 0, .08 + h * .6, 0, w + .01, .04, d + .01, { m: 'metal' }) })
  cs(3.3, -12.3, 1.3, .8, .8, ESC); cs(3.35, -12.3, .9, .1, .7, ESC); cs(4.1, -10.9, .8, 1.1, .8, '#8f2f3a'); cs(2.9, -.2, 1.2, .7, .7, ESC, .3); cs(4.0, -.3, .7, .5, .7, SOL, -.2); o.cx('#3d6f74', 3.3, .98, -12.3, .9, .5, .6)
  // claquete gigante na entrada do set
  o.em(1.9, 0, -4.2, -.5, q => { for (const s of [-1, 1]) q.cx(MAD, s * .55, 0, -.12, .08, 1.5, .08, { rx: .12 }); q.cx('#1c2225', 0, .35, 0, 1.7, 1.15, .08); for (let i = 0; i < 7; i++) { q.cx(i % 2 ? '#f5efdf' : '#1c2225', -.72 + i * .24, 1.5, .0, .24, .17, .09, { r: 0 }); q.cx(i % 2 ? '#1c2225' : '#f5efdf', -.74 + i * .235, 1.72 + i * .055, .0, .24, .17, .09, { r: 0, rz: .23 }) } })
}

function roteiro(o) {
  const Q = QUADRO, r = rnd(9)
  // parede do mural
  o.cx(CLARA, Q.x, 0, Q.z - .16, Q.w + 1.6, 3.6, .2); o.cx(MAD, Q.x, Q.y - .10, Q.z, Q.w + .3, Q.h + .2, .1); o.cx('#fbf7ec', Q.x, Q.y, Q.z + .04, Q.w, Q.h, .05, { r: 0 }); o.cx(SOL, Q.x, 3.58, Q.z - .16, Q.w + 1.7, .08, .26, { m: 'liso' })
  o.cx('#d9c9a4', Q.x, Q.y - .16, Q.z + .16, Q.w, .05, .16); ['#d8473f', '#2f7fb8', '#3f7f58', '#22282b'].forEach((c, i) => o.cx(c, Q.x + 2.2 + i * .28, Q.y - .11, Q.z + .17, .18, .035, .035, { r: .01 }))
  o.cx('#e8b04a', Q.x, Q.y + .87, Q.z + .068, Q.w - .3, .02, .01, { r: 0 })
  // mesa das ideias, com papel, canecas, pizza e notebook
  const [mx, mz] = MESA_IDEIAS; o.cx('#e2633a', mx, .74, mz, 1.35, .07, 3.0, { m: 'liso' }); for (const a of [-1, 1]) for (const b of [-1, 1]) o.cx(MAD, mx + a * .58, 0, mz + b * 1.38, .08, .74, .08)
  o.cx('#2b3236', mx + .32, .81, mz + .1, .34, .02, .48); o.cx('#1b2c31', mx + .10, .82, mz + .1, .03, .34, .5, { rz: .2 }); o.cx('#bfe6ea', mx + .125, .85, mz + .1, .01, .28, .44, { rz: .2, m: 'luz', r: 0 })
  o.cx('#d9b98a', mx - .1, .81, mz + 1.0, .6, .05, .6, { ry: .2 }); o.cil('#f2c14e', mx - .1, .86, mz + 1.0, .24, .025, { n: 18 }); for (let i = 0; i < 6; i++) o.cil(VERM, mx - .1 + Math.sin(i * 2.2) * .13, .885, mz + 1.0 + Math.cos(i * 2.2) * .13, .035, .008, { n: 8 })
  for (let i = 0; i < 9; i++) o.cx(['#fbf1dd', '#f7dc8c', '#bfe0d2', '#f3b9a6'][i % 4], mx - .2 + r() * .7, .81 + i * .002, mz - 1.25 + r() * .8, .26, .004, .18, { ry: r() * 3, r: 0 }); for (const [z, c] of [[-.4, '#4fb3a5'], [-.62, VERM]]) o.cil(c, mx - .4, .81, mz + z, .055, .12, { m: 'liso' })
  // pufes, tapete, estante e planta
  for (let i = -4; i <= 4; i++) for (let k = -2; k <= 2; k++) o.cx(Math.abs(i) === 4 || Math.abs(k) === 2 ? SOL : (i + k) % 2 ? '#2f6a70' : '#285b61', -8.6 + i * .8, 0, 5.6 + k * .8, .79, .018, .79, { r: 0 })
  for (const [x, z, c] of [[-5.0, 8.7, '#c8583a'], [-6.7, 9.4, '#3d6f74']]) { o.cx(c, x, 0, z, 1.0, .42, .95, { r: .2, s: 3 }); o.cx(c, x, .3, z + .3, .9, .5, .4, { r: .18, s: 3, rx: .2 }) }
  o.cx(MAD, -14.5, 0, 9.2, .5, 1.9, 2.4); for (let k = 0; k < 4; k++) { o.cx('#5a3520', -14.42, .12 + k * .45, 9.2, .42, .40, 2.26); let z = 8.15; while (z < 10.2) { const w = .06 + r() * .07, h = .22 + r() * .13; o.cx([VERM, SOL, '#3d6f74', CREME, '#6fae4f', '#9b6bd3'][Math.floor(r() * 6)], -14.32, .15 + k * .45, z, .28, h, w, { r: .008 }); z += w + .012 } }
  planta(o, -3.2, 10.2, 1.2, r); o.cil('#8f9aa0', LIXO[0], 0, LIXO[1], .27, .62, { r2: .33, n: 18, m: 'metal' }); o.cil('#3a4348', LIXO[0], .6, LIXO[1], .3, .025, { n: 18 }); for (let i = 0; i < 9; i++) o.esf(['#fbf1dd', '#f7dc8c', '#bfe0d2'][i % 3], LIXO[0] + Math.sin(i * 2.4) * .16, .58 + (i % 3) * .05, LIXO[1] + Math.cos(i * 2.4) * .16, .075, { n: 6 }); for (const [x, z] of [[-3.75, 4.6], [-2.95, 4.75], [-3.95, 4.0]]) o.esf('#fbf1dd', x, .06, z, .065, { n: 6 })
}
function planta(o, x, z, h, r) { o.cx('#d9653b', x, 0, z, .46, .42, .46); o.cx('#4a2f1f', x, .4, z, .38, .04, .38); for (let i = 0; i < 16; i++) { const a = i * 2.4, d = .06 + r() * .17; o.cx(['#4f8f4a', '#5fa556', '#3f7a3e'][i % 3], x + Math.sin(a) * d, .42 + r() * h * .5, z + Math.cos(a) * d, .07, .3 + r() * h * .4, .07, { rx: Math.cos(a) * .4, rz: -Math.sin(a) * .4 }) } }

function oficina(o) {
  // parede de ferramentas
  o.cx('#2f5158', 9.4, 0, 1.96, 10.4, 3.5, .2); o.cx(SOL, 9.4, 3.5, 1.96, 10.5, .08, .26, { m: 'liso' }); o.cx('#c9a26b', 12.5, 1.35, 2.09, 3.6, 1.85, .06); for (let i = 0; i < 17; i++) for (let k = 0; k < 8; k++) o.cx('#8a6a3e', 10.9 + i * .2, 1.5 + k * .22, 2.122, .03, .03, .008, { r: 0 })
  const P = (x, y, f) => o.em(x, y, 2.18, 0, f)
  P(11.0, 2.45, q => { q.cil('#c0c8cb', 0, 0, 0, .03, .42, { rz: 1.57, n: 10, m: 'metal' }); for (const s of [-1, 1]) q.cil('#39464c', s * .19, -.12 + .12, 0, .12, .08, { rz: 1.57, n: 8 }) })
  P(11.7, 2.35, q => { q.cx('#6d1f2a', 0, .0, 0, .34, .34, .05); q.cx('#6d1f2a', 0, .3, 0, .22, .18, .05) }); P(12.35, 2.3, q => { q.cil(SOL, 0, .1, 0, .15, .05, { rx: 1.57, n: 5, m: 'metal' }); q.cx(VERM, 0, -.1, 0, .07, .2, .02) })
  P(13.0, 2.25, q => { q.cil('#15191c', 0, .24, 0, .25, .22, { r2: .2 }); q.cil('#15191c', 0, .23, .02, .36, .03, { n: 22 }); q.cil(VERM, 0, .25, 0, .253, .04) }); P(13.75, 2.3, q => { for (const s of [-1, 1]) q.cil('#22282b', s * .12, .1, .02, .1, .02, { rx: 1.57 }); q.cx('#22282b', 0, .12, .02, .08, .02, .02); q.cil('#bfe6ea', -.12, .1, .03, .075, .015, { rx: 1.57, m: 'luz' }); q.cil('#bfe6ea', .12, .1, .03, .075, .015, { rx: 1.57, m: 'luz' }) })
  P(11.2, 1.65, q => { q.cx('#8b5733', 0, 0, 0, .04, .4, .04); q.cx('#7b868c', 0, .36, 0, .22, .09, .07, { m: 'metal' }) }); P(11.75, 1.65, q => { q.cx(VERM, 0, 0, 0, .05, .2, .04); q.cx('#c0c8cb', 0, .2, 0, .02, .22, .02, { m: 'metal' }) }); P(12.3, 1.62, q => { q.cx('#c0c8cb', 0, 0, 0, .05, .36, .03, { m: 'metal' }); q.cil('#c0c8cb', 0, .38, .0, .08, .03, { rx: 1.57, n: 6, m: 'metal' }) }); P(13.1, 1.66, q => { q.cx('#8b5733', -.2, .08, 0, .2, .12, .05); q.cx('#c0c8cb', .12, .06, 0, .48, .13, .01, { m: 'metal', r: 0 }) }); P(13.85, 1.6, q => { q.cil(VERM, 0, 0, 0, .13, .32, { r2: .17, n: 14 }); for (let i = 0; i < 8; i++) q.esf('#fff3cf', Math.sin(i * 2.4) * .1, .34 + (i % 2) * .05, Math.cos(i * 2.4) * .08, .045, { n: 6 }) })
  // bancada da parede
  o.cx(CLARA, 12.5, .86, 2.55, 3.7, .08, .72); for (const x of [10.8, 14.2]) o.cx(MAD, x, 0, 2.55, .1, .86, .62); o.cx('#5a3520', 12.5, .2, 2.5, 3.3, .05, .6); for (const [x, c, h] of [[11.2, VERM, .34], [12.0, '#3d6f74', .42], [12.9, SOL, .3], [13.7, '#6fae4f', .38]]) o.cx(c, x, .25, 2.5, .6, h, .46)
  for (const [x, c] of [[11.0, '#f0892f'], [11.26, '#4fb3a5'], [11.52, '#9b6bd3']]) o.cil(c, x, .94, 2.6, .09, .16, { n: 14 }); o.cx('#2b3236', 13.4, .94, 2.5, .62, .42, .05, { rx: -.12 }); o.cx('#bfe6ea', 13.4, .97, 2.53, .56, .36, .02, { rx: -.12, m: 'luz', r: 0 })
  // mesa giratória com anel de luz
  o.cil('#2b3236', GIRO.x, 0, GIRO.z, GIRO.r + .28, .10, { n: 40 }); o.cil(SOL, GIRO.x, .10, GIRO.z, GIRO.r + .20, .02, { n: 40, m: 'liso' }); for (let i = 0; i < 28; i++) { const a = i / 28 * 6.283; o.cx('#bfe6ea', GIRO.x + Math.sin(a) * (GIRO.r + .24), .1, GIRO.z + Math.cos(a) * (GIRO.r + .24), .08, .03, .05, { ry: a, m: 'luz' }) }
  // painel de teste atrás da mesa
  o.cx('#101a1d', GIRO.x, 1.0, 2.1, 3.5, 2.2, .1); 
  // teste de física: torre, cabo e colchão de areia
  for (const s of [-1, 1]) o.cx('#e2633a', PROVA.x + s * .72, 0, PROVA.z - .62, .12, 3.0, .12); o.cx('#e2633a', PROVA.x, 2.96, PROVA.z - .62, 1.6, .14, .16); o.cx('#e2633a', PROVA.x, 2.98, PROVA.z - .3, .12, .1, .7); for (let i = 0; i < 12; i++) o.cx(i % 2 ? '#fbf1dd' : '#22282b', PROVA.x + .80, .2 + i * .22, PROVA.z - .56, .03, .11, .1, { r: 0 })
  o.cx('#3a4348', PROVA.x, 0, PROVA.z, 1.5, .10, 1.2); o.cx('#2b3236', ALAVANCA[0], 0, ALAVANCA[2], .24, .95, .24)
  // mesa de pintura da Vó
  o.em(0, -.29, 0, 0, o => { o.cx('#6fae4f', 12.4, .88, 5.85, 2.0, .07, .85, { m: 'liso' }); for (const a of [-1, 1]) for (const b of [-1, 1]) o.cx(MAD, 12.4 + a * .9, .29, 5.85 + b * .34, .07, .59, .07); for (const [x, c] of [[11.65, VERM], [11.85, SOL], [12.05, '#2f7fb8']]) { o.cil('#c0c8cb', x, .95, 6.05, .07, .12, { n: 12, m: 'metal' }); o.cil(c, x, 1.065, 6.05, .06, .012, { n: 12 }) }
  o.cx('#fbf1dd', 13.15, .95, 5.85, .32, .28, .3); o.cx('#fbf1dd', 13.15, 1.23, 5.85, .30, .22, .28); o.cx('#22282b', 13.08, 1.3, 6.0, .04, .05, .01, { r: 0 }); o.cx('#22282b', 13.22, 1.3, 6.0, .04, .05, .01, { r: 0 }); o.cil('#2b3236', 13.0, 1.45, 5.85, .19, .03, { n: 16 }); o.cil('#2b3236', 13.0, 1.47, 5.85, .13, .18, { n: 16 }) })
  // prateleira de halteres, bolas e baldes
  o.cx('#2b3236', 14.45, 0, 8.4, .7, .06, 2.8); for (let k = 1; k < 4; k++) o.cx('#7b868c', 14.45, k * .62, 8.4, .66, .05, 2.8, { m: 'metal' }); for (const z of [7.05, 9.75]) o.cx('#2b3236', 14.45, 0, z, .6, 2.1, .06)
  for (let i = 0; i < 4; i++) { o.cil(['#f5f5f0', '#f0892f', '#4fb3a5', VERM][i], 14.4, .67, 7.4 + i * .66, .19, .30, { r2: .24, n: 14 }); o.esf(['#f5f5f0', '#e8762d', '#f4b942', '#f5f5f0'][i], 14.4, 1.44, 7.4 + i * .66, .16); o.cil('#39464c', 14.4, .17, 7.4 + i * .66, .13, .1, { rx: 1.57, n: 8 }); o.cil('#39464c', 14.4, .17, 7.62 + i * .66, .13, .1, { rx: 1.57, n: 8 }) }
  planta(o, 3.1, 10.2, 1.0, rnd(3))
}

function ilha(o) {
  const t = TELAO, cy = t.y; o.cx('#141f22', t.x, cy - .16, t.z - .12, t.w + .34, t.h + .32, .2, { r: .06 }); for (const y of [cy - .24, cy + t.h + .12]) o.cx(SOL, t.x, y, t.z - .06, t.w + .5, .07, .26, { m: 'liso' })
  for (const s of [-1, 1]) o.em(t.x + s * 4.55, 0, -11.75, -s * .5, q => { q.cx('#1b2427', 0, 0, 0, .8, 2.0, .6); for (const [y, r] of [[.42, .26], [1.0, .26], [1.55, .15]]) { q.cil('#0e1416', 0, y, .3, r + .04, .03, { rx: Math.PI / 2, n: 22 }) } })
  // mesas: montagem (esquerda) e som (direita)
  for (const [x, z, a, som] of [[6.75, -9.3, 52, 0], [13.35, -9.3, -52, 1]]) o.em(x, 0, z, a * Math.PI / 180, q => {
    q.cx(CLARA, 0, .76, .66, 2.3, .07, .82, { m: 'liso' }); q.cx(SOL, 0, .757, 1.07, 2.32, .076, .03, { m: 'liso' }); for (const s of [-1, 1]) q.cx(MAD, s * 1.08, 0, .66, .08, .76, .7)
    if (som) { q.cx('#2b3236', 0, .83, .58, 1.9, .08, .6, { rx: .1 }); for (let i = 0; i < 16; i++) { q.cx('#0e1416', -.82 + i * .11, .925, .60, .012, .008, .30, { r: 0, rx: .1 }); q.cil(['#e2633a', '#f4b942', '#4fb3a5'][i % 3], -.82 + i * .11, .93, .36, .022, .03, { n: 8 }) } }
    else { q.cx('#2b3236', 0, .83, .42, .95, .03, .26); for (let i = 0; i < 3; i++) for (let k = 0; k < 12; k++) q.cx([VERM, SOL, '#4fb3a5', CREME][(i * 5 + k) % 4], -.40 + k * .073, .86, .35 + i * .075, .058, .014, .058, { r: 0 }); q.cil('#aeb8bc', .72, .83, .46, .13, .05, { n: 20, m: 'metal' }) }
    for (const s of som ? [-.62, .62] : [-.52, .52]) { q.cx('#15191c', s, .83, .98, .12, .16, .1); q.cx('#101a1d', s, .97, 1.0, .92, .52, .06) }
  })
  // pedestal do selo
  o.cx('#3d6f74', PEDESTAL[0], 0, PEDESTAL[2], .72, .86, .6); o.cx(SOL, PEDESTAL[0], .86, PEDESTAL[2], .8, .06, .68, { m: 'liso' }); o.cx('#fbf6e6', PEDESTAL[0], .92, PEDESTAL[2], .44, .012, .34, { r: 0 })
  // sofá de quem assiste
  o.em(8.0, 0, -4.4, Math.PI, q => { q.cx('#c8583a', 0, .12, 0, 2.6, .32, .95, { r: .08 }); q.cx('#b34c31', 0, .4, -.38, 2.6, .5, .24, { r: .08 }); for (const s of [-1, 1]) { q.cx('#b34c31', s * 1.3, .12, 0, .24, .55, .95, { r: .08 }); q.cx('#d9653b', s * .58, .42, .08, 1.08, .12, .7, { r: .05 }) } }); o.cx(MAD, 8.0, 0, -5.9, 1.3, .36, .6); o.cil('#f5f5f0', 7.7, .36, -5.9, .12, .2, { r2: .16 }); for (let i = 0; i < 9; i++) o.esf('#fff3cf', 7.7 + Math.sin(i * 2.4) * .08, .57, -5.9 + Math.cos(i * 2.4) * .08, .04, { n: 6 })
}

function fora(o) {
  // pátio do estúdio: asfalto, árvores, trailer, carrinho e caixa-d'água
  const r = rnd(21); o.cx('#59666a', 0, -.42, -1, 74, .1, 58, { r: 0 }); for (let i = 0; i < 9; i++) o.cx('#e9dfc8', -30 + i * 7.5, -.32, 15.2, 3.4, .015, .16, { r: 0 }); o.cx('#6f9a55', 0, -.36, -20.5, 74, .1, 11, { r: 0 }); for (const s of [-1, 1]) o.cx('#6f9a55', s * 27, -.36, 2, 14, .1, 34, { r: 0 })
  const arv = (x, z, h) => { o.cx('#6b4a30', x, -.3, z, .36, h * .5, .36); for (let i = 0; i < 4; i++) o.cx(['#4f8f4a', '#5fa556', '#3f7a3e'][i % 3], x + (r() - .5) * .7, h * .38 + i * .5, z + (r() - .5) * .7, 1.9 - i * .32, .8, 1.9 - i * .32, { r: .1 }) }
  for (const [x, z, h] of [[-20.5, -11, 4], [-22.5, -4, 3.4], [-20.8, 4, 3.8], [20.8, 3.5, 3.6], [22.8, -3, 4], [21.5, 9.5, 3.2], [-9, -18, 4.2], [2, -19, 3.8], [10, -18.4, 4.4], [-21.5, 11, 3.3], [-15, -19, 3.6]]) arv(x, z, h)
  o.em(19.6, -.3, -12.4, 0, q => { for (const a of [-1, 1]) for (const b of [-1, 1]) q.cx('#8f9aa0', a * 1.0, 0, b * 1.0, .16, 6, .16, { m: 'metal' }); for (const y of [2, 4]) for (const s of [-1, 1]) { q.cx('#8f9aa0', 0, y, s, 2, .1, .1, { m: 'metal' }); q.cx('#8f9aa0', s, y, 0, .1, .1, 2, { m: 'metal' }) } q.cil('#e2633a', 0, 5.9, 0, 1.65, 2.4, { n: 20 }); q.cil('#fbf1dd', 0, 6.7, 0, 1.67, .8, { n: 20 }); q.cil('#b34c31', 0, 8.3, 0, 1.8, 1.0, { r2: .1, n: 20 }) })
  o.em(-19.6, -.3, 8.2, .4, q => { q.cx('#eef1ec', 0, .5, 0, 2.3, 2.2, 5.4, { r: .15, s: 2 }); q.cx('#e2633a', 0, 1.1, 0, 2.34, .3, 5.42); q.cx('#9fd4e8', 1.17, 1.7, .9, .02, .6, 1.2); q.cx('#6b3a22', 1.17, .5, -1, .03, 1.8, .8); for (const z of [-1.6, 1.6]) for (const s of [-1, 1]) q.cil('#15191c', s * 1.0, .38, z, .38, .25, { rz: 1.57 }) })
  o.em(5.4, -.32, 14.2, 1.2, q => { q.cx('#fbf1dd', 0, .3, 0, 1.2, .35, 2.2, { r: .08 }); q.cx('#3d6f74', 0, .62, -.2, 1.0, .14, .6); q.cx('#3d6f74', 0, .7, -.5, 1.0, .5, .12); for (const a of [-1, 1]) { for (const b of [-.8, .7]) { q.cil('#15191c', a * .56, .24, b, .24, .16, { rz: 1.57 }); q.cx('#2b3236', a * .52, .6, b, .05, 1.25, .05) } } q.cx('#e2633a', 0, 1.84, -.05, 1.3, .07, 1.9) })
}

const SETS = {
  ep01(o) {                                                                    // cinema: palco com degraus, telão com cortina e a primeira fila
    const w = PALCO.x1 - PALCO.x0, cx = (PALCO.x0 + PALCO.x1) / 2; o.cx('#3a1f2a', cx, 0, (PALCO.z0 + PALCO.z1) / 2, w, .91, PALCO.z1 - PALCO.z0, { r: 0 }); for (let i = 0; i < 12; i++) o.cx(i % 2 ? '#8b5733' : '#7f4f2e', PALCO.x0 + w * (i + .5) / 12, .91, (PALCO.z0 + PALCO.z1) / 2, w / 12 - .01, .04, PALCO.z1 - PALCO.z0, { r: 0 })
    o.cx(SOL, cx, .06, PALCO.z1 + .02, w, .05, .04, { m: 'liso' }); for (let i = 0; i < 15; i++) o.cx('#ffe2a8', PALCO.x0 + .3 + i * (w - .6) / 14, .74, PALCO.z1 + .03, .10, .10, .03, { m: 'luz' })
    for (let i = 0; i < 5; i++) o.cx('#5f3a26', PALCO.e0 + (i + .5) * .28, 0, -12.15, .28, .19 * (i + 1), 1.7, { r: .01 })
    const z = SET.z - 3.15; for (const s of [-1, 1]) { for (let i = 0; i < 5; i++) o.cx(i % 2 ? '#a02a33' : '#8f2028', cx + s * (3.02 + i * .16), .95, z + .1 + (i % 2) * .06, .17, 3.75, .16, { r: .05 }); o.cx(SOL, cx + s * 3.72, .95, z, .1, 3.8, .3, { m: 'liso' }) }
    for (let i = 0; i < 16; i++) o.cx(i % 2 ? '#a02a33' : '#8f2028', cx - 3.55 + i * .473, 4.45, z + .16, .47, .5 + (i % 2) * .07, .14, { r: .05 }); o.cx(SOL, cx, 4.93, z + .05, 7.6, .12, .4, { m: 'liso' }); o.cx('#1c1216', cx, .95, z - .05, 5.9, 3.7, .02, { r: 0 }); 
    for (const x of [-9.2, -8.2, -2.6, -1.6]) o.em(x, 0, -4.7, Math.PI, q => { q.cx('#8f2028', 0, .16, 0, .74, .26, .62, { r: .06 }); q.cx('#a02a33', 0, .3, -.30, .74, .78, .18, { r: .07 }); for (const s of [-1, 1]) q.cx('#2a1a20', s * .42, 0, 0, .10, .62, .56) })
    o.cil('#f5f5f0', -2.62, .42, -4.62, .13, .26, { r2: .18 }); for (let i = 0; i < 6; i++) o.cx(VERM, -2.62 + Math.sin(i) * .15, .44, -4.62 + Math.cos(i) * .15, .05, .22, .02, { ry: i, r: 0 }); for (let i = 0; i < 14; i++) o.esf(i % 3 ? '#fff3cf' : '#f6d77a', -2.62 + Math.sin(i * 2.4) * .11, .69 + (i % 3) * .035, -4.62 + Math.cos(i * 2.4) * .11, .045, { n: 6 })
  },
  ep02(o) {                                                                    // estádio: gramado, gol com rede, bandeirinha e arquibancada de cenário
    for (let i = 0; i < 9; i++) o.cx(i % 2 ? '#4f9a4c' : '#58a854', -5, 0, -12.6 + i * 1.06, 8.6, .02, 1.055, { r: 0 }); const gz = SET.z - 3, W = 5.6, H = 2.5; o.cx('#fbf6df', -5, .021, gz, 8.4, .004, .1, { r: 0 }); for (const s of [-1, 1]) o.cx('#fbf6df', -5 + s * 3.9, .021, -8.2, .1, .004, 4.4, { r: 0 }); o.cx('#fbf6df', -5, .021, -6.0, 7.8, .004, .1, { r: 0 }); o.cil('#fbf6df', -5, .021, -6, .13, .006, { n: 16 })
    for (const s of [-1, 1]) { o.cil('#f8f8f4', -5 + s * W / 2, .02, gz, .065, H, { n: 14, m: 'liso' }); o.cx('#c9d3da', -5 + s * W / 2, .02, gz - 1.6, .05, 1.7, .05); o.cx('#c9d3da', -5 + s * W / 2, .02, gz - .8, .04, .04, 1.6); o.cx('#c9d3da', -5 + s * W / 2, 2.08, gz - .8, .04, .04, 1.78, { rx: -.46 }) } o.cil('#f8f8f4', -5, H + .02 - W / 2, gz, .065, W, { rz: Math.PI / 2, n: 14, m: 'liso' })
    for (let i = 0; i <= 18; i++) { const x = -5 - W / 2 + i * W / 18; o.cx('#e9eef0', x, .02, gz - 1.6, .015, 1.7, .015, { r: 0 }); o.cx('#e9eef0', x, 2.10, gz - .8, .015, .015, 1.78, { rx: -.46, r: 0 }) } for (let k = 0; k < 6; k++) o.cx('#e9eef0', -5, .1 + k * .32, gz - 1.6, W, .015, .015, { r: 0 }); for (const s of [-1, 1]) for (let k = 0; k < 6; k++) o.cx('#e9eef0', -5 + s * W / 2, .1 + k * .34, gz - .8 + (k > 4 ? .3 : 0), .015, .015, k > 4 ? 1.0 : 1.6, { r: 0 })
    const r = rnd(4); for (let k = 0; k < 3; k++) { o.cx(['#4c6fb5', '#5b80c8', '#4c6fb5'][k], -5, 0, -12.45 - k * .28, 8.6, .9 + k * .55, .28); for (let i = 0; i < 17; i++) { const x = -9.05 + i * .506, y = .9 + k * .55, c = ['#c8322a', '#fff1d6', '#ffc72e', '#2f7fb8', '#3f8f5a'][Math.floor(r() * 5)], p = ['#f0c39c', '#9a6238', '#6a4024', '#d99a6c'][Math.floor(r() * 4)]; o.cx(c, x, y, -12.4 - k * .28, .3, .3, .16); o.cx(p, x, y + .3, -12.4 - k * .28, .2, .22, .17); o.cx(['#2b1a10', '#5a3018', '#d9a441', '#15161a'][Math.floor(r() * 4)], x, y + .47, -12.41 - k * .28, .22, .08, .19) } }
    for (const s of [-1, 1]) { o.cil('#f8f8f4', -5 + s * 4.15, .02, gz, .02, 1.4, { n: 8 }); o.cx(VERM, -5 + s * 4.15 + .17, 1.12, gz, .32, .26, .015, { r: 0 }); o.cx('#8f9aa0', -5 + s * 4.55, 0, -12.2, .12, 5.2, .12, { m: 'metal' }); o.cx('#2b3236', -5 + s * 4.4, 5.0, -12.1, 1.1, .6, .12); for (let i = 0; i < 4; i++) o.cx('#fff6d6', -5 + s * 4.4 - .36 + i * .24, 5.12, -12.02, .18, .36, .03, { m: 'luz' }) }
  },
  ep05(o) {                                                                    // hospital: portas, balcão, cadeira de rodas e bancos
    for (let x = 0; x < 9; x++) for (let z = 0; z < 8; z++) o.cx((x + z) % 2 ? '#e6efec' : '#d3e2de', -9 + x, 0, -12.2 + z, .99, .02, .99, { r: 0 }); const z = -10.75
    o.cx('#dfeae6', -5, 0, z, 9, 3.6, .2, { r: 0 }); o.cx('#7fc4b8', -5, 1.0, z + .11, 9, .22, .03); o.cx('#7fc4b8', -5, 0, z + .11, 9, .14, .04); o.cx('#b9cfca', -5, 0, z + .10, 2.5, 2.8, .08); for (const s of [-1, 1]) { o.cx('#8fd0d8', -5 + s * .6, .08, z + .15, 1.1, 2.6, .05); o.cx('#dff4f6', -5 + s * .6, 1.3, z + .18, .7, 1.0, .02, { m: 'luz' }); o.cx('#c0c8cb', -5 + s * .14, 1.0, z + .2, .04, .5, .05, { m: 'metal' }) }
    o.cx('#f6faf8', -5, 2.92, z + .14, 2.6, .5, .1); for (const [w, h] of [[.3, .1], [.1, .3]]) o.cx('#2fa79b', -5.95, 3.17 - h / 2, z + .21, w, h, .03, { m: 'luz' })
    o.em(-1.9, 0, -9.0, -.35, q => { q.cx('#f6faf8', 0, 0, 0, 2.2, 1.0, .7); q.cx('#7fc4b8', 0, .98, 0, 2.3, .07, .8, { m: 'liso' }); q.cx('#2fa79b', 0, .35, .36, 1.7, .14, .02); q.cx('#1b2c31', -.5, 1.05, 0, .55, .36, .05, { ry: .3 }); q.cil('#d8473f', .5, 1.05, .1, .08, .05); q.cil('#6fae4f', .85, 1.05, 0, .07, .3, { n: 10 }) })
    o.em(-7.9, 0, -8.8, .75, q => { for (const s of [-1, 1]) { q.cil('#22282b', s * .36, .36, -.05, .36, .05, { rz: Math.PI / 2, n: 22 }); q.cil('#c0c8cb', s * .37, .36, -.05, .29, .06, { rz: Math.PI / 2, n: 22, m: 'metal' }); q.cil('#22282b', s * .3, .10, .42, .10, .05, { rz: Math.PI / 2, n: 14 }); q.cx('#c0c8cb', s * .32, .74, .05, .05, .05, .5, { m: 'metal' }); q.cx('#c0c8cb', s * .3, .5, -.32, .04, .72, .04, { m: 'metal' }) } q.cx('#2f7fb8', 0, .5, .05, .56, .07, .54); q.cx('#2f7fb8', 0, .55, -.28, .56, .62, .06); q.cx('#22282b', 0, .12, .52, .4, .04, .2) })
    for (const x of [-8.6, -7.8]) o.em(x, 0, -10.2, 0, q => { q.cx('#4fb3a5', 0, .4, 0, .62, .07, .55); q.cx('#4fb3a5', 0, .47, -.24, .62, .5, .07); for (const s of [-1, 1]) q.cx('#8f9aa0', s * .25, 0, 0, .05, .4, .45, { m: 'metal' }) })
  },
}

export default function Complexo() {
  const fixo = useMemo(() => { const o = new Obra(); fora(o); piso(o); paredes(o); setBase(o); roteiro(o); oficina(o); ilha(o); return o.grupo() }, [])
  const ep = usar(s => s.ep), set = useMemo(() => { const o = new Obra(); (SETS[ep] || SETS.ep02)(o); return o.grupo() }, [ep])
  return <><primitive object={fixo} /><primitive key={ep} object={set} /><Letreiros key={ep} ep={ep} /></>
}

// Placas pintadas: nome de cada setor e o letreiro do estúdio.
function placa(w, h, f) { const t = tela(w, h); f(t.x, w, h); t.t.needsUpdate = true; return t.t }
function Letreiros({ ep }) {
  const L = useMemo(() => {
    const nome = (txt, cor, fundo) => placa(1024, 160, (x, w, h) => { caixa(x, 0, 0, w, h, 26, fundo); escrever(x, txt, w / 2, 112, 92, cor, 800, 0, 1, 'center') })
    return [
      [nome('SET DE GRAVAÇÃO', '#fbf1dd', '#c8322a'), [-11.6, 5.35, -13.2], [4.6, .72], 0], [nome('ILHA DE MONTAGEM', '#17343a', '#f4b942'), [TELAO.x, 6.38, -13.2], [3.4, .5], 0],
      [nome('SALA DE ROTEIRO', '#17343a', '#f4b942'), [QUADRO.x, 3.86, QUADRO.z - .16], [3.6, .56], 0], [nome('OFICINA 3D', '#fbf1dd', '#2f7f78'), [9.4, 3.86, 1.96], [3.0, .56], 0],
      [placa(1024, 256, (x, w, h) => { caixa(x, 0, 0, w, h, 0, '#fbf1dd'); escrever(x, 'BRICKVILLE', w / 2, 178, 150, '#c8322a', 900, 0, 1, 'center') }), [19.6, 6.8, -10.7], [2.4, .62], 0],
      ep === 'ep05' && [placa(1024, 256, (x, w, h) => { caixa(x, 0, 0, w, h, 0, '#f6faf8'); escrever(x, 'HOSPITAL', w / 2, 172, 150, '#1f6f68', 900, 0, 1, 'center') }), [-4.72, 3.17, -10.545], [1.8, .44], 0],
    ].filter(Boolean)
  }, [])
  return L.map(([t, p, [w, h]], i) => <group key={i} position={p}>{i > 0 && i < 4 && <mesh position={[0, 0, -.05]}><boxGeometry args={[w + .12, h + .1, .08]} /><meshStandardMaterial color="#22343a" /></mesh>}<mesh><planeGeometry args={[w, h]} /><meshStandardMaterial map={t} emissiveMap={t} emissive="#ffffff" emissiveIntensity={.55} roughness={.7} transparent /></mesh></group>)
}
