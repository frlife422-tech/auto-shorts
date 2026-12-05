// Renders 3D frames for a timeline and streams them to stdout as [uint32 length][jpeg bytes].
// usage: node render.mjs timeline.json startFrame endFrame
import { chromium } from 'playwright-core';
import { readFileSync, existsSync } from 'fs';
import { fileURLToPath } from 'url';
import path from 'path';

const here = path.dirname(fileURLToPath(import.meta.url));
const [tlPath, a, b] = process.argv.slice(2);
const tl = JSON.parse(readFileSync(tlPath, 'utf8'));
const start = Number(a || 0), end = Number(b || Math.round(tl.total * tl.fps));

const candidates = [process.env.CHROME_PATH, '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',
  '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/google-chrome'].filter(Boolean);
const executablePath = candidates.find((p) => existsSync(p));
const browser = await chromium.launch({
  executablePath,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'],
});
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on('pageerror', (e) => process.stderr.write(`pageerror: ${e}\n`));
page.on('console', (m) => { if (m.type() === 'error') process.stderr.write(`console: ${m.text()}\n`); });
await page.goto('file://' + path.join(here, 'scene.html'));
await page.waitForFunction(() => window.ready === true);
await page.evaluate((t) => window.loadTimeline(t), tl);
if (a === 'plan') {   // print the movement plan's sound cues (contacts) and stop
  process.stdout.write(JSON.stringify(await page.evaluate(() => window.planSummary())));
  await browser.close();
  process.exit(0);
}

const out = process.stdout;
const write = (buf) => new Promise((res) => (out.write(buf) ? res() : out.once('drain', res)));
for (let i = start; i < end; i++) {
  const url = await page.evaluate((t) => window.renderFrame(t), i / tl.fps);
  const jpg = Buffer.from(url.slice(url.indexOf(',') + 1), 'base64');
  const len = Buffer.alloc(4);
  len.writeUInt32LE(jpg.length);
  await write(len);
  await write(jpg);
}
await browser.close();
