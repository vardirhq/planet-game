// Opens the exported game in Chromium at desktop and phone sizes, checks it
// starts cleanly, and that Pip visibly walks and jumps: the camera follows Pip,
// so the planets in view move and turn.
import { chromium } from 'playwright';
import { PNG } from 'pngjs';
import { mkdir } from 'node:fs/promises';
import assert from 'node:assert/strict';

const out = process.env.CAPTURE_DIR || 'captures';
const url = process.env.GAME_URL || 'http://127.0.0.1:4173/planet-game/';
await mkdir(out, { recursive: true });
const browser = await chromium.launch({
  // Linux WebGPU presentation needs a display; CI provides one with Xvfb.
  headless: false,
  // CI installs Playwright's own Chromium; elsewhere point this at one.
  executablePath: process.env.CHROMIUM_PATH || undefined,
  args: ['--enable-unsafe-webgpu', '--use-webgpu-adapter=swiftshader', '--use-angle=vulkan',
    '--use-vulkan=swiftshader', '--enable-features=Vulkan', '--disable-vulkan-surface'],
});

// Meadow's green (#5cc76b as authored, give or take blending) in the frame.
function greenPixels(bytes) {
  const image = PNG.sync.read(bytes);
  let count = 0;
  for (let i = 0; i < image.data.length; i += 4) {
    const [r, g, b] = image.data.subarray(i, i + 3);
    if (g > 150 && r < 120 && b < 140 && g - r > 60) count++;
  }
  return count;
}

function difference(a, b) {
  const x = PNG.sync.read(a), y = PNG.sync.read(b);
  let changed = 0;
  for (let i = 0; i < x.data.length; i += 4) {
    if (Math.abs(x.data[i] - y.data[i]) + Math.abs(x.data[i + 1] - y.data[i + 1])
      + Math.abs(x.data[i + 2] - y.data[i + 2]) > 40) changed++;
  }
  return changed / (x.width * x.height);
}

try {
  for (const [name, viewport] of [
    ['desktop', { width: 960, height: 540 }],
    ['mobile', { width: 360, height: 640 }],
  ]) {
    const mobile = name === 'mobile';
    const context = await browser.newContext({
      viewport, deviceScaleFactor: 1, hasTouch: mobile, isMobile: mobile,
    });
    const page = await context.newPage();
    await page.route('**/favicon.ico', route => route.fulfill({ status: 204 }));
    const errors = [];
    page.on('pageerror', error => {
      errors.push(String(error));
      page.evaluate(() => { window.__planetFailed = true; }).catch(() => {});
    });
    page.on('console', message => {
      console.log(name + ': ' + message.type() + ': ' + message.text());
      if (message.type() === 'error') errors.push(message.text());
    });
    await page.goto(url, { waitUntil: 'networkidle' });
    await page.waitForFunction(() =>
      window.__planetFailed || (!document.querySelector('#sindri-loading') &&
      document.querySelector('#sindri-canvas') &&
      document.querySelector('#sindri-error')?.dataset.visible !== 'true'),
      null, { timeout: 60000 });
    assert.deepEqual(errors, [], name + ': the game must start without errors');
    await page.waitForTimeout(1500);
    const canvas = page.locator('#sindri-canvas');
    const start = await canvas.screenshot({ path: `${out}/${name}-start.png` });
    assert(greenPixels(start) > 500, name + ': Meadow, the home planet, must be on screen');

    if (mobile) {
      // Hold the on-screen right button, as a thumb would.
      const box = await canvas.boundingBox();
      const x = box.x + box.width / 2 - 0.16 * box.height / 2;
      const y = box.y + box.height / 2 + 0.82 * box.height / 2;
      const session = await context.newCDPSession(page);
      const touch = (type, points) => session.send('Input.dispatchTouchEvent', { type, touchPoints: points });
      await touch('touchStart', [{ x, y, id: 1 }]);
      await page.waitForTimeout(900);
      await touch('touchEnd', []);
    } else {
      await canvas.click();
      await page.keyboard.down('d');
      await page.waitForTimeout(700);
      await page.keyboard.press('Space');
      await page.waitForTimeout(400);
      await page.keyboard.up('d');
    }
    await page.waitForTimeout(600);
    const moved = await canvas.screenshot({ path: `${out}/${name}-moved.png` });
    const change = difference(start, moved);
    console.log(`${name}: ${(change * 100).toFixed(1)}% of the view changed after moving`);
    assert(change > 0.02, name + ': moving Pip must visibly move the view');
    assert.deepEqual(errors, [], name + ': playing must not raise errors');
    await context.close();
  }
} finally {
  await browser.close();
}
