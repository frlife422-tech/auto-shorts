// Bix, 3/4 view facing screen-right. Cut-out rig: every part hangs off a parent pivot and is posed by angles.
// Units: ~900 tall, origin = hips. Angles in degrees, 0 = limb hanging straight down, + = swings toward screen-right.
import { part, tones, ell, limb, blob, curve, nid, DEFS, mix, taper, stitch } from './style.js';

// fabric / material patterns, emitted once per page
let patOnce = false;
function pats() {
  if (patOnce) return; patOnce = true;
  DEFS.push(`<pattern id="twill" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(62)"><path d="M0,1.5H7" stroke="#a9c0f5" stroke-width="1.4" opacity="0.45"/><path d="M0,5H7" stroke="#1e2f72" stroke-width="1.2" opacity="0.35"/></pattern>`);
  DEFS.push(`<pattern id="fleece" width="5" height="5" patternUnits="userSpaceOnUse"><circle cx="1.2" cy="1.4" r="0.9" fill="#fff6d8" opacity="0.35"/><circle cx="3.7" cy="3.8" r="0.8" fill="#a85a00" opacity="0.22"/></pattern>`);
  DEFS.push(`<radialGradient id="irisG"><stop offset="0" stop-color="#2a1408"/><stop offset="0.42" stop-color="#6a3a1a"/><stop offset="0.82" stop-color="#9a6232"/><stop offset="1" stop-color="#3a1a0a"/></radialGradient>`);
  DEFS.push(`<pattern id="tread" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="4" height="8" fill="#000" opacity="0.18"/></pattern>`);
}

const C = {
  skin: tones('#f6c6a0'), hood: tones('#f8b52a'), hoodDark: tones('#e69a12'), jeans: tones('#4d6fc4'),
  shoe: tones('#3d7af0'), sole: '#f5f2ee', hair: tones('#4a2414'), string: '#fff4e4',
};
C.skin.line = '#8a4a3a'; C.skin.rim = '#ffd6c4';
const INK = '#3a1a2a';
const rad = (a) => a * Math.PI / 180;
const fk = (p, ang, len) => [p[0] + Math.sin(rad(ang)) * len, p[1] + Math.cos(rad(ang)) * len];

export const EXPR = {
  lazy:    { lid: 0.48, tilt: 0.05, brow: [0, 4], px: 0.25, py: 0.25, pr: 1, mouth: 'rest', blush: 0.35 },
  happy:   { lid: 0.12, tilt: 0, brow: [-14, -6], px: 0.1, py: 0, pr: 1, mouth: 'smile', lower: 0.35, blush: 0.6 },
  angry:   { lid: 0.32, tilt: 0.45, brow: [18, 14], px: 0.05, py: 0.05, pr: 0.9, mouth: 'grit', blush: 0.15 },
  sad:     { lid: 0.34, tilt: -0.35, brow: [-16, -12], px: -0.05, py: 0.35, pr: 1.1, mouth: 'frown', blush: 0.2 },
  shocked: { lid: 0, tilt: 0, brow: [-26, -12], px: 0, py: 0, pr: 0.55, mouth: 'O', blush: 0 },
  smug:    { lid: 0.52, tilt: 0.12, brow: [8, -16], px: 0.35, py: 0.1, pr: 1, mouth: 'smirk', blush: 0.3 },
};

// ---------------------------------------------------------------- mouth chart (local frame, ~90 wide)
export const MOUTHS = ['rest', 'MBP', 'AI', 'E', 'O', 'U', 'FV', 'L', 'smile', 'frown', 'grit', 'smirk'];
export function mouth(shape, x, y, s = 1) {
  const L = `stroke="${INK}" stroke-width="${5 / s}" stroke-linecap="round" stroke-linejoin="round"`;
  const IN = '#5a1a2e', TG = '#ee6f7f', TE = '#fffaf2';
  const open = (d, extra = '') => {
    const id = nid('m'); DEFS.push(`<clipPath id="${id}"><path d="${d}"/></clipPath>`);
    return `<path d="${d}" fill="${IN}"/><g clip-path="url(#${id})">${extra}</g><path d="${d}" fill="none" ${L}/>`;
  };
  let inner;
  switch (shape) {
    case 'rest': inner = `<path d="M-38,-4 Q-6,14 34,-10" fill="none" ${L}/><path d="M30,-14 q8,2 10,8" fill="none" ${L}/>`; break;
    case 'MBP': inner = `<path d="M-34,0 Q0,6 34,0" fill="none" ${L}/><path d="M-20,8 Q0,14 20,8" fill="none" stroke="${INK}" stroke-width="2.5" opacity="0.5"/>`; break;
    case 'AI': inner = open('M-40,-10 Q0,-18 40,-10 Q34,40 0,46 Q-34,40 -40,-10Z', `<rect x="-40" y="-20" width="80" height="16" fill="${TE}"/><ellipse cx="0" cy="44" rx="30" ry="18" fill="${TG}"/>`); break;
    case 'E': inner = open('M-44,-8 Q0,-14 44,-8 Q30,22 0,24 Q-30,22 -44,-8Z', `<rect x="-44" y="-16" width="88" height="14" fill="${TE}"/><rect x="-44" y="12" width="88" height="12" fill="${TE}"/>`); break;
    case 'O': inner = open('M0,-26 C22,-26 28,-6 28,8 C28,28 14,40 0,40 C-14,40 -28,28 -28,8 C-28,-6 -22,-26 0,-26Z', `<ellipse cx="0" cy="36" rx="18" ry="12" fill="${TG}"/>`); break;
    case 'U': inner = open('M0,-14 C12,-14 16,-4 16,4 C16,14 8,20 0,20 C-8,20 -16,14 -16,4 C-16,-4 -12,-14 0,-14Z'); break;
    case 'FV': inner = open('M-34,-6 Q0,-12 34,-6 Q24,14 0,14 Q-24,14 -34,-6Z', `<rect x="-34" y="-14" width="68" height="14" fill="${TE}"/>`) + `<path d="M-30,8 Q0,22 30,8" fill="none" ${L}/>`; break;
    case 'L': inner = open('M-36,-10 Q0,-16 36,-10 Q28,32 0,36 Q-28,32 -36,-10Z', `<rect x="-36" y="-18" width="72" height="12" fill="${TE}"/><ellipse cx="0" cy="2" rx="16" ry="14" fill="${TG}"/>`); break;
    case 'smile': inner = open('M-44,-10 Q0,-6 44,-10 Q36,40 0,44 Q-36,40 -44,-10Z', `<rect x="-44" y="-18" width="88" height="16" fill="${TE}"/><ellipse cx="4" cy="44" rx="28" ry="16" fill="${TG}"/>`); break;
    case 'frown': inner = `<path d="M-32,10 Q0,-12 32,10" fill="none" ${L}/>`; break;
    case 'grit': inner = open('M-40,-8 L40,-12 L38,16 L-38,18Z', `<rect x="-42" y="-14" width="84" height="34" fill="${TE}"/><path d="M-42,4 L42,2" stroke="${IN}" stroke-width="3"/><path d="M-20,-14 v34 M0,-14 v34 M20,-14 v34" stroke="${IN}" stroke-width="2" opacity="0.6"/>`); break;
    case 'smirk': inner = `<path d="M-30,6 Q4,8 36,-14" fill="none" ${L}/><path d="M33,-18 q9,3 9,11" fill="none" ${L}/>`; break;
    default: inner = '';
  }
  return `<g transform="translate(${x},${y}) scale(${s})">${inner}</g>`;
}

// ---------------------------------------------------------------- eyes
function eye(cx, cy, rx, ry, e, side) {
  const id = nid('e'); const eyeD = ell(cx, cy, rx, ry);
  DEFS.push(`<clipPath id="${id}"><path d="${eyeD}"/></clipPath>`);
  const pr = rx * 0.52 * e.pr, px = cx + e.px * rx * 0.55, py = cy + e.py * ry * 0.5;
  // lid edge: straight-ish line across, tilted (tilt>0 = angry: inner corner lower). inner corner is screen-right for both eyes in 3/4
  const top = cy - ry, h = ry * 2, ly = top + e.lid * h;
  const tl = ly - e.tilt * ry * 0.6 * side, tr = ly + e.tilt * ry * 0.6 * side;
  const lidD = `M${cx - rx - 4},${top - 8} L${cx + rx + 4},${top - 8} L${cx + rx + 4},${tr} Q${cx},${(tl + tr) / 2 + ry * 0.14} ${cx - rx - 4},${tl}Z`;
  const lower = e.lower ? `<path d="M${cx - rx - 4},${cy + ry + 6} L${cx + rx + 4},${cy + ry + 6} L${cx + rx + 4},${cy + ry - e.lower * h * 0.5} Q${cx},${cy + ry - e.lower * h * 0.8} ${cx - rx - 4},${cy + ry - e.lower * h * 0.5}Z" fill="${C.skin.base}"/>` : '';
  const bag = taper([[cx - rx * 0.7, cy + ry * 1.12], [cx, cy + ry * 1.3], [cx + rx * 0.75, cy + ry * 1.12]], 4, 0.3, 0.6, C.skin.line, 0.35 * (e.bags ?? 1));
  const crease = taper([[cx - rx * 0.8, cy - ry * 1.12], [cx, cy - ry * 1.3], [cx + rx * 0.8, cy - ry * 1.1]], 3.5, 0.3, 0.6, C.skin.line, 0.3);
  return `<g>${bag}${crease}
    <path d="${eyeD}" fill="#fffdf8"/>
    <g clip-path="url(#${id})">
      <path d="${eyeD}" fill="#d8d4e8" transform="translate(${-rx * 0.15},${ry * 0.25})" opacity="0.5"/>
      <circle cx="${px}" cy="${py}" r="${pr}" fill="url(#irisG)"/>
      ${[0, 1, 2, 3, 4, 5, 6, 7].map((k) => { const a = k * 0.785 + 0.3; return `<path d="M${px + Math.cos(a) * pr * 0.55},${py + Math.sin(a) * pr * 0.55} L${px + Math.cos(a) * pr * 0.9},${py + Math.sin(a) * pr * 0.9}" stroke="#c88a4a" stroke-width="1.6" opacity="0.55"/>`; }).join('')}
      <circle cx="${px}" cy="${py}" r="${pr}" fill="none" stroke="#2a1206" stroke-width="2"/>
      <circle cx="${px}" cy="${py}" r="${pr * 0.48}" fill="#100808"/>
      <circle cx="${px - pr * 0.35}" cy="${py - pr * 0.4}" r="${pr * 0.28}" fill="#fff"/><circle cx="${px + pr * 0.35}" cy="${py + pr * 0.35}" r="${pr * 0.12}" fill="#fff" opacity="0.8"/>
      <path d="${lidD}" fill="none" stroke="#7a5a90" stroke-width="${ry * 0.5}" opacity="0.22" transform="translate(0,${ry * 0.18})" filter="url(#blur3)"/>
      ${e.lid > 0.02 ? `<path d="${lidD}" fill="${C.skin.base}"/><path d="${lidD}" fill="${C.skin.shade}" opacity="0.35"/>` : ''}
      ${lower}
    </g>
    <path d="${eyeD}" fill="none" stroke="${INK}" stroke-width="3.5" opacity="0.85"/>
    ${e.lid > 0.02 ? `<path d="M${cx - rx},${tl + 1} Q${cx},${(tl + tr) / 2 + ry * 0.14} ${cx + rx},${tr + 1}" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`
                   : `<path d="M${cx - rx * 0.95},${cy - ry * 0.35} Q${cx},${cy - ry * 1.18} ${cx + rx * 0.95},${cy - ry * 0.35}" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`}
  </g>`;
}

// ---------------------------------------------------------------- head (head-local: origin at neck pivot)
export function head(ex = EXPR.lazy, opts = {}) {
  pats();
  const hx = 18, hy = -150;                                   // head centre relative to neck
  let s = '';
  s += part(ell(hx - 150, hy + 22, 26, 36), C.skin, { shadeOff: 8 });                                   // ear (back side)
  s += taper([[hx - 146, hy + 2], [hx - 160, hy + 18], [hx - 150, hy + 42]], 6, 0.2, 0.7, C.skin.line, 0.7) + `<ellipse cx="${hx - 151}" cy="${hy + 24}" rx="9" ry="14" fill="${C.skin.shade}" opacity="0.6"/>`;
  const skull = blob([[hx - 6, hy - 152], [hx + 92, hy - 136], [hx + 160, hy - 74], [hx + 176, hy + 8], [hx + 158, hy + 82], [hx + 104, hy + 134], [hx + 20, hy + 150],
    [hx - 66, hy + 136], [hx - 130, hy + 88], [hx - 158, hy + 10], [hx - 144, hy - 72], [hx - 88, hy - 132]]);
  // hair casts a soft shadow band on the forehead
  const fringeShadow = `<path d="M${hx - 150},${hy - 70} Q${hx - 40},${hy - 40} ${hx + 20},${hy - 76} Q${hx + 90},${hy - 50} ${hx + 180},${hy - 74} L${hx + 180},${hy - 200} L${hx - 150},${hy - 200}Z" fill="${C.skin.shade}" opacity="0.55" filter="url(#blur3)"/>`;
  s += part(skull, C.skin, { shadeOff: 26, spot: true, hatch: 0, soft: true, extra: fringeShadow });
  // blush
  s += `<ellipse cx="${hx - 42}" cy="${hy + 62}" rx="34" ry="18" fill="#ff7f86" opacity="${ex.blush}" filter="url(#blur3)"/><ellipse cx="${hx + 140}" cy="${hy + 60}" rx="22" ry="16" fill="#ff7f86" opacity="${ex.blush}" filter="url(#blur3)"/>`;
  // eyes: near (bigger) and far (foreshortened)
  s += eye(hx + 4, hy - 2, 40, 47, ex, 1) + eye(hx + 106, hy - 2, 30, 45, ex, 1);
  // brows
  const b = ex.brow;
  s += `<path d="${curve([[hx - 34, hy - 64 + b[0] * 0.3], [hx + 4, hy - 76 - b[0] * 0.25], [hx + 40, hy - 70 + b[0] * 0.9]])}" fill="none" stroke="${C.hair.base}" stroke-width="13" stroke-linecap="round"/>`;
  s += `<path d="${curve([[hx + 82, hy - 70 + b[1] * 0.9], [hx + 108, hy - 76 - b[1] * 0.25], [hx + 134, hy - 64 + b[1] * 0.3]])}" fill="none" stroke="${C.hair.base}" stroke-width="11" stroke-linecap="round"/>`;
  // nose (sits on the cheek line, slightly toward the facing side)
  s += part(blob([[hx + 66, hy + 22], [hx + 92, hy + 26], [hx + 98, hy + 48], [hx + 80, hy + 62], [hx + 58, hy + 52]]), tones('#f2b28e'), { shadeOff: 7, lw: 3.5, noRim: true });
  // mouth
  s += mouth(opts.mouth || ex.mouth, hx + 60, hy + 96, 0.9);
  // hair: big messy mass + fringe clumps falling toward the face
  const hair = blob([[hx - 162, hy + 4], [hx - 172, hy - 70], [hx - 140, hy - 140], [hx - 80, hy - 182], [hx - 10, hy - 196], [hx + 40, hy - 214], [hx + 64, hy - 186],
    [hx + 120, hy - 188], [hx + 150, hy - 150], [hx + 186, hy - 120], [hx + 172, hy - 86], [hx + 148, hy - 92], [hx + 132, hy - 70], [hx + 104, hy - 98],
    [hx + 76, hy - 80], [hx + 50, hy - 110], [hx + 14, hy - 86], [hx - 18, hy - 112], [hx - 56, hy - 90], [hx - 96, hy - 106], [hx - 128, hy - 70], [hx - 140, hy - 24]], 1);
  // strands: clumps flowing from the crown (hx-20, hy-190) out to the fringe tips, then a broken shine band
  const crown = [hx - 30, hy - 200];
  const tips = [[hx - 150, hy - 30], [hx - 120, hy - 78], [hx - 70, hy - 96], [hx - 20, hy - 108], [hx + 20, hy - 92], [hx + 56, hy - 106], [hx + 90, hy - 90], [hx + 120, hy - 78], [hx + 150, hy - 96], [hx + 176, hy - 118]];
  let strands = tips.map(([x, y], i) => taper([crown, [(crown[0] + x) / 2 + (i % 2 ? 14 : -10), (crown[1] + y) / 2 - 22], [x, y]], 7, 0.15, 0.55, C.hair.shade, 0.75)).join('');
  strands += tips.filter((_, i) => i % 2).map(([x, y]) => taper([[x - 30, y - 70], [x - 8, y - 30], [x, y - 4]], 5, 0.2, 0.5, mix(C.hair.line, '#000000', 0.2), 0.6)).join('');
  [[[hx - 110, hy - 128], [hx - 60, hy - 160], [hx - 10, hy - 166]], [[hx + 20, hy - 170], [hx + 56, hy - 176], [hx + 86, hy - 168]], [[hx + 104, hy - 160], [hx + 130, hy - 150], [hx + 150, hy - 132]]]
    .forEach((c) => { strands += taper(c, 9, 0.3, 0.6, C.hair.light, 0.55); });
  s += part(hair, C.hair, { shadeOff: 16, hatch: 0.12, extra: strands });
  return s;
}

// ---------------------------------------------------------------- full body
export const REST = { tilt: 0, headTilt: 0, armN: [8, 10], armF: [-6, 8], legN: [0, 0], legF: [4, 2], expr: 'lazy', mouth: null, hand: null };

export function bix(pose = {}) {
  const P = { ...REST, ...pose }; const ex = typeof P.expr === 'string' ? EXPR[P.expr] : P.expr;
  let back = '', mid = '', front = '';
  // legs
  const leg = (hip, [a, k], dark) => {
    const knee = fk(hip, a, 118), ank = fk(knee, a - k, 112);
    const jt = dark ? tones(mix('#4d6fc4', '#2a2050', 0.25)) : C.jeans;
    const den = `<rect x="-2000" y="-2000" width="4000" height="4000" fill="url(#twill)"/>`;
    const sideSeam = (A, B, r) => { const dx = B[0] - A[0], dy = B[1] - A[1], l = Math.hypot(dx, dy); const nx = dy / l, ny = -dx / l; return stitch([[A[0] + nx * r * 0.55, A[1] + ny * r * 0.55], [B[0] + nx * r * 0.5, B[1] + ny * r * 0.5]], '#e8a24a', 2.4); };
    let s = part(limb(knee, ank, 40, 36), jt, { shadeOff: 12, extra: den + sideSeam(knee, ank, 40) + taper([[knee[0] - 20, knee[1] + 20], [knee[0] + 4, knee[1] + 34], [knee[0] + 26, knee[1] + 22]], 4, 0.3, 0.6, jt.line, 0.6) });
    s += part(limb(hip, knee, 50, 42), jt, { shadeOff: 14, extra: den + sideSeam(hip, knee, 50) + taper([[knee[0] - 30, knee[1] - 16], [knee[0], knee[1] - 4], [knee[0] + 28, knee[1] - 18]], 5, 0.3, 0.6, jt.line, 0.55) });
    // rolled cuff
    const c0 = fk(ank, a - k, -22), c1 = fk(ank, a - k, -4);
    s += part(limb(c0, c1, 42, 42), tones(mix(jt.base, '#c8d6ff', 0.25)), { shadeOff: 6, lw: 4.5, noRim: true, hatch: 0, extra: stitch([[c0[0] - 40, c0[1] + 4], [c0[0] + 40, c0[1] + 4]], '#e8a24a', 2.2) });
    // sneaker (3/4, toe to screen-right)
    const st = dark ? tones(mix('#3d7af0', '#2a2050', 0.25)) : C.shoe;
    const sw = dark ? tones('#cfc8d8') : tones('#f4f0ea');
    const P = (pts) => pts.map(([x, y]) => [ank[0] + x, ank[1] + y]);
    const up = P([[-46, -2], [-36, -24], [-6, -30], [18, -24], [42, -8], [68, 4], [86, 18], [80, 30], [-46, 30]]);
    const toe = `<path d="${ell(ank[0] + 84, ank[1] + 26, 30, 20)}" fill="${sw.base}"/><path d="${ell(ank[0] + 84, ank[1] + 26, 30, 20)}" fill="none" stroke="${st.line}" stroke-width="3"/>`;
    const laces = [0, 1, 2].map((i) => `<path d="M${ank[0] + 4 + i * 14},${ank[1] - 22 + i * 7} l16,10 M${ank[0] + 18 + i * 14},${ank[1] - 24 + i * 7} l-12,12" stroke="#fff" stroke-width="4.5" stroke-linecap="round"/>`).join('');
    const stripe = taper(P([[-30, 14], [6, 4], [44, 14]]), 11, 0.1, 0.8, sw.base, 0.95);
    s += part(blob(up), st, { shadeOff: 10, hatch: 0.12, extra: toe + stripe + laces + stitch(P([[-38, 6], [0, 0], [36, 8]]), sw.base, 2) });
    s += part(blob(P([[-52, 26], [-50, -12], [-40, -18], [-36, 0], [-44, 26]])), tones('#ff8a3c'), { shadeOff: 4, lw: 3.5, noRim: true, hatch: 0 });   // heel tab
    s += part(blob(P([[-54, 24], [30, 24], [86, 20], [98, 30], [88, 42], [-46, 42], [-58, 34]])), sw, { shadeOff: 5, lw: 4.5, noRim: true, hatch: 0.08,
      extra: `<rect x="${ank[0] - 70}" y="${ank[1] + 37}" width="180" height="10" fill="url(#tread)"/><path d="M${ank[0] - 52},${ank[1] + 33} L${ank[0] + 92},${ank[1] + 31}" stroke="${sw.line}" stroke-width="2" opacity="0.5"/>` });
    return s;
  };
  back += leg([48, 10], P.legF, true);
  mid += leg([-40, 14], P.legN, false);
  // torso group (rotates about hips)
  let torso = '';
  const body = blob([[-122, -10], [-138, -150], [-112, -262], [-46, -326], [44, -334], [108, -296], [146, -196], [166, -88], [146, 6], [64, 48], [-60, 46]]);
  const folds = taper([[-70, -150], [-52, -110], [-56, -56]], 9, 0.2, 0.6, C.hood.shade, 0.9) + taper([[-96, -60], [-70, -40], [-40, -30]], 6, 0.2, 0.6, C.hood.shade, 0.8)
    + taper([[88, -258], [108, -236], [122, -198]], 8, 0.2, 0.6, C.hood.shade, 0.7) + taper([[-20, -250], [0, -214], [-6, -180]], 6, 0.2, 0.6, C.hood.shade, 0.6)
    + stitch([[-30, -318], [-80, -240], [-112, -200]], C.hood.line, 2.2) + `<rect x="-300" y="-400" width="600" height="500" fill="url(#fleece)"/>`;
  const nearSh = [-96, -272], nE = fk(nearSh, P.armN[0], 112), nW = fk(nE, P.armN[0] + P.armN[1], 104);
  const occl = `<g filter="url(#blur10)" opacity="0.32" fill="#1c0b30"><ellipse cx="${14 + Math.sin(rad(P.headTilt)) * 120}" cy="-318" rx="150" ry="46"/><path d="${limb(nearSh, nE, 46, 40)}" transform="translate(16,8)"/><path d="${limb(nE, nW, 40, 36)}" transform="translate(16,8)"/></g>`;
  torso += part(body, C.hood, { shadeOff: 30, spot: true, extra: occl + folds });
  // kangaroo pocket with stitched edge
  const pocket = blob([[6, -150], [70, -168], [140, -164], [156, -92], [150, -38], [40, -36], [-6, -60], [20, -110]]);
  torso += part(pocket, tones(mix('#f8b52a', '#f0a018', 0.5)), { shadeOff: 10, lw: 4, noRim: true, hatch: 0.1,
    extra: stitch([[20, -140], [72, -156], [134, -152]], C.hood.line, 2) + taper([[12, -132], [26, -96], [8, -58]], 7, 0.2, 0.6, C.hood.shade, 0.9) });
  // ribbed hem band
  const hem = blob([[-124, -26], [-40, 2], [60, 4], [150, -16], [150, 14], [60, 50], [-58, 48], [-122, 12]]);
  torso += part(hem, C.hoodDark, { shadeOff: 8, lw: 4.5, noRim: true, hatch: 0.1, extra: Array.from({ length: 22 }, (_, i) => { const x = -120 + i * 12.5; return `<path d="M${x},-30 l2,80" stroke="${C.hoodDark.line}" stroke-width="2" opacity="0.35"/>`; }).join('') });
  // hood roll + strings
  torso += part(blob([[-118, -292], [-80, -350], [0, -368], [52, -340], [28, -306], [-40, -292], [-96, -262]]), C.hoodDark, { shadeOff: 12 });
  torso += `<circle cx="34" cy="-318" r="7" fill="#d9dce6" stroke="#6a6a80" stroke-width="2.5"/><circle cx="76" cy="-320" r="6" fill="#d9dce6" stroke="#6a6a80" stroke-width="2.5"/>`;
  torso += `<path d="${curve([[34, -318], [30, -270], [36, -220]])}" stroke="${C.string}" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="36" cy="-216" r="6" fill="${C.string}"/>`;
  torso += `<path d="${curve([[76, -320], [80, -276], [76, -232]])}" stroke="${C.string}" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="76" cy="-228" r="5" fill="${C.string}"/>`;
  // arms
  const arm = ([sh, el], shoulder, dark) => {
    const elbow = fk(shoulder, sh, 112), wrist = fk(elbow, sh + el, 104);
    const ht = dark ? tones(mix('#f8b52a', '#4a2a60', 0.22)) : C.hood;
    const fold = (A, B) => taper([fk(A, sh + el, 20), fk(B, sh + el, -20)], 6, 0.2, 0.6, ht.shade, 0.8);
    let s = part(limb(elbow, wrist, 36, 32), ht, { shadeOff: 12, extra: fold(elbow, wrist) + `<rect x="-2000" y="-2000" width="4000" height="4000" fill="url(#fleece)"/>` })
      + part(limb(shoulder, elbow, 42, 37), ht, { shadeOff: 12, extra: taper([[elbow[0] - 30, elbow[1] - 6], [elbow[0], elbow[1] + 6], [elbow[0] + 28, elbow[1] - 4]], 6, 0.2, 0.6, ht.shade, 0.9) });
    const k0 = fk(wrist, sh + el, -8), k1 = fk(wrist, sh + el, 12), ct = dark ? tones(mix('#e69a12', '#4a2a60', 0.22)) : C.hoodDark;
    const ribs = [-24, -12, 0, 12, 24].map((o) => { const a = rad(sh + el), ox = Math.cos(a) * o, oy = -Math.sin(a) * o; return `<path d="M${k0[0] + ox},${k0[1] + oy} L${k1[0] + ox},${k1[1] + oy}" stroke="${ct.line}" stroke-width="2" opacity="0.4"/>`; }).join('');
    s += part(limb(k0, k1, 36, 36), ct, { shadeOff: 6, noRim: true, hatch: 0.08, extra: ribs });   // ribbed cuff
    const hand = fk(wrist, sh + el, 34);
    const fingers = [-12, 2, 16].map((o) => taper([[hand[0] + o - 4, hand[1] + 26], [hand[0] + o + 2, hand[1] + 10], [hand[0] + o + 8, hand[1] - 2]], 3.5, 0.2, 0.6, C.skin.line, 0.55)).join('');
    s += part(blob([[hand[0] - 26, hand[1] - 18], [hand[0] + 6, hand[1] - 28], [hand[0] + 30, hand[1] - 8], [hand[0] + 26, hand[1] + 22], [hand[0] - 4, hand[1] + 30], [hand[0] - 30, hand[1] + 10]]), C.skin, { shadeOff: 8, hatch: 0, soft: true, extra: fingers });
    s += part(ell(hand[0] + 24, hand[1] - 14, 13, 17), C.skin, { shadeOff: 5, lw: 4, noRim: true, hatch: 0, extra: `<ellipse cx="${hand[0] + 29}" cy="${hand[1] - 24}" rx="5" ry="4" fill="#ffe2d0" opacity="0.8"/>` });   // thumb + nail
    return { svg: s, hand };
  };
  const far = arm(P.armF, [104, -282], true), near = arm(P.armN, [-96, -272], false);
  const hd = `<g transform="translate(14,-330) rotate(${P.headTilt})">${head(ex, { mouth: P.mouth })}</g>`;
  const torsoG = `<g transform="rotate(${P.tilt})">${far.svg}${torso}${hd}${near.svg}${P.hand ? P.hand(near.hand) : ''}</g>`;
  return `<g>${back}${mid}${torsoG}</g>`;
}
