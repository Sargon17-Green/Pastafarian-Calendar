'use strict';

const fs = require('fs');
const path = require('path');
const cp = require('child_process');

const BASE_SHA = '2cdc595b28796690b20de4d403d5755f46432d1b';
const NATIVE_EVIDENCE_SHA = '5f8409f5c3900f02c0d331682ce0b113ed9d184a';
const NATIVE_EVIDENCE_IMPORT = 'run=47892156370 job=146885002261 artifact=16094403057 source=5f8409f5c3900f02c0d331682ce0b113ed9d184a sha256=93f350cc7980f32a46b4bd39c4dd9bf157b1cae6f6565a0e68eddd40cf290c8a CRC PASS manifest20 driver_and_source_locks_exact Native21/PASIS PASS';
const BRANCH = 'qa/logo-ido-stage2-final-date-audit-20261205';
const M = (1n << 127n) - 1n;
const ANCHOR = {
  artifactId: 15539081132,
  artifactSha256: '0b6fb8a34fecc63e9035d2982211dee1664c793958c22cc2a381ca16361b030d',
  sourceSha: '1e50d24edf7cf70d5841461fc19ceb08d2dbbc8a',
  year: 5000,
  openIndex: -4,
  closeIndex: 4,
  openDay: -15057703,
  closeDay: -15053459,
  span: 4244,
};

const LOCKS = {
  'src/exact_integer.logo': 'f2c1a8aa5822423402cd5825255891183f0fc83c',
  'src/monster_bootstrap.logo': '817ff7323e1640decf4ee35147783f9875200f13',
  'src/stage02_boundary.logo': '7445e52e422ceefd537067d2d3e09a4e723d75d5',
  'src/stage02_context.logo': 'f8451359e6ddcf38bb823ff2b78c9acbfbcf7830',
  'src/stage02_counts.logo': '38a9f380ee62e39b31b9d247ff90a7111729e471',
  'src/stage02_stones.logo': 'ab569ef24d41cbe165fa743fdba4848943164c98',
  'src/stage02_hidden.logo': '54414e11b93869c649e617cfaaab017297bba25a',
  'src/stage02_visible_prefix.logo': '4f9cea70147722809e396e4e925e868834c848b1',
  'src/stage02_visible_ten.logo': '8ff5a4daba93e2c2fe2affcec28f563cf9adeb18',
  'src/stage02_visible_fifteen.logo': 'af57c76dc9e315c767c6ccb6097db35deeb2024c',
  'src/stage02_visible_twenty.logo': '5e1ff693d9563a3e5f56944eb8f72853a573d645',
  'src/stage02_visible_twentyfive.logo': '984dd38bb926a4c3244e3d105901939fcd0cc144',
  'src/stage02_visible_thirty.logo': '4fb8cb90411916927ca3547fc167b403ce2be1a1',
  'src/stage02_visible_thirtyfive.logo': '5c58c41abd5d63fb48dc9bcf11e7620dcf783f78',
  'src/stage02_visible_forty.logo': '08b473fcbc8d5890fdb90aaddf765808f9c555d7',
  'src/stage02_visible_fortyfive.logo': '5f21b5a5ac811e5ca15329e6717f24cfe9368a2b',
  'src/stage02_visible_fortysix.logo': '2864484f64234a17625045e16f3756eccc5db847',
  'src/stage02_sauce.logo': 'f74fd03fbccab378dfc5999f5d40ede0cc94fa88',
  'src/stage02_ask.logo': '8e15fa48c9e7f83d1df54aeb0929216945852e36',
  'src/stage02_choose_short.logo': 'a556145f52a6c59018b0ef216d7a4fc6813e0f23',
  'test/normative_reference.logo': '1c6665771bcb1b1ebec5ee0be0b861bb1c3cf376',
  'qa/logo_choose_rank_candidate.logo': 'b7d64f4ae8cc6a287f6bdb6b9fe9ac9a0d1fbed7',
  'qa/logo_choose_wide_limb_candidate_v3.logo': '34a952db7f3bb70a8258f37aee5bf97fc82a575e',
  'qa/logo_choose_rank_oracle.py': 'ab9bc2fcc9b3716b634b8e8e013594d13089ee3f',
  'qa/logo_month_geometry_candidate_v2.logo': '99e8c1477500d997ab3f8885c54f699b96d04ac8',
  'qa/logo_real_sauce_candidate.logo': 'd00b7507f3d36d56bde6e22209dfb3ee1688a874',
  'qa/logo_month_geometry_ask_candidate.logo': '312eb2b863e9fb5b7ee38174c3bbcd888858b775',
  'qa/logo_month_geometry_ask_driver.logo': '13ea673b50d200f5313e1ceadaf946a13c65992d',
};

function git(args) {
  return cp.execFileSync('git', args, { encoding: 'utf8' }).trim();
}

function checkLocks() {
  const head = git(['rev-parse', 'HEAD']);
  if (process.env.GITHUB_SHA && head !== process.env.GITHUB_SHA) {
    throw new Error(`HEAD ${head} != GITHUB_SHA ${process.env.GITHUB_SHA}`);
  }
  if (process.env.GITHUB_REF && process.env.GITHUB_REF !== `refs/heads/${BRANCH}`) {
    throw new Error(`unexpected ref ${process.env.GITHUB_REF}`);
  }
  cp.execFileSync('git', ['merge-base', '--is-ancestor', BASE_SHA, head]);
  cp.execFileSync('git', ['diff', '--exit-code', BASE_SHA, head, '--', 'src/', 'test/']);
  for (const [file, expected] of Object.entries(LOCKS)) {
    if (expected.startsWith('REPLACE_')) throw new Error(`unfilled source lock: ${file}`);
    const worktree = git(['hash-object', file]);
    const tree = git(['rev-parse', `HEAD:${file}`]);
    if (worktree !== expected || tree !== expected) {
      throw new Error(`source lock mismatch ${file}: worktree=${worktree}, tree=${tree}, expected=${expected}`);
    }
  }
  return head;
}

function buildDP(total, maxK) {
  const rows = new Array(maxK + 1);
  rows[0] = Array(total + 1).fill(0n);
  rows[0][0] = 1n;
  for (let k = 1; k <= maxK; k++) {
    const row = Array(total + 1).fill(0n);
    let window = 0n;
    for (let s = 0; s <= total; s++) {
      if (s >= 4) window += rows[k - 1][s - 4];
      if (s >= 124) window -= rows[k - 1][s - 124];
      row[s] = window;
    }
    rows[k] = row;
  }
  return rows;
}

function unrank(dp, total, k, rank1) {
  if (!Number.isInteger(total) || !Number.isInteger(k) || k < 1 || k >= dp.length || rank1 < 1n || rank1 > dp[k][total]) {
    throw new Error('unrank input outside exact DP domain');
  }
  let remaining = total;
  let rank = rank1;
  const out = [];
  for (let slots = k; slots > 0; slots--) {
    let chosen = null;
    for (let x = 4; x <= 123; x++) {
      const rest = remaining - x;
      const block = rest < 0 ? 0n : dp[slots - 1][rest];
      if (rank > block) rank -= block;
      else {
        chosen = x;
        remaining -= x;
        out.push(x);
        break;
      }
    }
    if (chosen === null) throw new Error(`unrank found no block at slots=${slots}`);
  }
  if (remaining !== 0 || rank !== 1n) throw new Error('unrank terminal invariant failed');
  return out;
}

function rankVector(dp, total, parts) {
  let remaining = total;
  let rank = 1n;
  for (let i = 0; i < parts.length; i++) {
    const slots = parts.length - i;
    const part = parts[i];
    for (let x = 4; x < part; x++) {
      const rest = remaining - x;
      if (rest >= 0) rank += dp[slots - 1][rest];
    }
    remaining -= part;
  }
  if (remaining !== 0) throw new Error('rank vector has wrong sum');
  return rank;
}

function* literal(total, slots, prefix = []) {
  if (slots === 0) {
    if (total === 0) yield prefix;
    return;
  }
  for (let x = 4; x <= 123 && x <= total; x++) {
    yield* literal(total - x, slots - 1, [...prefix, x]);
  }
}

function hostSelfTest() {
  let cases = 0;
  for (let total = 4; total <= 24; total++) {
    const dp = buildDP(total, 3);
    for (let k = 1; k <= 3; k++) {
      const vectors = [...literal(total, k)];
      if (dp[k][total] !== BigInt(vectors.length)) throw new Error('literal count mismatch');
      let ordinal = 0n;
      for (const parts of vectors) {
        ordinal++;
        const got = unrank(dp, total, k, ordinal);
        if (got.join(',') !== parts.join(',')) throw new Error('small unrank mismatch');
        if (rankVector(dp, total, parts) !== ordinal) throw new Error('small rank mismatch');
        cases++;
      }
    }
  }
  return cases;
}

function advance(value, step, modulus) {
  const next = value + BigInt(step);
  if (next < 1n) return modulus;
  if (next > modulus) return 1n;
  return next;
}

function answerAt(stream, k, modulus) {
  let value = stream.first;
  for (let i = 0; i < k; i++) value = advance(value, stream.step, modulus);
  return value;
}

function chooseRankBase(stream, count, base) {
  if (count < 1n || stream.first < 1n || stream.first > base || ![-1, 1].includes(stream.step)) {
    throw new Error('invalid chooser input');
  }
  if (count <= base) {
    const remainder = base % count;
    const limit = base - remainder;
    if (stream.first <= limit) return ((stream.first - 1n) % count) + 1n;
    return stream.step === 1 ? 1n : count;
  }
  let width = 1;
  let space = base;
  while (space < count) {
    space *= base;
    width++;
  }
  let wide = 1n;
  let weight = 1n;
  for (let j = 0; j < width; j++) {
    const digit = answerAt(stream, j, base) - 1n;
    wide += digit * weight;
    weight *= base;
  }
  const limit = space - (space % count);
  if (wide <= limit) return ((wide - 1n) % count) + 1n;
  return stream.step === 1 ? 1n : count;
}

function chooseRank(stream, count) {
  return chooseRankBase(stream, count, M);
}

function literalChooseRank(stream, count, base) {
  let width = 1;
  let space = base;
  while (space < count) {
    space *= base;
    width++;
  }
  let wide = 1n;
  let weight = 1n;
  for (let j = 0; j < width; j++) {
    wide += (answerAt(stream, j, base) - 1n) * weight;
    weight *= base;
  }
  const limit = space - (space % count);
  let walked = 0;
  while (wide > limit) {
    wide = advance(wide, stream.step, space);
    if (++walked > Number(space)) throw new Error('literal chooser self-test failed to terminate');
  }
  return ((wide - 1n) % count) + 1n;
}

function chooserSelfTest() {
  const base = 5n;
  let cases = 0;
  for (let count = 1n; count <= 125n; count++) {
    for (let first = 1n; first <= base; first++) {
      for (const step of [-1, 1]) {
        const stream = { first, step };
        const got = chooseRankBase(stream, count, base);
        const expected = literalChooseRank(stream, count, base);
        if (got !== expected) throw new Error(`chooser host self-test mismatch N=${count} first=${first} step=${step}`);
        cases++;
      }
    }
  }
  return cases;
}

function parseBI(raw, label) {
  const nested = raw.match(/^\\[(-?\\d+)\\s+\\[([0-9 ]+)\\]\\]$/);
  const flat = raw.match(/^(-?\\d+)\\s+\\[([0-9 ]+)\\]$/);
  const m = nested || flat;
  if (!m || !m[2].trim()) throw new Error(`${label}: malformed BI ${raw}`);
  const sign = BigInt(m[1]);
  const digits = m[2].trim().split(/\\s+/).map(BigInt);
  let value = 0n;
  for (let i = digits.length - 1; i >= 0; i--) value = value * 10000n + digits[i];
  return sign * value;
}

function marker(log, name) {
  const lines = log.split(/\r?\n/).filter(line => line.startsWith(`${name} `));
  if (lines.length !== 1) throw new Error(`${name}: expected exactly one marker, found ${lines.length}`);
  return lines[0].slice(name.length + 1).trim();
}

function parseStream(log, name) {
  const raw = marker(log, name);
  const nested = raw.match(/^(\[-?\d+\s+\[[0-9 ]+\]\])\s+(-?\d+)$/);
  const flat = raw.match(/^(-?\d+)\s+\[([0-9 ]+)\]\s+(-?\d+)$/);
  let biRaw;
  let stepRaw;
  if (nested) {
    biRaw = nested[1];
    stepRaw = nested[2];
  } else if (flat) {
    // UCBLogo PRINT/SENTENCE flattens the outer BI list in the marker.
    // Reconstruct the canonical [sign [base-10000 limbs]] representation.
    biRaw = `[${flat[1]} [${flat[2]}]]`;
    stepRaw = flat[3];
  } else {
    throw new Error(`${name}: malformed stream ${raw}`);
  }
  const step = Number(stepRaw);
  if (!Number.isSafeInteger(step) || ![-1, 1].includes(step)) {
    throw new Error(`${name}: invalid stream step ${stepRaw}`);
  }
  return { first: parseBI(biRaw, name), step };
}

function streamParserSelfTest() {
  const flatStream = parseStream('MGI_STREAM_FIX 1 [3179 2976] 1', 'MGI_STREAM_FIX');
  const nestedStream = parseStream('MGI_STREAM_FIX [1 [3179 2976]] 1', 'MGI_STREAM_FIX');
  if (flatStream.first !== nestedStream.first || flatStream.step !== nestedStream.step ||
      flatStream.first !== 29763179n || flatStream.step !== 1) {
    throw new Error('flat/nested ASK stream parser fixture mismatch');
  }

  const flatBI = parseBI('1 [3179 2976]', 'MGI_BI_FIX');
  const nestedBI = parseBI('[1 [3179 2976]]', 'MGI_BI_FIX');
  if (flatBI !== nestedBI || flatBI !== 29763179n) {
    throw new Error('flat/nested BI parser fixture mismatch');
  }

  const flatList = parseList('MGI_LIST_FIX 4 5 6', 'MGI_LIST_FIX');
  const nestedList = parseList('MGI_LIST_FIX [4 5 6]', 'MGI_LIST_FIX');
  if (flatList.join(',') !== nestedList.join(',') || flatList.join(',') !== '4,5,6') {
    throw new Error('flat/nested list parser fixture mismatch');
  }
  return 6;
}

function parseSmall(log, name) {
  const raw = marker(log, name);
  if (!/^-?\d+$/.test(raw)) throw new Error(`${name}: malformed small integer ${raw}`);
  const n = Number(raw);
  if (!Number.isSafeInteger(n)) throw new Error(`${name}: unsafe small integer ${raw}`);
  return n;
}

function parseList(log, name) {
  const raw = marker(log, name);
  const nested = raw.match(/^\\[([0-9 ]*)\\]$/);
  const flat = raw.match(/^[0-9]+(?:\\s+[0-9]+)*$/);
  const body = nested ? nested[1] : (flat ? raw : null);
  if (body === null) throw new Error(`${name}: malformed list ${raw}`);
  return body.trim() ? body.trim().split(/\\s+/).map(Number) : [];
}

function writePrepare(dir) {
  const head = checkLocks();
  fs.mkdirSync(dir, { recursive: true });
  const selfTests = hostSelfTest();
  const chooserTests = chooserSelfTest();
  const streamParserCases = streamParserSelfTest();
  const dp = buildDP(ANCHOR.span, 47);
  const counts = {};
  for (let k = 35; k <= 47; k++) counts[k] = dp[k][ANCHOR.span].toString();
  fs.writeFileSync(path.join(dir, 'driver.logo'), fs.readFileSync('qa/logo_month_geometry_ask_driver.logo'));
  fs.writeFileSync(path.join(dir, 'source-sha.txt'), `${head}\n`);
  fs.writeFileSync(path.join(dir, 'source-locks.json'), JSON.stringify(LOCKS, null, 2) + '\n');
  const blobList = git(['ls-tree', '-r', 'HEAD', 'src/', 'test/normative_reference.logo',
    'qa/logo_choose_rank_candidate.logo', 'qa/logo_choose_wide_limb_candidate_v3.logo',
    'qa/logo_choose_rank_oracle.py', 'qa/logo_month_geometry_candidate_v2.logo',
    'qa/logo_real_sauce_candidate.logo', 'qa/logo_month_geometry_ask_candidate.logo',
    'qa/logo_month_geometry_ask_driver.logo']);
  fs.writeFileSync(path.join(dir, 'source-blobs.txt'), blobList + '\n');
  fs.writeFileSync(path.join(dir, 'anchor-evidence.txt'), [
    `artifact_id=${ANCHOR.artifactId}`,
    `outer_sha256=${ANCHOR.artifactSha256}`,
    `source_sha=${ANCHOR.sourceSha}`,
    `year=${ANCHOR.year}`,
    `open_index=${ANCHOR.openIndex}`,
    `close_index=${ANCHOR.closeIndex}`,
    `open_day=${ANCHOR.openDay}`,
    `close_day=${ANCHOR.closeDay}`,
    `span=${ANCHOR.span}`,
  ].join('\n') + '\n');
  fs.writeFileSync(path.join(dir, 'host-counts.json'), JSON.stringify(counts, null, 2) + '\n');
  fs.writeFileSync(path.join(dir, 'host.log'), [
    `MGI_HOST_SELFTEST_CASES ${selfTests}`,
    'MGI_HOST_SELFTEST_PASS',
    `MGI_HOST_CHOOSE_SELFTEST_CASES ${chooserTests}`,
    'MGI_HOST_CHOOSE_SELFTEST_PASS',
    `MGI_HOST_STREAM_PARSER_CASES ${streamParserCases}`,
    'MGI_HOST_STREAM_PARSER_PASS',
    `MGI_HOST_SPAN ${ANCHOR.span}`,
    `MGI_HOST_K_BOUNDS 35 47`,
    `MGI_HOST_CANDIDATE_COUNTS ${Object.keys(counts).length}`,
  ].join('\n') + '\n');
  fs.writeFileSync(path.join(dir, 'limits.txt'), 'VA_KiB=2097152\nwall_seconds=2400\nchoose_rank_wall_seconds=900\n');
  console.log(fs.readFileSync(path.join(dir, 'host.log'), 'utf8').trim());
}

function verify(dir) {
  const head = checkLocks();
  const sourceSha = fs.readFileSync(path.join(dir, 'source-sha.txt'), 'utf8').trim();
  if (sourceSha !== head) throw new Error(`artifact source SHA ${sourceSha} != HEAD ${head}`);
  const triggerSha = fs.readFileSync(path.join(dir, 'trigger-sha.txt'), 'utf8').trim();
  if (triggerSha !== head) throw new Error(`trigger SHA ${triggerSha} != HEAD ${head}`);
  const nativeSourceSha = fs.readFileSync(path.join(dir, 'native-source-sha.txt'), 'utf8').trim();
  const nativeTriggerSha = fs.readFileSync(path.join(dir, 'native-trigger-sha.txt'), 'utf8').trim();
  if (nativeSourceSha !== NATIVE_EVIDENCE_SHA || nativeTriggerSha !== NATIVE_EVIDENCE_SHA) {
    throw new Error(`imported Native source/trigger SHA mismatch: ${nativeSourceSha}/${nativeTriggerSha}`);
  }
  cp.execFileSync('git', ['merge-base', '--is-ancestor', nativeSourceSha, head]);
  const nativeImport = fs.readFileSync(path.join(dir, 'native-import.txt'), 'utf8').trim();
  if (nativeImport !== NATIVE_EVIDENCE_IMPORT) throw new Error('exact prior Native import receipt mismatch');
  const importedDriver = fs.readFileSync(path.join(dir, 'driver.logo'));
  if (!importedDriver.equals(fs.readFileSync('qa/logo_month_geometry_ask_driver.logo'))) {
    throw new Error('imported Native driver differs from current tracked driver');
  }
  const ucblogoSha = fs.readFileSync(path.join(dir, 'ucblogo-sha.txt'), 'utf8').trim();
  if (ucblogoSha !== 'UCBOLOGO_SOURCE_SHA=a0215433f07384e4c42fe247525867f11e6f32f7') throw new Error(`unexpected UCBLogo source ${ucblogoSha}`);
  const sourceLocks = JSON.parse(fs.readFileSync(path.join(dir, 'source-locks.json'), 'utf8'));
  if (JSON.stringify(sourceLocks) !== JSON.stringify(LOCKS)) throw new Error('artifact source-locks.json differs from gate lock table');
  const blobLines = fs.readFileSync(path.join(dir, 'source-blobs.txt'), 'utf8').split(/\r?\n/);
  for (const [file, sha] of Object.entries(LOCKS)) {
    if (!blobLines.some(line => line.endsWith(`\t${file}`) && line.includes(`blob ${sha}\t`))) {
      throw new Error(`source-blobs.txt missing exact tree lock ${file}`);
    }
  }
  const limits = fs.readFileSync(path.join(dir, 'limits.txt'), 'utf8');
  if (limits !== 'VA_KiB=2097152\nwall_seconds=2400\nchoose_rank_wall_seconds=900\n') throw new Error('resource limits record mismatch');
  const nativeResource = fs.readFileSync(path.join(dir, 'resource.log'), 'utf8');
  const chooseResource = fs.readFileSync(path.join(dir, 'choose-rank-resource.log'), 'utf8');
  for (const [name, resource] of [['integration', nativeResource], ['choose-rank', chooseResource]]) {
    if (!resource.includes('Maximum resident set size') || !resource.includes('Exit status: 0')) {
      throw new Error(`${name} resource log lacks completed time/maximum-RSS evidence`);
    }
  }
  const nativeExit = fs.readFileSync(path.join(dir, 'native-exit.txt'), 'utf8').trim();
  const chooseExit = fs.readFileSync(path.join(dir, 'choose-rank-exit.txt'), 'utf8').trim();
  if (nativeExit !== '0' || chooseExit !== '0') throw new Error(`nonzero Native exit native=${nativeExit}, choose=${chooseExit}`);
  const hostLog = fs.readFileSync(path.join(dir, 'host.log'), 'utf8');
  const chooseHostLog = fs.readFileSync(path.join(dir, 'choose-rank-host.log'), 'utf8');
  if (!hostLog.includes('MGI_HOST_SELFTEST_PASS') || !hostLog.includes('MGI_HOST_SELFTEST_CASES 629') ||
      !hostLog.includes('MGI_HOST_CHOOSE_SELFTEST_PASS') || !hostLog.includes('MGI_HOST_CHOOSE_SELFTEST_CASES 1250') ||
      !hostLog.includes('MGI_HOST_STREAM_PARSER_PASS') || !hostLog.includes('MGI_HOST_STREAM_PARSER_CASES 6')) {
    throw new Error('independent DP/chooser/stream-parser host self-test missing');
  }
  if (!chooseHostLog.includes('QR_HOST_PASS') || !chooseHostLog.includes('QR_HOST_SELFTEST_CASES 4548') || !chooseHostLog.includes('QR_NATIVE_NOT_RUN')) {
    throw new Error('CHOOSE.RANK independent Python oracle preparation missing');
  }
  const native = fs.readFileSync(path.join(dir, 'native.log'), 'utf8');
  const choose = fs.readFileSync(path.join(dir, 'choose-rank-native.log'), 'utf8');
  if (/MGI_FAIL|MGI_NATIVE_FAIL|MGI_NATIVE_COUNT_FAIL|You don.t say what to do with|I don.t know how to|not enough inputs|doesn.t like|too many inputs|ERORO:/i.test(native)) {
    throw new Error('Native integration log contains a failure or Logo runtime error');
  }
  if (/QR_FAIL|QR_NATIVE_FAIL|QR_NATIVE_COUNT_FAIL|QR_NATIVE_CHECK_COUNT_FAIL|You don.t say what to do with|I don.t know how to|not enough inputs|doesn.t like|too many inputs|ERORO:/i.test(choose)) {
    throw new Error('CHOOSE.RANK Native log contains a failure or Logo runtime error');
  }
  if (!choose.split(/\r?\n/).includes('QR_NATIVE_CASES 39') ||
      !choose.split(/\r?\n/).includes('QR_NATIVE_CHECKS 156') ||
      !choose.split(/\r?\n/).includes('QR_NATIVE_PASS')) {
    throw new Error('CHOOSE.RANK 39/156 Native gate missing');
  }
  if (!native.split(/\r?\n/).includes('MGI_NATIVE_CHECKS 21') ||
      !native.split(/\r?\n/).includes('MGI_NATIVE_PASIS')) {
    throw new Error('month ASK integration 21-check Native gate missing');
  }

  const stream30 = parseStream(native, 'MGI_STREAM30');
  const oracle30 = parseStream(native, 'MGI_ORACLE_STREAM30');
  const stream31 = parseStream(native, 'MGI_STREAM31');
  const oracle31 = parseStream(native, 'MGI_ORACLE_STREAM31');
  if (stream30.first !== oracle30.first || stream30.step !== oracle30.step) throw new Error('production ASK(3,30) differs from independent normative ASK');
  if (stream31.first !== oracle31.first || stream31.step !== oracle31.step) throw new Error('production ASK(3,31) differs from independent normative ASK');

  const anchor = marker(native, 'MGI_ANCHOR').split(/\s+/).map(Number);
  if (anchor.join(',') !== '5000,-4,4,4244') throw new Error(`unexpected frozen anchor ${anchor}`);
  const total = parseSmall(native, 'MGI_SPAN');
  if (total !== ANCHOR.span) throw new Error(`span ${total} != accepted anchor ${ANCHOR.span}`);
  const minK = Math.ceil(total / 123);
  const maxK = Math.min(47, Math.floor(total / 4));
  if (minK !== 35 || maxK !== 47) throw new Error(`unexpected K bounds ${minK}..${maxK}`);

  const monthN = parseSmall(native, 'MGI_MONTH_COUNT_N');
  if (monthN !== maxK - minK + 1) throw new Error('month-count candidate cardinality mismatch');
  const rank30 = parseBI(marker(native, 'MGI_MONTH_COUNT_RANK'), 'MGI_MONTH_COUNT_RANK');
  const expectedRank30 = chooseRank(stream30, BigInt(monthN));
  if (rank30 !== expectedRank30) throw new Error(`month-count rank ${rank30} != independent BigInt ${expectedRank30}`);
  const monthCount = parseSmall(native, 'MGI_MONTH_COUNT');
  if (monthCount !== minK + Number(expectedRank30) - 1) throw new Error('month-count selected value mismatch');

  const dp = buildDP(total, 47);
  const lengthN = dp[monthCount][total];
  const printedLengthN = parseBI(marker(native, 'MGI_LENGTH_N'), 'MGI_LENGTH_N');
  if (printedLengthN !== lengthN) throw new Error(`month-length count ${printedLengthN} != independent DP ${lengthN}`);
  const rank31 = parseBI(marker(native, 'MGI_LENGTH_RANK'), 'MGI_LENGTH_RANK');
  const expectedRank31 = chooseRank(stream31, lengthN);
  if (rank31 !== expectedRank31) throw new Error(`month-length rank ${rank31} != independent BigInt ${expectedRank31}`);
  const lengths = parseList(native, 'MGI_MONTH_LENGTHS');
  if (lengths.length !== monthCount) throw new Error('month-length vector has wrong length');
  if (lengths.reduce((a, b) => a + b, 0) !== total) throw new Error('month-length vector has wrong sum');
  if (lengths.some(x => !Number.isInteger(x) || x < 4 || x > 123)) throw new Error('month-length vector outside [4,123]');
  const expectedLengths = unrank(dp, total, monthCount, expectedRank31);
  if (lengths.join(',') !== expectedLengths.join(',')) throw new Error('month-length vector differs from independent DP unrank');
  const inverseRank = rankVector(dp, total, lengths);
  if (inverseRank !== expectedRank31) throw new Error('independent DP rank/unrank inverse mismatch');

  console.log(`MGI_HOST_VERIFY_PASS monthCount=${monthCount} lengthN=${lengthN} lengthRank=${rank31}`);
  console.log(`MGI_MONTH_LENGTHS ${lengths.join(' ')}`);
  console.log('MGI_INDEPENDENT_DP_DIFFERENTIAL=PASS');
}

const [mode, dir] = process.argv.slice(2);
if (!mode || !dir) {
  console.error('usage: node logo_month_geometry_ask_gate.js prepare|verify <evidence-dir>');
  process.exit(2);
}
try {
  if (mode === 'prepare') writePrepare(dir);
  else if (mode === 'verify') verify(dir);
  else if (mode === 'selftest') {
    const cases = hostSelfTest();
    const chooserCases = chooserSelfTest();
    console.log(`MGI_HOST_SELFTEST_CASES ${cases}`);
    console.log('MGI_HOST_SELFTEST_PASS');
    console.log(`MGI_HOST_CHOOSE_SELFTEST_CASES ${chooserCases}`);
    console.log('MGI_HOST_CHOOSE_SELFTEST_PASS');
  } else throw new Error(`unknown mode ${mode}`);
} catch (error) {
  console.error(error && error.stack ? error.stack : String(error));
  process.exit(1);
}
