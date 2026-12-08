// Opens the exported game in Chromium at desktop and phone sizes, checks the
// level select starts cleanly, that PLAY opens the first level, and that Pip
// visibly walks there: the camera follows Pip, so the view moves and turns.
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
    assert(greenPixels(start) > 500, name + ': the title planet must be on screen');

    const box = await canvas.boundingBox();
    // An overlay point: 0 is the middle, one unit is half the canvas height.
    const at = (x, y) => [box.x + box.width / 2 + x * box.height / 2,
      box.y + box.height / 2 - y * box.height / 2];
    let level;
    if (mobile) {
      const session = await context.newCDPSession(page);
      const touch = (type, points) => session.send('Input.dispatchTouchEvent', { type, touchPoints: points });
      const [px, py] = at(0, -0.72);
      await touch('touchStart', [{ x: px, y: py, id: 1 }]);
      await page.waitForTimeout(100);
      await touch('touchEnd', []);
      await page.waitForTimeout(2500);
      level = await canvas.screenshot({ path: `${out}/${name}-level.png` });
      // Hold the on-screen right button, as a thumb would. ui/hud.weave puts
      // it 24 and 10 of its `--u` from the bottom-left corner, where `--u` is
      // a hundredth of the height on a wide screen, 0.9% of the width on a tall one.
      const u = box.width < box.height ? box.width * 0.009 : box.height * 0.01;
      const [rx, ry] = [box.x + 24 * u, box.y + box.height - 10 * u];
      await touch('touchStart', [{ x: rx, y: ry, id: 2 }]);
      await page.waitForTimeout(900);
      await touch('touchEnd', []);
    } else {
      await canvas.click({ position: { x: 10, y: 10 } });
      await page.keyboard.press('Space');
      await page.waitForTimeout(2500);
      level = await canvas.screenshot({ path: `${out}/${name}-level.png` });
      await page.keyboard.down('d');
      await page.waitForTimeout(900);
      await page.keyboard.up('d');
    }
    assert(difference(start, level) > 0.02, name + ': PLAY must open a level');
    await page.waitForTimeout(600);
    const moved = await canvas.screenshot({ path: `${out}/${name}-moved.png` });
    const change = difference(level, moved);
    console.log(`${name}: ${(change * 100).toFixed(1)}% of the view changed after moving`);
    assert(change > 0.02, name + ': moving Pip must visibly move the view');
    assert.deepEqual(errors, [], name + ': playing must not raise errors');
    await context.close();
  }
} finally {
  await browser.close();
}
