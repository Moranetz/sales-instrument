// The odds of telling two emails apart, worked out exactly from the rules in scripts/analyze.py.
// A test "finds" the better email when the 95% interval for the gap is above zero
// and the middle estimate is at least 3 points.
(function (root) {
  const STEP = 1 / 4000, SHIFT = 120; // 120 steps = 3 points
  const PRIOR_A = 1, PRIOR_B = 19;

  // Belief about a reply rate after y replies from n emails, on a grid from 0 to 1.
  function makeBelief(n) {
    const seen = new Map();
    return y => {
      if (seen.has(y)) return seen.get(y);
      const a = y + PRIOR_A - 1, b = n - y + PRIOR_B - 1, size = 4000;
      const top = a > 0 ? a / (a + b) : STEP / 2;
      const peak = a * Math.log(top) + b * Math.log(1 - top);
      const p = new Float64Array(size), below = new Float64Array(size);
      let sum = 0;
      for (let k = 0; k < size; k++) {
        const x = (k + 0.5) * STEP;
        sum += p[k] = Math.exp(a * Math.log(x) + b * Math.log(1 - x) - peak);
      }
      let run = 0;
      for (let k = 0; k < size; k++) { p[k] /= sum; below[k] = run + p[k] / 2; run += p[k]; }
      const out = { p, below };
      seen.set(y, out);
      return out;
    };
  }

  // Chance that rate i is above rate j by more than `shift` steps.
  function above(i, j, shift) {
    let s = 0;
    for (let k = 0; k < i.p.length; k++) {
      const m = k - shift;
      if (m >= 0) s += i.p[k] * j.below[m];
    }
    return s;
  }

  function strong(belief, yi, yj) {
    const i = belief(yi), j = belief(yj);
    return above(i, j, 0) >= 0.975 && above(i, j, SHIFT) >= 0.5;
  }

  // Chances of 0..n replies.
  function replies(n, rate) {
    const p = new Float64Array(n + 1);
    if (rate <= 0) { p[0] = 1; return p; }
    if (rate >= 1) { p[n] = 1; return p; }
    let l = n * Math.log(1 - rate);
    for (let k = 0; k <= n; k++) {
      p[k] = Math.exp(l);
      l += Math.log((n - k) / (k + 1)) + Math.log(rate / (1 - rate));
    }
    return p;
  }

  // Share of tests in which the email with rate `win` is declared better than the one with rate `lose`.
  function declared(win, lose, n) {
    const belief = makeBelief(n), pw = replies(n, win), pl = replies(n, lose);
    const tail = new Float64Array(n + 2);
    for (let k = n; k >= 0; k--) tail[k] = tail[k + 1] + pw[k];
    let total = 0, from = 0;
    for (let y = 0; y <= n; y++) {
      if (pl[y] < 1e-7) continue;
      let lo = Math.max(from, y), hi = n + 1; // fewest replies that would win
      while (lo < hi) {
        const mid = (lo + hi) >> 1;
        if (strong(belief, mid, y)) hi = mid; else lo = mid + 1;
      }
      from = lo;
      total += pl[y] * tail[lo];
    }
    return total;
  }

  // Emails of each needed to find the gap this often, to the nearest 25. Null if it takes more than `most`.
  function needed(low, high, target = 0.8, most = 3000) {
    if (high - low < 0.03 || declared(high, low, most) < target) return null;
    let lo = 1, hi = most / 25;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (declared(high, low, mid * 25) >= target) hi = mid; else lo = mid + 1;
    }
    return lo * 25;
  }

  // Real results: is the second email better, worse or too close to call?
  function verdict(y1, n1, y2, n2) {
    const one = makeBelief(n1)(y1), two = makeBelief(n2)(y2);
    const better = above(two, one, 0);
    if (better >= 0.975) return above(two, one, SHIFT) >= 0.5 ? "second" : "second, small";
    if (better <= 0.025) return above(one, two, SHIFT) >= 0.5 ? "first" : "first, small";
    return "too close";
  }

  const api = { declared, needed, verdict };
  if (typeof module !== "undefined") module.exports = api; else root.calc = api;
})(this);
