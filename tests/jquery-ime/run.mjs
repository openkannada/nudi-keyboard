// Types key sequences through a jquery.ime rules file, as jquery.ime's keypress handler does.
// Usage: node run.mjs rules.js < sequences.txt
// A [MODS K_NAME] token has no meaning to jquery.ime's KGP rules and types nothing.
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const registered = [];
const jQuery = { ime: { register: (im) => registered.push(im) } };
vm.runInNewContext(readFileSync(process.argv[2], 'utf8'), { jQuery });
const im = registered[0];

function transliterate(input, context) {
  for (const rule of im.patterns) {
    const regex = new RegExp(rule[0] + '$');
    const replacement = rule[rule.length - 1];
    if (!regex.test(input)) continue;
    if (rule.length === 3 && !new RegExp(rule[1] + '$').test(context)) continue;
    return { noop: false, output: input.replace(regex, replacement) };
  }
  return { noop: true, output: input };
}

function type(keys) {
  let text = '';
  let context = '';
  for (let i = 0; i < keys.length; i++) {
    let c = keys[i];
    if (c === '[') {
      i = keys.indexOf(']', i);
      context = '';
      continue;
    }
    const input = text.slice(Math.max(0, text.length - im.maxKeyLength));
    const r = transliterate(input + c, context);
    context = (context + c).slice(-im.contextLength);
    text = r.noop ? text + c : text.slice(0, text.length - input.length) + r.output;
  }
  return text;
}

const lines = readFileSync(0, 'utf8').split('\n');
if (lines[lines.length - 1] === '') lines.pop();
process.stdout.write(lines.map((l) => type(l) + '\n').join(''));
