// Bix & Brutus blocky 3D world. Everything is a function of time t, so any frame can be rendered alone.
import * as THREE from 'three';

const W = 1080, H = 1920;
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd3ff);
const camera = new THREE.PerspectiveCamera(38, W / H, 0.05, 60);

// ------------------------------------------------------------------ helpers
const mats = {};
function mat(color, opts = {}) {
  const key = color + JSON.stringify(opts);
  if (!mats[key]) mats[key] = new THREE.MeshStandardMaterial({ color, roughness: 0.75, metalness: 0.0, ...opts });
  return mats[key];
}
// Cartoon outline: a slightly bigger copy of each box, drawn inside-out in near-black (inverted hull).
let OUTLINE = 0;
const outlineMat = new THREE.MeshBasicMaterial({ color: 0x1c1410, side: THREE.BackSide });
function box(w, h, d, color, parent, x = 0, y = 0, z = 0, opts) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), Array.isArray(color) ? color : mat(color, opts));
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  if (OUTLINE > 0 && Math.max(w, h, d) < 3) {
    const o = new THREE.Mesh(m.geometry, outlineMat);
    const t = OUTLINE;
    o.scale.set((w + 2 * t) / w, (h + 2 * t) / h, (d + 2 * t) / d);
    m.add(o);
  }
  return m;
}
function group(parent, x = 0, y = 0, z = 0) {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  parent.add(g);
  return g;
}
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const lerp = (a, b, k) => a + (b - a) * k;

// ------------------------------------------------------------------ lights
scene.add(new THREE.HemisphereLight(0xfff4e0, 0x6b4a33, 1.4));
const sun = new THREE.DirectionalLight(0xfff1d6, 2.4);
sun.position.set(3.5, 7, 5);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 0.5, far: 25 });
sun.shadow.bias = -0.0008;
scene.add(sun);
const fill = new THREE.PointLight(0xffc98a, 6, 9);
fill.position.set(-2.6, 2.4, 1.5);
scene.add(fill);

// ------------------------------------------------------------------ set: Bix's apartment + Brutus's home gym
function plankTexture() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 512;
  const g = c.getContext('2d');
  const cols = ['#c98b55', '#bf8150', '#d39662', '#c4874f'];
  for (let i = 0; i < 8; i++) {
    g.fillStyle = cols[i % 4]; g.fillRect(0, i * 64, 512, 64);
    g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(0, i * 64, 512, 3);
    g.fillRect(((i * 197) % 512), i * 64, 3, 64);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3);
  return t;
}
const set = group(scene);
OUTLINE = 0.018;
{
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ map: plankTexture(), roughness: 0.8 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; set.add(floor);
  box(14, 10, 0.2, 0x9cc46b, set, 0, 5, -3.1);              // back wall (lime green)
  box(0.2, 10, 12, 0x8db45f, set, -5.1, 5, 2.5);             // left wall
  box(0.2, 10, 12, 0x8db45f, set, 5.1, 5, 2.5);              // right wall
  box(12, 0.25, 0.25, 0xf3e6cf, set, 0, 0.12, -2.95);        // baseboard
  // window with sky
  box(2.2, 1.5, 0.08, 0xffffff, set, -0.2, 2.6, -2.98);
  box(2.0, 1.3, 0.05, 0xbfe6ff, set, -0.2, 2.6, -2.93, { emissive: 0x8fd0ff, emissiveIntensity: 0.6 });
  box(0.06, 1.3, 0.07, 0xffffff, set, -0.2, 2.6, -2.9);
  box(2.0, 0.06, 0.07, 0xffffff, set, -0.2, 2.6, -2.9);
  // couch (left)
  const couch = group(set, -3.0, 0, -1.9);
  box(2.4, 0.45, 1.0, 0x4f78c9, couch, 0, 0.35, 0);
  box(2.4, 0.9, 0.3, 0x4369b8, couch, 0, 0.8, -0.38);
  box(0.3, 0.7, 1.0, 0x4369b8, couch, -1.2, 0.55, 0);
  box(0.3, 0.7, 1.0, 0x4369b8, couch, 1.2, 0.55, 0);
  box(0.5, 0.35, 0.15, 0xf2a6b8, couch, -0.7, 0.75, -0.15);  // pillows
  box(0.5, 0.35, 0.15, 0xffe08a, couch, 0.6, 0.75, -0.15);
  // coffee table with pizza box + game controller
  const table = group(set, -3.0, 0, -0.45);
  box(1.3, 0.08, 0.6, 0x9a6b43, table, 0, 0.42, 0);
  for (const sx of [-0.55, 0.55]) for (const sz of [-0.22, 0.22]) box(0.08, 0.42, 0.08, 0x7b5434, table, sx, 0.21, sz);
  box(0.55, 0.08, 0.55, 0xe9d7b5, table, -0.25, 0.5, 0);
  box(0.25, 0.06, 0.12, 0x333333, table, 0.35, 0.49, 0.05);
  // TV on back wall
  box(1.6, 0.9, 0.08, 0x1d1d22, set, -3.0, 2.2, -2.95);
  box(1.5, 0.8, 0.02, 0x2a3a66, set, -3.0, 2.2, -2.9, { emissive: 0x1d3f8a, emissiveIntensity: 0.7 });
  // gym corner (right)
  const gym = group(set, 3.0, 0, -2.2);
  box(1.8, 0.12, 0.6, 0x6a4a32, gym, 0, 0.5, 0);               // rack
  box(1.8, 0.12, 0.6, 0x6a4a32, gym, 0, 0.1, 0);
  for (const sx of [-0.85, 0.85]) box(0.1, 0.55, 0.55, 0x5a3e2a, gym, sx, 0.3, 0);
  const dbCols = [0xe94e4e, 0x3a7be0, 0xf2c230, 0x4cbf6a];
  for (let i = 0; i < 4; i++) {
    const x = -0.6 + i * 0.4;
    box(0.06, 0.06, 0.32, 0x555555, gym, x, 0.62, 0);
    box(0.16, 0.16, 0.08, dbCols[i], gym, x, 0.62, -0.17);
    box(0.16, 0.16, 0.08, dbCols[i], gym, x, 0.62, 0.17);
  }
  box(1.2, 2.0, 0.06, 0xd8f0ff, set, 3.0, 1.6, -2.98, { metalness: 0.3, roughness: 0.15 }); // mirror
  box(1.3, 2.1, 0.05, 0x3f6fae, set, 3.0, 1.6, -3.0);
  const bench = group(set, 2.4, 0, -0.9);
  box(1.4, 0.15, 0.4, 0x2f2f35, bench, 0, 0.5, 0);
  box(0.1, 0.45, 0.3, 0x777777, bench, -0.5, 0.22, 0);
  box(0.1, 0.45, 0.3, 0x777777, bench, 0.5, 0.22, 0);
  box(1.4, 0.04, 1.0, 0x2e8b7a, set, 2.6, 0.02, -0.6);           // gym mat
  // posters, plant, lamp, rug
  box(0.6, 0.8, 0.03, 0xffffff, set, 1.3, 2.6, -2.98);
  box(0.5, 0.7, 0.03, 0xe94e4e, set, 1.3, 2.6, -2.96);
  box(0.6, 0.8, 0.03, 0xffffff, set, -1.8, 3.4, -2.98);
  box(0.5, 0.7, 0.03, 0xf2c230, set, -1.8, 3.4, -2.96);
  box(0.4, 0.4, 0.4, 0xb5653a, set, -4.5, 0.2, -2.5);
  box(0.55, 0.6, 0.55, 0x3f9a4a, set, -4.5, 0.75, -2.5);
  box(0.35, 0.4, 0.35, 0x52b35d, set, -4.5, 1.2, -2.5);
  box(0.08, 1.6, 0.08, 0x333333, set, -4.4, 0.8, -0.8);
  box(0.45, 0.35, 0.45, 0xffe7a8, set, -4.4, 1.7, -0.8, { emissive: 0xffd27a, emissiveIntensity: 0.9 });
  box(3.2, 0.03, 2.0, 0xd96b6b, set, -0.2, 0.015, 0.2);
  box(2.9, 0.035, 1.7, 0xf0b35a, set, -0.2, 0.02, 0.2);
}

// ------------------------------------------------------------------ props
function dumbbell(color = 0xe94e4e) {
  const g = new THREE.Group();
  box(0.05, 0.05, 0.36, 0x555555, g, 0, 0, 0);
  box(0.16, 0.16, 0.08, color, g, 0, 0, -0.17);
  box(0.16, 0.16, 0.08, color, g, 0, 0, 0.17);
  return g;
}
function pizzaSlice() {
  const g = new THREE.Group();
  box(0.22, 0.03, 0.18, 0xf5c04a, g, 0, 0, 0);
  box(0.22, 0.04, 0.04, 0xc98a3c, g, 0, 0.01, -0.09);
  box(0.05, 0.035, 0.05, 0xd63b2f, g, 0.04, 0.02, 0.02);
  box(0.04, 0.035, 0.04, 0xd63b2f, g, -0.05, 0.02, -0.03);
  return g;
}
function phone() {
  const g = new THREE.Group();
  box(0.09, 0.17, 0.02, 0x222228, g, 0, 0, 0);
  box(0.08, 0.15, 0.005, 0x55aaff, g, 0, 0, 0.012, { emissive: 0x3388ff, emissiveIntensity: 0.8 });
  return g;
}
const PROPS = { dumbbell, pizza: pizzaSlice, phone };

// ------------------------------------------------------------------ faces
const SPEC = {
  bix: {
    skin: '#f2c6a0', skin3: 0xf2c6a0, legLen: 0.42, torsoH: 0.56, torsoW: 0.78, torsoD: 0.5,
    head: 0.52, armLen: 0.52, armW: 0.2, legW: 0.26,
    shirt: 0xe0a232, pants: 0x8f9298, shoes: 0x8a6a4e, sleepy: true, brow: '#4a2c1c',
  },
  brutus: {
    skin: '#e8b48c', skin3: 0xe8b48c, legLen: 0.62, torsoH: 0.82, torsoW: 1.18, torsoD: 0.62,
    head: 0.4, armLen: 0.8, armW: 0.34, legW: 0.34,
    shirt: 0xd8322f, pants: 0x1f1f24, shoes: 0xf2f2f2, sleepy: false, brow: '#d8b25a',
  },
};

function drawFace(g, s, emo, mouth, blink, look = 0) {
  const S = 256;
  g.fillStyle = s.skin; g.fillRect(0, 0, S, S);
  if (s.sleepy) { g.fillStyle = 'rgba(240,120,120,0.35)'; g.beginPath(); g.arc(52, 160, 22, 0, 7); g.arc(204, 160, 22, 0, 7); g.fill(); }
  const eyeY = 112, er = s.sleepy ? 27 : 22;
  for (const ex of [82, 174]) {
    const wide = emo === 'shocked' ? 1.25 : 1;
    g.fillStyle = '#fff'; g.beginPath(); g.ellipse(ex, eyeY, er * wide, er * 1.1 * wide, 0, 0, 7); g.fill();
    const px = ex + 2 + look * 8;
    g.fillStyle = '#2a1a12'; g.beginPath(); g.arc(px, eyeY + 3, emo === 'shocked' ? 8 : 12, 0, 7); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(px + 4, eyeY - 2, 4, 0, 7); g.fill();
    // eyelids
    let lid = 0;
    if (s.sleepy) lid = { neutral: 0.5, happy: 0.42, angry: 0.45, sad: 0.55, shocked: 0 }[emo] ?? 0.5;
    if (emo === 'happy' && !s.sleepy) lid = 0.25;
    if (blink) lid = 1;
    if (lid > 0) {
      g.fillStyle = s.sleepy ? '#e6b48c' : '#d9a47d';
      g.fillRect(ex - er * 1.3, eyeY - er * 1.3, er * 2.6, er * 2.6 * lid);
      g.fillStyle = '#7a4b33'; g.fillRect(ex - er * 1.2, eyeY - er * 1.3 + er * 2.6 * lid - 3, er * 2.4, 4);
    }
  }
  // brows
  g.fillStyle = s.brow;
  const browY = emo === 'shocked' ? 58 : 72;
  for (const [bx, side] of [[82, -1], [174, 1]]) {
    g.save(); g.translate(bx, browY);
    let a = 0;
    if (emo === 'angry') a = 0.35 * side;
    if (emo === 'sad') a = -0.3 * side;
    g.rotate(a); g.fillRect(-34, -8, 68, 16); g.restore();
  }
  // mouth
  const mx = 128, my = 192;
  const m = clamp(mouth);
  g.lineCap = 'round';
  if (m < 0.08) {
    g.strokeStyle = '#6b2f24'; g.lineWidth = 9; g.beginPath();
    if (emo === 'happy') g.arc(mx, my - 22, 34, 0.25 * Math.PI, 0.75 * Math.PI);
    else if (emo === 'angry' || emo === 'sad') g.arc(mx, my + 26, 30, 1.25 * Math.PI, 1.75 * Math.PI);
    else if (emo === 'shocked') { g.ellipse(mx, my, 12, 16, 0, 0, 7); }
    else { g.moveTo(mx - 24, my); g.lineTo(mx + 24, my); }
    g.stroke();
  } else {
    const w = (emo === 'happy' ? 46 : 34) + 14 * m, h = 10 + 44 * m;
    g.fillStyle = '#4a1414'; g.beginPath();
    if (emo === 'happy') { g.moveTo(mx - w, my - 8); g.lineTo(mx + w, my - 8); g.ellipse(mx, my - 8, w, h, 0, 0, Math.PI); }
    else g.ellipse(mx, my, w * 0.8, h * 0.75, 0, 0, 7);
    g.fill();
    g.save(); g.clip();
    g.fillStyle = '#fff'; g.fillRect(mx - w, my - h, w * 2, emo === 'happy' ? 14 : h * 0.3);
    g.fillStyle = '#e0626a'; g.beginPath(); g.ellipse(mx, my + h * 0.55, w * 0.55, h * 0.35, 0, 0, 7); g.fill();
    g.restore();
  }
}

// ------------------------------------------------------------------ characters
function buildCharacter(name) {
  const s = SPEC[name];
  const c = { name, s };
  c.root = group(scene);
  c.hips = group(c.root, 0, s.legLen, 0);
  c.legs = [-1, 1].map((side) => {
    const g = group(c.hips, side * (s.torsoW / 2 - s.legW / 2 - 0.04), 0, 0);
    box(s.legW, s.legLen - 0.08, s.legW, name === 'brutus' ? s.skin3 : s.pants, g, 0, -(s.legLen - 0.08) / 2, 0);
    if (name === 'brutus') box(s.legW + 0.04, 0.26, s.legW + 0.04, s.pants, g, 0, -0.12, 0);
    box(s.legW + 0.03, 0.1, s.legW + 0.12, s.shoes, g, 0, -s.legLen + 0.05, 0.05);
    return g;
  });
  c.torso = group(c.hips, 0, 0, 0);
  box(s.torsoW, s.torsoH, s.torsoD, s.shirt, c.torso, 0, s.torsoH / 2, 0);
  if (name === 'bix') {
    box(s.torsoW * 0.6, 0.16, 0.04, 0xc98b22, c.torso, 0, 0.16, s.torsoD / 2 + 0.01);           // pocket
    box(0.03, 0.18, 0.03, 0xffffff, c.torso, -0.07, s.torsoH - 0.12, s.torsoD / 2 + 0.02);      // strings
    box(0.03, 0.18, 0.03, 0xffffff, c.torso, 0.07, s.torsoH - 0.12, s.torsoD / 2 + 0.02);
    box(0.62, 0.22, 0.3, 0xd0942a, c.torso, 0, s.torsoH + 0.02, -0.18);                         // hood
  } else {
    box(0.42, 0.22, 0.04, s.skin3, c.torso, 0, s.torsoH - 0.1, s.torsoD / 2 + 0.005);           // neckline
    box(0.5, 0.04, 0.05, 0xb52825, c.torso, 0, s.torsoH * 0.55, s.torsoD / 2 + 0.01);           // pec line
  }
  c.neck = group(c.torso, 0, s.torsoH, 0);
  c.faceCanvas = document.createElement('canvas'); c.faceCanvas.width = c.faceCanvas.height = 256;
  c.faceCtx = c.faceCanvas.getContext('2d');
  c.faceTex = new THREE.CanvasTexture(c.faceCanvas); c.faceTex.colorSpace = THREE.SRGBColorSpace;
  const skin = mat(s.skin3);
  const faceMat = new THREE.MeshStandardMaterial({ map: c.faceTex, roughness: 0.7 });
  const hs = s.head;
  c.head = box(hs, hs, hs, [skin, skin, skin, skin, faceMat, skin], c.neck, 0, hs / 2 + 0.02, 0);
  // ears
  box(0.06, 0.12, 0.1, s.skin3, c.head, -hs / 2 - 0.03, 0, 0);
  box(0.06, 0.12, 0.1, s.skin3, c.head, hs / 2 + 0.03, 0, 0);
  if (name === 'bix') {
    const hair = 0x4a2c1c;
    box(hs + 0.06, 0.14, hs + 0.06, hair, c.head, 0, hs / 2 + 0.05, -0.01);
    const tufts = [[-0.18, 0.1, 0.2], [0.05, 0.14, 0.18], [0.2, 0.08, 0.15], [-0.05, 0.1, -0.1], [0.15, 0.12, -0.05], [-0.2, 0.12, -0.12]];
    for (const [x, h, z] of tufts) box(0.16, h, 0.16, hair, c.head, x, hs / 2 + 0.1 + h / 2, z);
    box(hs + 0.06, 0.12, 0.1, hair, c.head, 0, hs / 2 - 0.02, hs / 2 + 0.01);                    // fringe
    box(0.08, 0.3, hs, hair, c.head, -hs / 2 - 0.02, 0.08, -0.02);
    box(0.08, 0.3, hs, hair, c.head, hs / 2 + 0.02, 0.08, -0.02);
  } else {
    box(hs + 0.03, 0.08, hs + 0.03, 0xe3c46a, c.head, 0, hs / 2 + 0.03, 0);
    box(hs + 0.05, 0.08, hs + 0.05, 0xfafafa, c.head, 0, hs / 2 - 0.05, 0);                       // headband
  }
  c.arms = [-1, 1].map((side) => {
    const sh = group(c.torso, side * (s.torsoW / 2 + s.armW / 2), s.torsoH - s.armW / 2, 0);
    const up = s.armLen * 0.5;
    box(s.armW, up, s.armW, name === 'bix' ? s.shirt : s.skin3, sh, 0, -up / 2, 0);
    if (name === 'brutus') box(s.armW + 0.08, s.armW + 0.04, s.armW + 0.08, s.skin3, sh, 0, 0.0, 0); // delts
    const elbow = group(sh, 0, -up, 0);
    box(s.armW * 0.95, up, s.armW * 0.95, name === 'bix' ? s.shirt : s.skin3, elbow, 0, -up / 2, 0);
    const hand = group(elbow, 0, -up, 0);
    box(s.armW * 0.9, 0.14, s.armW * 0.9, s.skin3, hand, 0, -0.07, 0);
    return { sh, elbow, hand, side, props: {} };
  });
  c.height = s.legLen + s.torsoH + hs;
  c.lastFace = '';
  c.blinkSeed = name === 'bix' ? 0.7 : 1.9;
  return c;
}
const CHARS = { bix: buildCharacter('bix'), brutus: buildCharacter('brutus') };

function holdProp(c, kind) {
  const arm = c.arms[1];
  for (const [k, obj] of Object.entries(arm.props)) obj.visible = k === kind;
  if (kind && !arm.props[kind]) {
    const p = PROPS[kind]();
    p.position.set(0, -0.16, 0.02);
    if (kind === 'dumbbell') p.rotation.y = Math.PI / 2;
    if (kind === 'phone') { p.position.set(0, -0.12, 0.1); }
    arm.hand.add(p); arm.props[kind] = p;
  }
}

// ------------------------------------------------------------------ poses
// A pose is a plain object of joint angles plus hips height (hy) and squash (sq); every value blends smoothly.
const ZERO = { y: 0, hy: 0, tilt: 0, roll: 0, sq: 0, torsoX: 0, torsoZ: 0, headX: 0, headY: 0, headZ: 0,
  shX: [0, 0], shZ: [0.08, -0.08], elX: [0, 0], elZ: [0, 0], legX: [0, 0] };
const clonePose = (p) => JSON.parse(JSON.stringify(p));
const LOW = new Set(['sit', 'sit_eat', 'plank', 'pushup', 'flop']);
const bump = (x) => (x <= 0 || x >= 1 ? 0 : Math.sin(x * Math.PI));

// t = time since this act began, abs = episode time, v = gesture variant, walk = {phase, amp} while walking
function pose(act, t, mouth, who, abs = t, v = 0, walk = null) {
  const s = SPEC[who];
  const p = clonePose(ZERO);
  p.hy = s.legLen;
  const seed = who === 'bix' ? 0 : 1.3;
  const br = Math.sin(abs * 2.1 + seed);
  p.torsoX = 0.015 * br; p.headX = 0.02 * br;
  p.shZ = [0.08 + 0.02 * br, -0.08 - 0.02 * br];
  // idle weight shift: hips sway, shoulders counter
  const sway = Math.sin(abs * 0.9 + seed * 2);
  p.roll = 0.02 * sway; p.torsoZ = -0.025 * sway; p.headZ = 0.015 * sway;
  const talkBob = mouth * 0.08;
  switch (act) {
    case 'talk': {
      // three gesture styles, picked per line, with beats that follow the voice
      const g = 0.15 + mouth * 0.35;
      p.headX += -talkBob + 0.03 * Math.sin(abs * 5);
      p.headZ += 0.06 * Math.sin(abs * 1.7);
      if (v % 3 === 0) {
        p.shX = [-0.35 - g * (0.8 + 0.6 * Math.sin(abs * 3.1)), -0.15];
        p.elX = [-0.9 - 0.3 * Math.sin(abs * 3.1 + 1), -0.2];
      } else if (v % 3 === 1) {   // both hands open, explaining
        const a = Math.sin(abs * 2.6);
        p.shX = [-0.45 - g * (0.6 + 0.4 * a), -0.45 - g * (0.6 - 0.4 * a)];
        p.shZ = [0.35, -0.35]; p.elX = [-1.0, -1.0]; p.elZ = [-0.3, 0.3];
      } else {                    // hand on hip, the other one chopping the air
        p.shZ = [0.55, p.shZ[1]]; p.elZ = [1.6, 0]; p.elX = [-0.3, -0.6 - 0.4 * g * Math.sin(abs * 3.4)];
        p.shX = [0.1, -0.5 - g * (0.7 + 0.5 * Math.sin(abs * 3.4))];
        p.torsoZ += 0.05;
      }
      break;
    }
    case 'point':
      p.shX = [-0.1, -1.45]; p.shZ = [0.1, -0.15]; p.elX = [0, -0.05];
      p.headX = -talkBob; p.torsoZ = 0.04;
      break;
    case 'flex': {
      const k = 0.5 + 0.5 * Math.sin(abs * 4);
      p.shZ = [1.4, -1.4]; p.elZ = [1.6 + 0.35 * k, -1.6 - 0.35 * k]; p.shX = [0, 0];
      p.torsoX = -0.05 * k; p.headX = -talkBob; p.sq = 0.03 * k;
      break;
    }
    case 'curl': {
      const k = 0.5 - 0.5 * Math.cos(abs * 4.5);
      p.shX = [-0.15, -0.25]; p.elX = [-0.2, -0.2 - 2.0 * k];
      p.shZ[1] = -0.32;   // curl a little out to the side, so the dumbbell never hides the face
      p.headX = -talkBob; p.torsoX = -0.04 * k;
      break;
    }
    case 'shrug': {
      const up = bump(Math.min(t / 0.6, 0.999)) * 0.08;
      p.shZ = [0.45, -0.45]; p.elX = [-1.2, -1.2]; p.shX = [-0.3, -0.3];
      p.headZ = 0.18; p.headX = -talkBob; p.y = up * 0.3; p.sq = up;
      break;
    }
    case 'angry': {
      const j = Math.sin(abs * 28) * 0.08;
      p.shX = [-0.7 + j, -0.7 - j]; p.elX = [-1.4, -1.4]; p.torsoX = 0.12; p.headX = 0.1 - talkBob;
      p.sq = -0.04 * bump(Math.min(t / 0.3, 0.999));
      break;
    }
    case 'shocked': {
      // little hop: stretch going up, squash on landing
      const up = bump(t / 0.34), land = bump((t - 0.34) / 0.18);
      p.shZ = [2.3, -2.3]; p.elX = [-0.6, -0.6]; p.headX = -0.15; p.torsoX = -0.08;
      p.y = 0.16 * up; p.sq = 0.09 * up - 0.1 * land;
      break;
    }
    case 'jump': {
      // anticipation crouch -> stretched jump -> landing squash, every 0.62 s
      const P = 0.62, u = (t % P) / P;
      let y = 0, sq = 0;
      if (u < 0.2) sq = -0.14 * bump(u / 0.2);
      else if (u < 0.82) { const a = (u - 0.2) / 0.62; y = 0.45 * 4 * a * (1 - a); sq = 0.1 * (1 - 2 * a) * bump(a * 0.98 + 0.01) * 1.6; }
      else sq = -0.12 * bump((u - 0.82) / 0.18);
      const lift = clamp(y / 0.18);
      p.y = y; p.sq = sq; p.shZ = [0.3 + 2.3 * lift, -0.3 - 2.3 * lift]; p.legX = [-0.35 * lift, -0.35 * lift];
      p.headX = -0.1 * lift;
      break;
    }
    case 'squat': {   // reps: hips drop, legs swing forward (feet stay on the floor), arms out front
      const k = 0.5 - 0.5 * Math.cos(t * 4.2);
      const a = 1.05 * k;
      p.legX = [-a, -a]; p.hy = s.legLen * Math.cos(a) + 0.02; p.torsoX = 0.55 * k; p.headX = -0.45 * k - talkBob;
      p.shX = [-1.45 * k - 0.1, -1.45 * k - 0.1]; p.elX = [0, 0]; p.roll = 0; p.sq = -0.03 * k;
      break;
    }
    case 'facepalm':
      p.shX = [0, -2.0]; p.shZ = [0.08, 0.35]; p.elX = [0, -2.1]; p.headX = 0.3; p.torsoX = 0.08;
      break;
    case 'sit':
      p.hy = 0.62; p.y = -0.02; p.legX = [-1.5, -1.5]; p.torsoX = -0.12; p.headX = -talkBob; p.roll *= 0.3;
      p.shX = [-0.3, -0.3]; p.elX = [-0.6, -0.6];
      break;
    case 'sit_eat': {
      const k = 0.5 - 0.5 * Math.cos(abs * 3);
      p.hy = 0.62; p.y = -0.02; p.legX = [-1.5, -1.5]; p.torsoX = -0.1; p.roll *= 0.3;
      p.shX = [-0.3, -0.6 - 0.9 * k]; p.elX = [-0.6, -1.4 - 0.6 * k]; p.headX = 0.05 - talkBob;
      break;
    }
    case 'phone':
      p.shX = [-0.1, -0.9]; p.elX = [0, -1.3]; p.headX = 0.18;
      break;
    case 'plank':     // push-up position, face down
      p.hy = 0.22; p.roll = 0; p.torsoZ = 0;
      p.tilt = 1.25; p.y = 0.05; p.shX = [-1.3, -1.3]; p.elX = [0, 0];
      p.headX = -0.6;
      break;
    case 'pushup': {  // push-ups in rhythm, synced to the spoken "huss" beats when there are any nearby
      let k = 0.5 + 0.5 * Math.cos(abs * 11);
      const beats = (TL && TL.beats && TL.beats[who]) || [];
      let last = -99, next = 99;
      for (const b of beats) { if (b <= abs) last = b; else { next = b; break; } }
      if (next - abs < 1.0 || abs - last < 1.0) {
        const D = 0.22;
        if (next - abs < D) k = (next - abs) / D;
        else if (abs - last < D) k = (abs - last) / D;
        else k = 1;
        k = ease(k);
      }
      p.hy = 0.22; p.roll = 0; p.torsoZ = 0;
      p.tilt = 1.25 + 0.1 * (1 - k); p.y = 0.05 + 0.22 * k; p.shX = [-1.3 + 0.5 * (1 - k), -1.3 + 0.5 * (1 - k)];
      p.elX = [-0.9 * (1 - k), -0.9 * (1 - k)]; p.headX = -0.6;
      break;
    }
    case 'flop': {    // falls on the back, bounces once, arms out
      const b = t > 0.45 ? 0.09 * Math.abs(Math.sin((t - 0.45) * 13)) * Math.exp(-(t - 0.45) * 7) : 0;
      p.hy = s.torsoD / 2; p.roll = 0; p.torsoZ = 0;
      p.tilt = -Math.PI / 2; p.y = 0.12 + b; p.shZ = [1.4, -1.4]; p.headY = 0.4 * Math.sin(t * 0.8);
      p.sq = t > 0.45 ? -0.08 * Math.exp(-(t - 0.45) * 9) : 0;
      break;
    }
    case 'walk': {
      const w = walk ? Math.sin(walk.phase) : 0, a = walk ? walk.amp : 0;
      p.legX = [0.6 * w * a, -0.6 * w * a]; p.shX = [-0.5 * w * a, 0.5 * w * a];
      p.y = Math.abs(Math.cos(walk ? walk.phase : 0)) * 0.05 * a; p.torsoX = 0.06 * a; p.roll = 0.03 * w * a;
      p.torsoZ = 0;
      break;
    }
    default: // idle
      p.headX += -talkBob;
  }
  return p;
}

function blendPose(a, b, k) {
  const o = {};
  for (const key of Object.keys(ZERO)) {
    if (Array.isArray(ZERO[key])) o[key] = [lerp(a[key][0], b[key][0], k), lerp(a[key][1], b[key][1], k)];
    else o[key] = lerp(a[key], b[key], k);
  }
  return o;
}

function applyPose(c, p, x, z, rotY) {
  c.root.position.set(x, 0, z);
  c.root.rotation.set(0, rotY, 0);
  // squash & stretch around the feet, keeping the volume
  c.root.scale.set(1 - p.sq * 0.5, 1 + p.sq, 1 - p.sq * 0.5);
  c.hips.position.y = p.hy + p.y;
  c.hips.rotation.set(p.tilt, 0, p.roll);
  c.torso.rotation.set(p.torsoX, 0, p.torsoZ);
  c.neck.rotation.set(p.headX, p.headY, p.headZ);
  // positive shZ pairs [a, -a] lift both arms outward
  c.arms.forEach((a, i) => { a.sh.rotation.set(p.shX[i], 0, -p.shZ[i]); a.elbow.rotation.set(p.elX[i], 0, -p.elZ[i]); });
  c.legs.forEach((l, i) => l.rotation.set(p.legX[i], 0, 0));
}

function setFace(c, emo, mouth, t, look = 0) {
  const ph = (t + c.blinkSeed) % 3.4;
  const blink = ph < 0.12;
  const m = Math.round(mouth * 6) / 6;
  const lk = Math.round(look * 4) / 4;
  const key = `${emo}|${m}|${blink}|${lk}`;
  if (key === c.lastFace) return;
  c.lastFace = key;
  drawFace(c.faceCtx, c.s, emo, m, blink, lk);
  c.faceTex.needsUpdate = true;
}

// ------------------------------------------------------------------ movement planning
// Everything below is a pure function of the timeline, so every worker (chunk) sees the same motion.
const MARKS = {
  left: [-0.75, 0.3], right: [0.85, 0.2], center: [0, 0.95],
  couch: [-3.0, -1.55], gym: [2.4, 0.05], floor: [-1.3, 0.7], door: [4.2, 0.6], tv: [-2.6, 0.3],
};
// furniture footprints on the floor: [x0, x1, z0, z1]
const OBST = [
  [-4.35, -1.65, -2.4, -1.4],   // couch
  [-3.65, -2.35, -0.75, -0.15], // coffee table
  [2.05, 3.95, -2.5, -1.9],     // rack
  [1.7, 3.1, -1.1, -0.7],       // bench
  [-4.8, -4.2, -2.8, -2.2],     // plant
  [-4.65, -4.15, -1.05, -0.55], // lamp
];
const RAD = { bix: 0.35, brutus: 0.5 };
const SPEED = { bix: 1.5, brutus: 1.9 };
const STRIDE = { bix: 0.75, brutus: 1.0 };
const BOUNDS = [-4.6, 4.6, -2.6, 2.4];
const OTHER = { bix: 'brutus', brutus: 'bix' };
let TL = null;
let PLAN = null;

const inRect = (x, z, r) => x > r[0] && x < r[1] && z > r[2] && z < r[3];
function segHitsRect(ax, az, bx, bz, r) {   // Liang-Barsky: does the segment cross the rectangle's inside?
  const e = 1e-4, dx = bx - ax, dz = bz - az;
  const P = [-dx, dx, -dz, dz], Q = [ax - (r[0] + e), (r[1] - e) - ax, az - (r[2] + e), (r[3] - e) - az];
  let t0 = 0, t1 = 1;
  for (let i = 0; i < 4; i++) {
    if (Math.abs(P[i]) < 1e-9) { if (Q[i] < 0) return false; continue; }
    const u = Q[i] / P[i];
    if (P[i] < 0) { if (u > t1) return false; if (u > t0) t0 = u; } else { if (u < t0) return false; if (u < t1) t1 = u; }
  }
  return t0 < t1 - 1e-6;
}
// shortest path around the furniture (visibility graph over the corners of the inflated footprints + Dijkstra)
function planPath(a, b, rad, extra = []) {
  const rects = OBST.concat(extra).map((r) => [r[0] - rad, r[1] + rad, r[2] - rad, r[3] + rad])
    .filter((r) => !inRect(a[0], a[1], r) && !inRect(b[0], b[1], r));
  const nodes = [a, b];
  for (const r of rects) for (const x of [r[0] - 0.04, r[1] + 0.04]) for (const z of [r[2] - 0.04, r[3] + 0.04]) {
    if (x < BOUNDS[0] || x > BOUNDS[1] || z < BOUNDS[2] || z > BOUNDS[3]) continue;
    if (rects.some((q) => inRect(x, z, q))) continue;
    nodes.push([x, z]);
  }
  const n = nodes.length, dist = Array(n).fill(Infinity), prev = Array(n).fill(-1), done = Array(n).fill(false);
  const clear = (i, j) => !rects.some((r) => segHitsRect(nodes[i][0], nodes[i][1], nodes[j][0], nodes[j][1], r));
  dist[0] = 0;
  for (;;) {
    let u = -1;
    for (let i = 0; i < n; i++) if (!done[i] && dist[i] < Infinity && (u < 0 || dist[i] < dist[u])) u = i;
    if (u < 0 || u === 1) break;
    done[u] = true;
    for (let v = 0; v < n; v++) {
      if (done[v] || v === u || !clear(u, v)) continue;
      const d = dist[u] + Math.hypot(nodes[u][0] - nodes[v][0], nodes[u][1] - nodes[v][1]);
      if (d < dist[v]) { dist[v] = d; prev[v] = u; }
    }
  }
  if (dist[1] === Infinity) return [a, b];
  const path = [];
  for (let i = 1; i >= 0; i = prev[i]) path.unshift(nodes[i]);
  return path;
}

function along(mv, d) {   // point at distance d along a move's path
  const pts = mv.path;
  for (let i = 1; i < pts.length; i++) {
    const L = mv.cum[i] - mv.cum[i - 1];
    if (d <= mv.cum[i] || i === pts.length - 1) {
      const k = L > 0 ? clamp((d - mv.cum[i - 1]) / L) : 1;
      return [lerp(pts[i - 1][0], pts[i][0], k), lerp(pts[i - 1][1], pts[i][1], k)];
    }
  }
  return pts[pts.length - 1];
}
function moveDist(mv, t) { return mv.len * ease((t - mv.t0) / (mv.t1 - mv.t0)); }
function activeMove(who, t) {
  let m = null;
  for (const mv of PLAN[who].moves) { if (mv.t0 <= t) m = mv; else break; }
  return m;
}
function posAt(who, t) {
  const mv = activeMove(who, t);
  if (!mv) return PLAN[who].pos0;
  if (t >= mv.t1) return mv.path[mv.path.length - 1];
  return along(mv, moveDist(mv, t));
}

function buildPlan() {
  PLAN = {};
  for (const who of ['bix', 'brutus']) {
    const st = (TL.start && TL.start[who]) || {};
    let cur = { act: st.act || 'idle', mark: st.mark || (who === 'bix' ? 'left' : 'right'), emo: 'neutral', prop: st.prop || null, t0: -10, li: -1 };
    const events = [cur];
    TL.lines.forEach((ln, li) => {
      const speaking = ln.who === who;
      const next = { ...cur };
      next.act = speaking ? (ln.act || 'talk') : (ln.react_act || (cur.act === 'talk' ? 'idle' : cur.act));
      if (speaking && ln.mark) next.mark = ln.mark;
      if (!speaking && ln.react_mark) next.mark = ln.react_mark;
      next.emo = speaking ? (ln.emo || 'neutral') : (ln.react || 'neutral');
      if (speaking && 'prop' in ln) next.prop = ln.prop;
      if (!speaking && 'react_prop' in ln) next.prop = ln.react_prop;
      next.t0 = ln.start; next.li = li;
      events.push(next); cur = next;
    });
    PLAN[who] = { events, moves: [], pos0: MARKS[events[0].mark] || MARKS.center };
  }
  // moves, planned in time order so each one can steer around where the other character is
  const changes = [];
  for (const who of ['bix', 'brutus']) {
    const ev = PLAN[who].events;
    for (let i = 1; i < ev.length; i++) if (ev[i].mark !== ev[i - 1].mark) changes.push({ who, t: ev[i].t0, i });
  }
  changes.sort((p, q) => p.t - q.t);
  for (const ch of changes) {
    const { who } = ch, ev = PLAN[who].events;
    const pre = LOW.has(ev[ch.i - 1].act) ? 0.42 : 0.08;     // stand up first
    const t0 = ch.t + pre;
    const a = posAt(who, t0), o = posAt(OTHER[who], t0), r = RAD[OTHER[who]] * 0.8;
    let b = MARKS[ev[ch.i].mark] || MARKS.center;
    // never stop on top of the other one: keep a body's width between them
    const gap = (RAD[who] + RAD[OTHER[who]]) * 1.5, dx = b[0] - o[0], dz = b[1] - o[1];
    if (Math.hypot(dx, dz) < gap) {
      const dir = Math.abs(dx) > 0.05 ? Math.sign(dx) : (b[0] < 0 ? -1 : 1);
      b = [clamp(o[0] + dir * gap, BOUNDS[0] + 0.3, BOUNDS[1] - 0.3), b[1]];
    }
    const path = planPath(a, b, RAD[who], [[o[0] - r, o[0] + r, o[1] - r, o[1] + r]]);
    const cum = [0];
    for (let i = 1; i < path.length; i++) cum.push(cum[i - 1] + Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]));
    const len = cum[cum.length - 1];
    if (len < 0.05) continue;
    const dur = clamp(len / SPEED[who], 0.45, 2.4) * 1.25;   // the ease-in/out is slower at both ends
    PLAN[who].moves.push({ trigger: ch.t, t0, t1: t0 + dur, path, cum, len });
  }
  // act segments: the walk takes over during each move; acts that start mid-walk wait for the arrival
  for (const who of ['bix', 'brutus']) {
    const segs = PLAN[who].events.map((e) => ({ t0: e.t0, act: e.act, li: e.li }));
    for (const mv of PLAN[who].moves) {
      for (const sg of segs) if (sg.act !== 'walk' && sg.t0 >= mv.trigger && sg.t0 < mv.t1) sg.t0 = mv.t1;
      segs.push({ t0: mv.trigger, act: 'walk', li: -2, mv });
    }
    segs.sort((p, q) => p.t0 - q.t0 || (p.act === 'walk') - (q.act === 'walk') || p.li - q.li);
    const out = [];
    for (const sg of segs) {
      const last = out[out.length - 1];
      if (last && Math.abs(last.t0 - sg.t0) < 1e-6 && sg.act !== 'walk') out[out.length - 1] = sg;
      // the same act carried over to the next line keeps its clock (no restarting a fall or a jump)
      else if (last && last.act === sg.act && sg.act !== 'talk' && sg.act !== 'shocked' && sg.act !== 'walk') continue;
      else out.push(sg);
    }
    // transition length: longer when the body has to get up or down
    for (let i = 0; i < out.length; i++) {
      const a = i ? out[i - 1].act : out[i].act, b = out[i].act;
      out[i].trans = LOW.has(a) !== LOW.has(b) || (a === 'flop') !== (b === 'flop') ? 0.42 : b === 'walk' ? 0.2 : 0.26;
    }
    PLAN[who].segs = out;
  }
}

function segIndex(who, t) {
  const segs = PLAN[who].segs;
  let i = 0;
  for (let k = 0; k < segs.length; k++) if (segs[k].t0 <= t) i = k; else break;
  return i;
}
function eventAt(who, t) {
  let e = PLAN[who].events[0];
  for (const ev of PLAN[who].events) if (ev.t0 <= t) e = ev; else break;
  return e;
}

function rawPose(who, sg, t, mouth) {
  if (sg.act === 'walk') {
    const mv = sg.mv;
    const d = t < mv.t0 ? 0 : t >= mv.t1 ? mv.len : moveDist(mv, t);
    const v = (moveDist(mv, Math.min(t + 0.03, mv.t1)) - moveDist(mv, Math.max(t - 0.03, mv.t0))) / 0.06;
    const amp = clamp(v / (SPEED[who] * 0.8));
    return pose('walk', t - sg.t0, 0, who, t, 0, { phase: (d / STRIDE[who]) * Math.PI, amp });
  }
  return pose(sg.act, t - sg.t0, mouth, who, t, Math.max(sg.li, 0));
}
function poseAt(who, i, t, mouth, depth = 0) {
  const sg = PLAN[who].segs[i];
  const raw = rawPose(who, sg, t, mouth);
  const k = (t - sg.t0) / sg.trans;
  if (i === 0 || k >= 1 || depth > 2) return raw;
  return blendPose(poseAt(who, i - 1, t, mouth, depth + 1), raw, ease(k));
}

const wrapA = (a) => Math.atan2(Math.sin(a), Math.cos(a));
function desiredHeading(who, t) {
  const sg = PLAN[who].segs[segIndex(who, t)];
  const [x, z] = posAt(who, t);
  if (sg.act === 'walk') {
    const mv = sg.mv;
    const d = t < mv.t0 ? 0 : moveDist(mv, Math.min(t, mv.t1));
    if (d < mv.len - 0.02) {
      const q = along(mv, Math.min(d + 0.35, mv.len)), p0 = along(mv, d);
      return Math.atan2(q[0] - p0[0], q[1] - p0[1]);
    }
  }
  if (sg.act === 'plank' || sg.act === 'pushup') return Math.PI / 2;
  if (sg.act === 'flop' || sg.act === 'sit' || sg.act === 'sit_eat') return 0;
  const o = posAt(OTHER[who], t);
  return Math.atan2(o[0] - x, 4.0) * 0.6;   // face the camera, slightly toward the other one
}
function headingAt(who, t) {   // smoothed over the last ~0.3 s (pure function of t)
  let sx = 0, sz = 0;
  for (let k = 0; k < 7; k++) {
    const a = desiredHeading(who, t - k * 0.05), w = 7 - k;
    sx += Math.sin(a) * w; sz += Math.cos(a) * w;
  }
  return Math.atan2(sx, sz);
}

function lineAt(t) {
  for (let i = TL.lines.length - 1; i >= 0; i--) if (TL.lines[i].start <= t) return i;
  return -1;
}
// how much `who` is looking at the other one: listeners turn to the speaker, speakers glance at the listener
function lookWeight(who, t) {
  let w = 0;
  for (const ln of TL.lines) {
    if (ln.start > t + 0.5) break;
    const env = ease((t - ln.start) / 0.3) * (1 - ease((t - ln.end - 0.15) / 0.4));
    if (env <= 0) continue;
    if (ln.who !== who) w = Math.max(w, env);
    else w = Math.max(w, env * 0.35 * clamp(0.5 + 0.8 * Math.sin(t * 0.9 + ln.start)));
  }
  return w;
}

function mouthAt(who, t) {
  const arr = TL.mouth[who];
  const i = Math.round(t * TL.fps);
  return arr && i >= 0 && i < arr.length ? arr[i] : 0;
}

function placeCharacter(who, t) {
  const c = CHARS[who];
  const ev = eventAt(who, t);
  const i = segIndex(who, t);
  const sg = PLAN[who].segs[i];
  const mouth = mouthAt(who, t);
  const p = poseAt(who, i, t, mouth);
  const [x, z] = posAt(who, t);
  const rotY = headingAt(who, t);
  // head + eyes toward the other character
  const o = posAt(OTHER[who], t);
  const rel = wrapA(Math.atan2(o[0] - x, o[1] - z) - rotY);
  const w = lookWeight(who, t) * (1 - clamp(Math.abs(p.tilt) / 0.5)) * (sg.act === 'walk' ? 0 : 1);
  p.headY += w * clamp(rel, -0.75, 0.75);
  applyPose(c, p, x, z, rotY);
  setFace(c, ev.emo, mouth, t, w * clamp(rel / 0.6, -1, 1));
  const act = sg.act;
  const prop = act === 'curl' ? 'dumbbell' : act === 'sit_eat' ? 'pizza' : act === 'phone' ? 'phone' : ev.prop;
  holdProp(c, prop);
  return { c, act };
}

function headWorld(c) {
  const v = new THREE.Vector3();
  c.head.getWorldPosition(v);
  return v;
}

// ------------------------------------------------------------------ emotes (pop-up symbols above the heads)
function emoteTexture(kind) {
  const S = 256, cv = document.createElement('canvas'); cv.width = cv.height = S;
  const g = cv.getContext('2d');
  g.lineJoin = 'round'; g.lineCap = 'round';
  const text = (txt, fill, size = 190, dx = 0, dy = 0) => {
    g.font = `900 ${size}px "Inter Display", "DejaVu Sans", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.lineWidth = 22; g.strokeStyle = '#1c1410'; g.strokeText(txt, S / 2 + dx, S / 2 + dy);
    g.fillStyle = fill; g.fillText(txt, S / 2 + dx, S / 2 + dy);
  };
  switch (kind) {
    case 'anger': {   // the classic cartoon "vein" mark
      g.translate(S / 2, S / 2);
      for (let q = 0; q < 4; q++) {
        g.save(); g.rotate(q * Math.PI / 2 + Math.PI / 4);
        g.strokeStyle = '#1c1410'; g.lineWidth = 46; g.beginPath(); g.arc(0, -92, 52, 0.25 * Math.PI, 0.75 * Math.PI); g.stroke();
        g.strokeStyle = '#ff3b30'; g.lineWidth = 26; g.beginPath(); g.arc(0, -92, 52, 0.25 * Math.PI, 0.75 * Math.PI); g.stroke();
        g.restore();
      }
      break;
    }
    case 'shock': text('!', '#ffd400', 230); break;
    case 'question': text('?', '#ffffff', 220); break;
    case 'money': text('$', '#3ddc5a', 210); break;
    case 'zzz': text('z', '#bfe3ff', 110, -50, 50); text('Z', '#bfe3ff', 150, 40, -30); break;
    case 'sweat': {
      g.beginPath(); g.moveTo(128, 30); g.bezierCurveTo(200, 130, 210, 220, 128, 226); g.bezierCurveTo(46, 220, 56, 130, 128, 30);
      g.lineWidth = 16; g.strokeStyle = '#1c1410'; g.stroke(); g.fillStyle = '#6ec8ff'; g.fill();
      g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(105, 170, 14, 26, -0.4, 0, 7); g.fill();
      break;
    }
    case 'heart': {
      g.beginPath(); g.moveTo(128, 220);
      g.bezierCurveTo(10, 140, 40, 30, 128, 85); g.bezierCurveTo(216, 30, 246, 140, 128, 220);
      g.lineWidth = 16; g.strokeStyle = '#1c1410'; g.stroke(); g.fillStyle = '#ff4d6d'; g.fill();
      break;
    }
    default: { // sparkle
      for (const [x, y, r] of [[128, 118, 92], [52, 200, 40], [206, 48, 36]]) {
        g.beginPath();
        for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4, rr = k % 2 ? r * 0.28 : r; g.lineTo(x + Math.sin(a) * rr, y - Math.cos(a) * rr); }
        g.closePath(); g.lineWidth = 12; g.strokeStyle = '#1c1410'; g.stroke(); g.fillStyle = '#ffe14d'; g.fill();
      }
    }
  }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}
const EMOTES = {};
function emoteSprite(who, kind) {
  const key = `${who}:${kind}`;
  if (!EMOTES[key]) {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: emoteTexture(kind), depthTest: false, transparent: true }));
    sp.renderOrder = 10; scene.add(sp); EMOTES[key] = sp;
  }
  return EMOTES[key];
}
const backOut = (x) => { const c1 = 2.2; return 1 + (c1 + 1) * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
function placeEmotes(t) {
  for (const sp of Object.values(EMOTES)) sp.visible = false;
  for (const fx of TL.fx || []) {
    const a = t - fx.t, life = fx.dur || 1.5;
    if (a < 0 || a > life) continue;
    const c = CHARS[fx.who];
    const sp = emoteSprite(fx.who, fx.kind);
    const h = headWorld(c);
    const sc = a < 0.28 ? backOut(a / 0.28) : a > life - 0.25 ? (life - a) / 0.25 : 1;
    const size = (fx.kind === 'zzz' ? 0.5 : 0.42) * Math.max(sc, 0.001);
    sp.visible = true;
    sp.scale.set(size, size, 1);
    const side = fx.who === 'bix' ? -1 : 1;
    sp.position.set(h.x + side * 0.3, h.y + c.s.head * 0.5 + 0.28 + 0.03 * Math.sin(a * 6), h.z + 0.1);
    sp.material.rotation = 0.12 * side * Math.sin(a * 5);
    // keep it on screen: pull it back inside the frame edges
    // keep it below the caption band (NDC y ~0.05..0.35): slide it down beside the head instead
    const hv = h.clone().project(camera);
    if (Math.abs(hv.x) > 1 || Math.abs(hv.y) > 1 || hv.z > 1) { sp.visible = false; continue; }   // off screen
    const v = sp.position.clone().project(camera);
    if (Math.abs(v.x) > 0.78 || v.y > -0.12) {
      if (v.y > -0.12) { v.x += side * Math.min(v.y + 0.12, 0.3); v.y = -0.12; }
      v.x = clamp(v.x, -0.78, 0.78);
      sp.position.copy(v.unproject(camera));
    }
  }
}

// ------------------------------------------------------------------ camera
// Distances come from the width we want to see, because in a 9:16 frame the horizontal field of view limits.
function frameShot(target, width, yaw, pitchY, headFrac, fov) {
  const tanH = Math.tan(THREE.MathUtils.degToRad(fov / 2)) * (W / H);
  const dist = (width / 2) / tanH;
  const visH = 2 * dist * Math.tan(THREE.MathUtils.degToRad(fov / 2));
  const dir = new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw));
  const look = target.clone().add(new THREE.Vector3(0, headFrac * visH, 0));
  const pos = look.clone().addScaledVector(dir, dist).add(new THREE.Vector3(0, pitchY, 0));
  return { pos, look, fov };
}

function bodyCenter(c) {
  const v = new THREE.Vector3();
  c.torso.getWorldPosition(v);
  return v;
}

function punchAt(t) {   // quick zoom-in on emphasised words: fast in, slow out
  let z = 0;
  for (const pt of TL.punches || []) {
    const a = t - pt;
    if (a < 0 || a > 0.9) continue;
    z = Math.max(z, a < 0.07 ? a / 0.07 : Math.exp(-(a - 0.07) * 4.5));
  }
  return z;
}

function cameraAt(t) {
  const li = (() => { let k = -1; for (let i = 0; i < TL.lines.length; i++) if (TL.lines[i].start - 0.05 <= t) k = i; return k; })();
  const ln = TL.lines[Math.max(li, 0)];
  const start = li < 0 ? 0 : ln.start;
  const end = li < 0 ? TL.lines[0].start : ln.end;
  const speaker = CHARS[ln.who], listener = CHARS[OTHER[ln.who]];
  const autoShots = ['two', 'close', 'medium', 'close', 'two', 'low', 'close'];
  // each language gets its own cut (different angles, so the two versions are not identical videos)
  const variant = TL.variant || 0;
  let shot = li < 0 ? 'wide' : (ln.shot || autoShots[(li + 3 * variant) % autoShots.length]);
  let subject = speaker;
  let s0 = start, s1 = end;
  if (li >= 0 && ln.emo === 'shocked' && !ln.shot) shot = 'close';
  // long lines get sub-cuts every ~2.2 s: speaker -> listener's reaction -> speaker from another angle
  if (li >= 0 && !ln.shot && end - start > 3.0) {
    const n = Math.max(2, Math.round((end - start) / 2.2)), part = Math.min(n - 1, Math.floor((t - start) / ((end - start) / n)));
    s0 = start + part * (end - start) / n; s1 = s0 + (end - start) / n;
    if (part % 2 === 1) { shot = 'close'; subject = listener; }
    else if (part > 0) shot = shot === 'close' ? 'medium' : 'close';
  }
  const p = ease((t - s0) / Math.max(s1 - s0, 0.5));
  const yawBase = [0, 0.28, -0.22, 0.15, -0.3][(Math.max(li, 0) + 2 * variant + (subject === listener ? 1 : 0)) % 5];
  const yaw = (variant ? -1 : 1) * yawBase + 0.05 * Math.sin(t * 0.35);
  const h = headWorld(subject);
  const tilt = subject.hips.rotation.x;
  // someone walking: never a tight close-up (arms swing into the lens); pull back so the move reads
  const ws = PLAN[subject.name].segs[segIndex(subject.name, t)];
  if (ws.act === 'walk' && t < ws.mv.t1 && (shot === 'close' || shot === 'low')) shot = 'medium';
  if (tilt > 0.6 && shot !== 'wide') shot = 'side';          // push-up / plank: profile at floor level
  if (tilt < -0.6 && shot !== 'two' && shot !== 'wide') shot = 'top';   // lying on the back
  let f;
  switch (shot) {
    case 'close':
      f = frameShot(h.clone(), 1.5 - 0.15 * p, yaw, 0.05, 0.13, 30); break;
    case 'medium':
      f = frameShot(bodyCenter(subject), (ws.act === 'walk' ? 2.8 : 2.1) - 0.25 * p, yaw, 0.15, 0.12, 34); break;
    case 'low':
      f = frameShot(bodyCenter(subject), 2.0 - 0.2 * p, yaw, -0.75, 0.08, 40); break;
    case 'top': {
      const look = bodyCenter(subject);
      const away = Math.sign(subject.root.position.x - (subject === speaker ? listener : speaker).root.position.x) || 1;
      // from above, leaning away from the other character so they never stand between us and the face
      const pos = look.clone().add(new THREE.Vector3(1.0 * away, 3.1 - 0.4 * p, 1.3));
      f = { pos, look: look.add(new THREE.Vector3(0, 0, -0.2)), fov: 40 }; break;
    }
    case 'side': {   // lying / push-up: frame the whole body, from the hips to the head
      const mid = bodyCenter(subject).add(h).multiplyScalar(0.5);
      f = frameShot(mid.add(new THREE.Vector3(0, 0.1, 0)), 3.3 - 0.3 * p, yaw * 0.4, 0.25, 0.06, 34); break;
    }
    case 'wide':
      f = frameShot(new THREE.Vector3(-0.3, 0.9, -0.6), 6.5 - 0.5 * p, yaw, 0.6, 0.1, 40); break;
    default: { // two-shot: both bodies in frame
      const a = CHARS.bix.root.position, b = CHARS.brutus.root.position;
      const mid = a.clone().add(b).multiplyScalar(0.5); mid.y = 1.0;
      const spread = Math.abs(a.x - b.x);
      if (spread > 3.2) { f = frameShot(bodyCenter(subject), 2.3 - 0.25 * p, yaw, 0.2, 0.12, 34); break; }
      const width = spread + 2.0 - 0.2 * p;
      f = frameShot(mid, width, yaw * 0.6, 0.35, 0.16, 36);
    }
  }
  if (li >= 0 && (ln.emo === 'shocked' || ln.emo === 'angry') && t - start < 0.3) {
    f.pos.x += 0.03 * Math.sin(t * 90); f.pos.y += 0.03 * Math.cos(t * 75);
  }
  f.pos.y = Math.max(f.pos.y, 0.15);                  // never below the floor
  f.pos.x = clamp(f.pos.x, -4.85, 4.85);              // never behind the side walls
  f.pos.z = Math.max(f.pos.z, -2.8);
  camera.fov = f.fov * (1 - 0.13 * punchAt(t)); camera.updateProjectionMatrix();
  camera.position.copy(f.pos);
  camera.lookAt(f.look);
}

window.loadTimeline = (tl) => { TL = tl; buildPlan(); return true; };
window.renderFrame = (t) => {
  placeCharacter('bix', t);
  placeCharacter('brutus', t);
  scene.updateMatrixWorld(true);
  cameraAt(t);
  camera.updateMatrixWorld(true);
  placeEmotes(t);
  renderer.render(scene, camera);
  return canvas.toDataURL('image/jpeg', 0.92);
};
window.debugPlan = () => PLAN;
window.ready = true;
