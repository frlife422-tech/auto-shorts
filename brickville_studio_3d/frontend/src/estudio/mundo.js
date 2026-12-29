import * as T from 'three'
// Estado vivo do estúdio, fora do React: os bonecos, os objetos e as câmeras leem e escrevem aqui a cada quadro.
export const mundo = {
  t: 0, atores: {},
  set: { fase: 'preparar', bateu: false, tomada: 1, k: 0, ator: 'cris', clipe: null, quadro: 0, ancora: null },
  dolly: { x: -8.3, foco: new T.Vector3(-5, 1.2, -5) },
  carta: { onde: 'mesa', n: 0, alvo: 0 },                                      // a ideia que está passando de mão em mão
  prova: { fase: 'sobe', t: 0, n: 0 }, giro: { k: 'ferro', n: 0, emo: 0 }, selo: 0, mesaSom: [0, 0, 0, 0, 0, 0, 0, 0],
}
export const ator = k => mundo.atores[k]
if (new URLSearchParams(location.search).has('teste')) window.mundo = mundo
