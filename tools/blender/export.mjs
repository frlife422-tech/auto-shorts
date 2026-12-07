// Exports a stretch of an episode from the Three.js engine for rendering in Blender:
//   scene.glb      every mesh of the set and the characters (unique names m0, m1, ...)
//   anim.json      per frame: world matrix + visibility of every mesh, camera matrix / fov / focus distance
//   faces/<who>_NNNN.png  the face texture of each character, per frame (mouth, blinks, emotions)
// usage: node tools/blender/export.mjs build/0013/timeline_en.json OUTDIR startSec endSec
import { chromium } from '../../engine3d/node_modules/playwright-core/index.mjs';
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const here = path.dirname(fileURLToPath(import.meta.url));
const [tlPath, outDir, a, b] = process.argv.slice(2);
const tl = JSON.parse(readFileSync(tlPath, 'utf8'));
const f0 = Math.round(Number(a) * tl.fps), f1 = Math.round(Number(b) * tl.fps);
mkdirSync(path.join(outDir, 'faces'), { recursive: true });

const exe = [process.env.CHROME_PATH, '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', '/usr/bin/google-chrome']
  .filter(Boolean).find(existsSync);
const browser = await chromium.launch({ executablePath: exe,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
const page = await browser.newPage({ viewport: { width: 540, height: 960 } });
page.on('pageerror', (e) => process.stderr.write(`pageerror: ${e}\n`));
await page.goto('file://' + path.join(here, '../../engine3d/scene.html'));
await page.waitForFunction(() => window.ready === true);
await page.evaluate((t) => window.loadTimeline(t), tl);

// pose every frame once first: props are created the first time they are held
const glb = await page.evaluate(async ([f0, f1, fps]) => {
  for (let i = f0; i < f1; i += 3) window.poseFrame(i / fps);
  const { scene } = window.worldRefs();
  let n = 0;
  scene.traverse((o) => { if (o.isMesh) o.name = 'm' + n++; });
  const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js');
  const buf = await new GLTFExporter().parseAsync(scene, { binary: true, onlyVisible: false });
  let s = ''; const u = new Uint8Array(buf);
  for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
  return btoa(s);
}, [f0, f1, tl.fps]);
writeFileSync(path.join(outDir, 'scene.glb'), Buffer.from(glb, 'base64'));

const frames = [];
const lastFace = {};
for (let i = f0; i < f1; i++) {
  const fr = await page.evaluate((t) => {
    window.poseFrame(t);
    const { scene, camera, CHARS, FOCUS } = window.worldRefs();
    const meshes = {};
    scene.traverse((o) => {
      if (!o.isMesh) return;
      let vis = true;
      for (let p = o; p; p = p.parent) if (!p.visible) { vis = false; break; }
      meshes[o.name] = vis ? o.matrixWorld.elements.map((v) => +v.toFixed(5)) : 0;
    });
    const faces = {};
    // flipped vertically: three.js textures are flipY, glTF / Blender UVs start at the top
    for (const [k, c] of Object.entries(CHARS)) {
      const cv = document.createElement('canvas'); cv.width = c.faceCanvas.width; cv.height = c.faceCanvas.height;
      const g = cv.getContext('2d'); g.translate(0, cv.height); g.scale(1, -1); g.drawImage(c.faceCanvas, 0, 0);
      faces[k] = cv.toDataURL('image/png');
    }
    return { meshes, faces, cam: camera.matrixWorld.elements.map((v) => +v.toFixed(5)), fov: camera.fov,
      focus: FOCUS.dist, aperture: FOCUS.aperture, bg: scene.background && scene.background.getHex() };
  }, i / tl.fps);
  const k = i - f0 + 1;
  for (const [who, url] of Object.entries(fr.faces)) {
    // a sequence with one image per frame (Blender image sequences need every number)
    writeFileSync(path.join(outDir, 'faces', `${who}_${String(k).padStart(4, '0')}.png`),
      Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'));
    lastFace[who] = url;
  }
  delete fr.faces;
  frames.push(fr);
  if (k % 30 === 0) process.stderr.write(`  exported ${k}/${f1 - f0}\n`);
}
writeFileSync(path.join(outDir, 'anim.json'), JSON.stringify({ fps: tl.fps, start: f0, frames }));
await browser.close();
console.log(`exported ${f1 - f0} frames to ${outDir}`);
