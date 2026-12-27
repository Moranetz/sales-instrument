// The page's calculator against the Python one. Run: node tests/test_calc.js
const assert = require("node:assert");
const { declared, needed, verdict } = require("../calc.js");
// Figures from 4,000 runs of scripts/power.py, as in the README.
for (const [low, high, n, python] of [[.05, .09, 100, .18], [.05, .12, 100, .41], [.05, .15, 100, .66], [.05, .09, 650, .73]])
  assert(Math.abs(declared(high, low, n) - python) < 0.03, `${low} ${high} ${n}`);
assert(declared(.05, .09, 100) < 0.005);
const n = needed(.05, .12);
assert(declared(.12, .05, n) >= 0.8 && declared(.12, .05, n - 25) < 0.8);
assert.equal(needed(.02, .04), null);
assert.equal(verdict(5, 100, 9, 100), "too close");
assert.equal(verdict(5, 100, 20, 100), "second");
assert.equal(verdict(20, 100, 5, 100), "first");
assert.equal(verdict(0, 1, 1, 1), "too close");
assert.equal(verdict(500, 5000, 600, 5000), "second, small");
console.log("ok");
