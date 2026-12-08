// Bix & Brutus blocky 3D world. Everything is a function of time t, so any frame can be rendered alone.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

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
const outlineMat = new THREE.MeshBasicMaterial({ color: 0x1c1410, side: THREE.BackSide, name: 'outline' });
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

// ------------------------------------------------------------------ lights (colours set per location)
const hemi = new THREE.HemisphereLight(0xfff4e0, 0x6b4a33, 1.4);
scene.add(hemi);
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
// rim (back) light: separates the characters from the background, like the cinematic Roblox/Blender shorts
const rim = new THREE.DirectionalLight(0xcfe6ff, 1.6);
rim.position.set(-2.5, 4.5, -7);
scene.add(rim);

// ------------------------------------------------------------------ textures
function canvasTex(w, h, draw, repeat) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat, repeat); }
  return t;
}
const FONT = '"Inter Display", "DejaVu Sans", sans-serif';
function plankTexture() {
  return canvasTex(512, 512, (g) => {
    const cols = ['#c98b55', '#bf8150', '#d39662', '#c4874f'];
    for (let i = 0; i < 8; i++) {
      g.fillStyle = cols[i % 4]; g.fillRect(0, i * 64, 512, 64);
      g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(0, i * 64, 512, 3);
      g.fillRect(((i * 197) % 512), i * 64, 3, 64);
    }
  }, 3);
}
function tileTexture(base, line, n = 4, noise = 0.06) {
  return canvasTex(512, 512, (g, w) => {
    g.fillStyle = base; g.fillRect(0, 0, w, w);
    const s = w / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      g.fillStyle = `rgba(${(i * 7 + j * 13) % 2 ? '255,255,255' : '0,0,0'},${noise * (((i * 31 + j * 17) % 5) / 4)})`;
      g.fillRect(i * s, j * s, s, s);
    }
    g.strokeStyle = line; g.lineWidth = 6;
    for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, w); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(w, i * s); g.stroke(); }
  }, 6);
}
function signTexture(text, bg, fg, w = 1024, h = 256, size = 150, stroke = null) {
  return canvasTex(w, h, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.font = `900 ${size}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle';
    if (stroke) { g.lineWidth = size * 0.12; g.strokeStyle = stroke; g.strokeText(text, w / 2, h / 2 + 6); }
    g.fillStyle = fg; g.fillText(text, w / 2, h / 2 + 6);
  });
}
function texBox(w, h, d, tex, parent, x, y, z, color = 0xffffff) {
  const face = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.7 });
  const side = mat(color);
  return box(w, h, d, [side, side, side, side, face, side], parent, x, y, z);
}
function floorPlane(tex, parent) {
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; parent.add(floor);
}

// ------------------------------------------------------------------ locations
// Each one builds its geometry and returns where people can stand (marks), the furniture footprints the
// path planner walks around ([x0, x1, z0, z1]), raised marks (elev) and the colour of the dust puffs.
const SETS = {};

SETS.apartment = (set) => {   // Bix's apartment + Brutus's home-gym corner
  scene.background = new THREE.Color(0x9fd3ff);
  floorPlane(plankTexture(), set);
  box(14, 10, 0.2, 0x9cc46b, set, 0, 5, -3.1);              // back wall (lime green)
  box(0.2, 10, 12, 0x8db45f, set, -5.1, 5, 2.5);             // left wall
  box(0.2, 10, 12, 0x8db45f, set, 5.1, 5, 2.5);              // right wall
  box(12, 0.25, 0.25, 0xf3e6cf, set, 0, 0.12, -2.95);        // baseboard
  box(2.2, 1.5, 0.08, 0xffffff, set, -0.2, 2.6, -2.98);      // window with sky
  box(2.0, 1.3, 0.05, 0xbfe6ff, set, -0.2, 2.6, -2.93, { emissive: 0x8fd0ff, emissiveIntensity: 0.6 });
  box(0.06, 1.3, 0.07, 0xffffff, set, -0.2, 2.6, -2.9);
  box(2.0, 0.06, 0.07, 0xffffff, set, -0.2, 2.6, -2.9);
  const couch = group(set, -3.0, 0, -1.9);
  box(2.4, 0.45, 1.0, 0x4f78c9, couch, 0, 0.35, 0);
  box(2.4, 0.9, 0.3, 0x4369b8, couch, 0, 0.8, -0.38);
  box(0.3, 0.7, 1.0, 0x4369b8, couch, -1.2, 0.55, 0);
  box(0.3, 0.7, 1.0, 0x4369b8, couch, 1.2, 0.55, 0);
  box(0.5, 0.35, 0.15, 0xf2a6b8, couch, -0.7, 0.75, -0.15);  // pillows
  box(0.5, 0.35, 0.15, 0xffe08a, couch, 0.6, 0.75, -0.15);
  const table = group(set, -3.0, 0, -0.45);                  // coffee table, pizza box, controller
  box(1.3, 0.08, 0.6, 0x9a6b43, table, 0, 0.42, 0);
  for (const sx of [-0.55, 0.55]) for (const sz of [-0.22, 0.22]) box(0.08, 0.42, 0.08, 0x7b5434, table, sx, 0.21, sz);
  box(0.55, 0.08, 0.55, 0xe9d7b5, table, -0.25, 0.5, 0);
  box(0.25, 0.06, 0.12, 0x333333, table, 0.35, 0.49, 0.05);
  box(1.6, 0.9, 0.08, 0x1d1d22, set, -3.0, 2.2, -2.95);      // TV
  box(1.5, 0.8, 0.02, 0x2a3a66, set, -3.0, 2.2, -2.9, { emissive: 0x1d3f8a, emissiveIntensity: 0.7 });
  const gym = group(set, 3.0, 0, -2.2);                      // dumbbell rack
  box(1.8, 0.12, 0.6, 0x6a4a32, gym, 0, 0.5, 0);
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
  box(1.4, 0.04, 1.0, 0x2e8b7a, set, 2.6, 0.02, -0.6);       // gym mat
  box(0.6, 0.8, 0.03, 0xffffff, set, 1.3, 2.6, -2.98);       // posters, plant, lamp, rug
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
  return {
    marks: { left: [-0.75, 0.3], right: [0.85, 0.2], center: [0, 0.95], couch: [-3.0, -1.55], gym: [2.4, 0.05],
      floor: [-1.3, 0.7], door: [4.2, 0.6], tv: [-2.6, 0.3], bench: [2.4, 0.05] },
    obst: [[-4.35, -1.65, -2.4, -1.4], [-3.65, -2.35, -0.75, -0.15], [2.05, 3.95, -2.5, -1.9], [1.7, 3.1, -1.1, -0.7],
      [-4.8, -4.2, -2.8, -2.2], [-4.65, -4.15, -1.05, -0.55]],
    dust: 0xd9b38a,
  };
};

SETS.gym = (set) => {   // a real gym: "IRON TEMPLE" — rubber floor, mirror wall, power rack, treadmills
  scene.background = new THREE.Color(0x1d1f26);
  hemi.color.set(0xe8eeff); hemi.groundColor.set(0x2a2a30); hemi.intensity = 1.25;
  sun.color.set(0xfff6e8); sun.intensity = 2.0;
  fill.color.set(0xff6a3d); fill.intensity = 5; fill.position.set(3.5, 2.6, 1.2);
  rim.color.set(0x9cc2ff); rim.intensity = 1.8;
  floorPlane(tileTexture('#3b3c40', '#232326', 6, 0.08), set);
  box(14, 10, 0.2, 0x5a606b, set, 0, 5, -3.1);                // concrete walls
  box(0.2, 10, 12, 0x4f545e, set, -5.1, 5, 2.5);
  box(0.2, 10, 12, 0x4f545e, set, 5.1, 5, 2.5);
  box(14, 0.35, 0.05, 0xd8322f, set, 0, 1.05, -2.98);         // red stripe
  box(0.05, 0.35, 12, 0xd8322f, set, -4.98, 1.05, 2.5);
  box(0.05, 0.35, 12, 0xd8322f, set, 4.98, 1.05, 2.5);
  texBox(2.4, 0.62, 0.06, signTexture('IRON TEMPLE', '#111214', '#ffd400', 1024, 256, 165), set, -2.65, 2.95, -2.96, 0x111214);
  texBox(1.6, 0.42, 0.05, signTexture('NO PAIN NO GAIN', '#d8322f', '#ffffff', 1024, 256, 120), set, 3.35, 2.95, -2.96, 0xd8322f);
  box(3.6, 2.3, 0.05, 0xcfe3f5, set, 0.4, 2.0, -2.97, { metalness: 0.5, roughness: 0.08 }); // mirror wall
  box(3.75, 2.45, 0.04, 0x9aa3b0, set, 0.4, 2.0, -3.0);
  for (const x of [-3.6, -1.2, 1.2, 3.6]) box(1.4, 0.08, 0.3, 0xfff6dd, set, x, 4.2, 0.2, { emissive: 0xfff1cc, emissiveIntensity: 1.2 }); // lamps
  // treadmills (left), facing the camera
  for (const tx of [-3.9, -2.6]) {
    const t = group(set, tx, 0, -2.0);
    box(0.85, 0.14, 1.7, 0x2a2a2e, t, 0, 0.07, 0);
    box(0.62, 0.02, 1.5, 0x111111, t, 0, 0.15, 0);
    for (const sx of [-0.38, 0.38]) box(0.07, 1.0, 0.07, 0x9a9aa2, t, sx, 0.6, 0.78);
    box(0.85, 0.08, 0.12, 0x9a9aa2, t, 0, 1.1, 0.78);
    box(0.4, 0.22, 0.08, 0x1d1d22, t, 0, 1.2, 0.8);
    box(0.34, 0.15, 0.02, 0x46e07a, t, 0, 1.2, 0.85, { emissive: 0x2fd067, emissiveIntensity: 0.9 });
  }
  // power rack with a loaded barbell (right)
  const rack = group(set, 3.0, 0, -2.25);
  for (const sx of [-0.75, 0.75]) for (const sz of [-0.4, 0.4]) box(0.09, 2.3, 0.09, 0x222226, rack, sx, 1.15, sz);
  for (const sz of [-0.4, 0.4]) box(1.6, 0.08, 0.08, 0x222226, rack, 0, 2.3, sz);
  box(2.0, 0.05, 0.05, 0xb8b8c0, rack, 0, 1.4, 0.25);
  for (const sx of [-0.92, 0.92]) { box(0.08, 0.45, 0.45, 0xd8322f, rack, sx, 1.4, 0.25); box(0.06, 0.32, 0.32, 0x222226, rack, sx * 0.97, 1.4, 0.25); }
  // dumbbell rack along the right wall
  const dr = group(set, 4.55, 0, 0.2);
  box(0.6, 0.1, 1.8, 0x2a2a2e, dr, 0, 0.55, 0); box(0.6, 0.1, 1.8, 0x2a2a2e, dr, 0, 0.2, 0);
  for (let i = 0; i < 5; i++) {
    const z = -0.7 + i * 0.35, col = [0xe94e4e, 0x3a7be0, 0xf2c230, 0x4cbf6a, 0xff8a3d][i];
    box(0.36, 0.06, 0.06, 0x555555, dr, 0, 0.67, z); box(0.08, 0.17, 0.17, col, dr, -0.17, 0.67, z); box(0.08, 0.17, 0.17, col, dr, 0.17, 0.67, z);
  }
  // flat bench + kettlebells
  const bench = group(set, 1.5, 0, -0.95);
  box(1.4, 0.15, 0.4, 0x1d1d22, bench, 0, 0.5, 0);
  box(0.1, 0.45, 0.3, 0x777777, bench, -0.5, 0.22, 0); box(0.1, 0.45, 0.3, 0x777777, bench, 0.5, 0.22, 0);
  for (const [kx, kc] of [[-0.6, 0xf2c230], [-0.95, 0x3a7be0]]) { box(0.24, 0.22, 0.24, kc, set, kx, 0.11, -2.6); box(0.16, 0.06, 0.06, kc, set, kx, 0.27, -2.6); }
  box(2.0, 0.03, 1.4, 0x3a8f74, set, -0.9, 0.015, 0.4);       // stretching mat
  return {
    marks: { left: [-0.75, 0.3], right: [0.85, 0.2], center: [0, 0.95], floor: [-1.0, 0.45], door: [4.0, 1.8],
      treadmill: [-2.6, -2.1], treadmill2: [-3.9, -2.1], rack: [3.0, -1.35], bench: [1.5, -0.62], mirror: [0.4, -2.2],
      dumbbells: [3.75, 0.2], couch: [1.5, -0.62], gym: [3.0, -1.35], tv: [0.4, -2.2] },
    elev: { treadmill: 0.15, treadmill2: 0.15 },
    obst: [[-4.35, -3.45, -2.85, -1.15], [-3.05, -2.15, -2.85, -1.15], [2.15, 3.85, -2.7, -1.8], [4.2, 4.9, -0.75, 1.15],
      [0.8, 2.2, -1.15, -0.75], [-1.1, -0.45, -2.75, -2.45]],
    dust: 0x9aa0aa,
  };
};

SETS.street = (set) => {   // the street outside: pizza place, bank with an ATM, bench, lamp post
  scene.background = new THREE.Color(0x8ccfff);
  hemi.color.set(0xeaf6ff); hemi.groundColor.set(0x6b6b60); hemi.intensity = 1.5;
  sun.color.set(0xfff0d0); sun.intensity = 2.8; sun.position.set(5, 8, 4);
  fill.color.set(0xffd7a0); fill.intensity = 3;
  rim.color.set(0xfff2cc); rim.intensity = 1.4;
  floorPlane(tileTexture('#b9b6ad', '#8f8c84', 5, 0.07), set);
  box(30, 0.05, 6, 0x3b3d42, set, 0, 0.01, 6.0);              // road in front (behind the camera)
  const curb = box(30, 0.18, 0.3, 0xd8d4c8, set, 0, 0.09, 2.95);   // curb (hidden when a low camera stands behind it)
  const shop = (x, w, wall, awning, sign, signBg, signFg) => {
    box(w, 7, 0.4, wall, set, x, 3.5, -3.2);
    texBox(Math.min(w * 0.62, 2.1), 0.6, 0.08, signTexture(sign, signBg, signFg, 1024, 256, 150), set, x, 3.05, -2.96, 0x222222);
    for (let i = 0; i < 6; i++) box(w / 6 - 0.02, 0.12, 0.9, i % 2 ? 0xffffff : awning, set, x - w / 2 + (i + 0.5) * w / 6, 2.55, -2.6);
    box(w * 0.55, 1.6, 0.06, 0xbfe6ff, set, x - w * 0.12, 1.25, -2.98, { emissive: 0x9fd8ff, emissiveIntensity: 0.35 });
    box(0.9, 2.0, 0.06, 0x5b3a22, set, x + w * 0.3, 1.0, -2.98);   // door
    for (let r = 0; r < 2; r++) for (let k = 0; k < 3; k++) box(0.7, 0.9, 0.05, 0xffe9a8, set, x - w / 3 + k * w / 3, 4.6 + r * 1.3, -2.98, { emissive: 0xffd77a, emissiveIntensity: 0.5 });
  };
  shop(-3.0, 3.6, 0xe7c29a, 0xd8322f, 'PIZZA', '#d8322f', '#ffffff');
  shop(0.6, 3.6, 0xa9c4e0, 0x2b5fb3, 'BANK', '#1f3f7a', '#ffd400');
  shop(4.2, 3.0, 0x7c6f8f, 0x2a2a2e, 'GYM', '#111214', '#ffd400');
  // neighbours: they end where the shop fronts begin and sit a hair further back (no overlapping, flickering faces)
  box(30, 7, 0.4, 0xc9b8a0, set, -19.8, 3.5, -3.25); box(30, 7, 0.4, 0xb8c9a0, set, 20.7, 3.5, -3.25);
  // ATM in the bank wall
  const atm = group(set, 1.9, 0, -2.85);
  box(0.8, 1.7, 0.45, 0x2e3440, atm, 0, 0.85, 0);
  box(0.55, 0.38, 0.03, 0x46e07a, atm, 0, 1.35, 0.23, { emissive: 0x2fd067, emissiveIntensity: 0.8 });
  box(0.4, 0.06, 0.05, 0x111111, atm, 0, 1.0, 0.24);
  texBox(0.7, 0.16, 0.04, signTexture('ATM', '#1f3f7a', '#ffffff', 512, 128, 90), atm, 0, 1.62, 0.24, 0x1f3f7a);
  // bench, lamp post, trash can, hydrant, tree
  const bench = group(set, -3.4, 0, -1.9);
  box(1.8, 0.1, 0.5, 0x8a5a33, bench, 0, 0.5, 0); box(1.8, 0.5, 0.08, 0x8a5a33, bench, 0, 0.85, -0.24);
  for (const sx of [-0.75, 0.75]) box(0.08, 0.5, 0.45, 0x2a2a2e, bench, sx, 0.25, 0);
  box(0.12, 3.4, 0.12, 0x2a2a2e, set, -0.9, 1.7, -1.7); box(0.5, 0.25, 0.3, 0xfff3c4, set, -0.9, 3.45, -1.7, { emissive: 0xffe7a0, emissiveIntensity: 0.8 });
  box(0.45, 0.8, 0.45, 0x3d7a4a, set, 3.4, 0.4, -2.3); box(0.5, 0.06, 0.5, 0x2c5a37, set, 3.4, 0.83, -2.3);
  box(0.25, 0.5, 0.25, 0xd8322f, set, -4.2, 0.25, 1.2); box(0.38, 0.1, 0.1, 0xd8322f, set, -4.2, 0.35, 1.2);
  box(0.7, 0.55, 0.7, 0x9a8f80, set, -4.6, 0.27, -2.4); box(0.18, 1.6, 0.18, 0x6b4a33, set, -4.6, 1.4, -2.4);
  box(1.1, 1.0, 1.1, 0x4c9a52, set, -4.6, 2.6, -2.4); box(0.8, 0.6, 0.8, 0x5fb565, set, -4.6, 3.3, -2.4);
  return {
    marks: { left: [-0.75, 0.3], right: [0.85, 0.2], center: [0, 0.95], floor: [-1.4, 0.8], door: [4.9, 0.9],
      atm: [1.9, -2.05], bench: [-3.4, -1.55], shop: [-1.9, -2.45], bank: [0.7, -2.3], lamp: [-0.9, -1.0],
      couch: [-3.4, -1.55], gym: [2.9, -1.4], tv: [1.9, -2.05] },
    obst: [[1.45, 2.35, -3.1, -2.6], [-4.4, -2.4, -2.25, -1.6], [-1.05, -0.75, -1.85, -1.55], [3.1, 3.7, -2.6, -2.0],
      [-4.95, -4.25, -2.75, -2.05], [-4.35, -4.05, 1.05, 1.35]],
    hideBehind: [{ mesh: curb, z: 2.95 }],
    dust: 0xc9c3b4,
  };
};

const set = group(scene);
OUTLINE = 0.018;
let SET = null;
function buildSet(name) {
  SET = (SETS[name] || SETS.apartment)(set);
  SET.name = SETS[name] ? name : 'apartment';
  SET.elev = SET.elev || {};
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
function barbell() {
  const g = new THREE.Group();
  box(2.6, 0.055, 0.055, 0xb8b8c0, g, 0, 0, 0);                     // bar: wider than Brutus' grip
  for (const sx of [-1, 1]) {
    box(0.09, 0.46, 0.46, 0xd8322f, g, sx * 1.02, 0, 0);               // big plates, outside the hands
    box(0.07, 0.34, 0.34, 0x222226, g, sx * 1.1, 0, 0);
    box(0.05, 0.1, 0.1, 0x8a8a92, g, sx * 1.16, 0, 0);                 // collars
  }
  return g;
}
const PROPS = { dumbbell, pizza: pizzaSlice, phone, barbell };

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
  const faceMat = new THREE.MeshStandardMaterial({ map: c.faceTex, roughness: 0.7, name: 'face_' + name });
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
    if (kind === 'barbell') p.position.set(-(c.s.torsoW / 2 + c.s.armW / 2), -0.1, 0);   // centred between the hands
    arm.hand.add(p); arm.props[kind] = p;
  }
}

// ------------------------------------------------------------------ poses
// A pose is a plain object of joint angles plus hips height (hy) and squash (sq); every value blends smoothly.
const ZERO = { y: 0, hy: 0, tilt: 0, roll: 0, sq: 0, torsoX: 0, torsoY: 0, torsoZ: 0, headX: 0, headY: 0, headZ: 0,
  shX: [0, 0], shZ: [0.08, -0.08], elX: [0, 0], elZ: [0, 0], legX: [0, 0] };
const clonePose = (p) => JSON.parse(JSON.stringify(p));
const LOW = new Set(['sit', 'sit_eat', 'plank', 'pushup', 'flop', 'squat']);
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
    case 'run': {     // running in place (treadmill): fast stride, pumping arms, leaning in
      const w = Math.sin(abs * 15);
      p.legX = [0.75 * w, -0.75 * w]; p.shX = [-0.7 * w - 0.2, 0.7 * w - 0.2]; p.elX = [-1.4, -1.4];
      p.y = Math.abs(Math.cos(abs * 15)) * 0.07; p.torsoX = 0.14; p.headX = -0.1 - talkBob; p.roll = 0.03 * w;
      break;
    }
    case 'lift': {    // barbell overhead press: dip, drive up, lock out
      const k = ease(0.5 - 0.5 * Math.cos(t * 3.2));
      p.shX = [-1.55 - 1.45 * k, -1.55 - 1.45 * k]; p.elX = [-1.7 * (1 - k), -1.7 * (1 - k)];
      p.shZ = [0.25 * (1 - k), -0.25 * (1 - k)]; p.headX = 0.08 * k - talkBob; p.torsoX = -0.06 * k;
      p.sq = -0.04 * (1 - k); p.roll = 0;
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
      p.tilt = -Math.PI / 2; p.y = 0.12 + b; p.shZ = [1.15, -1.15]; p.headY = 0.4 * Math.sin(t * 0.8);
      p.sq = t > 0.45 ? -0.08 * Math.exp(-(t - 0.45) * 9) : 0;
      break;
    }
    case 'walk': {
      const w = walk ? Math.sin(walk.phase) : 0, a = walk ? walk.amp : 0;
      p.legX = [0.6 * w * a, -0.6 * w * a]; p.shX = [-0.5 * w * a, 0.5 * w * a];
      p.elX = [-0.35 * a - 0.25 * Math.max(0, w) * a, -0.35 * a - 0.25 * Math.max(0, -w) * a];   // arms bend on the forward swing
      p.y = Math.abs(Math.cos(walk ? walk.phase : 0)) * 0.05 * a; p.torsoX = 0.06 * a; p.roll = 0.03 * w * a;
      p.torsoZ = 0; p.torsoY = 0.12 * w * a; p.headY = -0.08 * w * a;   // shoulders counter the hips, head stays on target
      p.headX = -0.03 * a + 0.02 * Math.cos(2 * (walk ? walk.phase : 0)) * a;
      break;
    }
    case 'highfive': {   // u: time from the slap (arm itself is driven by IK in applyContacts)
      const u = contactU(who, abs);
      const hop = u > 0.02 && u < 0.4 ? bump((u - 0.02) / 0.38) : 0;
      p.y = 0.12 * hop; p.sq = -0.07 * bump((u + 0.02) / 0.1) + 0.04 * hop;
      p.torsoZ += 0.06; p.headX = -0.12 - talkBob; p.shZ = [0.25, -0.25];
      break;
    }
    case 'pat':
      p.headX = -talkBob; p.torsoX = 0.05;
      break;
    case 'patted': {     // dips a little under each pat
      const u = contactU(who, abs);
      const d = u > -0.05 && u < 0.75 ? Math.max(0, Math.sin((u + 0.05) * Math.PI / 0.4)) : 0;
      p.y = -0.025 * d; p.sq = -0.03 * d; p.headX = 0.06 * d - talkBob;
      break;
    }
    case 'shove': {      // lean in and drive both arms forward (hands by IK)
      const u = contactU(who, abs);
      const k = ease((u + 0.35) / 0.35) * (1 - ease((u - 0.25) / 0.5));
      p.torsoX = 0.32 * k - 0.1 * ease((u + 0.6) / 0.25) * (1 - ease((u + 0.35) / 0.2));   // tiny wind-up back, then drive
      p.legX = [-0.35 * k, 0.25 * k]; p.headX = 0.08 * k - talkBob; p.shZ = [0.15, -0.15];
      break;
    }
    case 'stumble': {    // knocked back: arms windmill, torso thrown back, quick scissor steps, then recover
      const u = Math.max(0, contactU(who, abs)), k = Math.exp(-u * 2.2);
      const wm = Math.sin(abs * 14);
      p.torsoX = -0.38 * k; p.headX = -0.25 * k - talkBob; p.headZ += 0.1 * k * Math.sin(abs * 9);
      p.shX = [-1.2 * k + 1.0 * wm * k, -1.2 * k - 1.0 * wm * k]; p.shZ = [0.9 * k + 0.08, -0.9 * k - 0.08];
      p.elX = [-0.6 * k, -0.6 * k]; p.legX = [0.45 * k * Math.sin(abs * 16), -0.45 * k * Math.sin(abs * 16)];
      p.y = 0.04 * k * Math.abs(Math.sin(abs * 16));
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

function applyPose(c, p, x, z, rotY, y = 0) {
  c.root.position.set(x, y, z);
  c.root.rotation.set(0, rotY, 0);
  // squash & stretch around the feet, keeping the volume
  c.root.scale.set(1 - p.sq * 0.5, 1 + p.sq, 1 - p.sq * 0.5);
  c.hips.position.y = p.hy + p.y;
  c.hips.rotation.set(p.tilt, 0, p.roll);
  c.torso.rotation.set(p.torsoX, p.torsoY, p.torsoZ);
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
// marks and furniture come from the location (SET); old mark names map to the nearest equivalent there
const markPos = (name) => (SET.marks[name] || SET.marks.center);
const RAD = { bix: 0.35, brutus: 0.5 };
// half the shoulder-to-shoulder width (torso + one arm): they mostly face the camera, so side by side this is
// what has to fit between them (RAD alone let Brutus's arm sink into Bix)
const HALFW = { bix: 0.78 / 2 + 0.2, brutus: 1.18 / 2 + 0.34 };
const RUNSPEED = { bix: 2.8, brutus: 3.2 };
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
  const rects = SET.obst.concat(extra).map((r) => [r[0] - rad, r[1] + rad, r[2] - rad, r[3] + rad])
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
const onMachine = (mark) => !!(SET.elev && mark in SET.elev);   // a treadmill: running stays on the spot
function rampDist(len, T, t) {   // constant speed with a quick start and stop (runs)
  const r = Math.min(0.35, T / 3), v = len / (T - r);
  if (t <= 0) return 0;
  if (t >= T) return len;
  if (t < r) return v * t * t / (2 * r);
  if (t > T - r) return len - v * (T - t) * (T - t) / (2 * r);
  return v * (t - r / 2);
}
function moveDist(mv, t) {
  if (mv.follow) {   // chasing: same path as the leader, a fixed distance behind, catching up at a capped speed
    const f = mv.follow, lead = rampDist(f.mv.len, f.mv.t1 - f.mv.t0, t - f.mv.t0);
    const own = rampDist(f.vmax * 40, 40, t - mv.t0);
    return clamp(Math.min(lead + f.dpre - f.gap, own), 0, mv.len);
  }
  if (mv.run) return rampDist(mv.len, mv.t1 - mv.t0, t - mv.t0);
  const k = clamp((t - mv.t0) / (mv.t1 - mv.t0));
  return mv.len * (mv.knock ? 1 - Math.pow(1 - k, 3) : ease(k));   // a shove starts at full speed
}
function pathOf(pts) {
  const cum = [0];
  for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return { path: pts, cum, len: cum[cum.length - 1] };
}
function joinPaths(list) {   // concatenate point lists, dropping repeated joints
  const out = [];
  for (const pts of list) for (const p of pts) {
    const q = out[out.length - 1];
    if (!q || Math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-3) out.push(p);
  }
  return out;
}
// a lap around the open floor, starting and ending at `a`, about `target` metres long, steering around furniture
// and around `avoid` (someone standing still), going the way that leads away from them first
function lapPath(a, target, avoid, rad) {
  const X0 = Math.max(BOUNDS[0] + 1.4, -2.9), X1 = Math.min(BOUNDS[1] - 1.4, 2.9);
  const Z0 = Math.max(BOUNDS[2] + 1.2, -1.3), Z1 = Math.min(BOUNDS[3] - 0.6, 1.7);
  const cx = (X0 + X1) / 2, cz = (Z0 + Z1) / 2;
  let sc = 1, best = null;
  for (let it = 0; it < 12; it++) {
    const hx = Math.max(0.9, (X1 - X0) / 2 * sc), hz = Math.max(0.6, (Z1 - Z0) / 2 * sc);
    const blockedAt = (x, z) => SET.obst.some((r) => inRect(x, z, [r[0] - rad, r[1] + rad, r[2] - rad, r[3] + rad]));
    const corners = [[cx - hx, cz + hz], [cx - hx, cz - hz], [cx + hx, cz - hz], [cx + hx, cz + hz]].map(([x, z]) => {
      for (let k = 0; k < 10 && blockedAt(x, z); k++) { x = lerp(x, cx, 0.2); z = lerp(z, cz, 0.2); }   // corner in the furniture: pull it in
      return [x, z];
    }).filter((c) => !blockedAt(c[0], c[1]));
    if (corners.length < 3) { sc *= 0.85; continue; }
    let i0 = 0;
    corners.forEach((c, i) => { if (Math.hypot(c[0] - a[0], c[1] - a[1]) < Math.hypot(corners[i0][0] - a[0], corners[i0][1] - a[1])) i0 = i; });
    const n = corners.length, nxt = corners[(i0 + 1) % n], prv = corners[(i0 + n - 1) % n];
    const dir = avoid && Math.hypot(prv[0] - avoid[0], prv[1] - avoid[1]) > Math.hypot(nxt[0] - avoid[0], nxt[1] - avoid[1]) ? -1 : 1;
    const way = [a];
    for (let k = 0; k <= n; k++) way.push(corners[(i0 + dir * k + n * 2) % n]);
    way.push(a);
    const extra = avoid ? [[avoid[0] - 0.8, avoid[0] + 0.8, avoid[1] - 0.5, avoid[1] + 0.5]] : [];
    const legs = [];
    for (let k = 1; k < way.length; k++) legs.push(planPath(way[k - 1], way[k], rad, extra));
    best = joinPaths(legs);
    const L = pathOf(best).len;
    if (L <= target * 1.15 || sc < 0.3) break;
    sc *= Math.max(0.5, Math.sqrt(target / L));
  }
  // long runs: more than one lap
  const one = pathOf(best).len, laps = Math.max(1, Math.round(target / one));
  const pts = [];
  for (let k = 0; k < laps; k++) pts.push(best);
  return joinPaths(pts);
}
function activeMove(who, t) {
  let m = null;
  for (const mv of PLAN[who].moves) { if (mv.t0 <= t) m = mv; else break; }
  return m;
}
function posAt(who, t) {
  const mv = activeMove(who, t);
  if (!mv) return PLAN[who].pos0;
  if (t >= mv.t1) return along(mv, mv.len);   // a chaser stops short of the end of the shared path
  return along(mv, moveDist(mv, t));
}

// Physical interactions: the speaker walks up to the other one and touches them; the other reacts.
const CONTACT = { highfive: 'highfive', pat: 'patted', shove: 'stumble' };
const CONTACT_ACTS = new Set(['highfive', 'pat', 'patted', 'shove', 'stumble']);
const CONTACT_GAP = { highfive: 0.62, pat: 0.4, shove: 0.35 };   // extra room between the two bodies (on top of RAD)
function contactU(who, t) {      // time from the nearest contact this character takes part in
  let best = 99;
  for (const c of (PLAN && PLAN.contacts) || []) {
    if (c.init !== who && c.recv !== who) continue;
    if (Math.abs(t - c.t) < Math.abs(best)) best = t - c.t;
  }
  return best;
}
function addContact(kind, init, t, li) {
  const recv = OTHER[init];
  PLAN.contacts.push({ kind, init, recv, t, li });
  // the other one's reaction starts at the touch, not at the start of the line
  for (const e of PLAN[recv].events) if (e.li === li) e.t0 = Math.max(e.t0, t - (kind === 'highfive' ? 0.6 : 0.05));
  if (kind !== 'shove') return;
  // shove: knocked back ~0.9 m, fast at first then sliding to a stop
  const a = posAt(recv, t), side = Math.sign(a[0] - posAt(init, t)[0]) || 1;
  let d = 0.9;
  while (d > 0.2 && (a[0] + side * d < BOUNDS[0] + 0.2 || a[0] + side * d > BOUNDS[1] - 0.2 ||
    SET.obst.some((r) => segHitsRect(a[0], a[1], a[0] + side * d, a[1], [r[0] - RAD[recv], r[1] + RAD[recv], r[2] - RAD[recv], r[3] + RAD[recv]])))) d -= 0.1;
  const path = [a, [a[0] + side * d, a[1]]];
  PLAN[recv].moves.push({ trigger: t, t0: t, t1: t + 0.5, path, cum: [0, d], len: d, act: 'stumble', knock: true });
}
function buildPlan() {
  PLAN = { contacts: [] };
  for (const who of ['bix', 'brutus']) {
    const st = (TL.start && TL.start[who]) || {};
    // a mark given in the very first line is where the character already stands when the video opens
    // (the hook must show faces, not someone walking away from the camera)
    const l0 = TL.lines[0] || {}, m0 = l0.who === who ? l0.mark : l0.react_mark;
    let cur = { act: st.act || 'idle', mark: st.mark || m0 || (who === 'bix' ? 'left' : 'right'), emo: 'neutral', prop: st.prop || null, t0: -10, li: -1 };
    const events = [cur];
    TL.lines.forEach((ln, li) => {
      const speaking = ln.who === who;
      const next = { ...cur };
      next.act = speaking ? (ln.act || 'talk') : (ln.react_act || (CONTACT[ln.act] || (cur.act === 'talk' || CONTACT_ACTS.has(cur.act) ? 'idle' : cur.act)));
      if (speaking && ln.mark) next.mark = ln.mark;
      if (speaking && CONTACT[ln.act] && !ln.mark) next.mark = '@c' + li;   // walk up to the other one
      if (!speaking && ln.react_mark) next.mark = ln.react_mark;
      next.emo = speaking ? (ln.emo || 'neutral') : (ln.react || 'neutral');
      if (speaking && 'prop' in ln) next.prop = ln.prop;
      if (!speaking && 'react_prop' in ln) next.prop = ln.react_prop;
      next.t0 = ln.start; next.li = li;
      events.push(next); cur = next;
    });
    PLAN[who] = { events, moves: [], pos0: markPos(events[0].mark) };
  }
  // moves, planned in time order so each one can steer around where the other character is
  const changes = [];
  for (const who of ['bix', 'brutus']) {
    const ev = PLAN[who].events;
    for (let i = 1; i < ev.length; i++) if (ev[i].mark !== ev[i - 1].mark) changes.push({ who, t: ev[i].t0, i });
  }
  // running without a mark: a lap (or, with run_len, out and back); both at once: a chase, leader first
  for (const who of ['bix', 'brutus']) {
    const ev = PLAN[who].events;
    for (let i = 1; i < ev.length; i++) {
      if (ev[i].act !== 'run' || ev[i].mark !== ev[i - 1].mark || ev[i - 1].act === 'run' || onMachine(ev[i].mark)) continue;
      let j = i;
      while (j + 1 < ev.length && ev[j + 1].act === 'run' && ev[j + 1].mark === ev[i].mark) j++;
      const tEnd = j + 1 < ev.length ? ev[j + 1].t0 : TL.total;
      const ln = TL.lines[ev[i].li] || {};
      changes.push({ who, t: ev[i].t0, i, run: true, tEnd, runLen: ln.who === who ? ln.run_len : null });
    }
  }
  changes.sort((p, q) => p.t - q.t || (q.run ? 1 : 0) - (p.run ? 1 : 0));
  const chases = new Set();
  for (const ch of changes) {
    const { who } = ch, ev = PLAN[who].events;
    if (ch.run) {
      if (chases.has(ch)) continue;
      const t0 = ch.t + (LOW.has(ev[ch.i - 1].act) ? 0.42 : 0.12);
      const a = posAt(who, t0), o = posAt(OTHER[who], t0);
      const mate = changes.find((c) => c.run && c.who === OTHER[who] && !chases.has(c) && c.t < ch.tEnd - 0.5 && c.tEnd > ch.t + 0.5);
      const dur = Math.max(0.8, (mate ? Math.min(ch.tEnd, mate.tEnd) : ch.tEnd) - t0 - 0.15);
      let pts;
      if (ch.runLen) {   // a short dash, away from the other one, and back
        const side = Math.sign(a[0] - o[0]) || -1, half = ch.runLen / 2;
        let tip = [clamp(a[0] + side * half, BOUNDS[0] + 0.5, BOUNDS[1] - 0.5), a[1]];
        pts = joinPaths([planPath(a, tip, RAD[who]), planPath(tip, a, RAD[who])]);
      } else pts = lapPath(a, RUNSPEED[who] * dur, mate ? null : o, RAD[who] + 0.1);
      const P = pathOf(pts);
      const T = ch.runLen ? Math.max(0.8, P.len / RUNSPEED[who] + 0.35) : dur;
      const mv = { trigger: ch.t, t0, t1: t0 + T, ...P, act: 'run', run: true };
      PLAN[who].moves.push(mv);
      if (mate) {    // the other one runs after them along the same path, a body length or two behind
        chases.add(mate);
        const f = mate.who, gap = HALFW.bix + HALFW.brutus + 1.0, react = Math.max(mate.t, t0) + 0.25 - t0;
        const b = posAt(f, t0 + react);
        const pre = planPath(b, pts[0], RAD[f]);
        const F = pathOf(joinPaths([pre, pts]));
        const dpre = F.len - P.len, len = Math.max(0, F.len - gap);
        const v = P.len / Math.max(T - 0.35, 0.5), vmax = v * 1.35;
        const fm = { trigger: mate.t, t0: t0 + react, t1: 0, ...F, len, act: 'run', follow: { mv, dpre, gap, vmax } };
        let te = fm.t0;
        while (te < t0 + T + 20 && moveDist(fm, te) < len - 1e-3) te += 0.05;
        fm.t1 = te;
        PLAN[f].moves.push(fm);
      }
      continue;
    }
    const pre = LOW.has(ev[ch.i - 1].act) ? 0.42 : 0.08;     // stand up first
    const t0 = ch.t + pre;
    const a = posAt(who, t0), o = posAt(OTHER[who], t0), r = RAD[OTHER[who]] * 0.8;
    let b = markPos(ev[ch.i].mark);
    const kind = ev[ch.i].mark.startsWith('@c') ? TL.lines[ev[ch.i].li].act : null;
    if (kind) {      // contact: stand right beside the other one, same depth, so the camera sees both faces
      const dist = RAD[who] + RAD[OTHER[who]] + CONTACT_GAP[kind];
      const ok = (x) => x > BOUNDS[0] + 0.3 && x < BOUNDS[1] - 0.3 &&
        !SET.obst.some((r) => inRect(x, o[1], [r[0] - RAD[who], r[1] + RAD[who], r[2] - RAD[who], r[3] + RAD[who]]));
      let side = Math.sign(a[0] - o[0]) || 1;
      if (!ok(o[0] + side * dist)) side = -side;
      b = [clamp(o[0] + side * dist, BOUNDS[0] + 0.3, BOUNDS[1] - 0.3), o[1]];
    }
    // never stop on top of the other one: keep a body's width between them
    const gap = HALFW[who] + HALFW[OTHER[who]] + 0.15, dx = b[0] - o[0], dz = b[1] - o[1];
    if (!kind && Math.hypot(dx, dz) < gap) {
      const dir = Math.abs(dx) > 0.05 ? Math.sign(dx) : (b[0] < 0 ? -1 : 1);
      b = [clamp(o[0] + dir * gap, BOUNDS[0] + 0.3, BOUNDS[1] - 0.3), b[1]];
    }
    const path = planPath(a, b, RAD[who], [[o[0] - r, o[0] + r, o[1] - r, o[1] + r]]);
    const cum = [0];
    for (let i = 1; i < path.length; i++) cum.push(cum[i - 1] + Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]));
    const len = cum[cum.length - 1];
    const sprint = ev[ch.i].act === 'run' && !onMachine(ev[ch.i].mark);
    const dur = sprint ? Math.max(0.6, len / RUNSPEED[who] + 0.35) : clamp(len / SPEED[who], 0.45, 2.4) * 1.25;   // walks ease in/out
    if (len >= 0.05) PLAN[who].moves.push({ trigger: ch.t, t0, t1: t0 + dur, path, cum, len, ...(sprint ? { act: 'run', run: true } : {}) });
    if (kind) addContact(kind, who, (len >= 0.05 ? t0 + dur : ch.t) + 0.45, ev[ch.i].li);
  }
  for (const who of ['bix', 'brutus']) PLAN[who].moves.sort((p, q) => p.t0 - q.t0);
  // act segments: the walk takes over during each move; acts that start mid-walk wait for the arrival
  for (const who of ['bix', 'brutus']) {
    const segs = PLAN[who].events.map((e) => ({ t0: e.t0, act: e.act, li: e.li }));
    for (const mv of PLAN[who].moves) {
      for (const sg of segs) if (sg.act !== 'walk' && sg.t0 >= mv.trigger && sg.t0 < mv.t1 && !(mv.knock && sg.act === 'stumble')) sg.t0 = mv.t1;
      segs.push({ t0: mv.trigger, act: mv.act || 'walk', li: -2, mv });
    }
    for (const c of PLAN.contacts) {
      if (c.init !== who && c.recv !== who) continue;
      const tEnd = c.t + (c.kind === 'shove' ? 1.0 : 1.25);
      const k = segs.filter((g) => g.t0 <= tEnd).sort((p, q) => p.t0 - q.t0).pop();
      if (k && CONTACT_ACTS.has(k.act) && !segs.some((g) => g.t0 > tEnd && g.t0 < tEnd + 0.3)) segs.push({ t0: tEnd, act: 'idle', li: k.li });
    }
    // after a run that travelled, they stop and stand (catching their breath), not run on the spot
    for (const sg of segs) if (sg.act === 'run' && !sg.mv && !onMachine(eventAt(who, sg.t0 + 1e-3).mark)) sg.act = 'idle';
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
  // dust puffs where bodies hit the floor: falls, jump landings, the shocked hop
  PLAN.dust = [];
  for (const who of ['bix', 'brutus']) {
    const segs = PLAN[who].segs;
    segs.forEach((sg, i) => {
      const end = i + 1 < segs.length ? segs[i + 1].t0 : TL.total;
      const add = (t, size) => { if (t < end) { const [x, z] = posAt(who, t); PLAN.dust.push({ t, x, z, size }); } };
      if (sg.act === 'flop') add(sg.t0 + 0.45, who === 'brutus' ? 1.3 : 1.0);
      if (sg.act === 'shocked') add(sg.t0 + 0.34, 0.6);
      if (sg.act === 'jump') for (let k = 0; sg.t0 + 0.62 * k + 0.51 < end; k++) add(sg.t0 + 0.62 * k + 0.51, 0.7);
    });
  }
  for (const ct of PLAN.contacts) {        // a little burst where hands meet / the pushed one skids
    const a = posAt(ct.init, ct.t), r = posAt(ct.recv, ct.t);
    if (ct.kind === 'highfive') PLAN.dust.push({ t: ct.t, x: (a[0] + r[0]) / 2, z: (a[1] + r[1]) / 2 + 0.12, y: 1.3, size: 0.45 });
    if (ct.kind === 'shove') { const e = posAt(ct.recv, ct.t + 0.5); PLAN.dust.push({ t: ct.t + 0.35, x: e[0], z: e[1], size: 0.7 }); }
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
  if (sg.act === 'walk' && sg.mv) {
    const mv = sg.mv;
    const d = t < mv.t0 ? 0 : t >= mv.t1 ? mv.len : moveDist(mv, t);
    const v = (moveDist(mv, Math.min(t + 0.03, mv.t1)) - moveDist(mv, Math.max(t - 0.03, mv.t0))) / 0.06;
    const amp = clamp(v / (SPEED[who] * 0.8));
    return pose('walk', t - sg.t0, 0, who, t, 0, { phase: (d / STRIDE[who]) * Math.PI, amp });
  }
  return pose(sg.act, t - sg.t0, mouth, who, t, Math.max(sg.li, 0));
}
// Distal parts (head, forearms) react later and overshoot when the body changes pose, like real flesh and
// clothes: each joint value is the pose history convolved with a damped-spring impulse response.
// The pose is a pure function of t, so this stays deterministic across render workers.
function springKernel(w, z, n = 20, dt = 1 / 30) {
  const wd = w * Math.sqrt(1 - z * z), k = [];
  for (let i = 0; i < n; i++) { const tt = (i + 1) * dt; k.push(Math.exp(-z * w * tt) * Math.sin(wd * tt)); }
  const sum = k.reduce((a, b) => a + b, 0);
  return k.map((v) => v / sum);
}
const K_LOOSE = springKernel(13, 0.38), K_MID = springKernel(16, 0.5), K_BODY = springKernel(19, 0.68);
const CYCLIC = new Set(['walk', 'run', 'pushup', 'jump', 'squat', 'curl', 'lift', 'flex', 'angry', 'stumble', 'shocked']);
const POSE_CACHE = new Map();
function filteredPose(who, t, mouth) {
  const now = poseAt(who, segIndex(who, t), t, mouth);
  const act = PLAN[who].segs[segIndex(who, t)].act;
  const hist = [];
  const f0 = Math.round(t * 30);
  for (let i = 0; i < K_LOOSE.length; i++) {
    // history on the 30 fps grid, cached: consecutive frames reuse 19 of the 20 poses
    const fi = Math.max(0, f0 - i - 1), key = who + fi;
    let h = POSE_CACHE.get(key);
    if (!h) {
      const tt = fi / 30;
      h = poseAt(who, segIndex(who, tt), tt, mouthAt(who, tt));
      if (POSE_CACHE.size > 400) POSE_CACHE.clear();
      POSE_CACHE.set(key, h);
    }
    hist.push(h);
  }
  const filt = (key, K, j) => hist.reduce((a, h, i) => a + K[i] * (j === undefined ? h[key] : h[key][j]), 0);
  const out = now;
  // the head always follows through; arms and torso only when they are not in a rhythmic cycle
  out.headX = filt('headX', K_LOOSE); out.headZ = filt('headZ', K_LOOSE);
  if (!CYCLIC.has(act)) {
    for (const j of [0, 1]) {
      out.shX[j] = filt('shX', K_MID, j); out.shZ[j] = filt('shZ', K_MID, j);
      out.elX[j] = filt('elX', K_LOOSE, j); out.elZ[j] = filt('elZ', K_LOOSE, j);
    }
    out.torsoX = filt('torsoX', K_BODY); out.torsoZ = filt('torsoZ', K_BODY); out.torsoY = filt('torsoY', K_BODY);
  }
  // talking: the head nods into stressed words
  if (mouth > 0.05) out.headX += 0.1 * punchAt(t);
  return out;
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
  if (sg.mv && !sg.mv.knock) {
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
  if (CONTACT_ACTS.has(sg.act) && Math.abs(contactU(who, t)) < 1.4) {   // turn into the touch (3/4 view)
    const k = 1 - ease((Math.abs(contactU(who, t)) - 0.8) / 0.6);
    return Math.atan2(o[0] - x, 4.0) * 0.6 * (1 - k) + Math.sign(o[0] - x) * (sg.act === 'patted' ? 0.35 : sg.act === 'pat' ? 0.5 : 0.85) * k;
  }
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

// personal space: how far each pose reaches out from the body's centre
function reach(who, act) {
  const r = RAD[who], w = HALFW[who];
  if (act === 'flop' || act === 'plank' || act === 'pushup') return Math.max(r + 0.75, w + 0.1);
  if (act === 'squat' || act === 'lift') return w + 0.25;
  if (act === 'jump') return w + 0.42;                                                           // arms flail
  if (act === 'shrug' || act === 'point' || act === 'flex') return w + 0.3;                      // arms swing out
  if (act === 'shocked' || act === 'angry' || act === 'run' || act === 'phone') return w + 0.16;
  if (CONTACT_ACTS.has(act)) return r - 0.05;
  return w + 0.06;
}
function rawPush(who, t) {
  const oth = OTHER[who];
  const A = posAt(who, t), B = posAt(oth, t);
  const aa = PLAN[who].segs[segIndex(who, t)].act, bb = PLAN[oth].segs[segIndex(oth, t)].act;
  const need = reach(who, aa) + reach(oth, bb);
  let dx = A[0] - B[0], dz = (A[1] - B[1]) * 0.5;
  const d = Math.hypot(dx, dz);
  if (d >= need) return [0, 0];
  if (d < 1e-3) { dx = who === 'bix' ? -1 : 1; dz = 0; }
  const n = Math.hypot(dx, dz);
  // who makes room: whoever is standing gives way to someone lying down; otherwise both step apart
  const lowA = LOW.has(aa), lowB = LOW.has(bb);
  const share = lowA && !lowB ? 0 : lowB && !lowA ? 1 : 0.5;
  const k = (need - d) * share;
  return [(dx / n) * k, (dz / n) * k];
}
function placeAt(who, t) {   // planned position + a smoothed side-step so bodies never overlap
  let sx = 0, sz = 0, sw = 0;
  for (let k = 0; k < 8; k++) { const [px, pz] = rawPush(who, t - k * 0.06), w = 8 - k; sx += px * w; sz += pz * w; sw += w; }
  const [x, z] = posAt(who, t);
  return [clamp(x + sx / sw, BOUNDS[0], BOUNDS[1]), clamp(z + sz / sw, BOUNDS[2], BOUNDS[3])];
}
function elevAt(x, z) {      // standing on something raised (treadmill deck)
  let e = 0;
  for (const [name, h] of Object.entries(SET.elev)) {
    const m = SET.marks[name];
    if (m) e = Math.max(e, h * clamp(1 - (Math.hypot(x - m[0], z - m[1]) - 0.25) / 0.3));
  }
  return e;
}

function placeCharacter(who, t, quick = false) {
  const c = CHARS[who];
  const ev = eventAt(who, t);
  const i = segIndex(who, t);
  const sg = PLAN[who].segs[i];
  const mouth = mouthAt(who, t);
  const p = quick ? poseAt(who, i, t, mouth) : filteredPose(who, t, mouth);
  const [x, z] = placeAt(who, t);
  const rotY = headingAt(who, t);
  // head + eyes toward the other character
  const o = placeAt(OTHER[who], t);
  const rel = wrapA(Math.atan2(o[0] - x, o[1] - z) - rotY);
  const w = lookWeight(who, t) * (1 - clamp(Math.abs(p.tilt) / 0.5)) * (sg.act === 'walk' ? 0 : 1);
  p.headY += w * clamp(rel, -0.75, 0.75);
  applyPose(c, p, x, z, rotY, elevAt(x, z));
  // listening eyes are never frozen: quick darts every second or so (snap, no in-betweens)
  const slot = Math.floor((t + c.blinkSeed) / 1.15), hsh = Math.abs(Math.sin(slot * 91.7 + c.blinkSeed * 13)) % 1;
  const dart = mouth < 0.05 && hsh > 0.45 ? (Math.abs(Math.sin(slot * 37.3)) % 1 - 0.5) * 0.7 : 0;
  setFace(c, ev.emo, mouth, t, clamp(w * clamp(rel / 0.6, -1, 1) + dart, -1, 1));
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
    // keep it out of the caption band (NDC y ~-0.12..-0.33, 61 % down): lift it above the band
    const hv = h.clone().project(camera);
    if (Math.abs(hv.x) > 1 || Math.abs(hv.y) > 1 || hv.z > 1) { sp.visible = false; continue; }   // off screen
    const v = sp.position.clone().project(camera);
    if (Math.abs(v.x) > 0.78 || v.y > 0.86 || (v.y > -0.36 && v.y < -0.08)) {
      if (v.y > 0.86) v.y = 0.86;
      if (v.y > -0.36 && v.y < -0.08) v.y = -0.06;
      v.x = clamp(v.x, -0.78, 0.78);
      sp.position.copy(v.unproject(camera));
    }
  }
}

// ------------------------------------------------------------------ dust puffs
const dustTex = canvasTex(128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 4, 64, 64, 62);
  gr.addColorStop(0, 'rgba(255,255,255,0.95)'); gr.addColorStop(0.55, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.beginPath(); g.arc(64, 64, 62, 0, 7); g.fill();
});
const DUST = [];
// ------------------------------------------------------------------ contacts: two-bone arm IK
// Puts the hand on a world-space target: law of cosines for the elbow, the elbow pointing down/back/out.
const _v = () => new THREE.Vector3();
function solveArm(c, i, target, w) {
  if (w <= 0.001) return;
  const a = c.arms[i], parent = a.sh.parent, L1 = c.s.armLen * 0.5, L2 = c.s.armLen * 0.5 + 0.07;
  const S = a.sh.position.clone(), T = parent.worldToLocal(target.clone());
  const D = T.clone().sub(S), dist = clamp(D.length(), Math.abs(L1 - L2) + 0.02, L1 + L2 - 0.005);
  const dn = D.normalize();
  const pole = new THREE.Vector3(a.side * 0.45, -1, -0.55).normalize();
  let perp = pole.clone().addScaledVector(dn, -pole.dot(dn));
  if (perp.lengthSq() < 1e-6) perp = new THREE.Vector3(0, 0, -1);
  perp.normalize();
  const A = Math.acos(clamp((L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist), -1, 1));
  const u = dn.clone().multiplyScalar(Math.cos(A)).addScaledVector(perp, Math.sin(A)).normalize();   // upper arm
  const E = S.clone().addScaledVector(u, L1);
  const f = S.clone().addScaledVector(dn, dist).sub(E).normalize();                                  // forearm
  const Y = u.clone().negate();
  let Z = f.clone().addScaledVector(u, -f.dot(u));
  if (Z.lengthSq() < 1e-6) Z = perp.clone().negate().addScaledVector(u, perp.dot(u));
  Z.normalize();
  const X = _v().crossVectors(Y, Z).normalize();
  const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z));
  a.sh.quaternion.slerp(q, w);
  const bend = Math.acos(clamp(f.dot(u), -1, 1));
  a.elbow.rotation.set(lerp(a.elbow.rotation.x, -bend, w), 0, lerp(a.elbow.rotation.z, 0, w));
}
const nearArm = (c, pt) => {   // the arm on the side of a world point
  const d = c.arms.map((a) => a.sh.getWorldPosition(_v()).distanceTo(pt));
  return d[0] < d[1] ? 0 : 1;
};
const ramp = (u, a, b, c2, d) => ease((u - a) / (b - a)) * (1 - ease((u - c2) / (d - c2)));
const BAR = barbell(); scene.add(BAR); BAR.visible = false;
function applyContacts(t) {
  for (const ct of PLAN.contacts) {
    const u = t - ct.t;
    if (u < -0.9 || u > 1.3) continue;
    const I = CHARS[ct.init], R = CHARS[ct.recv];
    if (ct.kind === 'highfive') {
      const pi = I.root.position, pr = R.root.position;
      const M = new THREE.Vector3((pi.x + pr.x) / 2, 1.38, (pi.z + pr.z) / 2 + 0.12);
      const w = ramp(u, -0.75, -0.45, 0.45, 0.8);
      for (const c of [I, R]) {
        const away = Math.sign(c.root.position.x - M.x) || 1;
        // wind-up (pulled back and up) -> slap at the meeting point -> rebound
        const back = u < 0 ? 0.38 * (1 - ease((u + 0.42) / 0.42)) : 0.16 * bump(clamp(u / 0.35, 0, 0.999));
        const up = u < 0 ? 0.22 * (1 - ease((u + 0.42) / 0.42)) : -0.12 * ease(u / 0.4);
        const tgt = M.clone().add(new THREE.Vector3(away * (0.07 + back), up, 0));
        solveArm(c, nearArm(c, M), tgt, w);
      }
    } else if (ct.kind === 'pat') {
      R.root.updateMatrixWorld(true);
      const bounce = 0.07 * Math.max(0, Math.sin((u + 0.05) * Math.PI / 0.2)) * (u > -0.05 && u < 0.75 ? 1 : 0);
      let tgt;
      if (false) {   // head pat: Bix's big head comes up to Brutus's shoulder, so the arm went through it
        // the tall one pats the short one on top of the head: reads from the front, and the size gap is the joke
        // the hand comes down onto the hair from above (never sweeping through the face on the way)
        const above = 0.32 * clamp(-u / 0.45), toward = Math.sign(I.root.position.x - R.root.position.x) * 0.12;
        tgt = R.head.getWorldPosition(_v()).add(new THREE.Vector3(toward, R.s.head / 2 + (ct.recv === 'bix' ? 0.31 : 0.08) + bounce + above, 0.09));
      } else {
        const k = nearArm(R, I.root.position.clone().setY(1.2));
        tgt = R.arms[k].sh.getWorldPosition(_v()).add(new THREE.Vector3(0, 0.16 + bounce, 0.06));
      }
      solveArm(I, nearArm(I, tgt), tgt, ramp(u, -0.7, -0.35, 0.85, 1.2));
    } else if (ct.kind === 'shove') {
      const chest = R.torso.getWorldPosition(_v()).add(new THREE.Vector3(0, R.s.torsoH * 0.55, 0));
      const toR = chest.clone().sub(I.root.position).setY(0).normalize();
      const pull = u < 0 ? 0.35 * (1 - ease((u + 0.35) / 0.35)) : 0;     // hands start back, then drive through
      const w = ramp(u, -0.55, -0.3, 0.2, 0.5);
      for (const i of [0, 1]) {
        const side = new THREE.Vector3(-toR.z, 0, toR.x).multiplyScalar((i ? 1 : -1) * 0.2);
        solveArm(I, i, chest.clone().addScaledVector(toR, -pull - 0.05).add(side), w);
      }
    }
  }
  // overhead press: the bar follows a real bar path (in front of the face, then over the head to lockout)
  // and both hands are put on it by IK, so the grip is always on the bar
  BAR.visible = false;
  for (const who of ['bix', 'brutus']) {
    const c = CHARS[who], sg = PLAN[who].segs[segIndex(who, t)];
    if (sg.act !== 'lift') continue;
    const tt = t - sg.t0, k = ease(0.5 - 0.5 * Math.cos(tt * 3.2)), w = ease(tt / 0.3);
    const shY = c.s.legLen + c.s.torsoH - c.s.armW / 2, reach = c.s.armLen + 0.07;
    const y = shY + 0.12 + k * (reach - 0.2), z = 0.36 - 0.26 * ease((k - 0.55) / 0.45);
    c.root.updateMatrixWorld(true);
    const grip = c.s.torsoW / 2 + c.s.armW * 0.9;
    const hands = [-1, 1].map((sd) => c.root.localToWorld(new THREE.Vector3(sd * grip, y, z)));
    c.arms.forEach((a, i) => solveArm(c, i, hands[a.side < 0 ? 0 : 1], w));
    BAR.position.copy(hands[0]).add(hands[1]).multiplyScalar(0.5);
    BAR.quaternion.setFromUnitVectors(new THREE.Vector3(1, 0, 0), hands[1].clone().sub(hands[0]).normalize());
    BAR.visible = true;
  }
}

function placeDust(t) {
  let n = 0;
  for (const d of PLAN.dust) {
    const a = t - d.t;
    if (a < 0 || a > 0.75) continue;
    for (let k = 0; k < 8; k++) {
      if (!DUST[n]) {
        const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, transparent: true, depthWrite: false }));
        scene.add(sp); DUST.push(sp);
      }
      const sp = DUST[n++], ang = k * Math.PI / 4 + d.t * 3, r = d.size * (0.25 + 0.7 * (1 - Math.pow(1 - a / 0.75, 2)));
      sp.visible = true;
      sp.material.color.set(SET.dust);
      sp.material.opacity = 0.75 * (1 - a / 0.75);
      sp.position.set(d.x + Math.cos(ang) * r, (d.y || 0.08) + 0.25 * a + 0.05 * (k % 2), d.z + Math.sin(ang) * r * 0.6);
      const sc = d.size * (0.25 + 0.45 * a / 0.75); sp.scale.set(sc, sc, 1);
    }
  }
  for (let k = n; k < DUST.length; k++) DUST[k].visible = false;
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

// The other character must not stand between the lens and the subject. The swing is chosen once per
// shot from where both will be over the whole shot (pure function of the shot window, so no jumps).
function blocked(cam, aim, fov, face, pts) {
  // screen-space test: does any part of the other one (body, head, hands, elbows: real posed
  // positions) sit in front of the subject's face and overlap it in the frame?
  const fwd = new THREE.Vector3().subVectors(aim, cam).normalize();
  const right = new THREE.Vector3().crossVectors(fwd, new THREE.Vector3(0, 1, 0)).normalize();
  const up = new THREE.Vector3().crossVectors(right, fwd);
  const tanV = Math.tan(THREE.MathUtils.degToRad(fov / 2)), tanH = tanV * (W / H);
  const proj = (q) => { const v = q.clone().sub(cam); const d = v.dot(fwd), k = Math.max(d, 0.05); return [d, v.dot(right) / (k * tanH), v.dot(up) / (k * tanV)]; };
  const [ds, xs, ys] = proj(face);
  const fr = 0.42 / ds;                                       // the face plus a margin
  for (const [q, r] of pts) {
    const [d, x, y] = proj(q);
    if (d < 0.1 || d > ds - 0.2) continue;                   // behind the lens or not in front of the face
    const rr = r / d;
    if (Math.abs(x - xs) < (rr + fr) / tanH && Math.abs(y - ys) < (rr + fr) / tanV) return true;
  }
  return false;
}
function partsAt(who, tt) {   // world positions of the parts that can hide someone, posed at time tt
  placeCharacter(who, tt, true);
  const c = CHARS[who]; c.root.updateMatrixWorld(true);
  const w = (o) => o.getWorldPosition(new THREE.Vector3());
  return [[w(c.torso).add(new THREE.Vector3(0, 0.3, 0)), who === 'brutus' ? 0.5 : 0.36], [w(c.head), 0.3],
    ...c.arms.flatMap((a) => [[w(a.hand), 0.2], [w(a.elbow), 0.2]])];
}
// where `c`'s face points (yaw, radians) over a shot window: body heading + head turn, averaged
function faceYawOver(c, s0, s1, tNow) {
  let sx = 0, sz = 0;
  const q = new THREE.Quaternion(), v = new THREE.Vector3();
  for (const k of [0.15, 0.5, 0.85]) {
    placeCharacter(c.name, s0 + k * Math.max(s1 - s0, 0.2), true); c.root.updateMatrixWorld(true);
    c.head.getWorldQuaternion(q); v.set(0, 0, 1).applyQuaternion(q);
    sx += v.x; sz += v.z;
  }
  placeCharacter(c.name, tNow); c.root.updateMatrixWorld(true);
  return Math.atan2(sx, sz);
}
// the whole head (hair included) stays below the top edge: raise the lens and its aim together if needed
const _camTmp = new THREE.PerspectiveCamera();
function keepHeadInFrame(f, c) {
  const hs = c.head.geometry.parameters.height;
  const top = headWorld(c).add(new THREE.Vector3(0, hs / 2 + 0.16, 0));
  for (let k = 0; k < 4; k++) {
    _camTmp.fov = f.fov; _camTmp.aspect = W / H; _camTmp.near = 0.05; _camTmp.far = 100; _camTmp.updateProjectionMatrix();
    _camTmp.position.copy(f.pos); _camTmp.lookAt(f.look); _camTmp.updateMatrixWorld(true);
    const y = top.clone().project(_camTmp).y;
    if (y <= 0.84) return;
    const half = f.pos.distanceTo(f.look) * Math.tan(THREE.MathUtils.degToRad(f.fov / 2));
    const dy = (y - 0.8) * half;
    f.pos.y += dy; f.look.y += dy;
  }
}
// two-shot: both heads well inside the frame (not cut by the side edges): pull back until they fit
function keepBothInFrame(f, mid, width, yaw) {
  for (let k = 0; k < 5; k++) {
    _camTmp.fov = f.fov; _camTmp.aspect = W / H; _camTmp.near = 0.05; _camTmp.far = 100; _camTmp.updateProjectionMatrix();
    _camTmp.position.copy(f.pos); _camTmp.lookAt(f.look); _camTmp.updateMatrixWorld(true);
    const worst = Math.max(...['bix', 'brutus'].map((w) => Math.abs(headWorld(CHARS[w]).project(_camTmp).x)));
    if (worst <= 0.8) return;
    width *= 1.15;
    const g = frameShot(mid, width, yaw, 0.35, 0.08, 36); f.pos.copy(g.pos); f.look.copy(g.look);
  }
}
function clearYaw(subject, onHead, s0, s1, width, yaw, py, hf, fov, aimMid = false, tNow = s0, faceYaw = null, faceLim = 9) {
  const who = subject.name, oth = OTHER[who];
  const ty = onHead ? headWorld(subject).y : bodyCenter(subject).y, fy = headWorld(subject).y;   // same aim as the real shot
  const times = [0.05, 0.3, 0.55, 0.8, 0.97].map((k) => s0 + k * Math.max(s1 - s0, 0.2));
  const parts = times.map((tt) => partsAt(oth, tt));
  placeCharacter(oth, tNow); CHARS[oth].root.updateMatrixWorld(true);   // put them back as they are now (full pose)
  let best = 0, bestHits = 99;
  for (const off of [0, 0.25, -0.25, 0.45, -0.45, 0.8, -0.8, 1.15, -1.15]) {
    if (faceYaw !== null && Math.abs(wrapA(yaw + off - faceYaw)) > faceLim) continue;   // would show a profile
    let hits = 0;
    times.forEach((tt, k) => {
      const [sx, sz] = placeAt(who, tt), [ox, oz] = placeAt(oth, tt);
      const aim = aimMid ? new THREE.Vector3((sx + ox) / 2, 1.0, (sz + oz) / 2) : new THREE.Vector3(sx, ty, sz);
      const fs = frameShot(aim, width, yaw + off, py, hf, fov), cam = fs.pos;
      if (cam.x < -4.85 || cam.x > 4.85) hits += 0.5;            // would be pushed into a wall
      if (blocked(cam, fs.look, fov, new THREE.Vector3(sx, fy, sz), parts[k])) hits++;
    });
    if (hits < bestHits) { best = off; bestHits = hits; }
    if (hits === 0) break;
  }
  return [best, bestHits];
}

let DEBUG_SHOT = "", DEBUG_EXTRA = null;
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
  // big reactions: wide-angle lens, low and close (exaggerated perspective), for the first ~1.3 s
  if (li >= 0 && !ln.shot && (ln.emo === 'shocked' || ln.emo === 'angry') && (li + variant) % 2 === 0 && t - start < 1.3) shot = 'hero';
  // a touch between the two is the joke: both in frame from the wind-up to the reaction
  const touch = li >= 0 && PLAN.contacts.find((c) => t - c.t > -0.85 && t - c.t < 1.1);
  if (touch) { shot = 'contact'; s0 = touch.t - 0.85; s1 = touch.t + 1.1; }
  // long lines get sub-cuts every ~2.2 s: speaker -> listener's reaction -> speaker from another angle
  if (li >= 0 && !ln.shot && !touch && end - start > 3.0) {
    // an odd number of parts: the line always ends on the speaker (the punchline is never on the listener's face)
    let n = Math.max(2, Math.round((end - start) / 2.2)); if (n % 2 === 0) n += 1;
    const part = Math.min(n - 1, Math.floor((t - start) / ((end - start) / n)));
    s0 = start + part * (end - start) / n; s1 = s0 + (end - start) / n;
    if (part % 2 === 1) { shot = 'close'; subject = listener; }
    else if (part > 0) shot = shot === 'close' ? 'medium' : 'close';
  }
  // face shots of someone turned away from the lens show only the back of the head:
  // cut to the other character's reaction if they face us, otherwise pull back to a medium shot
  const facesUs = (c) => Math.cos(c.root.rotation.y) > -0.15;
  if ((shot === 'close' || shot === 'hero' || shot === 'low') && !facesUs(subject)) {
    const other = subject === speaker ? listener : speaker;
    if (facesUs(other)) { subject = other; if (shot === 'hero') shot = 'close'; } else shot = 'medium';
  }
  const p = ease((t - s0) / Math.max(s1 - s0, 0.5));
  const yawBase = [0, 0.28, -0.22, 0.15, -0.3][(Math.max(li, 0) + 2 * variant + (subject === listener ? 1 : 0)) % 5];
  const yaw = (variant ? -1 : 1) * yawBase + 0.05 * Math.sin(t * 0.35);
  let h = headWorld(subject);
  const tilt = subject.hips.rotation.x;
  // someone walking: never a tight close-up (arms swing into the lens); pull back so the move reads
  const ws = PLAN[subject.name].segs[segIndex(subject.name, t)];
  if (ws.act === 'walk' && t < ws.mv.t1 && (shot === 'close' || shot === 'low')) shot = 'medium';
  // someone running somewhere: the whole set, so the run (and the chase) reads; the lens follows the runner
  const runner = ['bix', 'brutus'].map((w) => PLAN[w].segs[segIndex(w, t)]).find((g) => g.mv && g.mv.run || g.mv && g.mv.follow);
  if (runner && !touch && t < runner.mv.t1 + 0.3) shot = 'run';
  if (tilt > 0.6 && shot !== 'wide') shot = 'side';          // push-up / plank: profile at floor level
  if (tilt < -0.6 && shot !== 'two' && shot !== 'wide') shot = 'top';   // lying on the back
  if (shot === 'two') {   // far apart, or one far behind the other: a two-shot reads badly, frame the speaker
    const A = placeAt('bix', (s0 + s1) / 2), B = placeAt('brutus', (s0 + s1) / 2);
    if (Math.abs(A[0] - B[0]) > 3.2 || Math.abs(A[1] - B[1]) > 1.5) shot = 'medium';
  }
  let f;
  // single-subject shots: [aim at head?, width, yaw multiplier, camera height, head offset, lens]
  const SINGLE = {
    close: [true, 1.5 - 0.15 * p, 1, 0.05, -0.12, 30],     // face in the upper third, above the captions
    hero: [true, 1.45 - 0.12 * p, 1.4, -0.22, -0.12, 56],      // slightly low, face above the captions
    medium: [false, (ws.act === 'walk' ? 2.8 : 2.1) - 0.25 * p, 1, 0.15, 0.05, 34],
    low: [false, 2.0 - 0.2 * p, 1, -0.75, 0.08, 40],
  };
  switch (shot) {
    case 'close': case 'hero': case 'medium': case 'low': {
      const [onHead, width, mul, py, hf, fov] = SINGLE[shot];
      // blocky faces are a flat front plane: seen from more than ~45 deg they read as a profile (one eye at the edge).
      // Aim the lens at where the subject's FACE points over this shot (body + head turn), not at the set's front.
      const lim = shot === 'medium' ? 0.95 : 0.7;
      const pick = (subj) => {
        const fy = faceYawOver(subj, s0, s1, t);
        // the lens stays on the audience's side of the set (never behind the back wall or inside a building)
        const base = clamp(fy + clamp(yaw * mul - fy, -lim * 0.6, lim * 0.6), -1.2, 1.2);
        if (Math.abs(wrapA(base - fy)) > lim) return [base, 0, 99];     // that face points into the set: no shot
        const [off, hits] = clearYaw(subj, onHead, s0, s1, width, base, py, hf, fov, false, t, fy, lim);
        return [base, off, hits];
      };
      let [base, off, hits] = pick(subject);
      if (hits >= 2) {   // no clear angle on that face: show the other one (their reaction) if that is cleaner
        const other = subject === speaker ? listener : speaker;
        const alt = pick(other);
        if (alt[2] < hits) { subject = other; h = headWorld(subject); [base, off, hits] = alt; }
      }
      if (hits >= 99) {   // neither face can be seen from the front of the set: show both of them
        const a = CHARS.bix.root.position, b = CHARS.brutus.root.position;
        const mid = a.clone().add(b).multiplyScalar(0.5); mid.y = 1.0;
        const wd = Math.min(Math.abs(a.x - b.x) + 2.2, 6.0);
        f = frameShot(mid, wd, yaw * 0.6, 0.35, 0.08, 36); keepBothInFrame(f, mid, wd, yaw * 0.6);
        shot = 'two'; DEBUG_EXTRA = [base, 0, hits, s0, s1, f.pos.x, f.pos.z]; break;
      }
      f = frameShot(onHead ? h.clone() : bodyCenter(subject), width, base + off, py, hf, fov);
      keepHeadInFrame(f, subject);
      DEBUG_EXTRA = [base, off, hits, s0, s1, f.pos.x, f.pos.z]; break;
    }
    case 'top': {
      // centred between the chest and the head (the face is the point of the shot, not the belly)
      // aimed nearer the belly than the face, so the head sits in the upper part of the frame, above the captions
      const look = bodyCenter(subject).multiplyScalar(0.75).add(h.clone().multiplyScalar(0.25));
      const away = Math.sign(subject.root.position.x - (subject === speaker ? listener : speaker).root.position.x) || 1;
      // from above, leaning away from the other character so they never stand between us and the face
      // steep, from the feet side: the face reads upright and the chest does not hide the chin
      const feet = bodyCenter(subject).sub(h).setY(0); if (feet.lengthSq() < 1e-4) feet.set(0, 0, 1); feet.normalize();
      const pos = look.clone().add(new THREE.Vector3(0.45 * away + 0.7 * feet.x, 3.9 - 0.3 * p, 0.7 * feet.z + 0.35));
      f = { pos, look: look.add(new THREE.Vector3(0, 0, -0.2)), fov: 40 }; break;
    }
    case 'side': {   // lying / push-up: frame the whole body, from the hips to the head
      const mid = bodyCenter(subject).add(h).multiplyScalar(0.5);
      f = frameShot(mid.add(new THREE.Vector3(0, 0.1, 0)), 3.3 - 0.3 * p, yaw * 0.4, 0.25, 0.06, 34); break;
    }
    case 'contact': {   // tight two-shot at hand height, slightly from the front of the pair
      const a = CHARS.bix.root.position, b = CHARS.brutus.root.position;
      const mid = a.clone().add(b).multiplyScalar(0.5); mid.y = 1.05;
      f = frameShot(mid, Math.abs(a.x - b.x) + 1.7 - 0.15 * p, yaw * 0.5, 0.25, 0.1, 36); break;
    }
    case 'wide':
      f = frameShot(new THREE.Vector3(-0.3, 0.9, -0.6), 6.5 - 0.5 * p, yaw, 0.6, 0.1, 40); break;
    case 'run': {   // wide and a bit high, aimed between the set's centre and the runners
      const a = CHARS.bix.root.position, b = CHARS.brutus.root.position;
      const aim = new THREE.Vector3((a.x + b.x) * 0.3 - 0.1, 0.9, (a.z + b.z) * 0.3 - 0.2);
      f = frameShot(aim, 5.6, yaw * 0.5, 0.8, 0.1, 40); break;
    }
    default: { // two-shot: both bodies in frame
      const a = CHARS.bix.root.position, b = CHARS.brutus.root.position;
      const mid = a.clone().add(b).multiplyScalar(0.5); mid.y = 1.0;
      const spread = Math.abs(a.x - b.x);
      if (spread > 3.2) { f = frameShot(bodyCenter(subject), 2.3 - 0.25 * p, yaw, 0.2, 0.12, 34); break; }
      const width = spread + 2.0 - 0.2 * p;
      // the one further back must not be hidden behind the one in front
      const back = a.z < b.z ? CHARS.bix : CHARS.brutus;
      const off = Math.abs(a.z - b.z) > 0.6 ? clearYaw(back, false, s0, s1, width, yaw * 0.6, 0.35, 0.08, 36, true, t)[0] : 0;
      f = frameShot(mid, width, yaw * 0.6 + off, 0.35, 0.08, 36);
      keepBothInFrame(f, mid, width, yaw * 0.6 + off);
    }
  }
  if (li >= 0 && (ln.emo === 'shocked' || ln.emo === 'angry') && t - start < 0.3) {
    f.pos.x += 0.03 * Math.sin(t * 90); f.pos.y += 0.03 * Math.cos(t * 75);
  }
  f.pos.y = Math.max(f.pos.y, 0.15);                  // never below the floor
  f.pos.x = clamp(f.pos.x, -4.85, 4.85);              // never behind the side walls
  f.pos.z = Math.max(f.pos.z, -2.8);
  camera.fov = f.fov * (1 - 0.13 * punchAt(t)); camera.updateProjectionMatrix();
  // depth of field: sharp on the subject, background softly blurred (stronger the tighter the shot)
  FOCUS.dist = f.pos.distanceTo(h);
  FOCUS.aperture = { run: 0.0003, contact: 0.0009, close: 0.0034, hero: 0.0026, medium: 0.0016, low: 0.0016, side: 0.0012, top: 0.001, two: 0.0009, wide: 0.0004 }[shot] ?? 0.001;
  DEBUG_SHOT = shot + ":" + subject.name;
  camera.position.copy(f.pos);
  camera.lookAt(f.look);
}

// ------------------------------------------------------------------ post-processing
const FOCUS = { dist: 3, aperture: 0.001 };
const composer = new EffectComposer(renderer);
composer.setPixelRatio(1);
composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
const bokeh = new BokehPass(scene, camera, { focus: 3, aperture: 0.001, maxblur: 0.007 });
// the stock bokeh shader takes 41 texture taps per pixel (60 % of a frame in software GL); our blur radius is only a
// few pixels, so 13 taps (centre + two rings) look the same at a third of the cost
bokeh.materialBokeh.fragmentShader = `#include <common>
varying vec2 vUv; uniform sampler2D tColor; uniform sampler2D tDepth;
uniform float maxblur; uniform float aperture; uniform float nearClip; uniform float farClip; uniform float focus; uniform float aspect;
#include <packing>
void main() {
  float viewZ = perspectiveDepthToViewZ(unpackRGBAToDepth(texture2D(tDepth, vUv)), nearClip, farClip);
  vec2 b = vec2(clamp((focus + viewZ) * aperture, -maxblur, maxblur)) * vec2(1.0, aspect);
  vec4 col = texture2D(tColor, vUv) * 1.0;
  col += texture2D(tColor, vUv + vec2( 0.40,  0.00) * b) + texture2D(tColor, vUv + vec2(-0.40,  0.00) * b);
  col += texture2D(tColor, vUv + vec2( 0.20,  0.35) * b) + texture2D(tColor, vUv + vec2(-0.20, -0.35) * b);
  col += texture2D(tColor, vUv + vec2(-0.20,  0.35) * b) + texture2D(tColor, vUv + vec2( 0.20, -0.35) * b);
  col += texture2D(tColor, vUv + vec2( 0.00,  0.20) * b) + texture2D(tColor, vUv + vec2( 0.00, -0.20) * b);
  col += texture2D(tColor, vUv + vec2( 0.17,  0.10) * b) + texture2D(tColor, vUv + vec2(-0.17, -0.10) * b);
  col += texture2D(tColor, vUv + vec2(-0.17,  0.10) * b) + texture2D(tColor, vUv + vec2( 0.17, -0.10) * b);
  gl_FragColor = vec4(col.rgb / 13.0, 1.0);
}`;
bokeh.materialBokeh.needsUpdate = true;
composer.addPass(bokeh);
composer.addPass(new OutputPass());
// colour grade: a touch more saturation and contrast + soft vignette (the punchy "cartoon" look)
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, sat: { value: 1.12 }, con: { value: 1.05 }, vig: { value: 0.22 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float sat, con, vig; varying vec2 vUv;
    void main(){ vec4 c = texture2D(tDiffuse, vUv); float l = dot(c.rgb, vec3(0.299, 0.587, 0.114));
      c.rgb = mix(vec3(l), c.rgb, sat); c.rgb = (c.rgb - 0.5) * con + 0.5;
      vec2 d = (vUv - 0.5) * vec2(0.75, 1.0); c.rgb *= 1.0 - vig * smoothstep(0.3, 0.75, length(d));
      gl_FragColor = vec4(clamp(c.rgb, 0.0, 1.0), 1.0); }`,
});
composer.addPass(grade);

// a free-standing set piece (lamp post, bench, plant...) between the lens and a face is moved out of the shot for
// that frame, the way a film crew "cheats" the set: never a wall, the floor or anything hanging (awnings, signs)
const _ray = new THREE.Raycaster(), _hidden = [];
function setPiece(o) { while (o.parent && o.parent !== set) o = o.parent; return o.parent === set ? o : null; }
function hideOccluders() {
  for (const o of _hidden) o.visible = true;
  _hidden.length = 0;
  const cam = camera.position, box3 = new THREE.Box3(), sz = new THREE.Vector3();
  const grounded = (o) => { box3.setFromObject(o); box3.getSize(sz); return box3.min.y < 0.3 && Math.max(sz.x, sz.y, sz.z) < 3.6; };
  const hide = (o) => { if (o.visible) { o.visible = false; _hidden.push(o); } };
  for (const c of Object.values(CHARS)) {
    if (!c.root.visible) continue;
    const h = headWorld(c);
    for (const p of [h, h.clone().add(new THREE.Vector3(0, -0.28, 0))]) {
      const dir = p.clone().sub(cam), dist = dir.length();
      _ray.set(cam, dir.normalize()); _ray.far = dist - 0.3;
      for (const hit of _ray.intersectObject(set, true)) {
        const piece = setPiece(hit.object);
        if (!piece || !piece.visible || !grounded(piece)) continue;
        hide(piece);
        // the rest of the same prop (the lamp on top of its post): direct set pieces standing at the same spot
        const c0 = box3.setFromObject(piece).getCenter(new THREE.Vector3());
        for (const o of set.children) {
          if (o === piece || !o.visible || !o.isMesh) continue;
          const c1 = new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3());
          if (Math.hypot(c1.x - c0.x, c1.z - c0.z) < 0.3) { new THREE.Box3().setFromObject(o).getSize(sz); if (Math.max(sz.x, sz.z) < 1.2) hide(o); }
        }
      }
    }
  }
}

window.loadTimeline = (tl) => { TL = tl; buildSet(TL.set || 'apartment'); buildPlan(); return true; };
// pose the whole world at time t (no drawing): used by renderFrame and by the Blender export
window.poseFrame = (t) => {
  placeCharacter('bix', t);
  placeCharacter('brutus', t); if (window.debugHide) CHARS[window.debugHide].root.visible = false;
  scene.updateMatrixWorld(true);
  cameraAt(t);
  scene.updateMatrixWorld(true);
  applyContacts(t);                 // hands on targets (after the camera's look-ahead re-posed bodies)
  scene.updateMatrixWorld(true);
  camera.updateMatrixWorld(true);
  // set pieces between a low camera and the actors (the street curb) would fill the bottom of the frame: drop them
  for (const o of SET.hideBehind || []) o.mesh.visible = camera.position.z < o.z - 0.25;
  hideOccluders();
  placeEmotes(t);
  placeDust(t);
};
window.renderFrame = (t) => {
  window.poseFrame(t);
  bokeh.uniforms.focus.value = FOCUS.dist;
  bokeh.uniforms.aperture.value = FOCUS.aperture;
  composer.render();
  return canvas.toDataURL('image/jpeg', 0.92);
};
await document.fonts.load('900 100px "Inter Display"').catch(() => {});
window.debugPlan = () => PLAN;
// the live objects, for exporters (tools/blender)
window.worldRefs = () => ({ THREE, scene, camera, CHARS, FOCUS });
window.planSummary = () => ({ contacts: PLAN.contacts.map((c) => ({ kind: c.kind, init: c.init, t: +c.t.toFixed(3) })) });
window.debugState = () => ({ camPos: camera.position.toArray().map((v) => +v.toFixed(2)), hands: CHARS.brutus.arms.map((a) => a.hand.getWorldPosition(new THREE.Vector3()).toArray().map((v) => +v.toFixed(2))), bhead: CHARS.brutus.head.getWorldPosition(new THREE.Vector3()).toArray().map((v) => +v.toFixed(2)), cam: DEBUG_SHOT, x: DEBUG_EXTRA && DEBUG_EXTRA.map((v) => +(+v).toFixed(2)), bix: [CHARS.bix.root.position.x, CHARS.bix.root.position.z, CHARS.bix.root.rotation.y].map((v) => +v.toFixed(2)), brutus: [CHARS.brutus.root.position.x, CHARS.brutus.root.position.z, CHARS.brutus.root.rotation.y].map((v) => +v.toFixed(2)) });
window.ready = true;
// debug: times where the two bodies' meshes interpenetrate (used by tests, not by rendering):
// samples points on every box of one body and tests them against every box of the other (exact for boxes)
window.debugOverlap = (step = 0.1, from = 0, to = 1e9) => {
  const out = [];
  const parts = (c) => { const a = []; c.root.traverse((o) => { if (o.isMesh && o.visible && o.geometry && o.geometry.type === 'BoxGeometry' && o.material && !o.material.side) a.push(o); }); return a; };
  const B = parts(CHARS.bix), R = parts(CHARS.brutus);
  const samples = (m) => {
    const p = m.geometry.parameters, pts = [];
    for (const x of [-0.5, 0, 0.5]) for (const y of [-0.5, 0, 0.5]) for (const z of [-0.5, 0, 0.5]) pts.push(new THREE.Vector3(x * p.width, y * p.height, z * p.depth));
    return pts;
  };
  const inv = new THREE.Matrix4(), v = new THREE.Vector3();
  const test = (A, Bs) => {
    let n = 0, worst = 0, names = new Set();
    for (const m of A) {
      const pts = samples(m).map((q) => q.applyMatrix4(m.matrixWorld));
      for (const o of Bs) {
        inv.copy(o.matrixWorld).invert();
        const p = o.geometry.parameters;
        for (const q of pts) {
          v.copy(q).applyMatrix4(inv);
          const dx = p.width / 2 - Math.abs(v.x), dy = p.height / 2 - Math.abs(v.y), dz = p.depth / 2 - Math.abs(v.z);
          const d = Math.min(dx, dy, dz);
          if (d > 0.03) { n++; if (d > worst) { worst = d; window.__worstPair = [m.geometry.parameters, o.geometry.parameters, m.parent && m.parent.name, o.parent && o.parent.name]; } }
        }
      }
    }
    return [n, worst];
  };
  for (let t = from; t < Math.min(TL.total, to); t += step) {
    placeCharacter('bix', t); placeCharacter('brutus', t);
    scene.updateMatrixWorld(true); applyContacts(t); scene.updateMatrixWorld(true);
    const [n1, w1] = test(B, R), [n2, w2] = test(R, B);
    if (n1 + n2 > 0) out.push([+t.toFixed(2), n1 + n2, +Math.max(w1, w2).toFixed(2), PLAN.bix.segs[segIndex('bix', t)].act, PLAN.brutus.segs[segIndex('brutus', t)].act]);
  }
  return out;
};
window.debugPos = (t) => {
  placeCharacter('bix', t); placeCharacter('brutus', t); scene.updateMatrixWorld(true); applyContacts(t); scene.updateMatrixWorld(true);
  const r = (c) => [c.root.position.x, c.root.position.z, c.root.rotation.y].map((v) => +v.toFixed(2));
  const w = (o) => o.getWorldPosition(new THREE.Vector3()).toArray().map((v) => +v.toFixed(2));
  return { bixHead: w(CHARS.bix.head), brSh: CHARS.brutus.arms.map((a) => w(a.sh)), bix: r(CHARS.bix), brutus: r(CHARS.brutus), bixHands: CHARS.bix.arms.map((a) => w(a.hand)), brHands: CHARS.brutus.arms.map((a) => w(a.hand)) };
};
// debug: framing check per sampled time (used by tests, not by rendering). For the shot the camera picked:
// face angle to the lens, head position in the frame (cut at the top / off the sides), a hand in front of the face.
// Returns [t, shot, subject, reason, value] for every failing sample.
window.debugFrames = (step = 0.1, from = 0, to = 1e9) => {
  const out = [];
  const v = new THREE.Vector3(), q = new THREE.Quaternion();
  const ndc = (p) => p.clone().project(camera);
  for (let t = from; t < Math.min(TL.total, to); t += step) {
    placeCharacter('bix', t); placeCharacter('brutus', t); scene.updateMatrixWorld(true);
    cameraAt(t); scene.updateMatrixWorld(true); applyContacts(t); scene.updateMatrixWorld(true); camera.updateMatrixWorld(true);
    const [shot, name] = DEBUG_SHOT.split(':');
    const tt = +t.toFixed(2);
    const check = (c, single) => {
      const hp = c.head.getWorldPosition(new THREE.Vector3());
      const hs = c.head.geometry.parameters.height;
      c.head.getWorldQuaternion(q);
      const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(q).setY(0).normalize();
      const toCam = camera.position.clone().sub(hp).setY(0).normalize();
      const ang = THREE.MathUtils.radToDeg(Math.acos(clamp(fwd.dot(toCam), -1, 1)));
      const lim = { close: 55, hero: 55, low: 60, medium: 70, contact: 95, two: 95 }[shot];
      if (lim && (single || ang > 100) && ang > lim) out.push([tt, shot, c.name, 'face_angle', Math.round(ang)]);
      const up = new THREE.Vector3(0, 1, 0).applyQuaternion(q);
      const top = ndc(hp.clone().addScaledVector(up, hs / 2 + 0.14)), mid = ndc(hp);
      if (top.y > 1.0) out.push([tt, shot, c.name, 'head_cut_top', +top.y.toFixed(2)]);
      if (Math.abs(mid.x) > 0.92 || mid.y < -0.85) out.push([tt, shot, c.name, 'head_off_frame', +mid.x.toFixed(2)]);
      if (single && (shot === 'close' || shot === 'hero' || shot === 'low' || shot === 'medium')) {
        // any hand (own or the other's) in front of the face, overlapping it on screen
        const dFace = camera.position.distanceTo(hp);
        for (const o of ['bix', 'brutus']) for (const a of CHARS[o].arms) {
          const hw = a.hand.getWorldPosition(new THREE.Vector3());
          const dh = camera.position.distanceTo(hw);
          if (dh > dFace - 0.12) continue;
          const pf = ndc(hp), ph = ndc(hw);
          const rf = 0.9 * hs / dFace, rh = 0.12 / dh;          // rough screen radii (tan of half fov ~0.3)
          const dx = (pf.x - ph.x) * (W / H), dy = pf.y - ph.y;
          if (Math.hypot(dx, dy) < (rf + rh) * 1.2) out.push([tt, shot, c.name, o === c.name ? 'own_hand_on_face' : 'other_hand_on_face', +Math.hypot(dx, dy).toFixed(2)]);
        }
      }
    };
    const single = ['close', 'hero', 'low', 'medium'].includes(shot);
    if (single) check(CHARS[name], true);
    else if (shot === 'top' || shot === 'side') {   // lying / push-up: the head must be well inside the frame
      const m = ndc(CHARS[name].head.getWorldPosition(new THREE.Vector3()));
      if (Math.abs(m.x) > 0.75 || Math.abs(m.y) > 0.8) out.push([tt, shot, name, 'head_off_frame', +Math.max(Math.abs(m.x), Math.abs(m.y)).toFixed(2)]);
    }
    else if (shot !== 'wide' && shot !== 'run') { check(CHARS.bix, false); check(CHARS.brutus, false); }
  }
  return out;
};
