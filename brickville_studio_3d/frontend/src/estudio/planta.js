// Planta da sala, em metros. x: esquerda/direita, z: fundo (−) / câmera (+). yaw 0 = de frente para a câmera.
export const SALA = { L: 14.8, P: 14, A: 6.5 }, MESA = { x: 0, z: .55, r: 1.1 }
const e = (x, z, graus) => ({ x, z, yaw: graus * Math.PI / 180 })
export const ESTACAO = {
  bix: e(-5.75, 2.75, 62), brutus: e(-5.45, -.75, 56), diretor: e(-4.75, -4.35, 30),
  confeiteiro: e(4.35, -4.55, -24), pipoqueiro: e(5.85, -3.05, -42), oops: e(5.95, -.65, -58), seguranca: e(5.95, 1.65, -62), policial: e(5.95, 3.65, -66),
  tony: e(-1.05, -4.85, 0), vo: e(1.15, -4.85, 0),
}
// Sai pela lateral da mesa de trabalho antes de atravessar a sala.
const LADO = { bix: -1, brutus: 1, diretor: 1, confeiteiro: -1, pipoqueiro: -1, oops: 1, seguranca: -1, policial: -1, tony: -1, vo: 1 }
export const frente = (s, f, l = 0) => [s.x + Math.sin(s.yaw) * f + Math.cos(s.yaw) * l, s.z + Math.cos(s.yaw) * f - Math.sin(s.yaw) * l]
const saida = k => { const s = ESTACAO[k], l = LADO[k] * (k === 'brutus' ? 1.75 : 1.3); return [frente(s, 0, l), frente(s, 1.55, l)] }

export function lugarNaMesa(quem, k) {                                         // meio círculo no fundo da mesa: todos de rosto para a câmera
  const ordem = [...quem].sort((a, b) => ESTACAO[a].x - ESTACAO[b].x), n = ordem.length, i = ordem.indexOf(k), abre = n > 1 ? Math.min(2.5, .85 * (n - 1)) : 0, a = n > 1 ? -abre / 2 + abre * i / (n - 1) : 0, r = MESA.r + (k === 'brutus' ? 1.05 : .8)
  return { x: MESA.x + Math.sin(a) * r * 1.15, z: MESA.z - Math.cos(a) * r }
}
function desviar(a, b) {                                                       // não atravessa a mesa redonda
  const dx = b[0] - a[0], dz = b[1] - a[1], q = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((MESA.x - a[0]) * dx + (MESA.z - a[1]) * dz) / q)), px = a[0] + dx * t - MESA.x, pz = a[1] + dz * t - MESA.z, d = Math.hypot(px, pz), r = MESA.r + .85
  if (d >= r || t <= 0 || t >= 1) return [b]
  const n = d > .05 ? [px / d, pz / d] : [0, -1]; return [[MESA.x + n[0] * r * 1.1, MESA.z + n[1] * r * 1.1], b]
}
export function caminho(de, para, k, indo) {
  const S = saida(k), P = indo ? [...S, [para.x, para.z]] : [S[1], S[0], [para.x, para.z]], out = []; let a = [de.x, de.z]
  for (const b of P) { out.push(...desviar(a, b)); a = b }
  return out
}
// Câmeras: posição, alvo e a largura que precisa caber na tela.
export const CAMERAS = {
  geral: { rotulo: 'Visão geral', de: [0, 4.0, 10.4], para: [0, 2.0, -2.2], larg: 13.4 },
  telao: { rotulo: 'Telão e linha do tempo', de: [0, 4.2, 2.1], para: [0, 4.12, -6.8], larg: 8.35, frente: true },
  mesa: { rotulo: 'Mesa de debate', de: [0, 2.6, 5.6], para: [0, 1.3, -1.0], larg: 5.6 },
}
for (const [k, s] of Object.entries(ESTACAO)) {
  const d = k === 'brutus' ? 4.6 : 4.0, [x, z] = frente(s, d, k === 'tony' ? .9 : k === 'vo' ? -.9 : 0), [ax, az] = frente(s, 0, 0)
  CAMERAS[k] = { de: [x, k === 'bix' || k === 'vo' ? 1.9 : 2.2, z], para: [ax, k === 'brutus' ? 1.75 : 1.45, az], larg: 3.4 }
}
