import { QUADRO } from './planta.js'
// Mural de roteiro: em cima os quadros do episódio, embaixo a fileira de ganchos em teste.
export const CARTAO = { w: .92, h: .62 }
export const ganchoPos = i => [QUADRO.x - QUADRO.w / 2 + .75 + i * 1.16, QUADRO.y + .44, QUADRO.z + .12]
export const LIXO = [-3.35, 4.1], MESA_IDEIAS = [-13.1, 5.6]
