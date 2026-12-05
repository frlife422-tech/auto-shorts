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
function box(w, h, d, color, parent, x = 0, y = 0, z = 0, opts) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), Array.isArray(color) ? color : mat(color, opts));
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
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

function drawFace(g, s, emo, mouth, blink) {
  const S = 256;
  g.fillStyle = s.skin; g.fillRect(0, 0, S, S);
  if (s.sleepy) { g.fillStyle = 'rgba(240,120,120,0.35)'; g.beginPath(); g.arc(52, 160, 22, 0, 7); g.arc(204, 160, 22, 0, 7); g.fill(); }
  const eyeY = 112, er = s.sleepy ? 27 : 22;
  for (const ex of [82, 174]) {
    const wide = emo === 'shocked' ? 1.25 : 1;
    g.fillStyle = '#fff'; g.beginPath(); g.ellipse(ex, eyeY, er * wide, er * 1.1 * wide, 0, 0, 7); g.fill();
    g.fillStyle = '#2a1a12'; g.beginPath(); g.arc(ex + 2, eyeY + 3, emo === 'shocked' ? 8 : 12, 0, 7); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(ex + 6, eyeY - 2, 4, 0, 7); g.fill();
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
// A pose is a plain object of joint angles; poses are blended between lines.
const ZERO = { y: 0, tilt: 0, roll: 0, torsoX: 0, torsoZ: 0, headX: 0, headY: 0, headZ: 0,
  shX: [0, 0], shZ: [0.08, -0.08], elX: [0, 0], elZ: [0, 0], legX: [0, 0] };
const clonePose = (p) => JSON.parse(JSON.stringify(p));

function pose(act, t, mouth, who, abs = t) {
  const p = clonePose(ZERO);
  const br = Math.sin(t * 2.1 + (who === 'bix' ? 0 : 1.3));
  p.torsoX = 0.015 * br; p.headX = 0.02 * br;
  p.shZ = [0.08 + 0.02 * br, -0.08 - 0.02 * br];
  const talkBob = mouth * 0.08;
  switch (act) {
    case 'talk':
      p.headX += -talkBob + 0.03 * Math.sin(t * 5);
      p.headZ = 0.06 * Math.sin(t * 1.7);
      p.shX = [-0.5 - 0.25 * Math.sin(t * 3.1), -0.15];
      p.elX = [-0.9 - 0.3 * Math.sin(t * 3.1 + 1), -0.2];
      break;
    case 'point':
      p.shX = [-0.1, -1.45]; p.shZ = [0.1, -0.15]; p.elX = [0, -0.05];
      p.headX = -talkBob; p.torsoZ = 0.04;
      break;
    case 'flex': {
      const k = 0.5 + 0.5 * Math.sin(t * 4);
      p.shZ = [1.4, -1.4]; p.elZ = [1.6 + 0.35 * k, -1.6 - 0.35 * k]; p.shX = [0, 0];
      p.torsoX = -0.05 * k; p.headX = -talkBob;
      break;
    }
    case 'curl': {
      const k = 0.5 - 0.5 * Math.cos(t * 4.5);
      p.shX = [-0.15, -0.25]; p.elX = [-0.2, -0.2 - 2.0 * k];
      p.headX = -talkBob;
      break;
    }
    case 'shrug':
      p.shZ = [0.45, -0.45]; p.elX = [-1.2, -1.2]; p.shX = [-0.3, -0.3];
      p.headZ = 0.18; p.headX = -talkBob;
      break;
    case 'angry': {
      const j = Math.sin(t * 28) * 0.08;
      p.shX = [-0.7 + j, -0.7 - j]; p.elX = [-1.4, -1.4]; p.torsoX = 0.12; p.headX = 0.1 - talkBob;
      break;
    }
    case 'shocked':
      p.shZ = [2.3, -2.3]; p.elX = [-0.6, -0.6]; p.headX = -0.15; p.torsoX = -0.08;
      p.y = Math.max(0, Math.sin(Math.min(t, 0.35) * 9)) * 0.12;
      break;
    case 'jump':
      p.y = Math.abs(Math.sin(t * 6)) * 0.35; p.shZ = [2.6, -2.6]; p.legX = [-0.3, -0.3];
      break;
    case 'facepalm':
      p.shX = [0, -2.0]; p.shZ = [0.08, 0.35]; p.elX = [0, -2.1]; p.headX = 0.3; p.torsoX = 0.08;
      break;
    case 'sit':
      p.y = -0.02; p.legX = [-1.5, -1.5]; p.torsoX = -0.12; p.headX = -talkBob;
      p.shX = [-0.3, -0.3]; p.elX = [-0.6, -0.6];
      break;
    case 'sit_eat': {
      const k = 0.5 - 0.5 * Math.cos(t * 3);
      p.y = -0.02; p.legX = [-1.5, -1.5]; p.torsoX = -0.1;
      p.shX = [-0.3, -0.6 - 0.9 * k]; p.elX = [-0.6, -1.4 - 0.6 * k]; p.headX = 0.05 - talkBob;
      break;
    }
    case 'phone':
      p.shX = [-0.1, -0.9]; p.elX = [0, -1.3]; p.headX = 0.18;
      break;
    case 'plank':     // push-up position, face down
      p.tilt = 1.25; p.y = 0.05; p.shX = [-1.3, -1.3]; p.elX = [0, 0];
      p.headX = -0.6;
      break;
    case 'pushup': {  // push-ups in rhythm: down and up about twice a second
      // synced to the spoken "huss" beats when there are any nearby: down before the beat, push up on it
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
      p.tilt = 1.25 + 0.1 * (1 - k); p.y = 0.05 + 0.22 * k; p.shX = [-1.3 + 0.5 * (1 - k), -1.3 + 0.5 * (1 - k)];
      p.elX = [-0.9 * (1 - k), -0.9 * (1 - k)]; p.headX = -0.6;
      break;
    }
    case 'flop':      // lying on the back, arms out
      p.tilt = -Math.PI / 2; p.y = 0.12; p.shZ = [1.4, -1.4]; p.headY = 0.4 * Math.sin(t * 0.8);
      break;
    case 'walk': {
      const w = Math.sin(t * 9);
      p.legX = [0.55 * w, -0.55 * w]; p.shX = [-0.45 * w, 0.45 * w]; p.y = Math.abs(w) * 0.04;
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
  const s = c.s;
  c.root.position.set(x, 0, z);
  c.root.rotation.set(0, rotY, 0);
  // tilt rotates the whole body around the feet (plank / flop)
  c.hips.position.y = s.legLen + p.y;
  c.hips.rotation.set(p.tilt, 0, p.roll);
  if (p.tilt > 0.5) c.hips.position.y = 0.22 + p.y;                 // plank: body near the floor
  if (p.tilt < -0.5) c.hips.position.y = s.torsoD / 2 + p.y;        // flop: lying on the back
  if (p.legX[0] < -1.2) c.hips.position.y = 0.62 + p.y;             // sit height (couch seat)
  c.torso.rotation.set(p.torsoX, 0, p.torsoZ);
  c.neck.rotation.set(p.headX, p.headY, p.headZ);
  // positive shZ pairs [a, -a] lift both arms outward
  c.arms.forEach((a, i) => { a.sh.rotation.set(p.shX[i], 0, -p.shZ[i]); a.elbow.rotation.set(p.elX[i], 0, -p.elZ[i]); });
  c.legs.forEach((l, i) => l.rotation.set(p.legX[i], 0, 0));
}

function setFace(c, emo, mouth, t) {
  const ph = (t + c.blinkSeed) % 3.4;
  const blink = ph < 0.12;
  const m = Math.round(mouth * 6) / 6;
  const key = `${emo}|${m}|${blink}`;
  if (key === c.lastFace) return;
  c.lastFace = key;
  drawFace(c.faceCtx, c.s, emo, m, blink);
  c.faceTex.needsUpdate = true;
}

// ------------------------------------------------------------------ timeline
const MARKS = {
  left: [-0.75, 0.3], right: [0.85, 0.2], center: [0, 0.4],
  couch: [-3.0, -1.55], gym: [2.4, -0.3], floor: [-1.3, 0.7], door: [4.2, 0.6], tv: [-2.6, 0.3],
};
let TL = null;

function stateAt(who, t) {
  // walk through the lines to find this character's act/mark/emo at time t, plus the previous one for blending
  const st = TL.start[who];
  let cur = { act: st.act || 'idle', mark: st.mark || (who === 'bix' ? 'left' : 'right'), emo: 'neutral', prop: st.prop || null, t0: -10 };
  let prev = cur;
  for (const ln of TL.lines) {
    if (ln.start > t) break;
    const speaking = ln.who === who;
    const next = { ...cur };
    next.act = speaking ? (ln.act || 'talk') : (ln.react_act || (cur.act === 'talk' ? 'idle' : cur.act));
    if (speaking && ln.mark) next.mark = ln.mark;
    if (!speaking && ln.react_mark) next.mark = ln.react_mark;
    next.emo = speaking ? (ln.emo || 'neutral') : (ln.react || 'neutral');
    if (speaking && 'prop' in ln) next.prop = ln.prop;
    if (!speaking && 'react_prop' in ln) next.prop = ln.react_prop;
    next.t0 = ln.start;
    prev = cur; cur = next;
  }
  return { cur, prev };
}

function mouthAt(who, t) {
  const arr = TL.mouth[who];
  const i = Math.round(t * TL.fps);
  return arr && i >= 0 && i < arr.length ? arr[i] : 0;
}

function placeCharacter(who, t) {
  const c = CHARS[who];
  const { cur, prev } = stateAt(who, t);
  const dt = t - cur.t0;
  const mouth = mouthAt(who, t);
  const [px, pz] = MARKS[prev.mark] || MARKS.center;
  const [cx, cz] = MARKS[cur.mark] || MARKS.center;
  const dist = Math.hypot(cx - px, cz - pz);
  const walkDur = dist > 0.3 ? Math.min(1.6, 0.35 + dist * 0.35) : 0;
  let x = cx, z = cz, p;
  const other = CHARS[who === 'bix' ? 'brutus' : 'bix'].root.position;
  let rotY = Math.atan2(other.x - cx, 4.0) * 0.6;   // face the camera, slightly toward the other
  if (walkDur && dt < walkDur) {
    const k = ease(dt / walkDur);
    x = lerp(px, cx, k); z = lerp(pz, cz, k);
    p = pose('walk', t, 0, who);
    rotY = Math.atan2(cx - px, cz - pz);
  } else {
    const k = ease((dt - walkDur) / 0.25);
    const a = pose(walkDur ? 'idle' : prev.act, t, mouth, who);
    const b = pose(cur.act, t - cur.t0, mouth, who, t);
    p = blendPose(a, b, k);
    if (cur.act === 'plank' || cur.act === 'pushup') rotY = Math.PI / 2;
    if (cur.act === 'flop') rotY = 0.0;
  }
  applyPose(c, p, x, z, rotY);
  setFace(c, cur.emo, mouth, t);
  const prop = cur.act === 'curl' ? 'dumbbell' : cur.act === 'sit_eat' ? 'pizza' : cur.act === 'phone' ? 'phone' : cur.prop;
  holdProp(c, prop);
  return { c, cur };
}

function headWorld(c) {
  const v = new THREE.Vector3();
  c.head.getWorldPosition(v);
  return v;
}

// camera shots, chosen per line. Distances are computed from the width we want to see,
// because a 9:16 frame is narrow: horizontal field of view is the limiting one.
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

function cameraAt(t) {
  let li = -1;
  for (let i = 0; i < TL.lines.length; i++) if (TL.lines[i].start - 0.05 <= t) li = i;
  const ln = TL.lines[Math.max(li, 0)];
  const start = li < 0 ? 0 : ln.start;
  const end = li < 0 ? TL.lines[0].start : ln.end;
  const speaker = CHARS[ln.who], listener = CHARS[ln.who === 'bix' ? 'brutus' : 'bix'];
  const autoShots = ['two', 'close', 'medium', 'close', 'two', 'low', 'close'];
  // each language gets its own camera cut (different angles, so the two versions are not identical videos)
  const variant = TL.variant || 0;
  let shot = li < 0 ? 'wide' : (ln.shot || autoShots[(li + 3 * variant) % autoShots.length]);
  let subject = speaker;
  if (li >= 0 && end - start > 2.8 && t > end - 0.8 && !ln.shot) { shot = 'close'; subject = listener; }
  if (li >= 0 && ln.emo === 'shocked' && !ln.shot) shot = 'close';
  const p = ease((t - start) / Math.max(end - start, 0.5));
  const yaw = (variant ? -1 : 1) * [0, 0.28, -0.22, 0.15, -0.3][(Math.max(li, 0) + 2 * variant) % 5] + 0.05 * Math.sin(t * 0.35);
  const h = headWorld(subject);
  const tilt = subject.hips.rotation.x;
  if (tilt > 0.6 && shot !== 'wide') shot = 'side';          // push-up / plank: profile at floor level
  if (tilt < -0.6 && shot !== 'two' && shot !== 'wide') shot = 'top';   // lying on the back
  let f;
  switch (shot) {
    case 'close':
      f = frameShot(h.clone(), 1.5 - 0.15 * p, yaw, 0.05, 0.13, 30); break;
    case 'medium':
      f = frameShot(bodyCenter(subject), 2.1 - 0.25 * p, yaw, 0.15, 0.12, 34); break;
    case 'low':
      f = frameShot(bodyCenter(subject), 2.0 - 0.2 * p, yaw, -0.75, 0.08, 40); break;
    case 'top': {
      const look = bodyCenter(subject);
      const pos = look.clone().add(new THREE.Vector3(0.0, 3.2 - 0.4 * p, 1.6));
      f = { pos, look: look.add(new THREE.Vector3(0, 0, -0.2)), fov: 40 }; break;
    }
    case 'side':
      f = frameShot(bodyCenter(subject).add(new THREE.Vector3(0, 0.15, 0)), 2.7 - 0.3 * p, yaw * 0.4, 0.1, 0.1, 34); break;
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
  f.pos.y = Math.max(f.pos.y, 0.15);   // never below the floor
  camera.fov = f.fov; camera.updateProjectionMatrix();
  camera.position.copy(f.pos);
  camera.lookAt(f.look);
}

window.loadTimeline = (tl) => { TL = tl; return true; };
window.renderFrame = (t) => {
  placeCharacter('bix', t);
  placeCharacter('brutus', t);
  scene.updateMatrixWorld(true);
  cameraAt(t);
  renderer.render(scene, camera);
  return canvas.toDataURL('image/jpeg', 0.92);
};
window.ready = true;
