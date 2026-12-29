import { useEffect, useMemo, useRef, useState } from 'react'
import { useFrame } from '@react-three/fiber'
import * as T from 'three'
import { Obra, tela, escrever, caixa } from './bloco.js'
import { SALA, MESA, ESTACAO, frente } from './planta.js'
import { pegar, maoDigitando } from './Boneco.jsx'
import { EQUIPE } from '../equipe.js'
import { usar, bloqueios } from '../loja.js'

const { L, P, A } = SALA, X = L / 2, Z = P / 2
const PAREDE = '#2f5158', RODAPE = '#1d363b', PISO = ['#8f5836', '#85502f', '#99613d', '#7c4a2b'], CREME = '#f1e3c4', TIJOLO = ['#b5553a', '#a94c33', '#bf6143', '#9d452e'], AC = ['#e8b04a', '#d9653b', '#3d6f74', '#28474d'], MAD = '#7a4a2b', ESC = '#22343a'
const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647

function estrutura() {
  const o = new Obra(), r = rnd(11)
  o.cx('#5b3a26', 0, -.12, 3, L, .1, P + 6, { r: 0 })
  for (let i = 0; i < 40; i++) { const z = -Z + .25 + i * .5; let x = -X - r() * 1.8; while (x < X) { const w = 1.6 + r() * 1.3, a = Math.max(-X, x), b = Math.min(X, x + w); if (b - a > .1) o.cx(PISO[Math.floor(r() * 4)], (a + b) / 2, -.03, z, b - a - .012, .03, .488, { r: 0 }); x += w } }
  // fundo e laterais: tijolo à vista até a metade, parede pintada e rodapé
  o.cx(PAREDE, 0, 0, -Z - .1, L + .4, A, .2, { r: 0 }); o.cx(RODAPE, 0, 0, -Z + .03, L, .22, .06)
  o.cx(PAREDE, X + .1, 0, 3, .2, A, P + 6, { r: 0 }); o.cx(RODAPE, X - .03, 0, 3, .06, .22, P + 6)
  // parede da janela (esquerda), com vão
  const ja = { a: -4.9, b: 1.5, y0: 1.35, y1: 4.7 }; o.cx(PAREDE, -X - .1, 0, 0, .2, ja.y0, P, { r: 0 }); o.cx(PAREDE, -X - .1, 0, Z + 3, .2, A, 6, { r: 0 }); o.cx(PAREDE, -X - .1, ja.y1, 0, .2, A - ja.y1, P, { r: 0 }); o.cx(PAREDE, -X - .1, ja.y0, (-Z + ja.a) / 2, .2, ja.y1 - ja.y0, ja.a + Z, { r: 0 }); o.cx(PAREDE, -X - .1, ja.y0, (Z + ja.b) / 2, .2, ja.y1 - ja.y0, Z - ja.b, { r: 0 }); o.cx(RODAPE, -X + .03, 0, 0, .06, .22, P)
  for (let k = 0; k <= 4; k++) o.cx(CREME, -X - .02, ja.y0, ja.a + (ja.b - ja.a) * k / 4, .16, ja.y1 - ja.y0, .1)
  for (const y of [ja.y0 - .08, (ja.y0 + ja.y1) / 2, ja.y1 - .04]) o.cx(CREME, -X + (y < 2 ? .1 : -.02), y, (ja.a + ja.b) / 2, y < 2 ? .42 : .16, .11, ja.b - ja.a + .2)
  // faixas de tijolo ao lado do telão
  for (const s of [-1, 1]) for (let y = 0; y < 21; y++) for (let k = 0; k < 7; k++) { const w = .5, x0 = 4.42 + k * w + (y % 2 ? .25 : 0); if (x0 > X - .1) continue; const w2 = Math.min(w, X - x0) - .02; o.cx(TIJOLO[Math.floor(r() * 4)], s * (x0 + w2 / 2), .24 + y * .3, -Z + .03, w2, .275, .07, { r: .012 }) }
  // parede acústica (direita): cunhas de espuma em dois tons
  for (let z = 0; z < 13; z++) for (let y = 0; y < 5; y++) { const c = AC[(z * 2 + y * 3 + (z * y) % 3) % 4], v = (z + y) % 2; o.em(X - .02, .75 + y * .95, -5.7 + z * .95, -Math.PI / 2, q => { for (let i = 0; i < 4; i++) v ? q.cx(c, -.33 + i * .22, 0, .06, .17, .9, .12, { r: .05 }) : q.cx(c, 0, .02 + i * .22, .06, .9, .17, .12, { r: .05 }) }) }
  // forro: vigas, trilho e calhas de luz
  for (let k = 0; k < 8; k++) o.cx('#5a3825', 0, A - .42, -Z + 1 + k * 2.35, L, .34, .26)
  o.cx('#3a2519', 0, A - .06, 3, L, .08, P + 6, { r: 0 })
  for (const x of [-5.3, 5.3]) { o.cx(ESC, x, A - .62, .3, .07, .07, 11, { m: 'metal' }); for (let k = 0; k < 4; k++) { const z = -4.4 + k * 2.6; o.cil(ESC, x, A - .92, z, .13, .3, { r2: .1, m: 'metal' }); o.cil('#ffd9a0', x, A - .94, z, .11, .03, { m: 'luz' }) } }
  // tapete da mesa, em blocos
  for (let i = -5; i <= 5; i++) for (let j = -4; j <= 4; j++) { const b = Math.abs(i) === 5 || Math.abs(j) === 4; o.cx(b ? '#e2a23c' : (i + j) % 2 ? '#2f6a70' : '#285b61', i * .5, 0, MESA.z + j * .5 - .1, .49, .022, .49, { r: 0 }) }
  // mesa de debate
  o.cil('#f0b64c', MESA.x, .86, MESA.z, MESA.r, .1, { n: 40, m: 'liso' }); o.cil(MAD, MESA.x, .8, MESA.z, MESA.r - .06, .07, { n: 40 }); o.cil('#c8583a', MESA.x, .12, MESA.z, .3, .7, { r2: .2, n: 8 }); o.cil(ESC, MESA.x, 0, MESA.z, .7, .12, { r2: .5, n: 8 })
  for (const [a, d, c, w] of [[-.9, .72, '#fbf1dd', .34], [.35, .8, '#fbf1dd', .3], [1.4, .7, '#f7dc8c', .22], [2.6, .72, '#fbf1dd', .3]]) o.cx(c, MESA.x + Math.sin(a) * d, .96, MESA.z + Math.cos(a) * d, w, .012, w * 1.3, { ry: a, r: 0 })
  for (const [a, c] of [[-1.7, '#d8473f'], [.9, '#4fb3a5'], [2.1, '#9b6bd3']]) { const x = MESA.x + Math.sin(a) * .82, z = MESA.z + Math.cos(a) * .82; o.cil(c, x, .96, z, .055, .12, { m: 'liso' }); o.cx(c, x + .075, .98, z, .05, .07, .02, { m: 'liso' }) }
  // refletores de estúdio, pendurados no forro para não tampar ninguém
  for (const s of [-1, 1]) o.em(s * 3.9, 0, 2.6, 0, q => { for (const l of [-.6, .6]) q.cx(ESC, l, A - .95, 0, .03, .75, .03, { m: 'metal' }); q.cx(ESC, 0, A - 1.05, 0, 1.7, .1, .8); q.cx('#ffe2b5', 0, A - 1.07, 0, 1.58, .03, .68, { m: 'luz' }) })
  // plantas e caixas de rolo de filme
  for (const [x, z, h] of [[-6.75, 5.2, 1.2], [6.85, -5.9, 1.3], [-6.8, -3.0, 1.0]]) { o.cx('#d9653b', x, 0, z, .46, .42, .46); o.cx('#4a2f1f', x, .4, z, .38, .04, .38); for (let i = 0; i < 16; i++) { const a = i * 2.4, d = .06 + r() * .17; o.cx(['#4f8f4a', '#5fa556', '#3f7a3e'][i % 3], x + Math.sin(a) * d, .42 + r() * h * .5, z + Math.cos(a) * d, .07, .3 + r() * h * .4, .07, { rx: Math.cos(a) * .4, rz: -Math.sin(a) * .4 }) } }
  for (const [x, z, n] of [[6.7, 5.7, 3]]) for (let i = 0; i < n; i++) o.cil(['#8f9aa0', '#c0c8cb', '#7b868c'][i], x, i * .1, z, .3, .09, { m: 'metal', n: 24 })
  return o.grupo()
}

// Moldura e console do telão.
function molduraTelao() {
  const o = new Obra(), z = -Z + .08; o.cx('#16262a', 0, 2.08, z, 8.3, 4.1, .16, { r: .06 }); o.cx('#e2a23c', 0, 2.02, z + .04, 8.4, .05, .2, { m: 'liso' }); o.cx('#e2a23c', 0, 6.17, z + .04, 8.4, .05, .2, { m: 'liso' })
  for (const s of [-1, 1]) { o.cx('#101c1f', s * 4.42, 2.4, z + .05, .42, 1.6, .3); for (const y of [2.75, 3.45]) o.cil('#2b454b', s * 4.42, y, z + .17, .14, .06, { rx: Math.PI / 2 }) }
  return o.grupo()
}

// Prateleira com as miniaturas dos lugares da cidade.
function prateleira() {
  const o = new Obra(), T0 = .92
  o.cx(MAD, 0, 0, 0, 7.8, .9, .44); for (let i = 0; i < 6; i++) { const x = -3.25 + i * 1.3; o.cx('#5d371f', x, .1, .215, 1.16, .7, .03); o.cx('#e2a23c', x, .46, .235, .3, .05, .03, { m: 'metal' }) }
  o.cx('#8b5733', 0, .9, .02, 7.95, .05, .56)
  o.em(-3.2, T0 + .03, .02, 0, q => { q.cx('#8f2f3a', 0, 0, 0, .8, .62, .36); q.cx('#e8b04a', 0, .3, .2, .74, .09, .08); q.cx('#fff1c9', 0, .39, .2, .6, .16, .05, { m: 'luz' }); q.cx('#e8b04a', 0, .55, .19, .12, .32, .06); for (const x of [-.22, 0, .22]) q.cx('#2a1a20', x, 0, .185, .15, .24, .02); q.cx('#5f1f29', 0, .62, 0, .86, .05, .4) })
  o.em(-2.15, T0 + .03, .02, 0, q => { q.cx('#4f9a4c', 0, 0, 0, .62, .06, .3, { r: 0 }); for (let i = 0; i < 3; i++) { q.cx(['#4c6fb5', '#5b80c8', '#4c6fb5'][i], 0, .02 + i * .07, -.2 - i * .035, .86, .07 + i * .02, .06); for (const s of [-1, 1]) q.cx(['#c9d3da', '#b5c1ca', '#c9d3da'][i], s * (.36 + i * .04), .02 + i * .07, 0, .06, .08 + i * .02, .36) } q.cx('#f5f5f0', -.2, .06, 0, .02, .14, .16, { r: 0 }); q.cx('#f5f5f0', .2, .06, 0, .02, .14, .16, { r: 0 }); q.cx('#fbf6df', 0, .062, 0, .008, .004, .28, { r: 0 }); for (const x of [-.4, .4]) { q.cx('#8f9aa0', x, .1, -.26, .03, .5, .03); q.cx('#fff6d6', x, .58, -.24, .16, .08, .03, { m: 'luz' }) } })
  o.em(2.35, T0 + .03, .02, 0, q => { q.cx('#eef1ec', 0, 0, 0, .5, .72, .34); q.cx('#d9e2de', .3, 0, .02, .3, .4, .32); for (let y = 0; y < 3; y++) for (let x = 0; x < 3; x++) q.cx('#9fd4e8', -.15 + x * .15, .2 + y * .17, .175, .09, .1, .01, { m: 'luz' }); q.cx('#7fc4b8', 0, 0, .18, .16, .15, .02); q.cx('#2fa79b', 0, .76, .1, .06, .2, .05, { m: 'luz' }); q.cx('#2fa79b', 0, .83, .1, .2, .06, .05, { m: 'luz' }) })
  o.em(3.35, T0 + .03, .02, 0, q => { q.cx('#c65a38', 0, 0, 0, .78, .44, .34); for (let i = 0; i < 6; i++) q.cx(i % 2 ? '#f5efdf' : '#c8372f', -.325 + i * .13, .26, .22, .128, .05, .14, { rx: .35, r: 0 }); q.cx('#fbe3a6', -.17, .06, .175, .28, .18, .01, { m: 'luz' }); q.cx('#6b3a22', .2, 0, .175, .16, .24, .01); q.cx('#efc25a', 0, .48, 0, .36, .05, .3, { m: 'liso' }); q.cx('#d8473f', -.08, .53, .04, .08, .02, .08); q.cx('#d8473f', .1, .53, -.05, .08, .02, .08); q.cx('#8e3b22', 0, .44, 0, .84, .04, .38) })
  return o.grupo()
}

// Cofre da voz: a trava dos créditos pagos, sempre à vista.
function cofre() { const o = new Obra(); o.cx('#3c4d57', 0, 0, 0, 1.0, 1.05, .7, { r: .05, m: 'metal' }); o.cx('#4d626e', 0, .12, .36, .84, .82, .05, { r: .04, m: 'metal' }); o.cil('#d3dbdf', .22, .46, .42, .13, .05, { rx: Math.PI / 2, m: 'metal' }); for (let i = 0; i < 4; i++) o.cx('#eef2f3', .22, .425, .45, .38, .035, .03, { rz: i * Math.PI / 4, m: 'metal' }); o.cx('#e2a23c', -.26, .5, .4, .2, .16, .06, { m: 'liso' }); o.cx('#c08a2c', -.26, .64, .4, .13, .1, .03, { m: 'metal' }); return o.grupo() }

// Mesa de trabalho sob medida: a mão de cada um cai em cima do teclado.
function mesaDe(k, j) {
  const o = new Obra(), m = maoDigitando(j), dim = j.dims, prof = dim[3] / 2, h = m.y - .10, z0 = prof + .07, larg = Math.max(1.5, dim[2] + .75), fim = Math.max(m.z + .62, z0 + .62), cor = EQUIPE[k].cor, zc = (z0 + fim) / 2, f = fim - z0
  o.cx('#8b5733', 0, h - .06, zc, larg, .06, f, { m: 'liso' }); o.cx(cor, 0, h - .062, fim - .01, larg + .02, .066, .05, { m: 'liso' }); for (const s of [-1, 1]) o.cx(MAD, s * (larg / 2 - .06), 0, zc, .07, h - .06, f - .1); o.cx('#6a4027', 0, h * .3, fim - .07, larg - .1, h * .62, .04)
  o.cx('#2a3c42', 0, h, m.z, Math.max(.42, m.x * 2 + .16), .03, .2); for (let y = 0; y < 3; y++) for (let x = 0; x < 9; x++) o.cx('#e9dfc8', (x - 4) * Math.max(.042, m.x * .21), h + .03, m.z - .055 + y * .055, Math.max(.034, m.x * .17), .012, .042, { r: 0 })
  // monitor de costas para a sala, com o emblema aceso
  const mw = Math.min(.56, larg * .34), mz = fim - .13, my = h + .05, ax = -larg / 2 + mw / 2 + .06; o.cx(ESC, ax, h, mz, .24, .02, .16, { m: 'metal' }); o.cx(ESC, ax, h, mz, .05, .16, .04, { m: 'metal' }); o.cx('#1b2c31', ax, my, mz, mw, mw * .56, .045); o.cx(cor, ax, my + mw * .2, mz + .026, .1, .1, .01, { m: 'luz' }); o.cx('#bfe6ea', ax, my + .02, mz - .026, mw - .05, mw * .56 - .05, .006, { m: 'luz', r: 0 })
  const e = larg / 2 - .2, t = h
  const coisas = {
    bix: () => { for (let i = 0; i < 3; i++) o.cx(['#2b2b33', '#d8473f', '#4fb3a5'][i], e - .02, t + i * .02, mz - .02, .1, .018, .19, { ry: i * .4 }); o.cil('#6fd06a', e - .2, t, mz - .02, .035, .13, { m: 'metal' }); o.cil('#6fd06a', e - .3, t, mz + .02, .035, .13, { m: 'metal' }); o.cx('#fbf1dd', e - .1, t, fim - .3, .2, .1, .03, { rx: -.3 }) },
    brutus: () => { for (const s of [-1, 1]) for (let i = 0; i < 2; i++) o.cil('#39464c', e - .22 + s * (.13 + i * .045), t + .03, mz - .02, .1 - i * .02, .05, { rz: Math.PI / 2, n: 8 }); o.cil('#c0c8cb', e - .22, t + .115, mz - .02, .02, .22, { rz: Math.PI / 2, n: 10, m: 'metal' }); o.cil('#1f6fb0', e + .06, t, mz - .1, .07, .2, { n: 16 }); o.cil('#f4b942', e + .06, t + .2, mz - .1, .074, .035, { n: 16 }) },
    diretor: () => { o.cx('#22282b', e - .1, t, mz, .32, .22, .025, { rx: -.2 }); for (let i = 0; i < 5; i++) o.cx(i % 2 ? '#f5efdf' : '#22282b', e - .1 - .128 + i * .064, t + .225, mz - .04, .062, .045, .03, { rx: -.2, r: 0 }); o.cil('#d8473f', e - .4, t + .06, mz - .02, .035, .2, { r2: .09, rx: 1.35, n: 16 }) },
    oops: () => { o.cx('#e8762d', e - .1, t + .05, mz - .05, .13, .13, .13, { ry: .5, rx: .3 }); for (const [c, a] of [['#d8473f', [.24, .014, .014]], ['#6fae4f', [.014, .24, .014]], ['#5b8def', [.014, .014, .24]]]) o.cx(c, e - .3 + a[0] / 2, t + .01, mz - .06 + a[2] / 2, a[0], a[1], a[2], { r: 0 }); },
    confeiteiro: () => { o.cil('#f5efdf', e - .12, t, mz - .05, .17, .02); o.cil('#f08bab', e - .12, t + .02, mz - .05, .13, .11); o.cil('#fff6ea', e - .12, t + .13, mz - .05, .135, .03); o.esf('#d8473f', e - .12, t + .18, mz - .05, .03) },
    pipoqueiro: () => { o.cx('#d8473f', e - .06, t, mz - .04, .28, .1, .24); for (const x of [-.12, .12]) for (const z of [-.1, .1]) o.cx('#e2a23c', e - .06 + x, t + .1, mz - .04 + z, .02, .3, .02); o.cx('#dff1f5', e - .06, t + .1, mz - .04, .24, .3, .2, { m: 'vidro' }); for (let i = 0; i < 22; i++) o.esf(i % 3 ? '#fff3cf' : '#f6d77a', e - .06 + Math.sin(i * 2.4) * .075, t + .12 + (i % 5) * .025, mz - .04 + Math.cos(i * 2.4) * .06, .024, { n: 7 }); o.cx('#d8473f', e - .06, t + .4, mz - .04, .3, .05, .26) },
    seguranca: () => { o.cil('#22343a', e - .1, t, mz - .03, .02, .24, { rx: 1.2, n: 8 }); o.cil('#22343a', e - .1, t + .05, mz + .05, .09, .02, { rx: Math.PI / 2 }); o.cx('#fbf1dd', e - .4, t, mz - .1, .22, .02, .3, { ry: .2 }) },
    policial: () => { o.cx('#fbf1dd', e - .3, t, mz - .1, .22, .02, .3, { ry: -.2 }); o.cil('#8f2f3a', e - .08, t, mz - .03, .05, .04); o.cil('#5d371f', e - .08, t + .04, mz - .03, .02, .1, { n: 8 }) },
    tony: () => { o.cx('#d9b98a', e - .16, t, mz - .1, .42, .045, .42, { ry: .15 }); o.cx('#c8372f', e - .16, t + .046, mz - .1, .2, .004, .2, { ry: .15 }); o.cil('#6fae4f', e - .5, t, mz - .02, .05, .1) },
    vo: () => { o.cx('#8a4f9e', e - .2, t, mz - .1, .34, .07, .44, { ry: -.2 }); o.cx('#fbf1dd', e - .2, t + .012, mz - .095, .33, .046, .43, { ry: -.2, r: 0 }); o.cil('#f5efdf', e - .5, t, mz - .03, .06, .08, { m: 'liso' }); o.esf('#f08bab', e - .02, t + .06, mz + .02, .06) },
  }; coisas[k]?.()
  return { g: o.grupo(), h: j.height, dh: h, fim }
}

function Estacao({ k }) {
  const s = ESTACAO[k], [m, setM] = useState(null), pin = useMemo(() => tela(640, 320), []), mat = useRef(), luz = useRef(), [px, pz] = frente(s, k === 'brutus' ? -1.0 : -.85)
  const ativo = usar(q => q.estacao === k || q.fala?.quem === k), cena = usar(q => q.d?.linha.cenas[q.cena]?.nome), n = usar(q => (q.d?.achados || []).filter(a => a.quem === k && a.nivel === 'bloqueia').length), rot = usar(q => q.d?.linha.cenas[q.cena]?.rotulo)
  useEffect(() => { pegar(k).then(j => setM(mesaDe(k, j))) }, [k])
  useEffect(() => {
    let vivo = true; const f = () => {
      if (!vivo) return; const { x, t } = pin, E = EQUIPE[k]; x.fillStyle = ativo ? '#17343a' : '#132a2f'; x.fillRect(0, 0, 640, 320); caixa(x, 0, 0, 22, 320, 0, E.cor); escrever(x, E.nome, 56, 96, 72, ativo ? '#fff8e6' : '#cfc4a8', 800); escrever(x, E.cargo, 58, 146, 34, E.cor, 600)
      caixa(x, 56, 186, 540, 92, 18, ativo ? E.cor : n ? '#7e2b2e' : '#1f3d43'); escrever(x, ativo ? 'Analisando' + (cena ? ': ' + (rot || cena) : '') : n ? `${n} ${n > 1 ? 'bloqueios' : 'bloqueio'} neste vídeo` : 'Tudo certo por aqui', 84, 246, 38, ativo ? '#142a2e' : n ? '#ffd9d2' : '#9fb7b4', 700, 490); t.needsUpdate = true
    }; document.fonts.ready.then(f); return () => { vivo = false }
  }, [ativo, cena, n, rot, k])
  useFrame((_, dt) => { if (mat.current) mat.current.emissiveIntensity = T.MathUtils.damp(mat.current.emissiveIntensity, ativo ? 1.15 : .6, 6, dt); if (luz.current) luz.current.intensity = T.MathUtils.damp(luz.current.intensity, ativo ? 9 : 0, 6, dt) })
  if (!m) return null
  const alto = Math.max(2.12, m.h + .3), w = 1.7, h = .85, chapa = k === 'tony' || k === 'vo'
  return <>
    <group position={[s.x, 0, s.z]} rotation-y={s.yaw}><primitive object={m.g} /></group>
    <group position={chapa ? [s.x, m.dh * .5 - (alto + h / 2) * .62, s.z + m.fim + .03] : [px, 0, pz]} rotation-y={s.yaw} scale={chapa ? .62 : 1}>
      {chapa ? null : <mesh position={[0, alto / 2, -.05]} castShadow><boxGeometry args={[.08, alto, .06]} /><meshStandardMaterial color={ESC} metalness={.6} roughness={.4} /></mesh>}
      <mesh position={[0, alto + h / 2, -.03]} castShadow><boxGeometry args={[w + .1, h + .1, .08]} /><meshStandardMaterial color="#101c1f" roughness={.5} /></mesh>
      <mesh position={[0, alto + h / 2, .015]}><planeGeometry args={[w, h]} /><meshStandardMaterial ref={mat} color="#000" emissive="#fff" emissiveMap={pin.t} emissiveIntensity={.4} roughness={1} envMapIntensity={0} /></mesh>
      <pointLight ref={luz} position={[0, alto + .1, 1.5]} color={EQUIPE[k].cor} intensity={0} distance={4.5} decay={2} />
    </group>
  </>
}

function Sirene() {                                                            // acesa enquanto o vídeo aberto tiver bloqueio
  const g = useRef(), l = useRef(), m = useRef(), faixa = useRef()
  useFrame((st, dt) => {
    const s = usar.getState(), n = bloqueios(s.d), forte = !!s.alerta, t = st.clock.elapsedTime; g.current.rotation.y += dt * (forte ? 9 : n ? 2.6 : 0)
    l.current.intensity = T.MathUtils.damp(l.current.intensity, forte ? 90 : n ? 14 : 0, 7, dt); m.current.emissiveIntensity = n || forte ? (forte ? 3.4 : 1.3) + Math.sin(t * (forte ? 14 : 3)) * .5 : .05; faixa.current.emissive.set(forte || n ? '#ff3b30' : '#56c2a6'); faixa.current.emissiveIntensity = forte ? 1.7 + Math.sin(t * 14) : n ? .8 : .7
  })
  const s = ESTACAO.seguranca, z = (s.z + ESTACAO.policial.z) / 2
  return <><group position={[X - .5, 4.35, z]}><mesh><cylinderGeometry args={[.2, .24, .1, 20]} /><meshStandardMaterial color={ESC} metalness={.6} roughness={.35} /></mesh><mesh position={[0, .2, 0]}><cylinderGeometry args={[.13, .17, .3, 20]} /><meshStandardMaterial ref={m} color="#c8372f" emissive="#ff2a1c" emissiveIntensity={.1} transparent opacity={.9} /></mesh>
    <group ref={g} position={[0, .25, 0]}><spotLight ref={l} position={[0, 0, 0]} color="#ff3a2a" angle={.55} penumbra={.7} distance={16} decay={1.4} intensity={0}><object3D attach="target" position={[-4, -1.2, 0]} /></spotLight></group></group>
    <mesh position={[0, 1.97, -Z + .22]}><boxGeometry args={[8.4, .05, .03]} /><meshStandardMaterial ref={faixa} color="#111" emissive="#56c2a6" emissiveIntensity={.7} /></mesh></>
}

function Quadros() {                                                           // cofre, relógio da trava e placa do estúdio
  const p = useMemo(() => tela(512, 256), []), q = useMemo(() => tela(1024, 220), [])
  useEffect(() => { document.fonts.ready.then(() => {
    let { x, t } = p; x.fillStyle = '#10251f'; x.fillRect(0, 0, 512, 256); escrever(x, 'GASTO PAGO', 256, 62, 34, '#9fd8b8', 600, 0, 1, 'center'); escrever(x, 'R$ 0,00', 256, 160, 96, '#b9f5cf', 800, 0, 1, 'center'); escrever(x, 'trancado até você aprovar', 256, 218, 30, '#9fd8b8', 500, 0, 1, 'center'); t.needsUpdate = true
    ;({ x, t } = q); x.fillStyle = '#c8583a'; x.fillRect(0, 0, 1024, 220); x.fillStyle = '#b34a2e'; for (let y = 0; y < 5; y++) for (let k = 0; k < 12; k++) x.fillRect(k * 92 + (y % 2) * 46 - 46, y * 46, 88, 42); escrever(x, 'Brickville Studio', 512, 146, 106, '#fff3d6', 800, 0, 1, 'center'); t.needsUpdate = true }) }, [])
  const c = useMemo(cofre, [])
  return <>
    <group position={[-X + .62, 0, 1.0]} rotation-y={Math.PI / 2 - .05}><primitive object={c} /><mesh position={[0, 1.32, .1]}><planeGeometry args={[.86, .43]} /><meshBasicMaterial map={p.t} toneMapped={false} /></mesh><mesh position={[0, 1.32, .07]}><boxGeometry args={[.94, .51, .05]} /><meshStandardMaterial color={ESC} /></mesh></group>
    <group position={[X - .22, 5.35, .4]} rotation-y={-Math.PI / 2}><mesh castShadow><boxGeometry args={[4.4, .95, .12]} /><meshStandardMaterial color="#8e3b22" /></mesh><mesh position={[0, 0, .066]}><planeGeometry args={[4.3, .87]} /><meshStandardMaterial map={q.t} roughness={.6} emissiveMap={q.t} emissive="#fff" emissiveIntensity={.35} /></mesh></group>
  </>
}

export default function Sala() {
  const base = useMemo(estrutura, []), mold = useMemo(molduraTelao, []), pr = useMemo(prateleira, []), ceu = useMemo(() => { const { q, x, t } = tela(64, 256), g = x.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, '#7fb3cf'); g.addColorStop(.45, '#f7c98b'); g.addColorStop(.75, '#f59a5b'); g.addColorStop(1, '#c9684b'); x.fillStyle = g; x.fillRect(0, 0, 64, 256); return t }, [])
  const predios = useMemo(() => { const o = new Obra(), r = rnd(5); for (let i = 0; i < 9; i++) { const h = 1.8 + r() * 2.6; o.cx(['#8a5a5a', '#a4684f', '#6f5f74', '#b77a55'][i % 4], -13 - r() * 3, -.5, -8 + i * 1.7, 1.3, h, 1.4, { r: 0 }); for (let y = 0; y < 3; y++) for (let z = 0; z < 2; z++) o.cx('#ffe0a0', -12.3, h - 1.1 - y * .55 + .2, -8.3 + i * 1.7 + z * .55, .05, .26, .22, { m: 'luz', r: 0 }) } return o.grupo() }, [])
  return <>
    <primitive object={base} /><primitive object={mold} />
    <group position={[0, 0, -Z + .3]}><primitive object={pr} /></group>
    <mesh position={[-17.5, 3.4, -1.5]} rotation-y={Math.PI / 2}><planeGeometry args={[34, 13]} /><meshBasicMaterial map={ceu} toneMapped={false} /></mesh><primitive object={predios} />
    {Object.keys(ESTACAO).map(k => <Estacao key={k} k={k} />)}
    <Sirene /><Quadros />
  </>
}
