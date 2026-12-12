// Shared 2D look: coloured ink outline + hard cel core-shadow + soft light spot + cool rim light.
// Everything returns SVG strings; defs are collected in DEFS and must be emitted once per page.
export const DEFS = [];
let uid = 0;
export const nid = (p = 'i') => `${p}${uid++}`;
export const LIGHT = { x: 0.8, y: -0.6 };          // key light direction (toward the light), screen space

export function baseDefs() {
  return `
  <filter id="blur1" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="1.2"/></filter>
  <filter id="blur3" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="blur10" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="10"/></filter>
  <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
  <!-- dry-brush terminator: the lit shape's edge is chewed by noise so the cel boundary reads painted, not vector -->
  <filter id="bedge" x="-10%" y="-10%" width="120%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency="0.07" numOctaves="2" seed="4" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="9" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="0.6"/></filter>
  <!-- thicker ink on the side away from the light -->
  <linearGradient id="lwG" x1="0.85" y1="0.1" x2="0.2" y2="0.85"><stop offset="0.25" stop-color="#000"/><stop offset="0.8" stop-color="#fff"/></linearGradient>
  <mask id="lwM" maskUnits="objectBoundingBox" x="-0.3" y="-0.3" width="1.6" height="1.6" maskContentUnits="objectBoundingBox"><rect x="-0.3" y="-0.3" width="1.6" height="1.6" fill="url(#lwG)"/></mask>
  ${inkFilter('ink', 3)}${inkFilter('ink2', 11)}${inkFilter('ink3', 23)}`;
}
// character-level finish: slight hand-inked wobble + painterly mottling + paper grain, all clipped to the drawing's alpha.
// several seeds exist so animation can "boil" the line every couple of frames.
export function inkFilter(id, seed, o = {}) {
  const wob = o.wob ?? 2.6, k = o.k ?? 1.7;          // k = texture contrast
  const gray = (src, out) => `<feColorMatrix in="${src}" type="matrix" values="1 0 0 0 0  1 0 0 0 0  1 0 0 0 0  0 0 0 0 1" result="${out}"/>`;
  return `<filter id="${id}" x="-4%" y="-4%" width="108%" height="108%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves="2" seed="${seed}" result="w"/>
    <feDisplacementMap in="SourceGraphic" in2="w" scale="${wob}" xChannelSelector="R" yChannelSelector="G" result="src"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.014" numOctaves="3" seed="${seed + 1}" result="t1"/>${gray('t1', 'big')}
    <feTurbulence type="fractalNoise" baseFrequency="0.012 0.05" numOctaves="2" seed="${seed + 2}" result="t2"/>${gray('t2', 'streak')}
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="${seed + 3}" result="t3"/>${gray('t3', 'fine')}
    <feComposite in="big" in2="streak" operator="arithmetic" k2="0.7" k3="0.3" result="m1"/>
    <feComposite in="m1" in2="fine" operator="arithmetic" k2="0.65" k3="0.35" result="m2"/>
    <feComponentTransfer in="m2" result="gc"><feFuncR type="linear" slope="${k}" intercept="${0.5 - k * 0.5}"/><feFuncG type="linear" slope="${k}" intercept="${0.5 - k * 0.5}"/><feFuncB type="linear" slope="${k}" intercept="${0.5 - k * 0.5}"/><feFuncA type="identity"/></feComponentTransfer>
    <feBlend in="gc" in2="src" mode="soft-light" result="b"/>
    <feComposite in="b" in2="src" operator="in"/></filter>`;
}
// diagonal hatch, one pattern per ink colour (cached)
const HATCH = new Map();
export function hatchFor(col) {
  if (!HATCH.has(col)) {
    const id = nid('h'); HATCH.set(col, id);
    DEFS.push(`<pattern id="${id}" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(-38)"><path d="M0,5 H10" stroke="${col}" stroke-width="2.2" stroke-linecap="round"/></pattern>`);
  }
  return HATCH.get(col);
}

// mix two hex colours
export function mix(a, b, t) {
  const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const A = p(a), B = p(b);
  return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join('');
}
// palette from one local colour: shadow is shifted toward purple (never toward grey/black)
export function tones(c) {
  return { base: c, shade: mix(c, '#5b2a86', 0.36), light: mix(c, '#fff8e8', 0.5), line: mix(mix(c, '#2a1236', 0.66), '#000000', 0.12), rim: mix(c, '#8fe0ff', 0.5) };
}

// one cel-shaded part. d = path, c = local colour.
// opts: shadeOff, lw (ink width), rimOff, noRim, spot (soft light bloom), hatch (opacity of shadow hatching), cast (occlusion it drops on what's behind), extra (inner svg, clipped)
export function part(d, c, o = {}) {
  const t = typeof c === 'string' ? tones(c) : c;
  const id = nid('p'); DEFS.push(`<clipPath id="${id}"><path d="${d}"/></clipPath><mask id="${id}o" maskUnits="userSpaceOnUse" x="-3000" y="-3000" width="6000" height="6000"><rect x="-3000" y="-3000" width="6000" height="6000" fill="#fff"/><path d="${d}" fill="#000"/></mask>`);
  const so = o.shadeOff ?? 18, lw = o.lw ?? 5.5;
  const sx = LIGHT.x * so, sy = LIGHT.y * so;
  const rimO = o.rimOff ?? 5, hatch = o.hatch ?? 0.16;
  const tw = lw * 0.55;   // how far the ink swells outward on the shadow side
  return `<g>
  ${o.cast ? `<path d="${d}" fill="#1c0b30" opacity="${o.cast}" transform="translate(${-LIGHT.x * 10},${-LIGHT.y * 10 + 8})" filter="url(#blur3)"/>` : ''}
  <path d="${d}" fill="${t.shade}"/>
  <g clip-path="url(#${id})">
    ${hatch ? `<rect x="-2000" y="-2000" width="4000" height="4000" fill="url(#${hatchFor(t.line)})" opacity="${hatch}"/>` : ''}
    <path d="${d}" fill="${t.base}" transform="translate(${sx},${sy})" filter="url(#${o.soft ? 'blur1' : 'bedge'})"/>
    ${o.spot ? `<path d="${d}" fill="${t.light}" opacity="${o.spot === true ? 0.4 : o.spot}" transform="translate(${sx * 2.4},${sy * 2.4}) " filter="url(#blur10)"/>` : ''}
    ${o.noRim ? '' : `<path d="${d}" fill="none" stroke="${t.rim}" stroke-width="${rimO * 1.4}" transform="translate(${LIGHT.x * rimO * 1.6},${LIGHT.y * rimO * 1.6})" opacity="0.5"/>`}
    ${o.extra || ''}
  </g>
  <g mask="url(#${id}o)"><path d="${d}" fill="none" stroke="${t.line}" stroke-width="${lw * 0.9}" stroke-linejoin="round" transform="translate(${-LIGHT.x * tw},${-LIGHT.y * tw})"/></g>
  <path d="${d}" fill="none" stroke="${t.line}" stroke-width="${lw * 0.9}" stroke-linejoin="round" stroke-linecap="round"/>
</g>`;
}

// tapered brush stroke along a smooth curve (folds, creases, hair strands, shine). w = max width; a/b = taper in/out fractions
export function taper(pts, w, a = 0.25, b = 0.7, fill = '#000', op = 1) {
  const S = sampleCurve(pts, 16), n = S.length, L = [], R = [];
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1), p = t < a ? t / a : t > b ? (1 - t) / (1 - b) : 1;
    const hw = w * Math.pow(Math.max(p, 0.04), 0.75) / 2;
    const q0 = S[Math.max(0, i - 1)], q1 = S[Math.min(n - 1, i + 1)];
    const dx = q1[0] - q0[0], dy = q1[1] - q0[1], l = Math.hypot(dx, dy) || 1;
    L.push([S[i][0] - dy / l * hw, S[i][1] + dx / l * hw]); R.push([S[i][0] + dy / l * hw, S[i][1] - dx / l * hw]);
  }
  const P = L.concat(R.reverse()).map((q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`);
  return `<path d="M${P.join('L')}Z" fill="${fill}" opacity="${op}"/>`;
}
export function sampleCurve(pts, per = 12) {
  const out = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    for (let k = 0; k < per; k++) {
      const t = k / per, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map((j) => 0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
    }
  }
  out.push(pts[pts.length - 1]); return out;
}
// dashed stitch line
export const stitch = (pts, col, w = 2.6) => `<path d="${curve(pts)}" fill="none" stroke="${col}" stroke-width="${w}" stroke-dasharray="7 6" stroke-linecap="round"/>`;

// path helpers
export const ell = (cx, cy, rx, ry) => `M${cx - rx},${cy}a${rx},${ry} 0 1,0 ${rx * 2},0a${rx},${ry} 0 1,0 ${-rx * 2},0Z`;
export function limb(a, b, ra, rb) {   // capsule a->b
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
  const f = (p, r, s) => `${p[0] + nx * r * s},${p[1] + ny * r * s}`;
  return `M${f(a, ra, 1)}L${f(b, rb, 1)}A${rb},${rb} 0 0,0 ${f(b, rb, -1)}L${f(a, ra, -1)}A${ra},${ra} 0 0,0 ${f(a, ra, 1)}Z`;
}
// smooth closed blob through points (Catmull-Rom -> cubic Bezier)
export function blob(pts, tension = 1) {
  const n = pts.length; let d = `M${pts[0][0]},${pts[0][1]}`;
  for (let i = 0; i < n; i++) {
    const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6 * tension, p1[1] + (p2[1] - p0[1]) / 6 * tension];
    const c2 = [p2[0] - (p3[0] - p1[0]) / 6 * tension, p2[1] - (p3[1] - p1[1]) / 6 * tension];
    d += `C${c1[0].toFixed(1)},${c1[1].toFixed(1)} ${c2[0].toFixed(1)},${c2[1].toFixed(1)} ${p2[0]},${p2[1]}`;
  }
  return d + 'Z';
}
// open smooth stroke through points
export function curve(pts) {
  let d = `M${pts[0][0]},${pts[0][1]}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    d += `C${p1[0] + (p2[0] - p0[0]) / 6},${p1[1] + (p2[1] - p0[1]) / 6} ${p2[0] - (p3[0] - p1[0]) / 6},${p2[1] - (p3[1] - p1[1]) / 6} ${p2[0]},${p2[1]}`;
  }
  return d;
}
export const g = (inner, tr = '') => `<g${tr ? ` transform="${tr}"` : ''}>${inner}</g>`;
