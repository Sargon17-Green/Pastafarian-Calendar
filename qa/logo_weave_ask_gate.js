'use strict';
// PC-BRANCH-LOGO-IDO | Independanta host-kontrolo por Appendix-A weaving.
const fs = require('fs');
const crypto = require('crypto');
const { countResidual } = require('./logo_weave_residual_rolling_count_v1.js');
const { fastRank, fastUnrank } = require('./logo_weave_lexicographic_extrema_v2.js');
const { valid } = require('./logo_weave_lexicographic_rank_v1.js');

const M = (1n << 127n) - 1n;
const ANCHOR = [115,108,119,109,106,81,115,114,117,120,98,52,81,97,121,97,115,96,107,61,106,115,119,39,84,103,115,107,55,119,97,50,122,110,81,54,101,83,88,40,25,77,98,122,105];

function marker(log, name) {
  const lines = log.split(/\r?\n/).filter(line => line.startsWith(name + ' '));
  if (lines.length !== 1) throw new Error(name + ': expected one marker, found ' + lines.length);
  return lines[0].slice(name.length + 1).trim();
}

function phase(log, name) {
  const n = log.split(/\r?\n/).filter(line => line.trim() === name).length;
  if (n !== 1) throw new Error(name + ': expected one phase marker, found ' + n);
}

function parseBI(raw, label) {
  const nested = raw.match(/^\[(-?\d+)\s+\[([0-9 ]+)\]\]$/);
  const flat = raw.match(/^(-?\d+)\s+\[([0-9 ]+)\]$/);
  const m = nested || flat;
  if (!m || !m[2].trim()) throw new Error(label + ': malformed BI ' + raw);
  const sign = BigInt(m[1]);
  const digits = m[2].trim().split(/\s+/).map(BigInt);
  let value = 0n;
  for (let i = digits.length - 1; i >= 0; i--) value = value * 10000n + digits[i];
  return sign * value;
}

function parseSmall(log, name) {
  const raw = marker(log, name);
  if (!/^-?\d+$/.test(raw)) throw new Error(name + ': malformed small integer ' + raw);
  const n = Number(raw);
  if (!Number.isSafeInteger(n)) throw new Error(name + ': unsafe small integer ' + raw);
  return n;
}

function parseList(log, name) {
  const raw = marker(log, name);
  const nested = raw.match(/^\[([0-9 ]*)\]$/);
  const flat = raw.match(/^[0-9]+(?:\s+[0-9]+)*$/);
  const body = nested ? nested[1] : (flat ? raw : null);
  if (body === null) throw new Error(name + ': malformed list ' + raw.slice(0, 120));
  return body.trim() ? body.trim().split(/\s+/).map(Number) : [];
}

function answerAt(stream, index) {
  const raw = stream.first + BigInt(stream.step) * BigInt(index);
  return ((raw - 1n) % M + M) % M + 1n;
}

function chooseRank(stream, count) {
  if (count < 1n || stream.first < 1n || stream.first > M || ![-1, 1].includes(stream.step)) {
    throw new Error('invalid chooser input');
  }
  if (count <= M) {
    const remainder = M % count;
    const limit = M - remainder;
    if (stream.first <= limit) return ((stream.first - 1n) % count) + 1n;
    return stream.step === 1 ? 1n : count;
  }
  let width = 1;
  let space = M;
  while (space < count) {
    space *= M;
    width++;
  }
  let wide = 1n;
  let weight = 1n;
  for (let j = 0; j < width; j++) {
    wide += (answerAt(stream, j) - 1n) * weight;
    weight *= M;
  }
  const limit = space - (space % count);
  if (wide <= limit) return ((wide - 1n) % count) + 1n;
  return stream.step === 1 ? 1n : count;
}

function equal(a, b) {
  return a.length === b.length && a.every((x, i) => x === b[i]);
}

function verify(logPath) {
  const log = fs.readFileSync(logPath, 'utf8');
  if (/WX_ASK_FAIL|WX_ASK_NATIVE_FAIL|WX_ASK_COUNT_FAIL|ERORO:|out of memory|You don.t say what to do with|I don.t know how to|not enough inputs|doesn.t like|too many inputs/i.test(log)) {
    throw new Error('Native log contains failure or Logo runtime error');
  }
  for (const name of ['WX_ASK_PHASE_STREAM','WX_ASK_PHASE_COUNT','WX_ASK_PHASE_RANK','WX_ASK_PHASE_UNRANK']) phase(log, name);
  if (!log.split(/\r?\n/).some(line => line.trim() === 'WX_ASK_NATIVE_PASIS')) throw new Error('Native PASS marker missing');
  if (parseSmall(log, 'WX_ASK_CHECKS') !== 23) throw new Error('Native assertion count mismatch');

  const lengths = parseList(log, 'WX_ASK_LENGTHS');
  const weave1 = parseList(log, 'WX_ASK_WEAVE');
  const weave = weave1.map(x => x - 1);
  const monthCount = parseSmall(log, 'WX_ASK_MONTH_COUNT');
  const stream = {
    first: parseBI(marker(log, 'WX_ASK_STREAM_FIRST'), 'WX_ASK_STREAM_FIRST'),
    step: parseSmall(log, 'WX_ASK_STREAM_STEP')
  };
  const total = parseBI(marker(log, 'WX_ASK_TOTAL'), 'WX_ASK_TOTAL');
  const rank = parseBI(marker(log, 'WX_ASK_RANK'), 'WX_ASK_RANK');
  const oracleRank = parseBI(marker(log, 'WX_ASK_ORACLE_RANK'), 'WX_ASK_ORACLE_RANK');
  const inverse = parseBI(marker(log, 'WX_ASK_INVERSE'), 'WX_ASK_INVERSE');

  if (!equal(lengths, ANCHOR)) throw new Error('month-length vector differs from frozen Year-5000 anchor');
  if (monthCount !== 45 || lengths.length !== 45 || lengths.reduce((a, b) => a + b, 0) !== 4244) {
    throw new Error('month-length dimensions or sum mismatch');
  }
  if (lengths.some(x => !Number.isInteger(x) || x < 4 || x > 123)) throw new Error('month-length bounds mismatch');
  const expectedTotal = countResidual(lengths, 0);
  if (total !== expectedTotal) throw new Error('Native weave total differs from independent BigInt residual-DP');
  const expectedRank = chooseRank(stream, expectedTotal);
  if (rank !== expectedRank || oracleRank !== expectedRank || inverse !== expectedRank) {
    throw new Error('Native ASK/CHOOSE.RANK/roundtrip rank differs from independent BigInt rank');
  }
  if (weave.length !== 4244 || !valid(lengths, weave)) throw new Error('weave length/count/order invariant failed');
  const expectedWeave = fastUnrank(lengths, expectedRank);
  if (!equal(weave, expectedWeave)) throw new Error('Native weave differs from independent BigInt unrank');
  if (fastRank(lengths, weave) !== expectedRank) throw new Error('independent host inverse rank mismatch');

  const digest = crypto.createHash('sha256').update(weave.join(',')).digest('hex');
  console.log('WX_ASK_HOST_VERIFY_PASS');
  console.log('WX_ASK_HOST_TOTAL_DIGITS ' + total.toString().length);
  console.log('WX_ASK_HOST_RANK_DIGITS ' + rank.toString().length);
  console.log('WX_ASK_HOST_WEAVE_LENGTH ' + weave.length);
  console.log('WX_ASK_HOST_WEAVE_SHA256 ' + digest);
}

const [mode, logPath] = process.argv.slice(2);
if (mode !== 'verify' || !logPath) {
  console.error('uzo: node qa/logo_weave_ask_gate.js verify <native-log>');
  process.exit(2);
}
try {
  verify(logPath);
} catch (error) {
  console.error(error && error.stack ? error.stack : String(error));
  process.exit(1);
}
