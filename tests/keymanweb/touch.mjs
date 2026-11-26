// Taps the phone layout in KeymanWeb's touch mode (a Pixel 7 profile in headless Chromium).
// Usage: node touch.mjs build/kannada_kgp.js < cases.tsv
// Each case line: taps<TAB>expected. Taps are space-separated: layer-KEY taps a key
// (default-K_K, shift-K_X); a long press is layer-KEY>SUBKEY (default-K_K>T_QA).
import { readFileSync } from 'node:fs';
import { chromium, devices } from 'playwright';

const keyboardJs = readFileSync(process.argv[2], 'utf8');
const cases = readFileSync(0, 'utf8').split('\n').filter((l) => l && !l.startsWith('#')).map((l) => l.split('\t'));
const html = `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<script src="https://s.keyman.com/kmw/engine/${process.env.KEYMANWEB_VERSION || '18.0.255'}/keymanweb.js"></script><textarea id="t"></textarea>`;

const browser = await chromium.launch();
const ctx = await browser.newContext({ ...devices['Pixel 7'] });
const page = await ctx.newPage();
await page.route('http://kgp.test/**', (r) => r.request().url().endsWith('.js')
  ? r.fulfill({ contentType: 'application/javascript', body: keyboardJs })
  : r.fulfill({ contentType: 'text/html', body: html }));
await page.goto('http://kgp.test/');
await page.evaluate(async () => {
  await keyman.init({ attachType: 'auto' });
  await keyman.addKeyboards({ id: 'kannada_kgp', name: 'Kannada KGP', filename: 'http://kgp.test/kannada_kgp.js', languages: { id: 'kn', name: 'Kannada' } });
  await keyman.setActiveKeyboard('kannada_kgp', 'kn');
});
await page.tap('#t');
const cdp = await ctx.newCDPSession(page);

async function centre(selector) {
  const box = await page.locator(selector).first().boundingBox({ timeout: 3000 });
  return { x: box.x + box.width / 2, y: box.y + box.height / 2 };
}
async function touch(type, p) {
  await cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x: p.x, y: p.y }] });
}
async function visibleLayer() {
  for (const l of ['default', 'shift', 'numeric']) {
    if (await page.locator(`#${l}-K_SPACE`).first().isVisible()) return l;
  }
  return null;
}
async function showLayer(layer) {
  const switches = { default: { shift: 'K_SHIFT', numeric: 'K_LOWER' }, shift: { default: 'K_SHIFT', numeric: 'K_LOWER' }, numeric: { default: 'K_NUMLOCK', shift: 'K_NUMLOCK' } };
  for (let i = 0; i < 3; i++) {
    const current = await visibleLayer();
    if (current === layer) return;
    const p = await centre(`#${current}-${switches[layer][current]}`);
    await touch('touchStart', p);
    await touch('touchEnd', p);
    await page.waitForTimeout(50);
  }
  throw new Error('cannot show layer ' + layer);
}
async function tap(spec) {
  const [main, subkey] = spec.split('>');
  const [layer, key] = main.split('-');
  await showLayer(layer);
  const p = await centre(`#${layer}-${key}`);
  await touch('touchStart', p);
  if (subkey) {
    await page.waitForTimeout(700);
    const q = await centre(`[id="popup-${layer}-${subkey}"], [id="popup-${layer}-${subkey}+shift"], [id="popup-${layer}-${subkey}+default"]`);
    for (let i = 1; i <= 5; i++) {
      await touch('touchMove', { x: p.x + (q.x - p.x) * i / 5, y: p.y + (q.y - p.y) * i / 5 });
      await page.waitForTimeout(20);
    }
    if (process.env.DEBUG) console.log(spec, p, q);
    await page.waitForTimeout(50);
    await touch('touchEnd', q);
  } else {
    await touch('touchEnd', p);
  }
  await page.waitForTimeout(30);
}

let failures = 0;
for (const [taps, expected, note] of cases) {
  await page.evaluate(() => { document.getElementById('t').value = ''; keyman.resetContext(); });
  await showLayer('default');
  let got;
  try {
    for (const t of taps.split(' ')) await tap(t);
    got = await page.evaluate(() => document.getElementById('t').value);
  } catch (e) {
    got = 'ERROR ' + e.message.split('\n')[0];
  }
  const want = JSON.parse('"' + expected + '"');
  if (got !== want) {
    failures++;
    console.log(`touch ${taps} (${note}): expected ${JSON.stringify(want)}, got ${JSON.stringify(got)}`);
  }
}
console.log(`touch: ${cases.length - failures}/${cases.length} pass`);
await browser.close();
process.exit(failures ? 1 : 0);
