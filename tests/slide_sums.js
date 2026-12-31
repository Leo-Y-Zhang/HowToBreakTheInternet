// Runs the sums of slides.html without a browser and prints them as JSON for test_demos.py.
// It takes the block <script id="sums"> as it stands, so the audience's code is what is tested.
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const page = fs.readFileSync(path.join(__dirname, '..', 'slides.html'), 'utf8');
const block = /<script id="sums">([\s\S]*?)<\/script>/.exec(page);
if (!block) { console.error('slides.html has no <script id="sums">'); process.exit(1); }
const box = {};
vm.runInNewContext(block[1] + ';this.SUMS = SUMS;', box, { timeout: 20000 });
const S = box.SUMS;

const out = { outcomes: [], fractions: [], factors: [], limit: S.MAX_N };
for (const [a, N] of [[7, 15], [2, 21], [3, 35]]) {
  const { Q, r, probs } = S.outcomes(a, N);
  out.outcomes.push({ a, N, Q, r, probs: Array.from(probs) });
  out.fractions.push(Array.from({ length: Q }, (_, y) => S.periodFromFraction(y, Q, N)));
}
for (let N = 4; N <= 120; N++) for (let a = 2; a < N; a++) {
  const r = S.gcd(a, N) === 1 ? S.period(a, N) : null;
  const f = S.factorsFromPeriod(a, N, r);
  out.factors.push([a, N, r, f.ok ? [f.p, f.q] : null, f.msg]);
}
// The slowest number that the slide accepts: 999983 is the largest prime below a million.
const start = process.hrtime.bigint();
out.slowest = S.period(5, 999983);
S.factorsFromPeriod(5, 999983, out.slowest);
out.milliseconds = Number(process.hrtime.bigint() - start) / 1e6;

/* The deck itself: its own script runs as it stands, on a screen that only remembers what was written on it. */
const deck = page.slice(page.lastIndexOf('<script>') + 8, page.lastIndexOf('</script>'));
function screen(demo) {
  const section = new RegExp('<section class="slide" data-demo="' + demo + '">([\\s\\S]*?)</section>').exec(page)[1];
  const made = {}, brush = new Proxy({}, { get: () => () => undefined, set: () => true });
  const thing = (data) => ({ dataset: data || {}, style: {}, value: '', heard: {}, width: 1420, height: 250,
    classList: { contains: () => false, add() {}, remove() {}, toggle() {} }, getContext: () => brush,
    addEventListener(name, f) { this.heard[name] = f; }, querySelectorAll: () => [], querySelector: () => null });
  const buttons = [...section.matchAll(/<button data-(preset|act)="([^"]*)"/g)].map(m => Object.assign(thing({ [m[1]]: m[2] }), { kind: m[1] }));
  const slide = Object.assign(thing({ demo }), { querySelectorAll: q => buttons.filter(b => q === `button[data-${b.kind}]`) });
  const el = id => made[id] || (made[id] = thing());
  const box = vm.createContext({ window: {}, document: { body: thing(), getElementById: el, addEventListener() {}, querySelectorAll: () => [slide] },
    location: { href: '', hash: '' }, innerWidth: 1600, innerHeight: 900, performance, history: { replaceState() {} },
    getComputedStyle: () => ({ getPropertyValue: () => '' }), addEventListener() {}, setInterval() {}, clearInterval() {}, setTimeout() {} });
  // Two seconds for each touch: what takes longer has frozen the screen in front of the audience.
  const touch = (f) => { box.f = f; try { vm.runInContext('f()', box, { timeout: 2000 }); return true; } catch (e) {
    if (e.code !== 'ERR_SCRIPT_EXECUTION_TIMEOUT') throw e; return false; } };
  el('pa').value = '7'; el('pN').value = '15';
  vm.runInContext(block[1] + ';' + deck, box, { timeout: 20000 });
  return { el, buttons, touch, box };
}

/* Slide 18, by hand: every small N, and what a listener may call out. */
out.slide18 = [];
const powers = screen('powers');
const called = [['5', '999983'], ['5', '1000000'], ['5', '1000001'], ['5', '9999999967'], ['2', '9'.repeat(617)], ['5', '1e400'],
  ['-3', '15'], ['99', '15'], ['', ''], ['abc', 'abc'], ['0', '0'], ['2', '3'], ['2', '-15'], ['2.7', '15.9']];
for (let N = 4; N <= 60; N++) for (let a = 2; a < N; a++) called.push([String(a), String(N)]);
for (const [a, N] of called) {
  powers.el('pa').value = a; powers.el('pN').value = N;
  const alive = powers.touch(powers.el('pN').heard.input), read = id => String(powers.el(id).innerHTML || '') + ' ' + String(powers.el(id).textContent || '');
  out.slide18.push({ called: [a, N], alive, a: powers.el('pwa').textContent, N: powers.el('pwN').textContent, tiles: powers.el('pstrip').innerHTML,
    text: read('ptext'), factors: read('pfact') });
  for (const id of ['ptext', 'pfact']) { powers.el(id).innerHTML = ''; powers.el(id).textContent = ''; }
}

/* Slide 21, by hand: every result that has a real chance, for every button. */
out.slide21 = [];
const qft = screen('qft'), button = (kind, value) => qft.buttons.find(b => b.dataset[kind] === value).heard.click;
for (const b of qft.buttons.filter(b => b.kind === 'preset')) {
  const [a, N] = b.dataset.preset.split(',').map(Number), { probs } = S.outcomes(a, N);
  let before = 0;
  probs.forEach((p, y) => {
    if (p > 1e-3) {
      b.heard.click();
      vm.runInContext(`Math.random = () => ${before + p / 2}`, qft.box);
      button('act', 'measure')();
      out.slide21.push({ a, N, Q: probs.length, y, text: qft.el('qread').innerHTML });
    }
    before += p;
  });
}
process.stdout.write(JSON.stringify(out));
