// debug helper: node stills_debug.mjs timeline.json outdir t1 t2 ...  (also prints the movement plan)
import { chromium } from 'playwright-core';
import { readFileSync, writeFileSync, existsSync } from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const [tlPath, outDir, ...ts] = process.argv.slice(2);
const tl = JSON.parse(readFileSync(tlPath, 'utf8'));
const exe = [process.env.CHROME_PATH, '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'].filter(Boolean).find(existsSync);
const browser = await chromium.launch({ executablePath: exe, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on('pageerror', (e) => console.error('pageerror', e));
page.on('console', (m) => console.error('console', m.text()));
await page.goto('file://' + path.join(here, 'scene.html'));
await page.waitForFunction(() => window.ready === true);
await page.evaluate((t) => window.loadTimeline(t), tl);
const plan = await page.evaluate(() => { const P = window.debugPlan(); const o = {}; for (const w of ["bix","brutus"]) o[w] = { moves: P[w].moves.map((m) => ({ trig: m.trigger, t0: +m.t0.toFixed(2), t1: +m.t1.toFixed(2), path: m.path.map((p) => p.map((v) => +v.toFixed(2))) })), segs: P[w].segs.map((s) => `${s.t0.toFixed(2)}:${s.act}`).join(' ') }; return o; });
console.log(JSON.stringify(plan, null, 1));
for (const t of ts) {
  const url = await page.evaluate((x) => window.renderFrame(x), Number(t));
  writeFileSync(path.join(outDir, `f_${t}.jpg`), Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'));
}
await browser.close();
