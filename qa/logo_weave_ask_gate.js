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
  if (lines.length !== 1) throw new Error(name + ': atendita unu marko, trovita ' + lines.length);
  return lines[0].slice(name.length + 1).trim();
}

function phase(log, name) {
  const n = log.split(/\r?\n/).filter(line => line.trim() === name).length;
  if (n !== 1) throw new Error(name + ': atendita unu faza marko, trovita ' + n);
}

function parseBI(raw, label) {
  const nested = raw.match(/^\[(-?\d+)\s+\[([0-9 ]+)\]\]$/);
  const flat = raw.match(/^(-?\d+)\s+\[([0-9 ]+)\]$/);
  const m = nested || flat;
  if (!m || !m[2].trim()) throw new Error(label + ': BI ne valida ' + raw);
  const sign = BigInt(m[1]);
  const digits = m[2].trim().split(/\s+/).map(BigInt);
  let value = 0n;
  for (let i = digits.length - 1; i >= 0; i--) value = value * 10000n + digits[i];
  return sign * value;
}

function parseSmall(log, name) {
  const raw = marker(log, name);
  if (!/^-?\d+$/.test(raw)) throw new Error(name + ': malvalida malgranda entjero ' + raw);
  const n = Number(raw);
  if (!Number.isSafeInteger(n)) throw new Error(name + ': nesekura malgranda entjero ' + raw);
  return n;
}

function parseList(log, name) {
  const raw = marker(log, name);
  const nested = raw.match(/^\[([0-9 ]*)\]$/);
  const flat = raw.match(/^[0-9]+(?:\s+[0-9]+)*$/);
  const body = nested ? nested[1] : (flat ? raw : null);
  if (body === null) throw new Error(name + ': malvalida listo ' + raw.slice(0, 120));
  return body.trim() ? body.trim().split(/\s+/).map(Number) : [];
}

function answerAt(stream, index) {
  const raw = stream.first + BigInt(stream.step) * BigInt(index);
  return ((raw - 1n) % M + M) % M + 1n;
}

function chooseRank(stream, count) {
  if (count < 1n || stream.first < 1n || stream.first > M || ![-1, 1].includes(stream.step)) {
    throw new Error('malvalida selektilo');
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
    throw new Error('Native-logu kontenas fiasko o Logo-runtima eroro');
  }
  for (const name of ['WX_ASK_PHASE_STREAM','WX_ASK_PHASE_COUNT','WX_ASK_PHASE_RANK','WX_ASK_PHASE_UNRANK']) phase(log, name);
  if (!log.split(/\r?\n/).some(line => line.trim() === 'WX_ASK_NATIVE_PASIS')) throw new Error('Native PASS-marko mankas');
  if (parseSmall(log, 'WX_ASK_CHECKS') !== 24) throw new Error('Native nombro di aserti ne konkordas');
  if (parseSmall(log, 'WX_ASK_CRT_CACHE_HITS') < 1) throw new Error('Native ne uzis la verifikita CRT-cache');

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

  if (!equal(lengths, ANCHOR)) throw new Error('month-length vektoro diferas de la frostigita Year-5000 ankro');
  if (monthCount !== 45 || lengths.length !== 45 || lengths.reduce((a, b) => a + b, 0) !== 4244) {
    throw new Error('dimensioni o sumo di month-length ne konkordas');
  }
  if (lengths.some(x => !Number.isInteger(x) || x < 4 || x > 123)) throw new Error('limiti di month-length ne konkordas');
  const expectedTotal = countResidual(lengths, 0);
  if (total !== expectedTotal) throw new Error('Native weave-totalo diferas de la independanta BigInt residual-DP');
  const expectedRank = chooseRank(stream, expectedTotal);
  if (rank !== expectedRank || oracleRank !== expectedRank || inverse !== expectedRank) {
    throw new Error('Native ASK/CHOOSE.RANK/retro-rango diferas de la independanta BigInt-rango');
  }
  if (weave.length !== 4244 || !valid(lengths, weave)) throw new Error('invarianto di weave-longeco/nombro/ordino ne pasas');
  const expectedWeave = fastUnrank(lengths, expectedRank);
  if (!equal(weave, expectedWeave)) throw new Error('Native weave diferas de la independanta BigInt unrank');
  if (fastRank(lengths, weave) !== expectedRank) throw new Error('independanta host retro-rango ne konkordas');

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
