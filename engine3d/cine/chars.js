// Stylized "cinema" Bix & Brutus: rounded bodies, painted faces on a curved cap, ink outline.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const outlineMats = {};
export function outlineMat(width) {   // inverted hull pushed along the normal: a soft ink line around the silhouette
  if (outlineMats[width]) return outlineMats[width];
  const m = new THREE.MeshBasicMaterial({ color: 0x1b120e, side: THREE.BackSide });
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\n transformed += normalize(normal) * ${width.toFixed(4)};`);
  };
  return (outlineMats[width] = m);
}

export function std(color, rough = 0.75, extra = {}) {
  return new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0, ...extra });
}

function part(parent, geo, material, x = 0, y = 0, z = 0, ink = 0.012) {
  const m = new THREE.Mesh(geo, material);
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  parent.add(m);
  if (ink) { const o = new THREE.Mesh(geo, outlineMat(ink)); o.castShadow = false; m.add(o); }
  return m;
}
const grp = (parent, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g; };
const sph = (r, ws = 32, hs = 24) => new THREE.SphereGeometry(r, ws, hs);
const cap = (r, len) => new THREE.CapsuleGeometry(r, len, 8, 20);

// ------------------------------------------------------------------ painted face
export function drawFace(g, who, emo, mouth, blink, look) {
  const S = 1024;
  g.clearRect(0, 0, S, S);
  const bix = who === 'bix';
  const eyeY = 420, ex = [322, 702], er = bix ? 118 : 96;
  // cheeks
  g.fillStyle = bix ? 'rgba(235,120,110,0.28)' : 'rgba(200,90,70,0.22)';
  for (const x of [200, 824]) { g.beginPath(); g.ellipse(x, 620, 80, 50, 0, 0, 7); g.fill(); }
  if (bix) {   // tired bags under the eyes
    g.strokeStyle = 'rgba(120,70,90,0.35)'; g.lineWidth = 12; g.lineCap = 'round';
    for (const x of ex) { g.beginPath(); g.arc(x, eyeY + 30, er * 0.95, 0.2 * Math.PI, 0.8 * Math.PI); g.stroke(); }
  }
  for (let i = 0; i < 2; i++) {
    const x = ex[i], wide = emo === 'shocked' ? 1.22 : 1;
    const rx = er * wide, ry = er * 1.12 * wide;
    g.fillStyle = '#fbf7f2'; g.beginPath(); g.ellipse(x, eyeY, rx, ry, 0, 0, 7); g.fill();
    g.strokeStyle = '#2a1a14'; g.lineWidth = 9; g.stroke();
    g.save(); g.beginPath(); g.ellipse(x, eyeY, rx, ry, 0, 0, 7); g.clip();
    const px = x + look * 40 + (i ? -10 : 10), pr = emo === 'shocked' ? 40 : 62;
    const grad = g.createRadialGradient(px, eyeY + 8, 4, px, eyeY + 8, pr);
    grad.addColorStop(0, bix ? '#5b3a22' : '#2f5b7a'); grad.addColorStop(0.75, bix ? '#3a2416' : '#1d3a52'); grad.addColorStop(1, '#120a06');
    g.fillStyle = grad; g.beginPath(); g.arc(px, eyeY + 8, pr, 0, 7); g.fill();
    g.fillStyle = '#0b0605'; g.beginPath(); g.arc(px, eyeY + 8, pr * 0.45, 0, 7); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(px + pr * 0.35, eyeY - pr * 0.25, pr * 0.28, 0, 7); g.fill();
    g.beginPath(); g.arc(px - pr * 0.3, eyeY + pr * 0.4, pr * 0.12, 0, 7); g.fill();
    // eyelid
    let lid = bix ? ({ neutral: 0.42, happy: 0.35, angry: 0.4, sad: 0.5, shocked: 0.02, smug: 0.5 }[emo] ?? 0.42) : ({ angry: 0.22, smug: 0.3, happy: 0.12 }[emo] ?? 0.05);
    if (blink) lid = 1;
    if (lid > 0.01) {
      const top = eyeY - ry - 4, h = (ry * 2 + 8) * lid;
      g.fillStyle = bix ? '#f0c8a6' : '#c98a5e';
      g.beginPath(); g.ellipse(x, top + h / 2, rx + 6, h / 2 + 2, 0, 0, 7); g.rect(x - rx - 8, top - 40, rx * 2 + 16, 40 + h / 2); g.fill();
      g.strokeStyle = '#2a1a14'; g.lineWidth = 10; g.beginPath(); g.moveTo(x - rx - 4, top + h); g.quadraticCurveTo(x, top + h + 10, x + rx + 4, top + h); g.stroke();
    }
    g.restore();
  }
  // brows
  g.fillStyle = bix ? '#3b2416' : '#2a1d14';
  const by = emo === 'shocked' ? 210 : bix ? 262 : 280;
  for (let i = 0; i < 2; i++) {
    const side = i ? 1 : -1;
    g.save(); g.translate(ex[i], by);
    let a = bix ? -0.08 * side : 0;
    if (emo === 'angry' || (!bix && emo !== 'sad' && emo !== 'shocked')) a = 0.32 * side;
    if (emo === 'sad') a = -0.32 * side;
    if (emo === 'smug') a = i ? -0.25 : 0.1;
    g.rotate(a);
    const w = bix ? 170 : 200, h = bix ? 34 : 50;
    g.beginPath(); g.ellipse(0, 0, w / 2, h / 2, 0, 0, 7); g.fill();
    g.restore();
  }
  // mouth
  const mx = 512, my = 760, m = Math.max(0, Math.min(1, mouth));
  g.lineCap = 'round'; g.strokeStyle = '#3a1712';
  if (m < 0.06) {
    g.lineWidth = 16; g.beginPath();
    if (emo === 'happy') g.arc(mx, my - 70, 110, 0.22 * Math.PI, 0.78 * Math.PI);
    else if (emo === 'smug') { g.moveTo(mx - 90, my + 6); g.quadraticCurveTo(mx + 30, my + 20, mx + 100, my - 30); }
    else if (emo === 'sad' || emo === 'angry') g.arc(mx, my + 80, 90, 1.27 * Math.PI, 1.73 * Math.PI);
    else if (emo === 'shocked') g.ellipse(mx, my, 34, 46, 0, 0, 7);
    else { g.moveTo(mx - 70, my); g.quadraticCurveTo(mx, my + 14, mx + 70, my - 4); }
    g.stroke();
  } else {
    const grin = emo === 'happy' || (!bix && emo !== 'sad' && emo !== 'shocked');
    const w = (grin ? 140 : 90) + 40 * m, h = 34 + 120 * m;
    g.fillStyle = '#4a1612';
    g.beginPath();
    if (grin) { g.moveTo(mx - w, my - 30); g.quadraticCurveTo(mx, my - 10, mx + w, my - 30); g.ellipse(mx, my - 30, w, h, 0, 0, Math.PI); }
    else g.ellipse(mx, my, w * 0.75, h * 0.7, 0, 0, 7);
    g.fill(); g.lineWidth = 10; g.stroke();
    g.save(); g.clip();
    g.fillStyle = '#fffaf3'; g.fillRect(mx - w, my - h - 40, w * 2, grin ? 46 : 30 + h * 0.18);
    g.fillStyle = '#d9555f'; g.beginPath(); g.ellipse(mx, my + h * 0.6, w * 0.6, h * 0.4, 0, 0, 7); g.fill();
    g.restore();
  }
  if (!bix) {   // chin cleft + stubble shadow
    g.fillStyle = 'rgba(60,40,30,0.18)'; g.beginPath(); g.ellipse(mx, 880, 230, 110, 0, 0, Math.PI); g.fill();
  }
}

// ------------------------------------------------------------------ builder
const SPEC = {
  bix: { skin: 0xf2c6a2, hoodie: 0xe0a23a, hoodieDark: 0xb97d22, pants: 0x6f7480, shoe: 0x5b8fd6, hair: 0x3d2517, headR: 0.3 },
  brutus: { skin: 0xc98a5e, tank: 0xd8342c, shorts: 0x23252b, shoe: 0xf4f4f2, hair: 0x2a1b12, band: 0xf2f2f0, headR: 0.21 },
};

export function buildCharacter(scene, who) {
  const s = SPEC[who], bix = who === 'bix';
  const c = { who, s, root: grp(scene) };
  const skin = std(s.skin, 0.55);
  c.hips = grp(c.root, 0, bix ? 0.5 : 0.62, 0);
  // legs: hip joint -> thigh -> knee -> shin -> foot
  c.legs = [-1, 1].map((side) => {
    const hip = grp(c.hips, side * (bix ? 0.13 : 0.15), 0, 0);
    const thighLen = bix ? 0.22 : 0.26, r = bix ? 0.085 : 0.07;
    part(hip, cap(r, thighLen), std(bix ? s.pants : s.skin, bix ? 0.9 : 0.55), 0, -thighLen / 2 - 0.02, 0);
    if (!bix) part(hip, cap(0.1, 0.12), std(s.shorts, 0.85), 0, -0.07, 0);
    const knee = grp(hip, 0, -thighLen - 0.04, 0);
    part(knee, cap(r * 0.92, thighLen * 0.9), std(bix ? s.pants : s.skin, bix ? 0.9 : 0.55), 0, -thighLen * 0.45, 0);
    if (!bix) part(knee, cap(0.075, 0.05), std(0xf7f7f7, 0.9), 0, -thighLen * 0.8, 0);   // socks
    const foot = grp(knee, 0, -thighLen * 0.95 - 0.05, 0);
    part(foot, new RoundedBoxGeometry(bix ? 0.2 : 0.24, 0.1, bix ? 0.32 : 0.36, 3, 0.045), std(s.shoe, 0.6), 0, 0, 0.06);
    if (!bix) part(foot, new RoundedBoxGeometry(0.245, 0.035, 0.365, 2, 0.015), std(0xdc3b33, 0.6), 0, -0.04, 0.06, 0);
    return { hip, knee, foot };
  });
  c.torso = grp(c.hips, 0, 0, 0);
  if (bix) {
    part(c.torso, new RoundedBoxGeometry(0.6, 0.56, 0.42, 5, 0.17), std(s.hoodie, 0.92), 0, 0.27, 0);
    part(c.torso, new RoundedBoxGeometry(0.4, 0.15, 0.06, 3, 0.03), std(s.hoodieDark, 0.95), 0, 0.14, 0.205, 0.006);   // pocket
    for (const x of [-0.07, 0.07]) part(c.torso, cap(0.012, 0.14), std(0xf6f1e6, 0.8), x, 0.42, 0.22, 0);              // strings
    const hood = part(c.torso, new THREE.TorusGeometry(0.2, 0.075, 12, 28), std(s.hoodie, 0.92), 0, 0.56, -0.05);
    hood.rotation.x = Math.PI / 2 - 0.25;
  } else {
    // V-shaped torso: a lathe profile (narrow waist, wide chest), flattened front-to-back
    const prof = [[0.0, 0.0], [0.25, 0.0], [0.28, 0.12], [0.33, 0.28], [0.43, 0.46], [0.47, 0.6], [0.44, 0.7], [0.32, 0.78], [0.16, 0.82], [0.0, 0.83]]
      .map(([r, y]) => new THREE.Vector2(r, y));
    const tank = part(c.torso, new THREE.LatheGeometry(prof, 40), std(s.tank, 0.82), 0, 0, 0);
    tank.scale.set(1.12, 1, 0.66);
    for (const side of [-1, 1]) {   // pecs pushing the tank top forward
      const pec = part(c.torso, sph(0.2, 28, 20), std(s.tank, 0.82), side * 0.19, 0.6, 0.14, 0.008); pec.scale.set(1.05, 0.7, 0.55);
    }
    part(c.torso, sph(0.2), skin, 0, 0.8, -0.02, 0.008).scale.set(2.3, 0.55, 1.0);        // traps
    const nl = part(c.torso, new THREE.CircleGeometry(0.15, 24, 0, Math.PI), skin, 0, 0.82, 0.25, 0); nl.rotation.set(Math.PI + 0.35, 0, 0); nl.scale.set(1.2, 0.9, 1);  // neckline
    part(c.torso, new THREE.TorusGeometry(0.3, 0.025, 8, 40, Math.PI), std(0x1b1b1f, 0.8), 0, 0.02, 0, 0.004).rotation.x = Math.PI / 2;
  }
  c.neck = grp(c.torso, 0, bix ? 0.56 : 0.86, 0);
  if (!bix) part(c.neck, cap(0.085, 0.06), skin, 0, 0.03, 0);
  c.head = grp(c.neck, 0, s.headR * (bix ? 0.95 : 1.05), 0);
  const skull = part(c.head, sph(s.headR, 48, 36), skin, 0, 0, 0, 0.01);
  skull.scale.set(bix ? 1.0 : 1.08, bix ? 0.93 : 1.0, bix ? 0.95 : 0.98);
  // face: painted canvas on a spherical cap that follows the skull's shape
  c.faceCanvas = document.createElement('canvas'); c.faceCanvas.width = c.faceCanvas.height = 1024;
  c.faceCtx = c.faceCanvas.getContext('2d');
  c.faceTex = new THREE.CanvasTexture(c.faceCanvas); c.faceTex.colorSpace = THREE.SRGBColorSpace; c.faceTex.anisotropy = 4;
  const L = 1.9;
  const faceGeo = new THREE.SphereGeometry(s.headR * 1.006, 48, 32, Math.PI / 2 - L / 2, L, 0.78, 1.42);
  const face = new THREE.Mesh(faceGeo, new THREE.MeshStandardMaterial({ map: c.faceTex, transparent: true, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -2 }));
  face.receiveShadow = true; skull.add(face);
  part(c.head, sph(bix ? 0.034 : 0.03), skin, 0, -0.035, s.headR * 0.96, 0.005).scale.set(1, 0.85, 0.9);   // nose
  for (const side of [-1, 1]) part(c.head, sph(bix ? 0.06 : 0.045), skin, side * s.headR * (bix ? 1.0 : 1.08), 0, 0, 0.006).scale.set(0.5, 1, 0.8);  // ears
  if (bix) {
    const hair = std(s.hair, 0.95);
    const clumps = [[0, 0.2, -0.04, 0.2], [-0.15, 0.17, 0.02, 0.13], [0.15, 0.18, 0.0, 0.14], [0.02, 0.22, 0.12, 0.12], [-0.1, 0.12, -0.18, 0.14], [0.12, 0.12, -0.18, 0.14],
      [-0.23, 0.05, -0.05, 0.1], [0.23, 0.06, -0.05, 0.1], [0.06, 0.25, -0.1, 0.12], [-0.06, 0.2, 0.16, 0.1]];
    for (const [x, y, z, r] of clumps) { const m = part(c.head, sph(r, 20, 14), hair, x, y, z, 0.008); m.scale.set(1, 0.8, 1); }
    for (const [x, z, a] of [[-0.05, 0.05, -0.5], [0.08, -0.02, 0.4], [0.0, -0.12, 0.1]]) {
      const t = part(c.head, new THREE.ConeGeometry(0.05, 0.16, 10), hair, x, 0.33, z, 0.006); t.rotation.z = a;
    }
  } else {
    const buzz = part(c.head, new THREE.SphereGeometry(s.headR * 1.04, 32, 16, 0, Math.PI * 2, 0, 1.0), std(s.hair, 0.95), 0, 0.01, -0.01, 0.006);
    buzz.scale.set(1.08, 1, 0.98);
    const band = part(c.head, new THREE.TorusGeometry(s.headR * 0.8, 0.028, 10, 40), std(s.band, 0.7), 0, 0.13, 0, 0.006);
    band.rotation.x = Math.PI / 2; band.scale.set(1.08, 0.98, 1);
  }
  // arms: shoulder -> upper -> elbow -> fore -> hand
  c.arms = [-1, 1].map((side) => {
    const sh = grp(c.torso, side * (bix ? 0.33 : 0.56), bix ? 0.46 : 0.66, 0);
    const up = bix ? 0.2 : 0.26, r = bix ? 0.07 : 0.11;
    if (!bix) part(sh, sph(0.15), skin, 0, -0.01, 0).scale.set(1, 0.9, 1);           // delts
    part(sh, cap(r, up), bix ? std(s.hoodie, 0.92) : skin, 0, -up / 2 - 0.02, 0);
    if (!bix) part(sh, sph(0.12), skin, 0, -up * 0.55, 0.05).scale.set(1, 1.1, 1);    // biceps
    const elbow = grp(sh, 0, -up - 0.05, 0);
    part(elbow, cap(r * 0.9, up * 0.9), bix ? std(s.hoodie, 0.92) : skin, 0, -up * 0.45, 0);
    if (bix) part(elbow, cap(r * 1.05, 0.02), std(s.hoodieDark, 0.95), 0, -up * 0.9, 0, 0.006);   // cuff
    if (!bix) part(elbow, new THREE.TorusGeometry(0.075, 0.025, 8, 20), std(0xd8342c, 0.7), 0, -up * 0.75, 0, 0.004).rotation.x = Math.PI / 2; // wristband
    const hand = grp(elbow, 0, -up * 0.95 - 0.04, 0);
    part(hand, sph(bix ? 0.07 : 0.095), skin, 0, -0.03, 0, 0.008).scale.set(1, 1.1, 0.85);
    part(hand, cap(bix ? 0.025 : 0.032, 0.05), skin, side * -0.06, -0.01, 0.03, 0.006).rotation.z = side * 0.7;   // thumb
    return { sh, elbow, hand, side };
  });
  c.face = { emo: 'neutral', mouth: 0, blink: false, look: 0 };
  c.setFace = (emo, mouth = 0, blink = false, look = 0) => {
    drawFace(c.faceCtx, who, emo, mouth, blink, look); c.faceTex.needsUpdate = true;
  };
  c.setFace('neutral');
  return c;
}

// pose: angles in radians. arms: [shoulderX, shoulderZ, elbowX] per side (L,R); legs: [hipX, kneeX]
export function pose(c, p = {}) {
  const d = (v, k) => (v === undefined ? k : v);
  c.root.position.set(...(p.pos || [0, 0, 0]));
  c.root.rotation.y = d(p.rotY, 0);
  c.hips.position.y = (c.who === 'bix' ? 0.5 : 0.62) + d(p.hipY, 0);
  c.hips.rotation.set(d(p.hipX, 0), 0, d(p.hipZ, 0));
  c.torso.rotation.set(d(p.lean, 0), d(p.twist, 0), d(p.tilt, 0));
  c.neck.rotation.set(d(p.headX, 0), d(p.headY, 0), d(p.headZ, 0));
  const A = p.arms || [[0, 0.15, -0.2], [0, -0.15, -0.2]];
  c.arms.forEach((a, i) => { const [x, z, e] = A[i]; a.sh.rotation.set(x, 0, a.side * z); a.elbow.rotation.set(e, 0, 0); });
  const Lg = p.legs || [[0, 0], [0, 0]];
  c.legs.forEach((l, i) => { l.hip.rotation.set(Lg[i][0], 0, 0); l.knee.rotation.set(Lg[i][1], 0, 0); l.foot.rotation.set(-(Lg[i][0] + Lg[i][1]) * 0.6, 0, 0); });
  c.setFace(d(p.emo, 'neutral'), d(p.mouth, 0), !!p.blink, d(p.look, 0));
}


// ------------------------------------------------------------------ Blender-built rig (assets/<who>.glb)
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const HEAD = { bix: { r: 0.3, scale: [1.0, 0.93, 0.95], y: 1.36 }, brutus: { r: 0.215, scale: [1.08, 1.02, 1.0], y: 1.66 } };
const HIPS_Y = { bix: 0.5, brutus: 0.62 };

export async function loadCharacter(scene, who) {
  const gltf = await new GLTFLoader().loadAsync(`assets/${who}.glb`);
  const root = new THREE.Group(); scene.add(root); root.add(gltf.scene);
  const c = { who, root, bones: {}, rest: {} };
  const skinned = [];
  gltf.scene.traverse((o) => {
    if (o.isBone) { c.bones[o.name] = o; c.rest[o.name] = o.quaternion.clone(); c.restPos = c.restPos || {}; c.restPos[o.name] = o.position.clone(); }
    if (o.isMesh) {
      o.castShadow = o.receiveShadow = true; o.frustumCulled = false;
      const m = o.material; m.roughness = Math.min(1, m.roughness); m.metalness = 0; m.envMapIntensity = 0.6;
      skinned.push(o);
    }
  });
  for (const o of skinned) {   // ink outline that follows the skin
    const ink = o.name.includes('hair') || o.name.includes('Cone') ? 0.006 : o.name.includes('head') ? 0.008 : 0.011;
    const ol = o.isSkinnedMesh ? new THREE.SkinnedMesh(o.geometry, outlineMat(ink)) : new THREE.Mesh(o.geometry, outlineMat(ink));
    if (o.isSkinnedMesh) { ol.bind(o.skeleton, o.bindMatrix); }
    ol.frustumCulled = false; ol.castShadow = false;
    o.parent.add(ol); ol.position.copy(o.position); ol.quaternion.copy(o.quaternion); ol.scale.copy(o.scale);
  }
  // painted face on a cap that follows the head bone
  const H = HEAD[who];
  c.faceCanvas = document.createElement('canvas'); c.faceCanvas.width = c.faceCanvas.height = 1024;
  c.faceCtx = c.faceCanvas.getContext('2d');
  c.faceTex = new THREE.CanvasTexture(c.faceCanvas); c.faceTex.colorSpace = THREE.SRGBColorSpace; c.faceTex.anisotropy = 4;
  const L = 1.9;
  const face = new THREE.Mesh(new THREE.SphereGeometry(H.r * 1.008, 48, 32, Math.PI / 2 - L / 2, L, 0.78, 1.42),
    new THREE.MeshStandardMaterial({ map: c.faceTex, transparent: true, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -2 }));
  face.scale.set(...H.scale); face.position.set(0, H.y, 0); face.receiveShadow = true;
  gltf.scene.updateMatrixWorld(true);
  root.add(face); c.bones.head.attach(face);
  const skinM = skinned.find((o) => o.name.endsWith('_head')).material;
  const nose = new THREE.Mesh(new THREE.SphereGeometry(who === 'bix' ? 0.034 : 0.03, 20, 14), skinM);
  nose.scale.set(1, 0.85, 0.9); nose.position.set(0, H.y - 0.035, H.r * H.scale[2] * 0.97); nose.castShadow = true;
  root.add(nose); c.bones.head.attach(nose);
  c.setFace = (emo, mouth = 0, blink = false, look = 0) => { drawFace(c.faceCtx, who, emo, mouth, blink, look); c.faceTex.needsUpdate = true; };
  c.setFace('neutral');
  return c;
}

const _e = new THREE.Euler(), _q = new THREE.Quaternion();
// rotate a bone from its rest pose. pitch: about world X (+ = top of an upright bone tips forward, a hanging limb swings back);
// roll: about the bone's forward-facing axis; yaw: about the bone's own length.
function rot(c, name, pitch = 0, roll = 0, yaw = 0) {
  const b = c.bones[name]; if (!b) return;
  const upright = ['hips', 'spine', 'chest', 'neck', 'head'].includes(name);
  _e.set(upright ? -roll : roll, yaw, pitch, 'ZXY');
  b.quaternion.copy(c.rest[name]).multiply(_q.setFromEuler(_e));
}

// same parameters as pose(): arms [[pitch, abduction, elbow] right(-X), left(+X)], legs [[hip, knee] right, left]
export function pose2(c, p = {}) {
  const d = (v, k) => (v === undefined ? k : v);
  c.root.position.set(...(p.pos || [0, 0, 0]));
  c.root.position.y += d(p.hipY, 0);
  c.root.rotation.set(d(p.rootX, 0), d(p.rotY, 0), d(p.rootZ, 0), 'YXZ');
  rot(c, 'hips', d(p.hipX, 0), d(p.hipZ, 0));
  const lean = d(p.lean, 0), twist = d(p.twist, 0), tilt = d(p.tilt, 0);
  rot(c, 'spine', lean * 0.5, tilt * 0.5, twist * 0.5); rot(c, 'chest', lean * 0.5, tilt * 0.5, twist * 0.5);
  rot(c, 'neck', d(p.headX, 0) * 0.4, d(p.headZ, 0) * 0.4, d(p.headY, 0) * 0.4);
  rot(c, 'head', d(p.headX, 0) * 0.6, d(p.headZ, 0) * 0.6, d(p.headY, 0) * 0.6);
  const A = p.arms || [[0, 0.1, -0.2], [0, 0.1, -0.2]];
  [['R', -1], ['L', 1]].forEach(([s, side], i) => {
    const [x, ab, el] = A[i];
    rot(c, 'upperarm' + s, x, side * ab); rot(c, 'forearm' + s, el); rot(c, 'hand' + s, d(p.wrist, 0));
  });
  const Lg = p.legs || [[0, 0], [0, 0]];
  [['R', -1], ['L', 1]].forEach(([s, side], i) => {
    const [h, k] = Lg[i];
    rot(c, 'thigh' + s, h, side * d(p.spread, 0.0)); rot(c, 'shin' + s, k); rot(c, 'foot' + s, -(h + k) * 0.5 - d(p.hipX, 0));
  });
  c.setFace(d(p.emo, 'neutral'), d(p.mouth, 0), !!p.blink, d(p.look, 0));
}
