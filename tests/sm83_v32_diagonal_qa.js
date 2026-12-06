// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host QA only. See sm83_v32_diagonal.md for the change of variables and costs.
"use strict";
const assert = require("node:assert/strict");
const crypto = require("node:crypto");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const sum = a => a.reduce((s, r) => s + r, 0);
const bytes = n => n === 0n ? 0 : Math.ceil(n.toString(16).length / 2);
const sha = b => crypto.createHash("sha256").update(b).digest("hex");
const LIMIT = 5778;

function domain(S, L) {
  assert(Number.isInteger(S) && S >= 0 && Array.isArray(L) && L.length <= 47);
  assert(L.every(r => Number.isInteger(r) && r >= 2 && r <= 123));
  assert(S + sum(L) <= LIMIT);
}
function exact(a, b) {
  assert(b > 0n && a >= 0n && a % b === 0n, "non-integral division");
  return a / b;
}
function ratio(a, n, d) {
  return n === d ? a : exact(a * BigInt(n), BigInt(d));
}
function choose(n, k) {
  k = Math.min(k, n - k);
  let z = 1n;
  for (let i = 1; i <= k; ++i) z = ratio(z, n - k + i, i);
  return z;
}

// One descending sweep. B[j] is the multinomial-scaled suffix at diagonal d.
// At a new left endpoint the old denominator has (v[a]-1)! in place of v[a]!.
function seed(S, L, field = null) {
  domain(S, L);
  const m = L.length, v = L.map(r => r - 1), y = [S];
  for (const t of v) y.push(y.at(-1) + t);
  const B = Array(m).fill(0n);
  let cells = 0, ratios = 0, high = 0, live = 0;
  const traffic = {bytes:0};
  function scale(z, n, den) {
    if (n === den) return z;
    ++ratios;
    return field ? field.scale(z, n, den, traffic) : ratio(z, n, den);
  }
  let a = m - 1;
  for (let d = m ? y[m - 1] : -1; d >= 0; --d) {
    while (a && y[a - 1] >= d) --a;
    const b = y[a] - d || v[a];
    for (let j = m - 1; j >= a; --j) {
      const x = y[j] - d;
      ++cells;
      let z;
      if (j === m - 1) {
        // H_last(x) = C(x + v, v), so B_last is just C_m.
        z = x === 0 ? 1n : scale(B[j], x + v[j], b);
      } else {
        const old = x === 0 ? 0n : scale(B[j], x, b);
        z = old + scale(B[j + 1], v[j], x + v[j]);
        if (field && z >= field.M) z -= field.M;
      }
      if (!field) {
        live += bytes(z) - bytes(B[j]);
        high = Math.max(high, live);
      }
      B[j] = z;
    }
  }
  return {B, v, y, N:B[0] ?? 1n, cells, ratios, stateBytes:high,
    transferBytes:traffic.bytes};
}

// Reverse the SAME table online. A continuation increments d, a first
// occurrence changes only the active base. All operands below are integers.
function unrank(L, rank, table = seed(0, L)) {
  const { v, y, N } = table, B = table.B.slice(), m = L.length;
  assert(typeof rank === "bigint" && rank >= 1n && rank <= N);
  const rem = Array(m).fill(0), word = [];
  let u = 0, d = 0, P = 1n, undoCells = 0, probes = 0, rebases = 0, joins = 0;
  const length = sum(L);
  function previous(j, S) {
    const x = y[j] - d;
    if (j === m - 1) return ratio(B[j], S, x + v[j]);
    const delta = ratio(B[j + 1], v[j], x + v[j]);
    assert(B[j] >= delta);
    return ratio(B[j] - delta, S, x);
  }
  while (word.length < length) {
    const S = y[u] - d;
    let F = 0n;
    if (S > 0) {
      F = u === m ? 1n : previous(u, S);
      if (u < m) ++probes;
    }
    if (P > 1n && F > 1n) ++joins;
    const continuations = P * F;
    if (rank > continuations) {
      assert(u < m, "no next label");
      rank -= continuations;
      const factor = choose(S + v[u], v[u]);
      P *= ratio(factor, v[u], S + v[u]);
      // Rebase from S to S+v[u]. Never round a wide quotient.
      B[u] = 0n;
      if (factor !== 1n) for (let j = u + 1; j < m; ++j) {
        B[j] = exact(B[j], factor);
        ++rebases;
      }
      rem[u] = v[u];
      word.push(u++);
    } else {
      // Peel the highest active label first. Of its s available slots
      // the last is fixed. Exactly rem[j]-1 of the other s-1 are its own.
      let mass = continuations, prefix = P, s = S, selected = -1;
      for (let j = u - 1; j >= 0; --j) {
        const r = rem[j];
        if (!r) continue;
        const left = s === r ? 0n : ratio(mass, s - r, s - 1);
        const leftP = s === r ? 0n : ratio(prefix, s - r, s - 1);
        if (rank > left) {
          rank -= left;
          P = prefix - leftP;
          selected = j;
          break;
        }
        mass = left;
        prefix = leftP;
        s -= r;
      }
      assert(selected >= 0 && P > 0n);
      --rem[selected];
      word.push(selected);
      if (u < m) {
        B[u] = F;
        for (let j = u + 1; j < m; ++j) B[j] = previous(j, S);
        undoCells += m - u;
      }
      ++d;
    }
  }
  assert(u === m && rank === 1n && P === 1n && d === y[m] && !sum(rem));
  return { word, undoCells, probes, rebases, joins };
}
// Two coprime Mersenne moduli. They need not themselves be prime.
// Divide only after adding a small multiple of the modulus. No wide inverse.
function inverse(a, d) {
  let r = d, x = 0, y = 1;
  while (a) {
    const t = Math.floor(r / a);
    [r, a] = [a, r - t * a];
    [x, y] = [y, x - t * y];
  }
  assert.equal(r, 1, "non-unit denominator");
  return (x % d + d) % d;
}
function ring(bits) {
  const shift = BigInt(bits), M = (1n << shift) - 1n;
  function scale(z, n, d, traffic) {
    const D = BigInt(d), num = z * BigInt(n);
    const t = d === 1 ? 0 :
      ((d - Number(num % D)) * inverse(Number(M % D), d)) % d;
    const q = exact(num + BigInt(t) * M, D);
    // Non-fused two-scan variant with leading zero bytes omitted. Count
    // z read, num written/read, q written. No charge for lift/fold or metadata.
    if (traffic) traffic.bytes += bytes(z) + 2 * bytes(num) + bytes(q);
    const folded = (q & M) + (q >> shift);
    return folded >= M ? folded - M : folded;
  }
  return { bits, shift, M, scale };
}
const small = ring(16139), large = ring(16141);
function recover(a, b) {
  // large.M = 4 * small.M + 3. Solve b + t * large.M = a mod small.M.
  const diff = (a - b % small.M + small.M) % small.M;
  const t = small.scale(diff, 1, 3);
  return b + (t << large.shift) - t;
}
function splitCount(S, L) {
  // Retain only the scalar result of the first pass across sweeps.
  const {N: lo, transferBytes: bytesLo} = seed(S, L, small);
  const {N: hi, ratios, transferBytes: bytesHi} = seed(S, L, large);
  const N = recover(lo, hi);
  assert.equal(N % small.M, lo);
  assert.equal(N % large.M, hi);
  // A specific non-fused schedule, NOT the cost of every implementation.
  // Two materialized scans per ratio (read and write each), 4 T/byte.
  const width = Math.ceil(large.bits / 8), tmp = Math.ceil((large.bits + 14) / 8);
  const slots = S === 0 && L.length > 1 ? L.length - 1 : L.length;
  const storage = slots * width + width + tmp + 3 * L.length;
  return {N, modeledBytes:storage, fixedTransferT:2 * ratios * 4 * width * 4,
    trimmedTransferT:4 * (bytesLo + bytesHi)};
}

function pinnedOracle() {
  const raw = fs.readFileSync(path.join(__dirname, "sm83_v32_shared_prefix_qa.js"));
  const blob = crypto.createHash("sha1").update("blob " + raw.length + "\0")
    .update(raw).digest("hex");
  assert.equal(blob, "25ba632e849c71428dcb068b6176a0289bab2e7b", "row oracle changed");
  return vm.runInNewContext(raw.toString() + "\noptimizedSuite(true)");
}
function suite(input) {
  const ref = pinnedOracle();
  const expected = (S, L) => ref.suffix(S, L, 0, {slots:0, ops:0});
  let counts = 0, exhaustiveWords = 0, selectedWords = 0, units = 0;
  assert.equal(large.M, 4n * small.M + 3n);
  assert(small.M * large.M > 48n ** BigInt(LIMIT));
  for (const R of [small, large]) {
    for (let d = 1; d <= LIMIT; ++d) {
      const z = R.M - BigInt(d), n = LIMIT + 1 - d;
      const q = R.scale(z, n, d);
      assert(q >= 0n && q < R.M && (q * BigInt(d) - z * BigInt(n)) % R.M === 0n);
      ++units;
    }
  }
  for (const n of [0n, 1n, small.M - 1n, small.M, large.M, 48n ** BigInt(LIMIT),
                   small.M * large.M - 1n])
    assert.equal(recover(n % small.M, n % large.M), n);
  for (const [S,L] of [[-1,[4]],[0,[1]],[0,[124]],[0,Array(48).fill(2)],[5777,[2]]])
    assert.throws(() => seed(S,L));
  assert.throws(() => unrank([4,4], 0n));
  assert.throws(() => unrank([4,4], seed(0,[4,4]).N + 1n));
  function enumerate(L) {
    const t = seed(0, L);
    for (let S = 0; S <= 4; ++S) {
      const n = expected(S, L);
      assert.equal(S ? seed(S, L).N : t.N, n);
      assert.equal(splitCount(S, L).N, n);
      ++counts;
    }
    if (sum(L) <= 9) {
      const words = ref.oracle(L);
      assert.equal(t.N, BigInt(words.length));
      words.forEach((w, i) => {
        assert.deepEqual(unrank(L, BigInt(i + 1), t).word, [...w]);
        ++exhaustiveWords;
      });
    } else {
      for (const r of new Set([1n, (t.N + 1n) / 2n, t.N])) {
        assert.deepEqual(unrank(L, r, t).word, [...ref.walk(L, r).word]);
        ++selectedWords;
      }
    }
    if (L.length < 4) for (let r = 2; r <= 5; ++r) enumerate([...L, r]);
  }
  enumerate([]);
  const synthetic = [];
  for (const [S,L] of [[0,Array(47).fill(6)], [2000,Array(30).fill(123)],
                      [0,[...Array(46).fill(123),120]]]) {
    const t = seed(S, L), { N, ...split } = splitCount(S, L);
    assert.equal(N, t.N);
    assert.equal(N, expected(S, L));
    const profile = {S, total:S + sum(L), bits:N.toString(2).length, cells:t.cells,
      ratios:t.ratios, stateBytes:t.stateBytes, ...split, words:[]};
    if (S === 0) {
      const ids = L.map((_, j) => j);
      const first = ids.flatMap(j => Array(L[j]).fill(j));
      const last = [...ids, ...ids.slice().reverse().flatMap(j => Array(L[j]-2).fill(j)), ...ids];
      const mid = (N + 1n) / 2n;
      const oracleMid = ref.walk(L, mid);
      assert.equal(oracleMid.N, N);
      for (const [rank, w] of [[1n, first], [mid, [...oracleMid.word]], [N, last]]) {
        const {word, ...metrics} = unrank(L, rank, t);
        assert.deepEqual(word, w);
        profile.words.push({...metrics, sha256:sha(Buffer.from(word))});
      }
    }
    synthetic.push(profile);
  }
  const actual = [];
  if (input) {
    const data = JSON.parse(fs.readFileSync(input, "utf8"));
    assert.equal(data.schema, "sm83-v32-byte-bank-input-v1");
    assert.equal(data.actualPaths.length, 6);
    for (const row of data.actualPaths) {
      assert(row.kind === "actual" && row.path === actual.length + 1);
      const t = seed(0, row.lengths);
      assert.equal(t.N, BigInt(row.count));
      const {word, ...metrics} = unrank(row.lengths, BigInt(row.rank), t);
      assert.deepEqual(word, row.word);
      actual.push({path:row.path, length:word.length, cells:t.cells, ratios:t.ratios,
        stateBytes:t.stateBytes, ...metrics, sha256:sha(Buffer.from(word))});
    }
  }
  return {counts, exhaustiveWords, selectedWords, units, synthetic, actual,
    scope:"Host exact seed, reversible unrank and split count only. No calendar Native or full budget proof."};
}
if (require.main === module) {
  assert(process.argv.length <= 3);
  console.log("HOST_V32_DIAGONAL=" + JSON.stringify(suite(process.argv[2])));
}
module.exports = { seed, splitCount, unrank };
