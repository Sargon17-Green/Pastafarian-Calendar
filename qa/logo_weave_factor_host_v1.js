'use strict';
// PC-BRANCH-LOGO-IDO | QA en host. Etiketi de 0, rangi de 1.
// K = 1..47, longi = 1..123, sumo <= 5778 inkluzive reduktita modeli.
// La fonti di Logo e la 24-aserta ASK-pordego restas senchanja.
// Nula aserto pri la tempo, memoro o acepto di Native per ca modelo.
const fs = require('node:fs');
const crypto = require('node:crypto');

function check(ok, msg) { if (!ok) throw Error(msg); }
function binom(n, k) {
  let b = 1n;
  for (let i = 1; i <= Math.min(k, n - k); i++) b = b * BigInt(n - i + 1) / BigInt(i);
  return b;
}
function exact(a, b) {
  const d = BigInt(b);
  check(d > 0n && a % d === 0n, 'divido ne exakta');
  return a / d;
}

// S_j = sumo di r[c..j] por la apertita, ne fermita etiketi c..o-1.
// W = produkto C(S_j-1,r_j-1). Por interkalar etiketo j en vorto
// di la precedanta etiketi, la lasta loko apartenas obligante a j.
// R = S_(o-1). Omna R literi devas precedar la unesma fermo dil
// ne-apertita sufixo. Do la nombro di interkalaci G_o(R) ne dependas
// de la etiketi di ca R literi. La totala nombro esas W * G_o(R).
//
// Kande la sequanta litero ja apertis, restas G_o(R-1) interkalaci.
// Se ol apertas etiketo o di longeso m, restas m-1 nova literi,
// kun lasta loko fixigita en la apertita parto. La nova faktoro esas
// C(R+m-2,m-2) * G_(o+1)(R+m-1). Por m=1 la nova etiketo povas
// aparar nur se R=0. La koeficiento esas 1 ye R=0, 0 pose.
// G_K(R)=1. Por o, R ne povas superirar sumo(v[0..o-1])-o.
// Tempo e memoro dil tabelo O(K * sumo(v)) en operaci e celuli BigInt.
function setup(v) {
  check(Array.isArray(v) && v.length >= 1 && v.length <= 47, 'nombro di etiketi');
  v = Array.from(v);
  check(v.every(x => Number.isInteger(x) && x >= 1 && x <= 123), 'longi ne valida');
  const K = v.length, max = [0], G = Array(K + 1);
  for (const x of v) max.push(max.at(-1) + x - 1);
  const L = max[K] + K;
  check(L <= 5778, 'tro longa vorto');
  G[K] = Array(max[K] + 1).fill(1n);
  for (let o = K - 1; o >= 0; o--) {
    const m = v[o], row = G[o] = [];
    let sum = 0n, b = 1n;
    for (let u = 0; u <= max[o]; u++) {
      sum += b * G[o + 1][u + m - 1];
      row.push(sum);
      if (u < max[o]) b = exact(b * BigInt(u + m - 1), u + 1);
    }
  }

  // A_j nombros la apertita vorti kun unesma etiketo <= j.
  // A_(o-1)=W. Dum interkalaco di j, la unesma loko restas anciena
  // en S_(j-1)/(S_j-1) dil aranji. Do A_(j-1)=A_j * ca fraciono.
  // Se j=c, A_(j-1)=0, anke kande S_c=1.
  function before(A, j, c, s, m) {
    return j === c ? 0n : exact(A * BigInt(s - m), s - 1);
  }
  function allBlocks(r, o) {
    check(Array.isArray(r) && r.length === K && Number.isInteger(o) && o >= 0 && o <= K, 'stato ne valida');
    let c = 0, R = 0, W = 1n;
    while (c < o && r[c] === 0) c++;
    for (let j = c; j < K; j++) {
      const m = r[j];
      check(Number.isInteger(m) && m > 0 && (j < o ? m < v[j] : m === v[j]), 'residuo ne valida');
      if (j < o) { R += m; W *= binom(R - 1, m - 1); }
    }
    const total = W * G[o][R], blocks = [];
    const f = R ? G[o][R - 1] : 0n;
    if (o < K && (!R || v[o] > 1)) blocks.push({j:o, n:total - W * f});
    let A = W, s = R;
    for (let j = o - 1; j >= c; j--) {
      const a = before(A, j, c, s, r[j]);
      if (j === c || r[j] > 1) blocks.push({j, n:(A - a) * f});
      A = a;
      s -= r[j];
    }
    blocks.reverse();
    check(blocks.every(x => x.n > 0n) && blocks.reduce((n,x) => n + x.n, c === K ? 1n : 0n) === total, 'partiso ne valida');
    return {total, blocks};
  }

  // Por desrango, un divido reduktas la selekto ad A_j. Por rango,
  // la etiketo donas la limo rekte. W aktualigesas sen ri-konstruktar ol.
  function walk(q, word) {
    const decode = word === undefined, r = v.slice(), out = [];
    if (decode) check(typeof q === 'bigint' && q >= 1n && q <= G[0][0], 'rango exter limiti');
    else check(Array.isArray(word) && word.length === L, 'longeso ne valida');
    let R = 0, c = 0, o = 0, W = 1n, index = 1n;
    for (let i = 0; i < L; i++) {
      const f = R ? G[o][R - 1] : 0n;
      const target = decode && R ? (q - 1n) / f + 1n : 0n;
      let j = decode ? o : word[i], skip;
      if (!decode) check(Number.isInteger(j) && j >= c && j <= o && j < K && (r[j] > 1 || j === c), 'etiketo ne legala');
      if (decode ? !R || target > W : j === o) {
        check(o < K && (v[o] > 1 || !R), 'aperto ne legala');
        skip = W * f;
        const m = --r[o++];
        R += m;
        if (m) W *= binom(R - 1, m - 1);
        else c++;
      } else {
        let A = W, s = R;
        for (let k = o - 1; k >= c; k--) {
          const a = before(A, k, c, s, r[k]);
          if (decode ? target > a : j === k) {
            j = k;
            skip = a * f;
            W = A - a;
            R--;
            if (--r[k] === 0) { check(k === c, 'fermo ne legala'); c++; }
            break;
          }
          A = a;
          s -= r[k];
        }
      }
      check(skip !== undefined && W > 0n, 'mankas bloko');
      if (decode) {
        out.push(j);
        q -= skip;
        check(q >= 1n && q <= W * G[o][R], 'residuala rango ne valida');
      } else index += skip;
    }
    check(c === K && o === K && !R && W === 1n && (decode ? q === 1n : index <= G[0][0]), 'fino ne valida');
    return decode ? out : index;
  }
  allBlocks.unrank = q => walk(q);
  allBlocks.rank = w => { check(Array.isArray(w), 'vorto ne valida'); return walk(null, w); };
  return allBlocks;
}
function unrank(v, q) { return setup(v).unrank(q); }
function rank(v, w) { return setup(v).rank(w); }

// Sendependa literala rekursado, sen W o G. Komparo di omna bloki
// e tri rangi (extremi e mezo, sen duopligo) por singla vektoro.
function literalTest() {
  let vectors = 0, states = 0, blocks = 0, ranks = 0;
  function test(v) {
    const f = setup(v), memo = new Map();
    function visit(r, o) {
      const key = r.join(',') + ':' + o;
      if (memo.has(key)) return memo.get(key);
      const expected = [], c = r.findIndex(x => x > 0);
      let n = c < 0 ? 1n : 0n;
      for (let j = 0; j < r.length; j++) {
        if (r[j] === 0 || j > o || (r[j] === 1 && j !== c)) continue;
        const a = r.slice(); a[j]--;
        const b = visit(a, Math.max(o, j + 1));
        expected.push({j,n:b});
        n += b;
      }
      const got = f(r, o);
      check(got.total === n && got.blocks.length === expected.length &&
        expected.every((x,h) => x.j === got.blocks[h].j && x.n === got.blocks[h].n), 'literala partiso ' + key);
      states++; blocks += expected.length;
      memo.set(key, n);
      return n;
    }
    const N = visit(v, 0);
    for (const q of new Set([1n, (N + 1n) / 2n, N])) {
      const w = f.unrank(q), r = v.slice();
      let o = 0, index = 1n;
      for (const j of w) {
        const c = r.findIndex(x => x > 0);
        for (let h = 0; h < j; h++) if (r[h] > 1 || h === c) {
          const a = r.slice(); a[h]--;
          index += memo.get(a.join(',') + ':' + Math.max(o, h + 1));
        }
        r[j]--; o = Math.max(o, j + 1);
      }
      check(index === q && f.rank(w) === q, 'literala rango');
      ranks++;
    }
    vectors++;
  }
  function gen(v,k) {
    if (!k) return test(v);
    for (let m = 1; m <= 4; m++) gen(v.concat(m),k - 1);
  }
  for (let k = 1; k <= 4; k++) gen([], k);
  check(vectors === 340 && states === 8762 && blocks === 15982, 'kovro ne kompleta');
  return {vectors, states, blocks, ranks};
}

function chooseRank(first, step, N) {
  const M = (1n << 127n) - 1n;
  check(first >= 1n && first <= M && (step === 1n || step === -1n) && N >= 1n, 'fluo ne valida');
  let digit = first - 1n, value = 0n, space = 1n;
  do {
    value += digit * space;
    space *= M;
    digit = (digit + step + M) % M;
  } while (space < N);
  if (value >= space - space % N) return step === 1n ? 1n : N;
  return value % N + 1n;
}
function diagnostic(path) {
  const lines = fs.readFileSync(path, 'utf8').split(/\r?\n/);
  function read(name) {
    const key = 'WX_ASK_' + name + ' ';
    const matches = lines.filter(x => x.startsWith(key));
    check(matches.length === 1, 'marko ne unika ' + name);
    return matches[0].slice(key.length);
  }
  function bi(key) {
    const m = /^1 \[([0-9]{1,4}(?: [0-9]{1,4})*)\]$/.exec(read(key));
    check(m && !/(^| )0+$/.test(m[1]), 'BI ne valida ' + key);
    return m[1].split(' ').reduceRight((n,d) => n * 10000n + BigInt(d), 0n);
  }
  check(lines.filter(x => x === 'WX_ASK_DIAG_PASIS').length === 1 && read('DIAG_CHECKS') === '14' &&
    !lines.some(x => /FAIL|ERORO:/.test(x)), 'diagnostiko ne valida');
  const v = read('LENGTHS').split(' ').map(Number);
  check(read('MONTH_COUNT') === '45' && v.length === 45 && v.reduce((n,x) => n + x,0) === 4244 &&
    v.every(x => x >= 4 && x <= 123), 'ankro ne valida');
  const f = setup(v), {total:N} = f(v,0);
  const q = chooseRank(bi('STREAM_FIRST'), BigInt(read('STREAM_STEP')), N);
  check(N === bi('TOTAL') && q === bi('RANK'), 'totalo o rango diferas de diagnostiko');
  const w = f.unrank(q);
  check(f.rank(w) === q, 'retro-rango ne konkordas');
  const first = [], last = [], counts = v.map(() => 0);
  for (const j of w) {
    if (!counts[j]) first.push(j);
    if (++counts[j] === v[j]) last.push(j);
  }
  check(w.length === 4244 && v.every((x,j) => counts[j] === x && first[j] === j && last[j] === j), 'ordino o multipliceso');
  const digest = s => crypto.createHash('sha256').update(s).digest('hex');
  return {K:v.length, L:w.length, Ndigits:String(N).length, rankDigits:String(q).length,
    rankSHA256:digest(String(q)), weaveSHA256:digest(w.join(',')), prefix:w.slice(0,12)};
}
if (require.main === module) {
  console.log(JSON.stringify(literalTest()));
  if (process.argv[2]) console.log(JSON.stringify(diagnostic(process.argv[2])));
  console.log('WX_FACTOR_HOST_PASIS');
  console.log('STAGE2_NE_ACEPTITA');
}
module.exports = {setup, unrank, rank, chooseRank, literalTest, diagnostic};
