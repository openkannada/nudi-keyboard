// Types key sequences through KeymanWeb, the engine of Keyman for Android, iOS and the web,
// in headless Chromium. Sequences use the same notation as tests/core/kgp_core.cpp.
// Usage: node run.mjs build/kannada_kgp.js < sequences.txt
// KEYMANWEB_VERSION picks the engine release (default 18.0.255).
import { readFileSync } from 'node:fs';
import { chromium } from 'playwright';

const version = process.env.KEYMANWEB_VERSION || '18.0.255';
const keyboardJs = readFileSync(process.argv[2], 'utf8');
const lines = readFileSync(0, 'utf8').split('\n');
if (lines[lines.length - 1] === '') lines.pop();

const page_html = `<!doctype html><meta charset="utf-8">
<script src="https://s.keyman.com/kmw/engine/${version}/keymanweb.js"></script>
<textarea id="t"></textarea>`;

const PUNCT = {
  ' ': 'Space', '.': 'Period', '>': 'Shift+Period', ',': 'Comma', '<': 'Shift+Comma', '/': 'Slash',
  '?': 'Shift+Slash', '\\': 'Backslash', '|': 'Shift+Backslash', ';': 'Semicolon', ':': 'Shift+Semicolon',
  "'": 'Quote', '"': 'Shift+Quote', '-': 'Minus', '_': 'Shift+Minus', '=': 'Equal', '+': 'Shift+Equal',
  '`': 'Backquote', '~': 'Shift+Backquote', '!': 'Shift+Digit1', '(': 'Shift+Digit9', ')': 'Shift+Digit0',
};
const NAMED = { K_SPACE: 'Space', K_PERIOD: 'Period', K_COMMA: 'Comma', K_BKSP: 'Backspace' };

function presses(seq) {
  const out = [];
  for (let i = 0; i < seq.length; i++) {
    const c = seq[i];
    if (c === '[') {
      const end = seq.indexOf(']', i);
      const parts = seq.slice(i + 1, end).split(' ');
      i = end;
      const name = parts.pop();
      const mods = parts.map((m) => ({ SHIFT: 'Shift', RALT: 'AltRight' }[m]));
      const key = NAMED[name] || (name.length === 3 ? 'Key' + name[2] : null);
      out.push([...mods, key].join('+'));
    } else if (/[a-z]/.test(c)) out.push('Key' + c.toUpperCase());
    else if (/[A-Z]/.test(c)) out.push('Shift+Key' + c);
    else if (/[0-9]/.test(c)) out.push('Digit' + c);
    else if (PUNCT[c]) out.push(PUNCT[c]);
    else throw new Error('cannot type ' + c);
  }
  return out;
}

const browser = await chromium.launch();
const page = await browser.newPage();
await page.route('http://kgp.test/**', (route) => {
  const url = route.request().url();
  if (url.endsWith('/kannada_kgp.js')) return route.fulfill({ contentType: 'application/javascript', body: keyboardJs });
  return route.fulfill({ contentType: 'text/html', body: page_html });
});
await page.goto('http://kgp.test/');
await page.evaluate(async () => {
  await keyman.init({ attachType: 'auto' });
  await keyman.addKeyboards({
    id: 'kannada_kgp', name: 'Kannada KGP (Nudi)', filename: 'http://kgp.test/kannada_kgp.js',
    languages: { id: 'kn', name: 'Kannada' },
  });
  await keyman.setActiveKeyboard('kannada_kgp', 'kn');
});
const out = [];
for (const seq of lines) {
  await page.evaluate(() => { const t = document.getElementById('t'); t.value = ''; t.focus(); keyman.resetContext(); });
  for (const p of presses(seq)) await page.keyboard.press(p);
  out.push(await page.evaluate(() => document.getElementById('t').value));
}
await browser.close();
process.stdout.write(out.map((s) => s + '\n').join(''));
