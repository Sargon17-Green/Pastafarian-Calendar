"use strict";
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

function fail(message) { throw new Error(message); }
function assert(condition, message) { if (!condition) fail(message); }
function read(relative) { return fs.readFileSync(path.join(__dirname, relative), "utf8"); }
function replaceExactly(source, before, after, label) {
  const count = source.split(before).length - 1;
  assert(count === 1, label + ": expected one source anchor, found " + count);
  return source.replace(before, after);
}
function sum(values) { return values.reduce((a, b) => a + b, 0); }
function bitLength(value) { return value === 0n ? 0 : value.toString(2).length; }
function byteLength(value) { return Math.ceil(bitLength(value) / 8); }
function sameArray(a, b) {
  if (a.length !== b.length) return false;
  for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
  return true;
}
function choose(n, k) {
  if (k < 0 || k > n) return 0n;
  k = Math.min(k, n - k);
  let x = 1n;
  for (let i = 1; i <= k; i++) x = x * BigInt(n - k + i) / BigInt(i);
  return x;
}
function hashWord(word) {
  return crypto.createHash("sha256").update(Buffer.from(word)).digest("hex").slice(0, 20);
}

const logPath = process.argv[2];
const exportPath = process.argv[3] || null;
assert(logPath, "missing AC.1 tee log path");
const log = fs.readFileSync(logPath, "utf8");
const actual = [];
for (const line of log.split(/\r?\n/)) {
  const marker = "HOST_AC1_STRUCTURE=";
  const at = line.indexOf(marker);
  if (at < 0) continue;
  actual.push(JSON.parse(line.slice(at + marker.length)));
}
assert(actual.length === 6, "expected six exact AC.1 structures, got " + actual.length);
for (let i = 0; i < actual.length; i++) {
  const a = actual[i];
  assert(Array.isArray(a.monthLengths) && a.monthLengths.length > 0, "missing monthLengths " + i);
  assert(a.monthLengths.every(x => Number.isInteger(x) && x >= 2 && x <= 123), "invalid month lengths " + i);
  assert(sum(a.monthLengths) <= 5778, "actual path exceeds L<=5778 " + i);
  assert(typeof a.v32Count === "string" && typeof a.v32Rank === "string", "missing exact count/rank " + i);
}

const direct = new Function(read("sm83_v32_shared_prefix_qa.js") + "\nreturn optimizedSuite(true);")();

const reverseSource = replaceExactly(
  read("sm83_v32_reverse_suffix_qa.js"),
  "let checks=0;",
  "return {walk,dist};\nlet checks=0;",
  "reverse API"
);
const reverse = new Function(reverseSource + "\nreturn reverseSuffixSuite([],false);")();

const closed = new Function(read("sm83_v32_closed_ring_qa.js") + "\nreturn closed;")();

const threeSource = replaceExactly(
  read("sm83_v32_three_factor_qa.js"),
  "function check(S,L){",
  "return {count,triple};\nfunction check(S,L){",
  "three-factor API"
);
const three = new Function("prior", "two", threeSource + "\nreturn threeSuite(prior,two);")(direct, closed);

const scaledSource = replaceExactly(
  read("sm83_v32_scaled_prefix_qa.js"),
  "function check(S,L){",
  "return {scaled,forward,fresh,count};\nfunction check(S,L){",
  "scaled-prefix API"
);
const scaled = new Function("prior", scaledSource + "\nreturn scaledSuite(prior);")(direct);

let ringSource = read("sm83_v32_full_ring_qa.js");
ringSource = replaceExactly(
  ringSource,
  "const s={mul:0,cmp:0,sub:0,digit:0,shift:0};",
  "const s={mul:0,cmp:0,sub:0,digit:0,shift:0,cmpStart:0,cmpDiv:0,cmpPost:0,cmpCap:0};",
  "ring counters"
);
ringSource = replaceExactly(
  ringSource,
  "for(let i=r.length-1;i>=off;i--){s.cmp++;let x=r[i]-at(i);",
  "for(let i=r.length-1;i>=off;i--){s.cmp++;s.cmpDiv++;let x=r[i]-at(i);",
  "ring division compare counter"
);
ringSource = replaceExactly(
  ringSource,
  'assert(cmp(r,n)<0,"remainder")',
  'const beforePost=s.cmp,postOk=cmp(r,n);s.cmpPost+=s.cmp-beforePost;assert(postOk<0,"remainder")',
  "ring post-remainder counter"
);
ringSource = replaceExactly(
  ringSource,
  "r.fill(0);r[0]=1;do{mul(false);k++}while(cmp(r,n)<0);",
  "r.fill(0);r[0]=1;let below;do{mul(false);k++;const beforeStart=s.cmp;below=cmp(r,n)<0;s.cmpStart+=s.cmp-beforeStart;}while(below);",
  "ring capacity compare counter"
);
ringSource = replaceExactly(
  ringSource,
  "divN();const rejected=cmp(q,capq)>=0;",
  "divN();const beforeCap=s.cmp,rejected=cmp(q,capq)>=0;s.cmpCap+=s.cmp-beforeCap;",
  "ring cap counter"
);
ringSource = replaceExactly(
  ringSource,
  "return {checks,rejections,examples,rawBytes:2*4012+80,backupBytes:4092,outputBytes:4334,firstInputBytes:16};",
  "return {checks,rejections,examples,run,enc,dec,oracle};",
  "ring API"
);
const ringModule = new Function(ringSource + "\nreturn {qa,flow};")();
const ringQA = ringModule.qa(actual, ringModule.flow);
assert(typeof ringQA.oracle === "function", "ring BigInt oracle not exposed");
console.log("HOST_V32_RING_QA=PASS checks=" + ringQA.checks + " rejects=" + ringQA.rejections);
assert(ringQA.checks === 344, "ring QA checks changed: " + ringQA.checks);
assert(ringQA.rejections === 7, "ring QA rejection count changed: " + ringQA.rejections);

function cycleModel(s) {
  assert(s.cmp === s.cmpStart + s.cmpDiv + s.cmpPost + s.cmpCap, "comparison counters do not reconcile");
  assert(s.shift === s.cmpDiv + s.sub, "shifted-byte counters do not reconcile");
  const otherCmp = s.cmpStart + s.cmpPost + s.cmpCap;
  // Mandatory data/ALU floor only; deliberately excludes shifted-modulus work,
  // pointer arithmetic and loop control.
  const floor =
    48 * s.mul +
    12 * s.cmpDiv +
    20 * otherCmp +
    20 * s.sub +
    12 * s.digit;
  // Explicit SM83 T-cycle design budgets. The compare/subtract budgets include
  // same-bank shifted-modulus work, carry handling, pointer/loop work and setup.
  // This is a planning envelope, NOT an assembled-ROM or PyBoy measurement.
  const budget =
    192 * s.mul +
    160 * s.cmpDiv +
    40 * otherCmp +
    224 * s.sub +
    64 * s.digit +
    500000;
  return {
    floorT: floor,
    floorFrames: Math.ceil(floor / 70224),
    budgetT: budget,
    budgetFrames: Math.ceil(budget / 70224),
    shiftedBytes: s.shift
  };
}

function runInOneSramBank(N, first, direction) {
  const B = byteLength(N);
  const leaseBytes = B + 80;
  const firstBytes = 16;
  const required = B + firstBytes + leaseBytes;
  assert(required <= 8192, "ring input/scratch/first input exceed one 8 KiB SRAM bank");
  const bank = new Uint8Array(8192);
  bank.fill(0xA5);
  const n = bank.subarray(0, B);
  const firstBuffer = bank.subarray(B, B + firstBytes);
  const lease = bank.subarray(B + firstBytes, required);
  n.fill(0);
  firstBuffer.fill(0);
  lease.fill(0);
  ringQA.enc(N, n);
  ringQA.enc(first - 1n, firstBuffer);
  const nBefore = n.slice();
  const firstBefore = firstBuffer.slice();
  const result = ringQA.run(n, firstBuffer, direction, lease);
  const rank = ringQA.dec(result.r);
  const oracle = ringQA.oracle(N, first, direction);
  assert(rank === oracle.rank, "same-bank ring rank differs from BigInt oracle");
  assert(result.k === oracle.k, "same-bank ring digit count differs from BigInt oracle");
  assert(result.rejected === oracle.rejected, "same-bank ring rejection differs from BigInt oracle");
  assert(sameArray(n, nBefore), "ring mutated immutable N input");
  assert(sameArray(firstBuffer, firstBefore), "ring mutated first-digit input");
  assert(lease.subarray(B + 16).every(x => x === 0), "ring scratch was not cleared");
  assert(bank.subarray(required).every(x => x === 0xA5), "ring crossed the 8 KiB bank boundary");
  assert(result.r.length === B + 16, "rank region length changed");
  return {bank, n, firstBuffer, lease, result, rank, rankBytes:result.r.slice(), required, B};
}

function pack6(word) {
  const out = new Uint8Array(Math.ceil(word.length * 6 / 8));
  let bit = 0;
  for (const value of word) {
    assert(Number.isInteger(value) && value >= 0 && value < 47, "word label outside 0..46");
    const byte = bit >> 3;
    const shift = bit & 7;
    const v = value << shift;
    out[byte] |= v & 255;
    if (shift > 2) out[byte + 1] |= (v >> 8) & 255;
    bit += 6;
  }
  return out;
}
function unpack6(bytes, count) {
  const out = [];
  let acc = 0;
  let bits = 0;
  let cursor = 0;
  while (out.length < count) {
    while (bits < 6) {
      assert(cursor < bytes.length, "packed output ended early");
      acc |= bytes[cursor++] << bits;
      bits += 8;
    }
    out.push(acc & 63);
    acc >>>= 6;
    bits -= 6;
  }
  assert(cursor === bytes.length, "packed output byte count mismatch");
  assert(acc === 0, "nonzero packed padding bits");
  return out;
}
function verifyWord(word, lengths) {
  assert(word.length === sum(lengths), "unranked word length mismatch");
  const freq = Array(lengths.length).fill(0);
  const first = Array(lengths.length).fill(-1);
  const last = Array(lengths.length).fill(-1);
  for (let i = 0; i < word.length; i++) {
    const j = word[i];
    assert(j >= 0 && j < lengths.length, "unranked label outside alphabet");
    freq[j]++;
    if (first[j] < 0) first[j] = i;
    last[j] = i;
  }
  assert(freq.every((x, i) => x === lengths[i]), "unranked word multiplicities mismatch");
  for (let i = 1; i < lengths.length; i++) {
    assert(first[i - 1] < first[i], "first-occurrence order violated");
    assert(last[i - 1] < last[i], "last-occurrence order violated");
  }
  return true;
}

function bitProxy(stats) {
  return Number(stats.scalarBitProxy || 0) +
    Number(stats.wideBitProxy || 0) +
    Number(stats.addBitProxy || 0);
}

function adaptiveSuffix(S, L, stats) {
  stats.suffixCalls++;
  if (L.length === 0) return 1n;
  if (L.length === 4 && S >= 32) {
    const scaledStats = scaled.fresh();
    const forwardStats = scaled.fresh();
    const scaledValue = scaled.scaled(S, L, scaledStats);
    const forwardValue = scaled.forward(S, L, forwardStats);
    assert(scaledValue === forwardValue, "four-label scaled/forward mismatch");
    const directValue = direct.suffix(S, L, 0, {slots:0,ops:0});
    assert(scaledValue === directValue, "four-label candidate differs from direct suffix oracle");
    const scaledCost = bitProxy(scaledStats);
    const forwardCost = bitProxy(forwardStats);
    stats.fourCalls++;
    stats.fourScaledProxy += scaledCost;
    stats.fourForwardProxy += forwardCost;
    stats.maxFourSlotBytes = Math.max(stats.maxFourSlotBytes, Math.ceil((scaledStats.slotBits || 0) / 8));
    if (scaledCost < forwardCost) {
      stats.fourScaledWins++;
      return scaledValue;
    }
    stats.fourForwardWins++;
    return forwardValue;
  }
  if (L.length <= 3) {
    const tripleStats = {scalar:0,wide:0,terms:0,maxBits:0};
    const tripleValue = three.count(S, L, tripleStats);
    const directValue = direct.suffix(S, L, 0, {slots:0,ops:0});
    assert(tripleValue === directValue, "three-label path differs from direct suffix oracle");
    stats.threeCalls++;
    stats.threeScalar += tripleStats.scalar;
    stats.threeWide += tripleStats.wide;
    stats.threeTerms += tripleStats.terms;
    stats.maxThreeBits = Math.max(stats.maxThreeBits, tripleStats.maxBits);
    return tripleValue;
  }
  stats.directCalls++;
  return direct.suffix(S, L, 0, {slots:0,ops:0});
}

function adaptiveWalk(lengths, inputRank) {
  const stats = {
    suffixCalls:0, directCalls:0, threeCalls:0, fourCalls:0,
    fourScaledWins:0, fourForwardWins:0,
    fourScaledProxy:0, fourForwardProxy:0, maxFourSlotBytes:0,
    threeScalar:0, threeWide:0, threeTerms:0, maxThreeBits:0
  };
  const remaining = lengths.map(() => 0);
  const word = [];
  let startedPositions = 0;
  let nextLabel = 0;
  let prefixProduct = 1n;
  let total = adaptiveSuffix(0, lengths, stats);
  const N = total;
  let rank = inputRank;
  let rankOut = 1n;
  assert(rank >= 1n && rank <= total, "adaptive rank outside [1,N]");
  while (word.length < sum(lengths)) {
    const firstStarted = remaining.findIndex(x => x > 0);
    const blocks = [];
    let continuation = 0n;
    if (startedPositions) {
      const suffixCount = adaptiveSuffix(startedPositions - 1, lengths.slice(nextLabel), stats);
      const prefix = [];
      let running = 0;
      for (let j = 0; j < nextLabel; j++) {
        running += remaining[j];
        prefix[j] = running;
      }
      let numerator = 1n;
      let denominator = 1n;
      for (let j = nextLabel - 1; j >= firstStarted; j--) {
        const r = remaining[j];
        const q = prefix[j];
        if (!r) continue;
        if (r > 1 || j === firstStarted) {
          let a = prefixProduct * numerator;
          let b = denominator;
          if (j !== firstStarted) {
            a *= BigInt(r - 1);
            b *= BigInt(q - 1);
          }
          assert(a % b === 0n, "adaptive child ratio is not integral");
          const childProduct = a / b;
          const childCount = childProduct * suffixCount;
          blocks.push([j, childProduct, childCount]);
          continuation += childCount;
        }
        if (j !== firstStarted) {
          numerator *= BigInt(q - r);
          denominator *= BigInt(q - 1);
        }
      }
      blocks.reverse();
    }
    if (nextLabel < lengths.length && (lengths[nextLabel] > 1 || startedPositions === 0)) {
      const r = lengths[nextLabel] - 1;
      const childCount = total - continuation;
      const childProduct = r ? prefixProduct * choose(startedPositions + r - 1, r - 1) : prefixProduct;
      blocks.push([nextLabel, childProduct, childCount]);
    }
    assert(blocks.reduce((a, b) => a + b[2], 0n) === total, "adaptive child blocks do not partition parent");
    let chosen = -1;
    let nextProduct = 0n;
    let nextTotal = 0n;
    for (const block of blocks) {
      if (rank <= block[2]) {
        chosen = block[0];
        nextProduct = block[1];
        nextTotal = block[2];
        break;
      }
      rank -= block[2];
      rankOut += block[2];
    }
    assert(chosen >= 0 && nextTotal > 0n, "adaptive walk failed to choose a child");
    if (chosen === nextLabel) {
      remaining[nextLabel] = lengths[nextLabel] - 1;
      startedPositions += remaining[nextLabel];
      nextLabel++;
    } else {
      remaining[chosen]--;
      startedPositions--;
    }
    word.push(chosen);
    prefixProduct = nextProduct;
    total = nextTotal;
  }
  assert(total === 1n && prefixProduct === 1n && rank === 1n, "adaptive walk terminal invariant failed");
  assert(rankOut === inputRank, "adaptive unrank rank accumulator mismatch");
  return {word, N, rank:rankOut, stats};
}

function allocate(owner, count, owners) {
  const banks = [];
  for (let bank = 3; bank <= 15 && banks.length < count; bank++) {
    if (owners[bank] === 0) {
      owners[bank] = owner;
      banks.push(bank);
    }
  }
  assert(banks.length === count, "not enough MBC5 SRAM leases");
  return banks;
}
function release(owner, owners) {
  for (let bank = 3; bank <= 15; bank++) if (owners[bank] === owner) owners[bank] = 0;
}
const ownerSource = fs.readFileSync(path.join(__dirname, "../src/runtime/sram_owner.asm"), "utf8");
for (const token of ["OwnerLeaseAlloc::", "OwnerLeaseSelectBank::", "OwnerLeaseRelease::", "call LeaseAlloc", "call SRAMZero8KiB", "wLeaseTable + 3", "cp 16"]) {
  assert(ownerSource.includes(token), "owner allocator contract anchor missing: " + token);
}
const ownerTable = Array(16).fill(0);
ownerTable[0] = ownerTable[1] = ownerTable[2] = -1;
const ringBanks = allocate(41, 1, ownerTable);
const outputBanks = allocate(42, 1, ownerTable);
const unrankBanks = allocate(43, 11, ownerTable);
assert(ringBanks[0] === 3 && outputBanks[0] === 4, "unexpected fresh-pool SRAM lease map");
assert(unrankBanks[0] === 5 && unrankBanks[10] === 15, "unexpected unrank scratch lease map");

const rows = [];
const byteBankPaths = [];
let maxReverseRawRow = 0;
let maxReverseFactoredRow = 0;
let totalFourCalls = 0;
let totalFourScaledWins = 0;
let totalFourForwardWins = 0;
let totalThreeCalls = 0;
let totalDirectCalls = 0;
let maxActualL = 0;
let maxActualOutput = 0;
for (let index = 0; index < actual.length; index++) {
  const item = actual[index];
  const lengths = item.monthLengths;
  const N = BigInt(item.v32Count);
  const expectedRank = BigInt(item.v32Rank);
  const flow = ringModule.flow(item.c, item.open + 1);
  const ring = runInOneSramBank(N, flow.first, flow.step);
  assert(ring.rank === expectedRank, "same-bank ring rank mismatch on actual path " + index);
  assert(ring.result.k === item.digits, "same-bank ring digit mismatch on actual path " + index);

  const directResult = direct.walk(lengths, expectedRank);
  const reverseResult = reverse.walk(lengths, expectedRank, true);
  const adaptiveResult = adaptiveWalk(lengths, ring.rank);
  assert(directResult.N === N, "direct unrank N mismatch " + index);
  assert(reverseResult.N === N, "reverse unrank N mismatch " + index);
  assert(adaptiveResult.N === N, "adaptive unrank N mismatch " + index);
  assert(sameArray(directResult.word, reverseResult.word), "direct/reverse whole-word mismatch " + index);
  assert(sameArray(directResult.word, adaptiveResult.word), "direct/adaptive whole-word mismatch " + index);
  assert(adaptiveResult.rank === expectedRank, "adaptive unrank rank mismatch " + index);
  verifyWord(adaptiveResult.word, lengths);

  const outputBank = new Uint8Array(8192);
  outputBank.fill(0xA5);
  const packed = pack6(adaptiveResult.word);
  assert(packed.length <= 4334 && packed.length <= 8192, "packed output exceeds SRAM bank");
  outputBank.set(packed, 0);
  const decoded = unpack6(outputBank.subarray(0, packed.length), adaptiveResult.word.length);
  assert(sameArray(decoded, adaptiveResult.word), "packed output round-trip mismatch " + index);
  assert(outputBank.subarray(packed.length).every(x => x === 0xA5), "packed output crossed its bank boundary");
  assert(sameArray(ring.result.r, ring.rankBytes), "rank bytes changed while actual unranking/output was produced");

  const reverseRaw = reverseResult.stats.maxRowBytes || 0;
  const reverseFactored = reverseResult.stats.maxFactoredRowBytes || reverseRaw;
  const workspaceCapacity = (11 * 8192) + (8192 - ring.result.r.length) + (8192 - packed.length);
  maxReverseRawRow = Math.max(maxReverseRawRow, reverseRaw);
  maxReverseFactoredRow = Math.max(maxReverseFactoredRow, reverseFactored);
  totalFourCalls += adaptiveResult.stats.fourCalls;
  totalFourScaledWins += adaptiveResult.stats.fourScaledWins;
  totalFourForwardWins += adaptiveResult.stats.fourForwardWins;
  totalThreeCalls += adaptiveResult.stats.threeCalls;
  totalDirectCalls += adaptiveResult.stats.directCalls;
  maxActualL = Math.max(maxActualL, sum(lengths));
  maxActualOutput = Math.max(maxActualOutput, packed.length);

  rows.push({
    path:index + 1,
    labels:lengths.length,
    L:sum(lengths),
    Nbits:bitLength(N),
    rankBits:bitLength(expectedRank),
    digits:ring.result.k,
    ringBytes:ring.required,
    ringSlack:8192 - ring.required,
    outputBytes:packed.length,
    outputSlack:8192 - packed.length,
    reverseRawRowBytes:reverseRaw,
    reverseFactoredRowBytes:reverseFactored,
    workspacePayloadCapacity:workspaceCapacity,
    fourCalls:adaptiveResult.stats.fourCalls,
    fourScaledWins:adaptiveResult.stats.fourScaledWins,
    fourForwardWins:adaptiveResult.stats.fourForwardWins,
    fourScaledBitProxy:adaptiveResult.stats.fourScaledProxy,
    fourForwardBitProxy:adaptiveResult.stats.fourForwardProxy,
    maxFourSlotPayloadBytes:adaptiveResult.stats.maxFourSlotBytes,
    threeCalls:adaptiveResult.stats.threeCalls,
    threeScalar:adaptiveResult.stats.threeScalar,
    threeWide:adaptiveResult.stats.threeWide,
    threeTerms:adaptiveResult.stats.threeTerms,
    maxThreeOperandBits:adaptiveResult.stats.maxThreeBits,
    directCalls:adaptiveResult.stats.directCalls,
    ringCounters:ring.result.s,
    ringCycleModel:cycleModel(ring.result.s),
    wordSHA256:hashWord(adaptiveResult.word)
  });
  byteBankPaths.push({
    kind:"actual",
    path:index + 1,
    lengths:lengths.slice(),
    count:N.toString(),
    rank:expectedRank.toString(),
    firstMinusOne:(flow.first - 1n).toString(),
    ringRankBytes:Buffer.from(ring.rankBytes).toString("hex"),
    word:adaptiveResult.word
  });
}

console.log("HOST_V32_ACTUAL_FULL_WORDS=PASS paths=" + rows.length + " maxL=" + maxActualL + " maxOutput=" + maxActualOutput + " maxReverseFactoredRowBytes=" + maxReverseFactoredRow);
const M = (1n << 127n) - 1n;
const fullN = 47n ** 5778n;
const fullFirstAccepted = M - 1234567n;
const fullFirstOther = M / 2n;
const fullAccepted = runInOneSramBank(fullN, fullFirstAccepted, 1);
const fullOther = runInOneSramBank(fullN, fullFirstOther, -1);
assert(fullAccepted.rank === ringQA.oracle(fullN, fullFirstAccepted, 1).rank, "full-bound accepted rank mismatch");
assert(fullOther.rank === ringQA.oracle(fullN, fullFirstOther, -1).rank, "full-bound second rank mismatch");

// A deliberately late-start whole word: finish the first 24 labels before
// introducing labels 24..46. Rank it with the direct oracle, then unrank it
// with the adaptive path so the byte-bank lifecycle receives an exact word.
const lateLengths = Array(47).fill(6);
const lateWord = [];
for (let j = 0; j < 24; j++) lateWord.push(j);
for (let j = 0; j < 24; j++) for (let k = 1; k < lateLengths[j]; k++) lateWord.push(j);
for (let j = 24; j < 47; j++) lateWord.push(j);
for (let j = 24; j < 47; j++) for (let k = 1; k < lateLengths[j]; k++) lateWord.push(j);
const lateRanked = direct.walk(lateLengths, 0n, lateWord);
const lateUnranked = adaptiveWalk(lateLengths, lateRanked.rank);
assert(sameArray(lateUnranked.word, lateWord), "late-start adaptive round-trip mismatch");
assert(lateUnranked.N === lateRanked.N && lateUnranked.rank === lateRanked.rank, "late-start count/rank mismatch");
verifyWord(lateUnranked.word, lateLengths);
const lateRankBytes = new Uint8Array(byteLength(lateRanked.N) + 16);
ringQA.enc(lateRanked.rank, lateRankBytes);
byteBankPaths.push({
  kind:"late",
  lengths:lateLengths,
  count:lateRanked.N.toString(),
  rank:lateRanked.rank.toString(),
  firstMinusOne:"0",
  ringRankBytes:Buffer.from(lateRankBytes).toString("hex"),
  word:lateUnranked.word
});
const fullBoundExport = {
  count:fullN.toString(),
  firstAcceptedMinusOne:(fullFirstAccepted - 1n).toString(),
  acceptedRank:fullAccepted.rank.toString(),
  acceptedRankBytes:Buffer.from(fullAccepted.rankBytes).toString("hex"),
  firstOtherMinusOne:(fullFirstOther - 1n).toString(),
  otherRank:fullOther.rank.toString(),
  otherRankBytes:Buffer.from(fullOther.rankBytes).toString("hex"),
  outputBytes:Math.ceil(5778 * 6 / 8)
};

const B = 4012;
const R = B + 16;
let span = 0;
for (let sh = 0; sh < 127; sh++) span += R - (sh >> 3);
const worstCounts = {
  mul:2 * 253 * R,
  cmpStart:253 * R,
  cmpDiv:2 * span,
  cmpPost:2 * R,
  cmpCap:16,
  sub:2 * span,
  digit:2 * (253 - 1) * 16,
  shift:4 * span
};
worstCounts.cmp = worstCounts.cmpStart + worstCounts.cmpDiv + worstCounts.cmpPost + worstCounts.cmpCap;
const worstModel = cycleModel(worstCounts);
assert(worstModel.budgetFrames < 120000, "SM83 ring design budget exceeds 120000-frame envelope");
const maxOutput = Math.ceil(5778 * 6 / 8);
const maxWorkspaceCapacity = (11 * 8192) + (8192 - R) + (8192 - maxOutput);
release(41, ownerTable);
release(43, ownerTable);
assert(ownerTable[4] === 42, "releasing rank/count owners erased published output owner");
assert(ownerTable[3] === 0 && ownerTable.slice(5).every(x => x === 0), "lease release did not free only scratch owners");

const report = {
  checks: {
    ring: ringQA.checks,
    ringRejects: ringQA.rejections,
    actualWholeWords: rows.length,
    directReverseAdaptiveExact: true,
    packedOutputRoundTrips: rows.length,
    rankBytesPreservedDuringUnrank: rows.length,
    sameBankRingRuns: rows.length + 2
  },
  actualPaths: rows,
  adaptiveTotals: {
    fourCalls:totalFourCalls,
    fourScaledWins:totalFourScaledWins,
    fourForwardWins:totalFourForwardWins,
    threeCalls:totalThreeCalls,
    directCalls:totalDirectCalls,
    maxReverseRawRowBytes:maxReverseRawRow,
    maxReverseFactoredRowBytes:maxReverseFactoredRow,
    maxActualL,
    maxActualOutput,
    maxUnrankScratchPayloadCapacity:maxWorkspaceCapacity
  },
  sramPlan: {
    bankSize:8192,
    reservedBanks:[0,1,2],
    ownerIdsInThisTestAreSynthetic:true,
    ringRankOwner:41,
    ringRankBank:ringBanks,
    outputOwner:42,
    outputBank:outputBanks,
    unrankScratchOwner:43,
    unrankScratchBanks:unrankBanks,
    ringBankLayout:{
      N:{offset:0,bytes:4012},
      firstDigit:{offset:4012,bytes:16},
      mutableRankAndScratch:{offset:4028,bytes:4092},
      rankRegionBytes:4028,
      scratchBytes:64,
      tailSlackBytes:72,
      totalBytes:8120
    },
    outputBankLayout:{packedWordOffset:0,maxPackedBytes:4334,tailSlackBytes:3858},
    maxUnrankScratchPayloadCapacity:maxWorkspaceCapacity,
    reverseRowPayloadFits:maxReverseFactoredRow <= maxWorkspaceCapacity,
    reverseRowPayloadStatus:maxReverseFactoredRow <= maxWorkspaceCapacity ? "payload-fits-only" : "exceeds-available-payload",
    workspaceEvidenceScope:"reverse-suffix row payload comparison; not native allocation or a complete calendar invocation frame",
    outputOwnerSurvivesScratchRelease:true
  },
  ringCycleModel: {
    note:"SM83 T-cycle planning envelope only; no assembled V32 ROM or Native execution",
    fullBoundNBits:bitLength(fullN),
    B:4012,
    R,
    k:253,
    spanPerReduction:span,
    worstOperationCounts:worstCounts,
    mandatoryOperationFloorT:worstModel.floorT,
    mandatoryOperationFloorFrames:worstModel.floorFrames,
    designBudgetT:worstModel.budgetT,
    designBudgetFrames:worstModel.budgetFrames,
    limitFrames:120000,
    budgetBelowFrameLimit:worstModel.budgetFrames < 120000,
    perByteBudgetT:{mul:192,cmpDiv:160,sub:224,cmpStartPostCap:40,digit:64},
    fixedBudgetT:500000,
    bankSelectT:64,
    innerLoopBankSwitches:0,
    rankOutputAccessModel:{maxSymbols:5778,bankSelectT:64,perSymbolSwitches:2,perSymbolSwitchCycles:2*5778*64,perSymbolSwitchFrames:Math.ceil((2*5778*64)/70224),outputChunkBytes:64,outputChunks:Math.ceil(maxOutput/64),chunkSwitchCalls:2*Math.ceil(maxOutput/64),chunkSwitchCycles:2*Math.ceil(maxOutput/64)*64}
  },
  fullBoundSameBank: {
    accepted:{rankBits:bitLength(fullAccepted.rank),k:fullAccepted.result.k,rejected:fullAccepted.result.rejected,cycleModel:cycleModel(fullAccepted.result.s)},
    second:{rankBits:bitLength(fullOther.rank),k:fullOther.result.k,rejected:fullOther.result.rejected,cycleModel:cycleModel(fullOther.result.s)}
  },
  leaseRelease:{ringOwnerReleased:true,unrankScratchOwnerReleased:true,outputOwnerRetained:true}
};
if (exportPath) {
  fs.writeFileSync(exportPath, JSON.stringify({
    schema:"sm83-v32-byte-bank-input-v1",
    actualPaths:byteBankPaths.filter(x => x.kind === "actual"),
    latePath:byteBankPaths.find(x => x.kind === "late"),
    fullBound:fullBoundExport
  }));
}
console.log("HOST_V32_ADAPTIVE_FULL_WORD=" + JSON.stringify(report));
