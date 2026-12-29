// Planta do complexo de gravação, em metros. x: esquerda/direita, z: fundo (−) / câmera (+). yaw 0 = de frente para a câmera.
export const AREA = { x0: -15, x1: 15, z0: -13.4, z1: 11 }
export const SET = { x: -5, z: -7.4 }                                          // origem do set de gravação: as atuações do Blender são contadas daqui
export const TRILHO = { z: -1.75, a: -8.3, b: -2.3 }                           // trilho da câmera
export const ENSAIO = [{ x: -12.7, z: -8.9 }, { x: -12.7, z: -4.6 }]            // onde as estrelas de fora do episódio treinam
export const QUADRO = { x: -8.75, z: 2.12, w: 7.6, h: 2.62, y: .62 }           // mural de storyboards
export const GIRO = { x: 8.6, z: 5.3, r: 1.25 }                                 // mesa giratória da oficina
export const PROVA = { x: 4.7, z: 4.6 }                                         // teste de física
export const TELAO = { x: 10, z: -13.12, w: 9.2, h: 5.3, y: .75 }               // telão da ilha de montagem
export const MURAL = { x: 0, z: 1.55, w: 4.5, h: 2.9, y: .55 }
// Câmeras de passeio: posição, alvo, largura e altura que precisam caber na tela.
export const CAMERAS = {
  drone: { rotulo: 'Drone geral do estúdio', de: [0, 21, 25], para: [0, 0, -2.6], larg: 38, estreito: 21 },
  set: { rotulo: 'Set de gravação', de: [-2.6, 7.4, 5.2], para: [-5.4, .75, -5.7], larg: 14.2, estreito: 7.4 },
  roteiro: { rotulo: 'Sala de roteiro', de: [-7.4, 3.0, 12.6], para: [-8.7, 1.5, 3.1], larg: 10.6, estreito: 5 },
  oficina: { rotulo: 'Oficina 3D', de: [7.4, 2.9, 12.4], para: [8.6, 1.35, 4.2], larg: 11.4, estreito: 5.4 },
  ilha: { rotulo: 'Ilha de montagem', de: [10, 3.7, -1.0], para: [10, 3.05, -11.6], larg: 12, estreito: 6 },
  telao: { rotulo: 'Telão cheio', de: [TELAO.x, TELAO.y + TELAO.h / 2, -5], para: [TELAO.x, TELAO.y + TELAO.h / 2, TELAO.z], larg: 9.3, estreito: 2.9, alt: 5.2, reto: true },
  mural: { de: [0, 2.05, 8], para: [0, 2.0, MURAL.z], larg: 4.7, estreito: 4.6, alt: 3.0 },
}
export const BOTOES = ['drone', 'set', 'roteiro', 'oficina', 'ilha', 'telao']
// Altura do chão: só o palco do cinema tem degrau.
export const PALCO = { x0: -8.7, x1: -1.3, z0: -13.0, z1: -7.92, h: .95, e0: -10.1 }
export function chao(x, z, cinema) {
  if (!cinema || z > PALCO.z1 || x > PALCO.x1 || x < PALCO.e0) return 0
  return x >= PALCO.x0 ? PALCO.h : z < -11.3 ? PALCO.h * (x - PALCO.e0) / (PALCO.x0 - PALCO.e0) : 0
}
