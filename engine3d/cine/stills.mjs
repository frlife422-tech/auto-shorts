// node stills.mjs outdir shot1 shot2 ...  -> outdir/<shot>.jpg (prototype stills of the cinematic look)
import { chromium } from 'playwright-core';
import { writeFileSync, existsSync, mkdirSync } from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const [outDir, ...shots] = process.argv.slice(2);
mkdirSync(outDir, { recursive: true });
const exe = [process.env.CHROME_PATH, '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', '/opt/pw-browsers/chromium'].filter(Boolean).find(existsSync);
const browser = await chromium.launch({ executablePath: exe, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
for (const s of shots) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', (e) => console.error('pageerror', s, e.message));
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.error('console', s, m.text().slice(0, 300)); });
  await page.goto('file://' + path.join(here, 'proto.html') + '?shot=' + s);
  await page.waitForFunction(() => window.ready === true, null, { timeout: 120000 });
  await page.evaluate(() => document.fonts.ready);
  const t0 = Date.now();
  const url = await page.evaluate(() => window.still());
  writeFileSync(path.join(outDir, `${s}.jpg`), Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'));
  console.log(s, ((Date.now() - t0) / 1000).toFixed(1) + 's');
  await page.close();
}
await browser.close();
