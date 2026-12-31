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
  out.factors.push([a, N, r, f.ok ? [f.p, f.q] : null]);
}
// The slowest number that the slide accepts: 999983 is the largest prime below a million.
const start = process.hrtime.bigint();
out.slowest = S.period(5, 999983);
S.factorsFromPeriod(5, 999983, out.slowest);
out.milliseconds = Number(process.hrtime.bigint() - start) / 1e6;
process.stdout.write(JSON.stringify(out));
