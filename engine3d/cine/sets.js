// Prototype sets for the cinematic look: cozy apartment at night, street at golden hour, the moon.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { std } from './chars.js';

const rnd = (() => { let s = 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); })();
function canvasTex(w, h, draw, repeat = null, srgb = true) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  draw(cv.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(cv);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  return t;
}
function mesh(parent, geo, mat, x = 0, y = 0, z = 0, cast = true) {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z);
  m.castShadow = cast; m.receiveShadow = true; parent.add(m); return m;
}
const rbox = (w, h, d, r = 0.04) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.01, h / 2.01, d / 2.01));
function sign(text, bg, fg, w = 1024, h = 256, size = 150) {
  return canvasTex(w, h, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.font = `900 ${size}px "Inter Display", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = fg; g.fillText(text, w / 2, h / 2 + 6);
  });
}

// ------------------------------------------------------------------ props
export function pizzaSlice(parent) {
  const g = new THREE.Group(); parent.add(g);
  const shape = new THREE.Shape(); shape.moveTo(0, 0); shape.lineTo(-0.11, 0.26); shape.quadraticCurveTo(0, 0.3, 0.11, 0.26); shape.lineTo(0, 0);
  const geo = new THREE.ExtrudeGeometry(shape, { depth: 0.02, bevelEnabled: true, bevelSize: 0.008, bevelThickness: 0.008, bevelSegments: 2 });
  const tex = canvasTex(256, 256, (c) => {
    c.fillStyle = '#f2b640'; c.fillRect(0, 0, 256, 256);
    c.fillStyle = '#e0892a'; for (let i = 0; i < 60; i++) { c.beginPath(); c.arc(rnd() * 256, rnd() * 256, 3 + rnd() * 6, 0, 7); c.fill(); }
    c.fillStyle = '#b8282a'; for (let i = 0; i < 7; i++) { c.beginPath(); c.arc(30 + rnd() * 196, 30 + rnd() * 196, 16, 0, 7); c.fill(); }
  });
  tex.repeat.set(3, 3);
  mesh(g, geo, [std(0xf3c04e, 0.6, { map: tex }), std(0xd99a45, 0.8)], 0, 0, 0);
  const crust = mesh(g, new THREE.CapsuleGeometry(0.03, 0.19, 6, 12), std(0xd7954a, 0.85), 0, 0.27, 0.01);
  crust.rotation.z = Math.PI / 2;
  return g;
}
export function dumbbell(parent, color = 0x2b2d33) {
  const g = new THREE.Group(); parent.add(g);
  mesh(g, new THREE.CylinderGeometry(0.025, 0.025, 0.36, 12), std(0x9aa0a8, 0.3, { metalness: 0.8 })).rotation.z = Math.PI / 2;
  for (const s of [-1, 1]) { const p = mesh(g, new THREE.CylinderGeometry(0.1, 0.1, 0.07, 24), std(color, 0.5, { metalness: 0.3 }), s * 0.15, 0, 0); p.rotation.z = Math.PI / 2; }
  return g;
}

// ------------------------------------------------------------------ apartment at night
export function apartment(scene) {
  scene.background = new THREE.Color(0x0d1020);
  scene.fog = new THREE.FogExp2(0x1a1420, 0.035);
  const room = new THREE.Group(); scene.add(room);
  const wood = canvasTex(1024, 1024, (g, w, h) => {
    for (let i = 0; i < 8; i++) {
      const base = 120 + rnd() * 30;
      g.fillStyle = `rgb(${base},${base * 0.62},${base * 0.38})`; g.fillRect(0, i * h / 8, w, h / 8);
      for (let k = 0; k < 40; k++) { g.fillStyle = `rgba(60,30,15,${0.05 + rnd() * 0.08})`; g.fillRect(0, i * h / 8 + rnd() * h / 8, w, 1 + rnd() * 2); }
      g.fillStyle = 'rgba(30,15,8,0.7)'; g.fillRect(0, i * h / 8, w, 3);
      const cut = rnd() * w; g.fillRect(cut, i * h / 8, 3, h / 8);
    }
  }, [3, 3]);
  mesh(room, new THREE.PlaneGeometry(9, 8), std(0xffffff, 0.55, { map: wood }), 0, 0, 0, false).rotation.x = -Math.PI / 2;
  const paper = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#3d5b5a'; g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 64) { g.fillStyle = 'rgba(255,255,255,0.05)'; g.fillRect(x, 0, 28, h); }
    g.fillStyle = 'rgba(230,200,140,0.12)';
    for (let y = 32; y < h; y += 64) for (let x = 46; x < w; x += 64) { g.beginPath(); g.arc(x, y, 5, 0, 7); g.fill(); }
  }, [6, 2]);
  const wallMat = std(0xffffff, 0.9, { map: paper });
  mesh(room, new THREE.PlaneGeometry(9, 3.4), wallMat, 0, 1.7, -2.6, false);
  const left = mesh(room, new THREE.PlaneGeometry(8, 3.4), wallMat, -3.2, 1.7, 0.5, false); left.rotation.y = Math.PI / 2;
  const right = mesh(room, new THREE.PlaneGeometry(8, 3.4), wallMat, 3.2, 1.7, 0.5, false); right.rotation.y = -Math.PI / 2;
  mesh(room, rbox(9, 0.14, 0.06, 0.02), std(0xe9dfcf, 0.6), 0, 0.07, -2.57);   // skirting
  // window on the left wall: night city
  const city = canvasTex(1024, 1024, (g, w, h) => {
    const sky = g.createLinearGradient(0, 0, 0, h); sky.addColorStop(0, '#0b1640'); sky.addColorStop(0.7, '#3a2a63'); sky.addColorStop(1, '#a04e62');
    g.fillStyle = sky; g.fillRect(0, 0, w, h);
    g.fillStyle = '#fff6d8'; g.beginPath(); g.arc(760, 200, 70, 0, 7); g.fill();
    for (let i = 0; i < 22; i++) {
      const bw = 50 + rnd() * 90, bh = 250 + rnd() * 500, bx = rnd() * w, by = h - bh;
      g.fillStyle = `rgb(${18 + rnd() * 15},${20 + rnd() * 15},${45 + rnd() * 20})`; g.fillRect(bx, by, bw, bh);
      for (let y = by + 14; y < h - 10; y += 26) for (let x = bx + 8; x < bx + bw - 10; x += 18) if (rnd() < 0.35) { g.fillStyle = rnd() < 0.7 ? '#ffd27a' : '#9fd6ff'; g.fillRect(x, y, 9, 13); }
    }
  });
  const win = mesh(room, new THREE.PlaneGeometry(1.8, 1.6), new THREE.MeshBasicMaterial({ map: city, toneMapped: true, color: 0xb0b0c8 }), -3.18, 1.75, -0.6, false);
  win.rotation.y = Math.PI / 2;
  const frameMat = std(0xf2ece0, 0.5);
  for (const [y, h] of [[0.93, 0.1], [2.57, 0.1], [1.75, 0.05]]) { const f = mesh(room, rbox(0.12, h, 1.95), frameMat, -3.14, y, -0.6); }
  for (const z of [-1.55, 0.35, -0.6]) mesh(room, rbox(0.12, 1.7, z === -0.6 ? 0.05 : 0.1), frameMat, -3.14, 1.75, z);
  // couch
  const couchMat = std(0x7a2f35, 0.95);
  const couch = new THREE.Group(); couch.position.set(0, 0, -1.7); room.add(couch);
  mesh(couch, rbox(2.6, 0.42, 1.0, 0.14), couchMat, 0, 0.33, 0);
  mesh(couch, rbox(2.6, 0.75, 0.3, 0.14), couchMat, 0, 0.75, -0.38);
  for (const s of [-1, 1]) mesh(couch, rbox(0.3, 0.62, 1.0, 0.14), couchMat, s * 1.3, 0.48, 0);
  for (const s of [-0.62, 0.62]) mesh(couch, rbox(1.18, 0.16, 0.8, 0.08), std(0x8c3a40, 0.95), s, 0.6, 0.06);
  for (const [x, z] of [[-1.2, -0.4], [1.2, -0.4], [-1.2, 0.4], [1.2, 0.4]]) mesh(couch, new THREE.CylinderGeometry(0.04, 0.03, 0.14, 10), std(0x2a1a10, 0.5), x, 0.07, z);
  const pillow = mesh(couch, rbox(0.5, 0.42, 0.16, 0.08), std(0xe6c35c, 0.95), -0.95, 0.85, -0.18); pillow.rotation.set(-0.25, 0.25, 0.15);
  // rug
  const rug = canvasTex(1024, 1024, (g, w) => {
    g.fillStyle = '#c96f4a'; g.beginPath(); g.arc(w / 2, w / 2, w / 2, 0, 7); g.fill();
    for (let r = w / 2 - 40; r > 40; r -= 70) { g.strokeStyle = r % 140 ? '#e8b46a' : '#8d3e2f'; g.lineWidth = 24; g.beginPath(); g.arc(w / 2, w / 2, r, 0, 7); g.stroke(); }
  });
  mesh(room, new THREE.CircleGeometry(1.7, 64), std(0xffffff, 1, { map: rug, transparent: true }), 0, 0.005, -0.3, false).rotation.x = -Math.PI / 2;
  // coffee table + open pizza box
  const table = new THREE.Group(); table.position.set(0.35, 0, -0.35); room.add(table);
  mesh(table, rbox(1.2, 0.07, 0.6, 0.03), std(0x6b4325, 0.45), 0, 0.4, 0);
  for (const [x, z] of [[-0.52, -0.24], [0.52, -0.24], [-0.52, 0.24], [0.52, 0.24]]) mesh(table, new THREE.CylinderGeometry(0.03, 0.025, 0.38, 10), std(0x4a2d18, 0.5), x, 0.19, z);
  const boxTex = canvasTex(512, 512, (g) => { g.fillStyle = '#efe6d6'; g.fillRect(0, 0, 512, 512); g.fillStyle = '#c4302b'; g.font = '900 90px "Inter Display"'; g.textAlign = 'center'; g.fillText('PIZZA', 256, 290); g.strokeStyle = '#c4302b'; g.lineWidth = 14; g.strokeRect(40, 40, 432, 432); });
  mesh(table, rbox(0.5, 0.05, 0.5, 0.01), std(0xefe6d6, 0.9), 0.15, 0.465, 0.0);
  const lid = mesh(table, new THREE.BoxGeometry(0.5, 0.01, 0.5), [std(0xefe6d6, 0.9), std(0xefe6d6, 0.9), std(0xffffff, 0.9, { map: boxTex }), std(0xd9cdb8, 0.9), std(0xefe6d6, 0.9), std(0xefe6d6, 0.9)], 0.15, 0.72, -0.25);
  lid.rotation.x = -1.35;
  for (let i = 0; i < 3; i++) { const s = pizzaSlice(table); s.position.set(0.05 + i * 0.1, 0.5, 0.08 - i * 0.05); s.rotation.set(-Math.PI / 2, 0, 0.6 + i * 1.9); s.scale.setScalar(0.85); }
  const can = mesh(table, new THREE.CylinderGeometry(0.035, 0.035, 0.12, 16), std(0x2f8fd6, 0.3, { metalness: 0.6 }), -0.4, 0.5, 0.1);
  // floor lamp (warm key)
  const lamp = new THREE.Group(); lamp.position.set(1.85, 0, -1.9); room.add(lamp);
  mesh(lamp, new THREE.CylinderGeometry(0.2, 0.22, 0.04, 24), std(0x222222, 0.4, { metalness: 0.5 }), 0, 0.02, 0);
  mesh(lamp, new THREE.CylinderGeometry(0.018, 0.018, 1.6, 10), std(0x222222, 0.4, { metalness: 0.5 }), 0, 0.82, 0);
  mesh(lamp, new THREE.CylinderGeometry(0.2, 0.3, 0.32, 32, 1, true), new THREE.MeshStandardMaterial({ color: 0xffe2b0, emissive: 0xffb85c, emissiveIntensity: 1.6, side: THREE.DoubleSide, roughness: 1 }), 0, 1.68, 0, false);
  const warm = new THREE.PointLight(0xffb36b, 9, 9, 1.6); warm.position.set(1.85, 1.6, -1.85); warm.castShadow = true;
  warm.shadow.mapSize.set(1024, 1024); warm.shadow.radius = 6; warm.shadow.bias = -0.002; scene.add(warm);
  // plant
  const pot = mesh(room, new THREE.CylinderGeometry(0.2, 0.15, 0.36, 20), std(0xd9d2c4, 0.6), -2.6, 0.18, -2.1);
  for (let i = 0; i < 9; i++) { const l = mesh(room, new THREE.SphereGeometry(0.16, 12, 10), std(0x3f7a45, 0.8), -2.6 + (rnd() - 0.5) * 0.5, 0.55 + rnd() * 0.6, -2.1 + (rnd() - 0.5) * 0.4); l.scale.set(1, 1.6, 0.6); l.rotation.z = (rnd() - 0.5); }
  // wall art: Brutus' poster + a framed pizza
  const poster = mesh(room, new THREE.PlaneGeometry(0.9, 1.25), std(0xffffff, 0.8, { map: canvasTex(512, 712, (g, w, h) => {
    g.fillStyle = '#1d1d22'; g.fillRect(0, 0, w, h); g.fillStyle = '#e53a30'; g.fillRect(0, h * 0.62, w, h * 0.38);
    g.fillStyle = '#fff'; g.font = '900 96px "Inter Display"'; g.textAlign = 'center'; g.fillText('NO', w / 2, h * 0.72 + 40); g.fillText('DAYS OFF', w / 2, h * 0.86 + 40);
    g.fillStyle = '#c98a5e'; g.beginPath(); g.ellipse(w / 2, h * 0.36, 150, 130, 0, 0, 7); g.fill(); g.fillStyle = '#e53a30'; g.fillRect(w / 2 - 150, h * 0.3, 300, 26);
  }) }), 1.6, 1.85, -2.58, false);
  poster.rotation.z = -0.06;
  const art = mesh(room, rbox(0.8, 0.6, 0.04, 0.01), std(0x2a1d14, 0.4), -1.3, 1.95, -2.56);
  mesh(room, new THREE.PlaneGeometry(0.66, 0.46), std(0xffffff, 0.7, { map: canvasTex(256, 180, (g) => { g.fillStyle = '#fbe3a8'; g.fillRect(0, 0, 256, 180); g.fillStyle = '#e8a13a'; g.beginPath(); g.moveTo(128, 160); g.lineTo(40, 30); g.quadraticCurveTo(128, 0, 216, 30); g.fill(); g.fillStyle = '#b8282a'; for (const [x, y] of [[100, 60], [150, 70], [125, 110]]) { g.beginPath(); g.arc(x, y, 14, 0, 7); g.fill(); } }) }), -1.3, 1.95, -2.535, false);
  // doorway on the right wall with a cold hall light
  mesh(room, new THREE.PlaneGeometry(1.05, 2.2), new THREE.MeshBasicMaterial({ color: 0xbfd4ff }), 3.19, 1.1, 0.9, false).rotation.y = -Math.PI / 2;
  for (const z of [0.33, 1.47]) mesh(room, rbox(0.1, 2.3, 0.1, 0.02), frameMat, 3.15, 1.15, z);
  const hall = new THREE.SpotLight(0xa9c6ff, 25, 9, 0.7, 0.6, 1.5); hall.position.set(3.6, 2.3, 0.9); hall.target.position.set(0.5, 0.5, 0.2); hall.castShadow = true; hall.shadow.mapSize.set(1024, 1024); hall.shadow.radius = 4;
  scene.add(hall, hall.target);
  // moonlight through the window + soft fill
  const moon = new THREE.DirectionalLight(0x8fa8ff, 1.3); moon.position.set(-6, 4.5, -0.6); moon.target.position.set(0, 0, -0.5);
  moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); Object.assign(moon.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5 }); moon.shadow.radius = 5; moon.shadow.bias = -0.0005;
  scene.add(moon, moon.target);
  scene.add(new THREE.HemisphereLight(0x6f78b8, 0x2a1a14, 0.55));
  const tv = new THREE.PointLight(0x7fb4ff, 2.2, 6, 1.5); tv.position.set(0.2, 0.9, 2.2); scene.add(tv);   // TV glow from off-screen
  return { name: 'apartment' };
}

// ------------------------------------------------------------------ street, golden hour
export function street(scene) {
  const skyTex = canvasTex(64, 1024, (g, w, h) => { const s = g.createLinearGradient(0, 0, 0, h); s.addColorStop(0, '#4f7fc4'); s.addColorStop(0.45, '#9fb8d8'); s.addColorStop(0.7, '#f6c48a'); s.addColorStop(1, '#ffdba8'); g.fillStyle = s; g.fillRect(0, 0, w, h); });
  scene.background = skyTex;
  scene.fog = new THREE.Fog(0xf2c99a, 14, 60);
  const town = new THREE.Group(); scene.add(town);
  const asphalt = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#4a4d55'; g.fillRect(0, 0, w, h); for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? '255,255,255' : '0,0,0'},0.06)`; g.fillRect(rnd() * w, rnd() * h, 2, 2); } }, [4, 30]);
  mesh(town, new THREE.PlaneGeometry(8, 140), std(0xffffff, 0.92, { map: asphalt }), 0, 0, -50, false).rotation.x = -Math.PI / 2;
  for (let z = 8; z > -110; z -= 4) mesh(town, new THREE.PlaneGeometry(0.16, 2), std(0xf4e7b0, 0.6), 0, 0.006, z, false).rotation.x = -Math.PI / 2;
  const tile = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#cfc7bb'; g.fillRect(0, 0, w, h); g.strokeStyle = '#a99f92'; g.lineWidth = 4; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * w / 4, 0); g.lineTo(i * w / 4, h); g.stroke(); g.beginPath(); g.moveTo(0, i * h / 4); g.lineTo(w, i * h / 4); g.stroke(); } }, [2, 50]);
  for (const s of [-1, 1]) {
    mesh(town, new THREE.BoxGeometry(3.2, 0.16, 140), std(0xffffff, 0.85, { map: tile }), s * 5.6, 0.08, -50, false);
    mesh(town, rbox(0.2, 0.18, 140, 0.04), std(0xb9b2a6, 0.8), s * 4.05, 0.09, -50, false);
  }
  const palette = [0xe9a37a, 0xf2d6a2, 0x9cc3c9, 0xe58e8e, 0xc9b6e4, 0xf0e2c6, 0xa8c79a];
  const shops = ['PIZZA', 'GYM', 'DONUTS', 'BAKERY', 'TACOS', 'PROTEIN', 'PIZZA', 'NAP SHOP'];
  let si = 0;
  for (const s of [-1, 1]) {
    for (let z = 4; z > -100; z -= 0) {
      const w = 4 + Math.floor(rnd() * 3), h = 4.5 + rnd() * 5, d = 5;
      const b = new THREE.Group(); b.position.set(s * (7.2 + d / 2), 0, z - w / 2); town.add(b);
      const col = palette[Math.floor(rnd() * palette.length)];
      mesh(b, rbox(d, h, w, 0.12), std(col, 0.9), 0, h / 2, 0);
      mesh(b, rbox(d + 0.2, 0.3, w + 0.2, 0.06), std(new THREE.Color(col).multiplyScalar(0.8).getHex(), 0.9), 0, h + 0.1, 0);
      const glassMat = std(0x2a3a4a, 0.15, { metalness: 0.2, emissive: 0xffc070, emissiveIntensity: 0.12 });
      for (let fy = 2.6; fy < h - 0.8; fy += 1.4) for (let fz = -w / 2 + 0.8; fz < w / 2 - 0.5; fz += 1.2) {
        mesh(b, rbox(0.08, 0.9, 0.7, 0.03), glassMat, -s * (d / 2 + 0.02), fy, fz);
        mesh(b, rbox(0.14, 0.08, 0.8, 0.02), std(0xf4efe6, 0.6), -s * (d / 2 + 0.05), fy - 0.5, fz);
      }
      // shopfront + awning + sign
      mesh(b, rbox(0.1, 1.6, w - 1.0, 0.04), std(0x3a4652, 0.1, { emissive: 0xffd9a0, emissiveIntensity: 0.25 }), -s * (d / 2 + 0.03), 1.1, 0);
      const awn = canvasTex(256, 64, (g) => { const c2 = ['#d8342c', '#2f7d5b', '#2b5fa8', '#e39a2a'][si % 4]; for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#f7f1e3' : c2; g.fillRect(i * 32, 0, 32, 64); } });
      const aw = mesh(b, new THREE.BoxGeometry(1.0, 0.05, w - 0.8), std(0xffffff, 0.9, { map: awn }), -s * (d / 2 + 0.5), 2.2, 0);
      aw.rotation.z = s * 0.35;
      const label = shops[si++ % shops.length];
      const sg = mesh(b, new THREE.PlaneGeometry(Math.min(w - 1, 3.2), 0.6), std(0xffffff, 0.6, { map: sign(label, '#1f2a36', '#ffe2a8'), emissive: 0xffffff, emissiveMap: sign(label, '#000', '#ffcf7a'), emissiveIntensity: 0.6 }), -s * (d / 2 + 0.07), 2.85, 0, false);
      sg.rotation.y = -s * Math.PI / 2;
      z -= w + 0.15;
    }
  }
  // trees and street lamps along the sidewalks
  for (const s of [-1, 1]) for (let z = 2; z > -90; z -= 9) {
    const tx = s * 4.7;
    mesh(town, new THREE.CylinderGeometry(0.1, 0.14, 2.2, 10), std(0x6b4a30, 0.9), tx, 1.1, z);
    for (let i = 0; i < 5; i++) { const l = mesh(town, new THREE.IcosahedronGeometry(0.75 + rnd() * 0.3, 1), std(i % 2 ? 0x5d9a4c : 0x4c8a44, 0.85, { flatShading: true }), tx + (rnd() - 0.5) * 0.8, 2.5 + rnd() * 0.9, z + (rnd() - 0.5) * 0.8); }
    const lz = z - 4.5;
    mesh(town, new THREE.CylinderGeometry(0.05, 0.07, 3.6, 10), std(0x2a2f36, 0.4, { metalness: 0.6 }), s * 4.4, 1.8, lz);
    mesh(town, new THREE.SphereGeometry(0.17, 16, 12), new THREE.MeshStandardMaterial({ color: 0xfff1d0, emissive: 0xffd28a, emissiveIntensity: 1.2 }), s * 4.4, 3.65, lz, false);
  }
  const sun = new THREE.DirectionalLight(0xffc27a, 4.2); sun.position.set(-14, 5.5, -30); sun.target.position.set(0, 0, -4);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); Object.assign(sun.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 80 });
  sun.shadow.radius = 3; sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02;
  scene.add(sun, sun.target);
  scene.add(new THREE.HemisphereLight(0x9fc0ff, 0x8a6a4a, 1.1));
  // big low sun disc in the sky
  mesh(scene, new THREE.CircleGeometry(4, 48), new THREE.MeshBasicMaterial({ color: 0xffe4b0, fog: false }), 14, 6, -70, false).lookAt(0, 1, 0);
  return { name: 'street' };
}

// ------------------------------------------------------------------ the moon
export function moon(scene) {
  scene.background = new THREE.Color(0x02030a);
  const geo = new THREE.PlaneGeometry(80, 80, 220, 220);
  const pos = geo.attributes.position;
  const craters = Array.from({ length: 70 }, () => [(rnd() - 0.5) * 70, (rnd() - 0.5) * 70, 0.5 + rnd() ** 2 * 5]);
  craters.push([3.2, -5, 2.4], [-3.5, 3, 1.6]);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i);
    let h = Math.sin(x * 0.21) * Math.cos(y * 0.17) * 0.35 + Math.sin(x * 0.9 + y * 0.6) * 0.04;
    for (const [cx, cy, r] of craters) {
      const d = Math.hypot(x - cx, y - cy) / r;
      if (d < 1.4) h += d < 1 ? -0.32 * r * 0.3 * (1 - d * d) : 0.12 * r * 0.3 * Math.sin((d - 1) / 0.4 * Math.PI);
    }
    pos.setZ(i, h);
  }
  geo.computeVertexNormals();
  const dust = canvasTex(1024, 1024, (g, w, h) => { g.fillStyle = '#8d8a86'; g.fillRect(0, 0, w, h); for (let i = 0; i < 20000; i++) { const v = 100 + rnd() * 90; g.fillStyle = `rgba(${v},${v},${v * 0.98},0.35)`; g.fillRect(rnd() * w, rnd() * h, 2, 2); } }, [10, 10]);
  const ground = mesh(scene, geo, std(0xffffff, 0.97, { map: dust }), 0, 0, -10, false); ground.rotation.x = -Math.PI / 2;
  // stars
  const sv = []; for (let i = 0; i < 2500; i++) { const th = rnd() * Math.PI * 2, ph = Math.acos(rnd() * 0.95); sv.push(150 * Math.sin(ph) * Math.cos(th), 150 * Math.cos(ph) - 10, 150 * Math.sin(ph) * Math.sin(th)); }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sv, 3));
  scene.add(new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xffffff, size: 0.45, sizeAttenuation: true, fog: false })));
  // the Earth
  const earthTex = canvasTex(1024, 512, (g, w, h) => {
    g.fillStyle = '#1d4f9a'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#4f9a52'; for (let i = 0; i < 14; i++) { g.beginPath(); g.ellipse(rnd() * w, h * 0.2 + rnd() * h * 0.6, 40 + rnd() * 110, 30 + rnd() * 70, rnd() * 3, 0, 7); g.fill(); }
    g.fillStyle = 'rgba(255,255,255,0.75)'; for (let i = 0; i < 40; i++) { g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 30 + rnd() * 90, 6 + rnd() * 14, rnd() * 0.4, 0, 7); g.fill(); }
    g.fillStyle = '#f4f8ff'; g.fillRect(0, 0, w, 26); g.fillRect(0, h - 30, w, 30);
  });
  const earth = mesh(scene, new THREE.SphereGeometry(9, 64, 48), new THREE.MeshStandardMaterial({ map: earthTex, roughness: 0.7, emissive: 0x0a1a3a, emissiveIntensity: 0.5 }), -12, 22, -95, false);
  earth.rotation.set(0.3, 2.2, 0.2);
  const atmo = mesh(scene, new THREE.SphereGeometry(9.5, 48, 32), new THREE.MeshBasicMaterial({ color: 0x6fb2ff, transparent: true, opacity: 0.18, side: THREE.BackSide }), -12, 22, -95, false);
  // camping chair, flag, rocket
  const chair = new THREE.Group(); chair.position.set(0.35, 0, -0.2); chair.rotation.y = 0.2; scene.add(chair);
  const fabric = std(0x2c6fb0, 0.9);
  mesh(chair, rbox(0.7, 0.06, 0.55, 0.02), fabric, 0, 0.42, 0).rotation.x = 0.12;
  mesh(chair, rbox(0.7, 0.6, 0.06, 0.02), fabric, 0, 0.72, -0.3).rotation.x = -0.25;
  for (const [x, z, a] of [[-0.33, 0.25, 0.3], [0.33, 0.25, 0.3], [-0.33, -0.25, -0.3], [0.33, -0.25, -0.3]]) { const l = mesh(chair, new THREE.CylinderGeometry(0.018, 0.018, 0.5, 8), std(0xc9ccd2, 0.3, { metalness: 0.8 }), x, 0.21, z); l.rotation.x = a; }
  const flag = new THREE.Group(); flag.position.set(1.4, 0, -1.6); scene.add(flag);
  mesh(flag, new THREE.CylinderGeometry(0.025, 0.025, 2.2, 10), std(0xdadde2, 0.3, { metalness: 0.8 }), 0, 1.1, 0);
  const flagGeo = new THREE.PlaneGeometry(1.2, 0.75, 20, 6); const fp = flagGeo.attributes.position;
  for (let i = 0; i < fp.count; i++) fp.setZ(i, Math.sin((fp.getX(i) + 0.6) * 5) * 0.04 * (fp.getX(i) + 0.6));
  flagGeo.computeVertexNormals();
  mesh(flag, flagGeo, std(0xffffff, 0.8, { map: sign('NO GYM ZONE', '#f4efe2', '#d8342c', 1024, 640, 150), side: THREE.DoubleSide }), 0.62, 1.8, 0);
  const rocket = new THREE.Group(); rocket.position.set(-4.5, 0, -9); rocket.rotation.z = 0.08; scene.add(rocket);
  mesh(rocket, new THREE.CapsuleGeometry(0.7, 2.6, 8, 24), std(0xd9dade, 0.55), 0, 3.2, 0);
  mesh(rocket, new THREE.ConeGeometry(0.72, 1.2, 24), std(0xd8342c, 0.5), 0, 5.4, 0);
  for (let k = 0; k < 3; k++) { const f = mesh(rocket, rbox(0.1, 1.0, 0.8, 0.03), std(0xd8342c, 0.5), Math.cos(k * 2.09) * 0.72, 1.8, Math.sin(k * 2.09) * 0.72); f.rotation.y = -k * 2.09; }
  mesh(rocket, new THREE.CircleGeometry(0.3, 24), std(0x9fd6ff, 0.1, { emissive: 0x9fd6ff, emissiveIntensity: 0.4 }), 0, 3.8, 0.71, false);
  mesh(rocket, new THREE.PlaneGeometry(1.4, 0.4), std(0xffffff, 0.6, { map: sign('BRUTUS 1', '#f2f2f0', '#1d1d22', 1024, 290, 180), transparent: true }), 0, 2.6, 0.72, false);
  const flame = mesh(rocket, new THREE.ConeGeometry(0.55, 2.4, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0xffb04a, transparent: true, opacity: 0.85 }), 0, 0.15, 0, false); flame.rotation.x = Math.PI;
  mesh(rocket, new THREE.ConeGeometry(0.3, 1.5, 20, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff2c0 }), 0, 0.5, 0, false).rotation.x = Math.PI;
  const fl = new THREE.PointLight(0xffa040, 6, 10, 1.8); fl.position.set(-4.5, 0.6, -9); scene.add(fl);
  // hard sun from the side, cold earthshine fill
  const sun = new THREE.DirectionalLight(0xfff4e6, 3.2); sun.position.set(12, 6, 4); sun.target.position.set(0, 0, -2);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 60 }); sun.shadow.radius = 2; sun.shadow.bias = -0.0004;
  scene.add(sun, sun.target);
  scene.add(new THREE.HemisphereLight(0x5c7cc4, 0x1a1a1e, 0.55));
  return { name: 'moon' };
}

// ------------------------------------------------------------------ gym (daylight + neon), with a climbing rope
export function gym(scene) {
  scene.background = new THREE.Color(0x20232b);
  scene.fog = new THREE.Fog(0x2a2d36, 9, 26);
  const g = new THREE.Group(); scene.add(g);
  const rubber = canvasTex(512, 512, (c, w, h) => { c.fillStyle = '#2b2e33'; c.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { const v = 40 + rnd() * 40; c.fillStyle = `rgba(${v},${v},${v + 6},0.5)`; c.fillRect(rnd() * w, rnd() * h, 2, 2); } c.strokeStyle = '#1b1d21'; c.lineWidth = 6; c.strokeRect(0, 0, w, h); }, [8, 8]);
  mesh(g, new THREE.PlaneGeometry(16, 16), std(0xffffff, 0.85, { map: rubber }), 0, 0, 0, false).rotation.x = -Math.PI / 2;
  const wall = std(0xd9d6cf, 0.9), dark = std(0x3a3f4a, 0.8);
  mesh(g, new THREE.PlaneGeometry(16, 5), wall, 0, 2.5, -4, false);
  mesh(g, new THREE.PlaneGeometry(16, 1.2), dark, 0, 0.6, -3.99, false);
  const lw = mesh(g, new THREE.PlaneGeometry(10, 5), wall, -5, 2.5, 1, false); lw.rotation.y = Math.PI / 2;
  // big windows with daylight
  for (const x of [-3.2, -0.6, 2.0]) {
    mesh(g, new THREE.PlaneGeometry(2.0, 1.8), new THREE.MeshBasicMaterial({ color: 0xcfe6ff }), x, 2.7, -3.97, false);
    mesh(g, rbox(2.1, 0.08, 0.1), std(0x22252b, 0.5), x, 1.78, -3.94); mesh(g, rbox(2.1, 0.08, 0.1), std(0x22252b, 0.5), x, 3.62, -3.94);
    mesh(g, rbox(0.06, 1.85, 0.08), std(0x22252b, 0.5), x, 2.7, -3.94);
  }
  // neon sign
  const neon = sign('NO PAIN NO GAIN', '#000000', '#ff3b6b', 1024, 200, 120);
  mesh(g, new THREE.PlaneGeometry(3.4, 0.66), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveMap: neon, emissiveIntensity: 2.2, transparent: true, alphaMap: neon }), 4.2, 3.6, -3.95, false);
  const pink = new THREE.PointLight(0xff3b6b, 3, 6, 1.6); pink.position.set(4.2, 3.4, -3.3); scene.add(pink);
  // dumbbell rack
  const rack = new THREE.Group(); rack.position.set(-1.5, 0, -3.3); g.add(rack);
  mesh(rack, rbox(3.2, 0.06, 0.5, 0.02), std(0x1c1e22, 0.5, { metalness: 0.6 }), 0, 0.55, 0);
  mesh(rack, rbox(3.2, 0.06, 0.5, 0.02), std(0x1c1e22, 0.5, { metalness: 0.6 }), 0, 0.95, -0.1);
  for (const x of [-1.5, 1.5]) mesh(rack, rbox(0.08, 1.0, 0.6, 0.02), std(0x1c1e22, 0.5, { metalness: 0.6 }), x, 0.5, -0.05);
  for (let i = 0; i < 9; i++) for (const [y, z] of [[0.66, 0], [1.06, -0.1]]) { const d = dumbbell(rack, [0x2b2d33, 0xd8342c, 0x2f6fd6][i % 3]); d.position.set(-1.3 + i * 0.32, y, z); d.rotation.y = Math.PI / 2; d.scale.setScalar(0.75 + (i % 3) * 0.08); }
  // squat rack with barbell
  const sq = new THREE.Group(); sq.position.set(3.0, 0, -2.2); g.add(sq);
  const steel = std(0x2b2f36, 0.4, { metalness: 0.7 });
  for (const [x, z] of [[-0.7, -0.5], [0.7, -0.5], [-0.7, 0.5], [0.7, 0.5]]) mesh(sq, rbox(0.08, 2.4, 0.08, 0.01), steel, x, 1.2, z);
  for (const y of [2.4]) for (const z of [-0.5, 0.5]) mesh(sq, rbox(1.5, 0.08, 0.08, 0.01), steel, 0, y, z);
  const bar = new THREE.Group(); bar.position.set(0, 1.45, 0.45); sq.add(bar);
  mesh(bar, new THREE.CylinderGeometry(0.025, 0.025, 2.2, 12), std(0xb9bec6, 0.25, { metalness: 0.9 })).rotation.z = Math.PI / 2;
  for (const s of [-1, 1]) for (let k = 0; k < 2; k++) mesh(bar, new THREE.CylinderGeometry(0.23 - k * 0.05, 0.23 - k * 0.05, 0.06, 28), std(k ? 0x2f6fd6 : 0xd8342c, 0.5), s * (0.8 + k * 0.07), 0, 0).rotation.z = Math.PI / 2;
  // ceiling beam + climbing rope (pizza tied on top, see the pilot)
  mesh(g, rbox(8, 0.25, 0.3, 0.02), std(0x30343c, 0.6, { metalness: 0.4 }), 0, 4.9, -0.6);
  const ropeGeo = new THREE.CylinderGeometry(0.04, 0.045, 4.6, 12, 40);
  const rope = mesh(g, ropeGeo, std(0xc9a46a, 0.95, { map: canvasTex(64, 512, (c, w, h) => { c.fillStyle = '#c9a46a'; c.fillRect(0, 0, w, h); c.strokeStyle = '#8a6a3a'; c.lineWidth = 6; for (let y = -64; y < h; y += 16) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y + 48); c.stroke(); } }, [1, 6]) }), 0.3, 2.55, -0.6);
  mesh(g, new THREE.SphereGeometry(0.08, 12, 10), std(0x8a6a3a, 0.9), 0.3, 0.3, -0.6);
  // punching bag, bench, mats
  mesh(g, new THREE.CapsuleGeometry(0.28, 0.9, 6, 20), std(0x9c2a26, 0.6), -3.6, 1.6, -1.6);
  mesh(g, new THREE.CylinderGeometry(0.01, 0.01, 2.2, 6), std(0x777777, 0.5, { metalness: 0.8 }), -3.6, 3.8, -1.6);
  mesh(g, rbox(0.35, 0.12, 1.3, 0.05), std(0x1d1f24, 0.6), 1.4, 0.48, 0.2); mesh(g, rbox(0.08, 0.42, 0.08, 0.01), steel, 1.4, 0.21, -0.3); mesh(g, rbox(0.08, 0.42, 0.08, 0.01), steel, 1.4, 0.21, 0.7);
  // lighting: daylight through the windows + overhead strips
  const sun = new THREE.DirectionalLight(0xfff1dc, 2.6); sun.position.set(-2, 6, -9); sun.target.position.set(0, 0, 0);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 30 }); sun.shadow.radius = 4; sun.shadow.bias = -0.0005;
  scene.add(sun, sun.target);
  for (const x of [-3, 0, 3]) {
    mesh(g, rbox(1.6, 0.05, 0.2, 0.02), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xf4f8ff, emissiveIntensity: 2 }), x, 4.75, 1.2, false);
    const l = new THREE.PointLight(0xeaf2ff, 3.5, 9, 1.6); l.position.set(x, 4.4, 1.2); scene.add(l);
  }
  scene.add(new THREE.HemisphereLight(0xdde8ff, 0x2a2622, 0.8));
  return { name: 'gym', rope };
}

// ------------------------------------------------------------------ snowy mountain peak above the clouds
export function peak(scene) {
  const skyTex = canvasTex(64, 1024, (c, w, h) => { const s = c.createLinearGradient(0, 0, 0, h); s.addColorStop(0, '#0f3a7a'); s.addColorStop(0.5, '#4f8fd6'); s.addColorStop(0.8, '#bfe0ff'); s.addColorStop(1, '#ffffff'); c.fillStyle = s; c.fillRect(0, 0, w, h); });
  scene.background = skyTex;
  scene.fog = new THREE.Fog(0xdcecff, 30, 140);
  const geo = new THREE.ConeGeometry(14, 9, 96, 40, false);
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const n = Math.sin(x * 0.9 + z * 0.4) * 0.35 + Math.sin(z * 1.7 - x * 0.6) * 0.2 + Math.sin(x * 3.1) * 0.08;
    const k = (4.5 - y) / 9;
    p.setX(i, x * (1 + n * 0.25 * k)); p.setZ(i, z * (1 + n * 0.25 * k)); p.setY(i, y + n * 0.6 * k);
  }
  geo.computeVertexNormals();
  const snow = std(0xf4f8ff, 0.75);
  const mtn = mesh(scene, geo, snow, 0, -4.55, -2, false); mtn.receiveShadow = true;
  // flat-ish summit to stand on
  mesh(scene, new THREE.CylinderGeometry(1.6, 2.2, 0.5, 32), snow, 0, -0.25, -0.2, false);
  // rocks poking through
  for (let i = 0; i < 14; i++) { const r = mesh(scene, new THREE.DodecahedronGeometry(0.3 + rnd() * 0.5, 0), std(0x5d6370, 0.9, { flatShading: true }), (rnd() - 0.5) * 10, -1 - rnd() * 3, -2 + (rnd() - 0.5) * 10); r.rotation.set(rnd() * 3, rnd() * 3, 0); }
  // sea of clouds below
  for (let i = 0; i < 90; i++) {
    const a = rnd() * Math.PI * 2, d = 12 + rnd() * 60;
    const cl = mesh(scene, new THREE.SphereGeometry(2 + rnd() * 3.5, 16, 12), std(0xffffff, 1, { emissive: 0xffffff, emissiveIntensity: 0.15 }), Math.cos(a) * d, -6 - rnd() * 2, -2 + Math.sin(a) * d, false);
    cl.scale.set(1.6, 0.55, 1.2);
  }
  // summit flag
  const flag = new THREE.Group(); flag.position.set(-0.9, 0, -0.9); scene.add(flag);
  mesh(flag, new THREE.CylinderGeometry(0.025, 0.025, 1.8, 8), std(0x8a6a3a, 0.8), 0, 0.9, 0);
  mesh(flag, new THREE.PlaneGeometry(0.8, 0.5, 12, 4), std(0xd8342c, 0.8, { side: THREE.DoubleSide }), 0.42, 1.55, 0);
  const sun = new THREE.DirectionalLight(0xfff6e8, 3.4); sun.position.set(8, 10, 6); sun.target.position.set(0, 0, -0.5);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 40 }); sun.shadow.radius = 3; sun.shadow.bias = -0.0005;
  scene.add(sun, sun.target);
  scene.add(new THREE.HemisphereLight(0xa8ccff, 0xe8f0ff, 1.0));
  // blowing snow
  const sv = []; for (let i = 0; i < 1400; i++) sv.push((rnd() - 0.5) * 12, rnd() * 5, (rnd() - 0.5) * 12 - 1);
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sv, 3));
  const flakes = new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xffffff, size: 0.03, transparent: true, opacity: 0.85 }));
  scene.add(flakes);
  return { name: 'peak', flakes };
}
