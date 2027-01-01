// Planta de Brickville em volta do Complexo, em metros. Calçada na altura −0,05; rua 15 cm abaixo.
export const CALC = -.05, RUA = -.20, LX = 27, Z0 = -20, Z1 = 24, CI = 3, VIA = 7, CE = 5     // miolo do quarteirão, calçada de dentro, rua, calçada de fora
export const RX = LX + CI, RZ0 = Z0 - CI, RZ1 = Z1 + CI                                        // meio-fio de dentro
export const SX = RX + VIA, SZ0 = RZ0 - VIA, SZ1 = RZ1 + VIA                                    // meio-fio de fora
export const FX = SX + CE, FZ0 = SZ0 - CE, FZ1 = SZ1 + CE                                       // linha das fachadas
const V = Math.PI / 2
// Prédios aprovados, exportados do Blender (tools/blender/pro/studio_city.py). giro 0 = fachada virada para a câmera. nivel: quando o lote abre.
export const LOTES = [
  { k: 'cinema', x: -33, z: FZ0, giro: 0, w: 27.6, ep: 'ep01', nome: 'Cinema' },
  { k: 'estadio', x: 4.7, z: FZ0, giro: 0, w: 47.2, ep: 'ep02', nome: 'Estádio' },
  { k: 'hospital', x: 37.9, z: FZ0, giro: 0, w: 18.6, ep: 'ep05', nome: 'Hospital' },
  { k: 'tony', x: -FX, z: -10.5, giro: V, w: 15, nome: 'Pizzaria do Tony' },
  { k: 'apartamento', x: -FX, z: 3.6, giro: V, w: 13, nome: 'Apartamento do Bix e do Brutus' },
  { k: 'academia', x: FX, z: -12.6, giro: -V, w: 10.8, nome: 'Academia' },
  { k: 'escola', x: -58.5, z: FZ0, giro: 0, w: 20.6, d: 17, nivel: 3, nome: 'Escola' },
  { k: 'banco', x: 55.2, z: FZ0, giro: 0, w: 15, d: 14, nivel: 3, nome: 'Banco' },
  { k: 'shopping', x: FX, z: 15, giro: -V, w: 42.6, d: 24, nivel: 3, nome: 'Shopping' },
  { k: 'parque', x: -FX, z: 22, giro: V, w: 22.5, d: 20, nivel: 3, nome: 'Parque' },
  { k: 'predio1', x: 70.5, z: FZ0, giro: 0, w: 14, fundo: true }, { k: 'predio2', x: -77, z: FZ0, giro: 0, w: 14, fundo: true }, { k: 'predio3', x: -FX, z: 41.5, giro: V, w: 13, fundo: true },
]
export const lote = k => LOTES.find(l => l.k === k)
export const daFachada = (l, x, z) => [l.x + x * Math.cos(l.giro) + z * Math.sin(l.giro), l.z - x * Math.sin(l.giro) + z * Math.cos(l.giro)]   // ponto na frente do lote -> mundo
// Volta fechada com cantos redondos. s em metros -> [x, z, direção]. Sentido anti-horário visto de cima (ou o contrário).
export function volta(x0, x1, z0, z1, r, horario = false) {
  const a = x1 - x0 - 2 * r, b = z1 - z0 - 2 * r, q = Math.PI * r / 2, L = 2 * (a + b) + 4 * q
  const P = s => {                                                                            // começa no canto de cima à direita, indo para a esquerda
    s = ((s % L) + L) % L
    for (const [len, f] of [[a, u => [x1 - r - u, z0, -V]], [q, u => canto(x0 + r, z0 + r, -Math.PI / 2, u)], [b, u => [x0, z0 + r + u, 0]], [q, u => canto(x0 + r, z1 - r, Math.PI, u)], [a, u => [x0 + r + u, z1, V]], [q, u => canto(x1 - r, z1 - r, V, u)], [b, u => [x1, z1 - r - u, Math.PI]], [q, u => canto(x1 - r, z0 + r, 0, u)]]) { if (s <= len) return f(s); s -= len }
    return [x1 - r, z0, -V]
  }
  // ang: direção do raio (atan2(z, x)); anti-horário na tela = ang diminui
  const canto = (cx, cz, ang, u) => { const t = ang - u / r, dx = Math.sin(t), dz = -Math.cos(t); return [cx + r * Math.cos(t), cz + r * Math.sin(t), Math.atan2(dx, dz)] }
  return { L, em: s => { if (!horario) return P(s); const p = P(-s); return [p[0], p[1], p[2] + Math.PI] } }
}
export const PISTA = { fora: volta(-SX + 1.8, SX - 1.8, SZ0 + 1.8, SZ1 - 1.8, 4.2), dentro: volta(-RX - 1.75, RX + 1.75, RZ0 - 1.75, RZ1 + 1.75, 3.2, true) }
export const PASSEIO = { fora: volta(-SX - 1.8, SX + 1.8, SZ0 - 1.8, SZ1 + 1.8, .8), dentro: volta(-LX - 1.1, LX + 1.1, Z0 - 1.1, Z1 + 1.1, .8, true) }
// Faixas de pedestre: [x, z, comprimento na direção de quem atravessa, giro]
export const FAIXA = { x: -15.5, z: (RZ0 + SZ0) / 2 }
export const FAIXAS = [[FAIXA.x, FAIXA.z, 0], [0, (RZ1 + SZ1) / 2, 0], [-SX - 1.8, FAIXA.z, 0], [SX + 1.8, FAIXA.z, 0], [-(RX + SX) / 2, -3.4, V], [(RX + SX) / 2, -6, V]]
// Trânsito: todo mundo anda e freia junto, no ritmo do sinal da faixa do cinema.
export const TEMPO = { anda: 15, para: 8.5 }
export const transito = t => { const C = TEMPO.anda + TEMPO.para, n = Math.floor(t / C), u = t - n * C, k = Math.min(1, u / TEMPO.anda), f = .14, s = k < f ? k * k / (2 * f) : k > 1 - f ? 1 - f - (1 - k) ** 2 / (2 * f) : k - f / 2; return { n, avanco: n + s / (1 - f), pare: u > TEMPO.anda, u: u - TEMPO.anda, v: k < f ? k / f : k > 1 - f ? (1 - k) / f : 1 } }
