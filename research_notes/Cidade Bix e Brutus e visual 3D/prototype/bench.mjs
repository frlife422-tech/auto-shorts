// usage: node bench.mjs configs.mjs [timeline] [nframes]
import { chromium } from '/home/user/auto-shorts/engine3d/node_modules/playwright-core/index.mjs';
import { readFileSync } from 'fs';
const S = '/tmp/claude-0/-home-user-auto-shorts/d2a60571-2996-540c-bd2b-49bdbf34310e/scratchpad';
const cfgMod = await import(process.argv[2]);
const tl = JSON.parse(readFileSync(process.argv[3] || '/home/user/auto-shorts/build/0012/timeline_en.json', 'utf8'));
const N = Number(process.argv[4] || 8);
const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on('pageerror', (e) => console.error('pageerror', e));
page.on('console', (m) => { if (m.type() === 'error' || m.type()==='warning') console.error('console', m.text()); });
await page.goto('file://' + S + '/eng/scene.html');
await page.waitForFunction(() => window.ready === true);
await page.evaluate((t) => window.loadTimeline(t), tl);
const times = process.env.FIXED ? Array.from({ length: N }, () => Number(process.env.FIXED)) : Array.from({ length: N }, (_, i) => 3 + i * (tl.total - 6) / N);
if (cfgMod.setup) await page.evaluate(cfgMod.setup);
for (const [name, code] of cfgMod.configs) {
  await page.evaluate(code);
  const r = await page.evaluate(async (times) => {
    window.renderFrame(times[0]); window.renderFrame(times[1]);   // warm-up / shader compile
    const out = [];
    for (const t of times) { const a = performance.now(); const u = window.renderFrame(t); out.push(performance.now() - a); }
    const info = window.__B.renderer.info.render;
    return { ms: out, calls: info.calls, tris: info.triangles };
  }, times);
  const s = [...r.ms].sort((a, b) => a - b); const mean = r.ms.reduce((a, b) => a + b) / r.ms.length;
  console.log(`${name.padEnd(42)} mean ${mean.toFixed(0).padStart(5)} ms  median ${s[s.length >> 1].toFixed(0).padStart(5)}  min ${s[0].toFixed(0).padStart(5)} max ${s[s.length - 1].toFixed(0).padStart(5)}  calls ${r.calls} tris ${r.tris}`);
  if (process.env.STILL) { for (const st of process.env.STILL.split(',')) { const u = await page.evaluate((t) => { const ne = window.__noEncode; window.__noEncode = false; const u = window.renderFrame(t); window.__noEncode = ne; return u; }, Number(st));
    const fs = await import('fs'); fs.mkdirSync(S + '/stills', { recursive: true }); fs.writeFileSync(S + '/stills/' + name.replace(/[^a-z0-9]+/gi, '_') + '_t' + st + '.jpg', Buffer.from(u.slice(u.indexOf(',') + 1), 'base64')); } }
}
if (cfgMod.after) await cfgMod.after(page);
await browser.close();
