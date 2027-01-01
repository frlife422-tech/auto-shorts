import { Obra } from './bloco.js'
// Objetos que ficam na mão. Cada grupo é filho do osso da mão: some e aparece conforme a pose.
const por = (osso, f, pos = [0, -.1, .05], rot = [0, 0, 0]) => { const o = new Obra(); f(o); const g = o.grupo(); g.position.set(...pos); g.rotation.set(...rot); g.visible = false; osso.add(g); return g }
export const ADERECOS = {
  brutus: O => ({ halter: por(O.hand_r, o => { o.cil('#c0c8cb', 0, -.30, 0, .034, .6, { n: 12, m: 'metal' }); for (const s of [-1, 1]) { o.cil('#22282b', 0, s * .23 - .065, 0, .17, .13, { n: 6 }); o.cil('#d8473f', 0, s * .31 - .01, 0, .10, .02, { n: 12 }) } }, [0, -.12, .05], [0, 0, Math.PI / 2]) }),
  diretor: (O, raiz) => ({
    claquete: por(raiz, o => { o.cx('#1c2225', 0, -.15, 0, .5, .32, .03, { r: .01 }); for (let i = 0; i < 3; i++) o.cx('#f5efdf', 0, -.07 + i * .07, .017, .44, .008, .004, { r: 0 }); for (let i = 0; i < 6; i++) { const q = -.2 + i * .08; o.cx(i % 2 ? '#f5efdf' : '#1c2225', q, .18, 0, .08, .05, .034, { r: 0 }); o.cx(i % 2 ? '#1c2225' : '#f5efdf', q, .245 + (q + .24) * .2, 0, .08, .05, .034, { r: 0, rz: .2 }) } }, [-.12, .98, .58], [-.12, 0, 0]),
    megafone: por(O.hand_r, o => { o.cil('#d8473f', 0, 0, 0, .05, .26, { r2: .15, rx: Math.PI / 2, n: 18, m: 'liso' }); o.cil('#fbf1dd', 0, .13, .245, .155, .02, { rx: Math.PI / 2, n: 18 }); o.cx('#22282b', 0, -.07, .04, .04, .1, .05) }, [0, -.10, .06], [-1.15, 0, 0]),
  }),
  policial: O => ({
    prancheta: por(O.hand_l, o => { o.cx('#8b5733', 0, 0, 0, .34, .02, .44); o.cx('#fbf6e6', 0, .02, .01, .29, .008, .37, { r: 0 }); o.cx('#c0c8cb', 0, .02, -.19, .12, .03, .05, { m: 'metal' }); for (let i = 0; i < 6; i++) o.cx(i < 4 ? '#3f7f58' : '#b9b09a', -.10, .03, -.12 + i * .05, .03, .003, .03, { r: 0 }), o.cx('#6d6a5e', .03, .03, -.12 + i * .05, .16, .002, .012, { r: 0 }) }, [-.12, -.11, .10], [.95, 0, 0]),
    carimbo: por(O.hand_r, o => { o.cil('#5d371f', 0, -.02, 0, .035, .13, { n: 10 }); o.esf('#5d371f', 0, .12, 0, .05); o.cil('#d8473f', 0, -.07, 0, .085, .05, { n: 18 }) }, [0, -.13, .02]),
  }),
  vo: O => ({ pincel: por(O.hand_r, o => { o.cil('#8b5733', 0, -.02, 0, .014, .22, { n: 8 }); o.cil('#c0c8cb', 0, -.06, 0, .02, .05, { n: 8, m: 'metal' }); o.cil('#d8473f', 0, -.14, 0, .008, .08, { r2: .022, n: 8 }) }, [0, -.12, .05], [-.5, 0, 0]) }),
  oops: O => ({ martelo: por(O.hand_r, o => { o.cil('#8b5733', 0, 0, 0, .018, .3, { rx: Math.PI / 2, n: 8 }); o.cx('#7b868c', 0, .09, .14, .06, .17, .07, { m: 'metal' }) }, [0, -.10, .05]) }),
}
