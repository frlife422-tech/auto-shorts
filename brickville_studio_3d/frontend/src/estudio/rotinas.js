import { mundo, ator } from './mundo.js'
import { SET, TRILHO, ENSAIO, QUADRO, GIRO, PROVA, TELAO, PALCO } from './planta.js'
import { ESTRELA } from '../equipe.js'
import { usar } from '../loja.js'
import { ganchoPos, LIXO, MESA_IDEIAS } from './lugares.js'

// Quem faz o quê, em laço, sem ninguém mandar. Cada passo é um objeto: ir (andar), faz (pose), clipe (atuação gravada no Blender) ou segue (acompanha algo).
const g = Math.PI / 180, S = mundo.set, sorte = L => L[Math.floor(Math.random() * L.length)], camera = [0, 2, 12]
export const INICIO = {
  diretor: [-10.2, -2.6, 130 * g], oops: [-8.8, -1.75, 90 * g], cris: [-5, -4, 180 * g], sombrio: [-12.7, -8.4, 60 * g], ney: [-12.7, -4.6, 60 * g],
  bix: [-11.6, 5.7, 150 * g], brutus: [-6.6, 4.7, 200 * g], tony: [-4.8, 4.9, 230 * g], seguranca: [6.15, 3.75, -70 * g], vo: [12.4, 5.05, 0],
  confeiteiro: [6.75, -9.3, 52 * g], pipoqueiro: [13.35, -9.3, -52 * g], policial: [10, -7.4, 180 * g],
}
const ir = (x, z, o) => ({ ir: [x, z], ...o }), faz = (faz, s, o) => ({ faz, s, ...o })

// ---------------------------------------------------------------- set de gravação
// A atuação de cada episódio no set: marca inicial e as tomadas (as mesmas animações do vídeo).
const CENA = {
  sombrio: { volta: [[-9.35, -6.2], [-9.95, -11.9], [-8.4, -12.15], [-4.5, -12.14]], yaw: 0, clipes: [['cinema_atravessa', SET, { emo: k => k < .55 ? 'bravo' : 'desconfiado', boca: k => k > .72 }]], diz: 'Lorde Sombrio atravessa o telão' },
  cris: { volta: [[-3.4, -3.9], [-5.5, -4.07]], yaw: 180 * g, clipes: [['estadio_siu', SET, { emo: () => 'feliz', boca: k => k > .3 && k < .8, segura: .1 }], ['estadio_chute', SET, { emo: k => k > .55 ? 'feliz' : 'convencido', segura: 1.2 }]], diz: 'Cris R7 treina o chute' },
  ney: { volta: [[-2.9, -6.9], [-2.9, -10.6], [-4.99, -9.9]], yaw: 0, clipes: [['hospital_rola', SET, { emo: () => 'panico', boca: () => true, segura: .5 }], ['hospital_desmaio', { x: SET.x, z: SET.z + .3 }, { emo: k => k < .6 ? 'panico' : 'cansado', boca: k => k < .6 }]], diz: 'Ney ensaia a queda' },
}
function* estrela(A, k) {
  const C = CENA[k]; S.ator = k; S.diz = C.diz; S.fase = 'preparar'; S.k = 0; S.clipe = null
  if (k === 'cris') for (const [x, z] of C.volta) yield ir(x, z)
  else for (const [x, z] of C.volta) yield ir(x, z)
  yield faz('livre', .5, { yaw: C.yaw }); yield k === 'cris' ? faz('aquecer', 1.6, { yaw: C.yaw }) : faz('alongar', 1.5, { yaw: C.yaw, emo: k === 'sombrio' ? 'convencido' : 'neutro' })
  S.bateu = false; S.fase = 'claquete'; yield { faz: 'livre', yaw: C.yaw, ate: () => S.bateu, max: 5, emo: 'neutro' }
  S.fase = 'gravando'; let i = 0
  for (const [nome, onde, o] of C.clipes) { S.parte = i++; yield { clipe: nome, ancora: onde, noSet: true, usa: o.usa, ...o } }
  S.fase = 'corta'; S.tomada++; S.k = 0; S.fita = null
  yield faz(sorte(['joinha', 'comemorar']), 1.7, { olha: 'diretor' }); yield faz('livre', .8, { olha: 'diretor' })
}
function* treino(A, k, onde) {
  S.fora = S.fora || {}; yield ir(onde.x + .2, onde.z + .3); const yaw = 75 * g
  if (k === 'cris') { yield faz('aquecer', 4, { yaw }); yield faz('alongar', 3.5, { yaw }); yield { clipe: 'estadio_siu', ancora: { x: onde.x, z: onde.z - 2.4, yaw: 0 }, emo: () => 'feliz', boca: q => q > .3, segura: .8 } }
  else if (k === 'ney') { yield faz('alongar', 3, { yaw }); yield { clipe: 'hospital_desmaio', ancora: { x: onde.x, z: onde.z, yaw: 0 }, emo: q => q < .6 ? 'panico' : 'cansado', boca: q => q < .6, segura: 2 }; yield faz('livre', 1.4, { olha: 'diretor' }); yield faz('joinha', 1.6, { yaw }) }
  else { yield faz('alongar', 3, { yaw, emo: 'bravo' }); yield { clipe: 'cinema_sabre', ancora: { x: onde.x, z: onde.z - .6, yaw: 60 * g }, emo: q => q < .5 ? 'bravo' : 'surpreso', boca: q => q > .1 && q < .3, segura: .8 }; yield faz('ombros', 1.7, { yaw, olha: camera }) }
  yield faz('livre', 1.6, { olha: S.ator })
}
const doSet = k => function* (A, ep) {
  const e = ESTRELA[ep] || 'cris', fora = ['cris', 'sombrio', 'ney'].filter(x => x !== e)
  if (k === e) yield* estrela(A, k); else yield* treino(A, k, ENSAIO[fora.indexOf(k)])
}
function* diretor() {
  const f = S.fase, noAtor = () => { const a = ator(S.ator); return a ? [a.x, 1.5, a.z] : camera }
  if (f === 'claquete') { yield { faz: 'claquete', s: 1.35, yaw: 70 * g }; S.bateu = true; yield faz('megafone', 1, { olha: noAtor }) }
  else if (f === 'gravando') yield { faz: sorte(['assistir', 'enquadrar', 'assistir']), yaw: 130 * g, olha: noAtor, ate: () => S.fase !== 'gravando', max: 2.6 }
  else if (f === 'corta') { yield faz('megafone', 1.7, { olha: noAtor }); yield { faz: 'joinha', olha: noAtor, ate: () => S.fase !== 'corta', max: 2.4 } }
  else { yield { faz: 'apontar', s: 1.7, alvo: () => [-6.6, 3.0, -5.6], olha: [-6.6, 3.0, -5.6] }; yield { faz: 'enquadrar', olha: noAtor, ate: () => S.fase !== 'preparar', max: 2.4 }; if (S.fase === 'preparar') yield { faz: 'megafone', olha: noAtor, ate: () => S.fase !== 'preparar', max: 2.2 } }
}
export const LUZ = [-1.55, 1.62, -4.35]                                        // cabeça do refletor que o Prof. Oops acerta
function* oops() {
  const barra = () => [mundo.dolly.x - .62, 1.0, TRILHO.z], atras = () => [mundo.dolly.x - 1.16, TRILHO.z]
  if (S.fase === 'preparar' || S.fase === 'corta') {
    yield ir(-1.35, -.85); yield ir(-.95, -4.05); yield { faz: 'ajustar', s: 2.6, yaw: -115 * g, alvo: () => LUZ, olha: LUZ }; yield faz('enquadrar', 1.2, { olha: S.ator }); yield ir(-1.35, -.85); yield ir(TRILHO.a - .9, -.72); yield ir(TRILHO.a - 1.16, TRILHO.z)
    yield { faz: 'empurrar', alvo: barra, yaw: 90 * g, olha: S.ator, ate: () => S.fase === 'gravando', max: 30 }
  } else if (S.fase === 'claquete') { yield ir(...atras()); yield { faz: 'empurrar', alvo: barra, yaw: 90 * g, olha: S.ator, ate: () => S.fase === 'gravando', max: 8 } }
  else { yield { segue: atras, faz: 'empurrar', alvo: barra, yaw: 90 * g, olha: () => { const a = ator(S.ator); return [a.x, 1.4, a.z] }, emo: 'convencido', ate: () => S.fase !== 'gravando' }; yield faz('joinha', 1.4, { olha: 'diretor' }) }
}

// ---------------------------------------------------------------- sala de roteiro: a ideia nasce na mesa, vai para o mural e só fica se passar pelo Tony
const C = mundo.carta, noQuadro = () => ganchoPos(C.alvo), diante = d => { const p = noQuadro(); return [p[0] + .1, QUADRO.z + d] }
function* bix(A) {
  C.onde = 'mesa'; yield ir(MESA_IDEIAS[0] + .95, MESA_IDEIAS[1] + .1); yield { faz: 'digitar', s: 2.4, yaw: -90 * g }; yield faz('pensar', 1.6, { yaw: -90 * g, emo: 'desconfiado' }); yield faz('susto', .9, { yaw: 60 * g, emo: 'feliz' })
  C.n++; C.onde = 'bix'; yield { ...ir(-10.4, 4.3), faz: 'segurar' }; yield { faz: 'apresentar', s: 2.6, olha: 'tony' }
  const [x, z] = diante(A.prof + .52); yield { ...ir(x, z), faz: 'segurar' }; C.t = 1; yield { faz: 'colar', s: 1.7, yaw: Math.PI, alvo: noQuadro, olha: noQuadro }; C.onde = 'quadro'
  yield ir(x - 1.15, z + 1.25); yield { faz: 'apontar', s: 1.7, alvo: noQuadro, olha: 'tony', emo: 'feliz' }; C.fase = 'julgar'
  yield { faz: 'livre', olha: 'tony', ate: () => C.fase !== 'julgar', max: 14 }; yield C.fica ? faz('comemorar', 1.6, { olha: 'brutus' }) : faz('ombros', 1.7, { olha: 'tony' })
  yield { faz: 'livre', olha: 'tony', ate: () => C.onde !== 'tony' && C.fase !== 'pregar', max: 9 }; yield ir(-11.2, 4.9)
}
function* tony() {
  yield ir(-4.75, 4.95)
  if (C.fase !== 'julgar') { yield { faz: 'pensar', yaw: 215 * g, olha: () => { const b = ator(C.onde === 'bix' || C.onde === 'mesa' ? 'bix' : 'brutus'); return [b.x, 1.3, b.z] }, ate: () => C.fase === 'julgar', max: 5 }; if (C.fase !== 'julgar') { yield { faz: 'apontar', s: 1.4, alvo: () => ganchoPos((C.alvo + 2) % 6), olha: 'brutus' }; return } }
  const [x, z] = diante(1.75), fica = C.n % 3 !== 0; yield ir(Math.min(x + .9, -5.4), z); yield { faz: 'pensar', s: 2.2, olha: noQuadro, emo: 'desconfiado' }; C.fica = fica
  if (fica) { yield { faz: 'joinha', s: 1.5, olha: 'bix' }; C.fase = 'pregar'; yield ir(-4.75, 4.95); return }
  C.fase = 'fora'; yield { faz: 'negar', s: 1.4, olha: 'bix' }; yield ir(noQuadro()[0] + .2, QUADRO.z + 1.0); yield { faz: 'colar', s: 1.3, yaw: Math.PI, alvo: noQuadro, olha: noQuadro }; C.onde = 'tony'
  yield { ...ir(LIXO[0] - .05, LIXO[1] + .95), faz: 'segurar' }; yield { faz: 'descartar', s: 1.0, yaw: Math.PI, alvo: () => [LIXO[0], .95, LIXO[1]] }; C.onde = 'lixo'; C.cai = mundo.t; C.fase = ''; yield faz('livre', .8, { olha: 'bix' })
}
function* brutus(A) {
  yield ir(-6.6, 4.75)
  if (C.fase === 'pregar') { const [x, z] = diante(A.prof + .62); yield ir(x, z); yield { faz: 'bater', s: 1.5, yaw: Math.PI, alvo: noQuadro, olha: noQuadro }; C.preso = C.alvo; C.fase = ''; C.alvo = (C.alvo + 1) % 6; yield ir(-6.6, 4.75); yield faz('joinha', 1.4, { olha: 'bix' }); return }
  yield { faz: sorte(['pensar', 'livre', 'assistir']), yaw: 200 * g, olha: () => C.onde === 'quadro' ? noQuadro() : [ator('bix').x, 1.1, ator('bix').z], ate: () => C.fase === 'pregar', max: 3 }
  // o halter só chegou ao estúdio depois que um roteiro em Blender passou a usar halter
  if (C.fase !== 'pregar' && usar.getState().evolucao?.nivel?.props?.includes('halter') && Math.random() < .55) { yield { faz: 'rosca', yaw: 200 * g, ate: () => C.fase === 'pregar', max: 5 }; if (C.fase !== 'pregar') yield faz('comemorar', 1.1, { olha: 'bix' }) }
  else if (C.fase !== 'pregar' && Math.random() < .4) yield { faz: 'rir', s: 1.5, olha: 'bix' }
}

// ---------------------------------------------------------------- oficina 3D
export const ALAVANCA = [PROVA.x + 1.02, 1.12, PROVA.z - .62]
function* seguranca() {
  const p = mundo.prova, ali = [PROVA.x + 1.5, PROVA.z - .92], yaw = -58 * g
  yield ir(...ali); p.fase = 'sobe'; yield { faz: 'alavanca', yaw, alvo: () => [ALAVANCA[0], ALAVANCA[1] + .16, ALAVANCA[2]], olha: () => [PROVA.x, 1 + mundo.prova.y, PROVA.z], ate: () => p.fase === 'pronto', max: 6 }
  yield { faz: 'alavanca', s: .5, yaw, alvo: () => [ALAVANCA[0], ALAVANCA[1] - .16, ALAVANCA[2] + .05], olha: [PROVA.x, 2.6, PROVA.z] }; p.fase = 'solta'; yield { faz: 'susto', s: 1.0, yaw, olha: [PROVA.x, .3, PROVA.z] }; yield { faz: 'assistir', s: 1.8, yaw, olha: [PROVA.x, .3, PROVA.z] }; p.n++; yield faz('joinha', 1.4, { olha: 'vo' })
}
function* vo() {
  const m = [12.4, .73, 5.62]; yield ir(12.4, 5.0); yield { faz: 'pintar', s: 6, yaw: 0, alvo: () => m }; yield { faz: 'pensar', s: 1.6, yaw: 0, olha: m, emo: 'feliz' }; yield { faz: 'pintar', s: 4, yaw: 0, alvo: () => m }
  yield ir(11.1, 4.7); yield { faz: 'assistir', s: 2.4, olha: [GIRO.x, 1.4, GIRO.z], emo: 'feliz' }; mundo.giro.pede = true; yield { faz: 'apontar', s: 1.5, alvo: () => [GIRO.x, 1.4, GIRO.z], olha: [GIRO.x, 1.4, GIRO.z] }
}

// ---------------------------------------------------------------- ilha de montagem
const tela = [TELAO.x, 3.4, TELAO.z]
function* confeiteiro() { yield ir(6.75, -9.3); yield faz('digitar', 5 + Math.random() * 3, { yaw: 52 * g }); yield faz(sorte(['pensar', 'enquadrar']), 1.8, { olha: tela, yaw: 100 * g }); if (Math.random() < .5) yield faz('apontar', 1.4, { alvo: () => [8.4, 1.6, -13], olha: 'pipoqueiro' }) }
function* pipoqueiro() { yield ir(13.35, -9.3); yield faz('faders', 6 + Math.random() * 3, { yaw: -52 * g, emo: 'feliz' }); yield faz(sorte(['sinal', 'rir']), 1.5, { olha: 'confeiteiro' }) }
export const PEDESTAL = [11.2, 1.0, -7.7]
function* policial(A) {
  yield ir(9.6, -7.35); yield { faz: 'assistir', s: 2.5, yaw: Math.PI, olha: tela }; yield { faz: 'prancheta', s: 3.5, yaw: 200 * g }
  yield ir(PEDESTAL[0], PEDESTAL[2] - A.prof - .5); yield { faz: 'carimbar', s: 1.5, yaw: 0, alvo: () => PEDESTAL }; mundo.selo = mundo.t; yield faz('joinha', 1.5, { yaw: 0, olha: camera }); yield { faz: 'prancheta', s: 2.5, yaw: 0 }
}
export const ROTINAS = { cris: doSet('cris'), sombrio: doSet('sombrio'), ney: doSet('ney'), diretor, oops, bix, tony, brutus, seguranca, vo, confeiteiro, pipoqueiro, policial }
