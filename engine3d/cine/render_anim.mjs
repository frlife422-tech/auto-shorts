// node render_anim.mjs outdir [fps] [t0] [t1] -> outdir/f_00000.jpg ... (frames of anim.html)
import { chromium } from 'playwright-core';
import { writeFileSync, existsSync, mkdirSync } from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const [outDir, fpsArg = '30', a = '0', b = ''] = process.argv.slice(2);
mkdirSync(outDir, { recursive: true });
const fps = Number(fpsArg);
const exe = [process.env.CHROME_PATH, '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'].filter(Boolean).find(existsSync);
const browser = await chromium.launch({ executablePath: exe, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on('pageerror', (e) => console.error('pageerror', e.message));
await page.goto('file://' + path.join(here, 'anim.html'));
await page.waitForFunction(() => window.ready === true, null, { timeout: 180000 });
await page.evaluate(() => document.fonts.ready);
const dur = b ? Number(b) : await page.evaluate(() => window.duration);
const t0 = Date.now();
for (let i = Math.round(Number(a) * fps); i < Math.round(dur * fps); i++) {
  const url = await page.evaluate((t) => window.frame(t), i / fps);
  writeFileSync(path.join(outDir, `f_${String(i).padStart(5, '0')}.jpg`), Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'));
  if (i % 30 === 0) console.log('frame', i, ((Date.now() - t0) / 1000).toFixed(0) + 's');
}
await browser.close();
