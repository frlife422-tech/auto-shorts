// node shot.mjs <page.html> <out.png>  -> screenshot of a 1080x1920 SVG page
import { chromium } from '../../engine3d/node_modules/playwright-core/index.mjs';
import path from 'path';
const [page_, out] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', args: ['--allow-file-access-from-files'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on('pageerror', (e) => console.error('pageerror', e.message));
await page.goto('file://' + path.resolve(page_));
await page.waitForFunction(() => window.ready === true);
await page.evaluate(() => document.fonts.ready);
await page.screenshot({ path: out });
await browser.close();
