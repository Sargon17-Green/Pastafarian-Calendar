'use strict';
// PC-BRANCH-LOGO-IDO | Sendependa oraklo por QA. Etiketi komencas ye 0.
// La sufixa distribuo uzas la retrograda rekursado di
// logo_weave_residual_rolling_count_v1.js nur por etiketi ne apertita.
// Nula rango, rezulto di frata bloko o selektita vorto eniras la kalkulo.

function setupOracle(v) {
  if (!Array.isArray(v)) throw Error('vektoro ne valida');
  const lengths = Array.from(v), k = lengths.length;
  if (lengths.some(x => !Number.isSafeInteger(x) || x < 1) ||
      !Number.isSafeInteger(lengths.reduce((s, x) => s + x, 0))) {
    throw Error('longeso ne valida');
  }

  // a[i][t] nombras la vorti di la sufixo i..k-1 kun unesma fermo ye t.
  // Por insertar m kopii, la unesma okupas poziciono 1. La lasta
  // sequas q anciena simboli. La anciena fermo mustas eventar pos q.
  // On selektas m-2 pozicioni inter la du extrema kopii.
  const a = new Array(k);
  for (let i = k - 1; i >= 0; --i) {
    const m = lengths[i];
    if (i === k - 1) {
      a[i] = Array(m + 1).fill(0n);
      a[i][m] = 1n;
      continue;
    }
    const old = a[i + 1];
    let tail = old.reduce((s, x) => s + x, 0n);
    if (m === 1) {
      a[i] = [0n, tail];
      continue;
    }
    const row = Array(m + old.length - 1).fill(0n);
    let b = 1n;
    for (let q = 0; q < old.length - 1; ++q) {
      row[m + q] = b * tail;
      tail -= old[q + 1];
      b = b * BigInt(q + m - 1) / BigInt(q + 1);
    }
    a[i] = row;
  }

  // Interplektar R simboli ja apertita kun un sufixa vorto.
  // Omna R preiras la unesma fermo dil sufixo. Por fermo ye t
  // esas C(R+t-1,R) manieri, inkluzive la kazo R=0.
  const weights = Array.from({length: k}, () => new Map());
  function weight(o, R) {
    if (o === k) return 1n;
    if (weights[o].has(R)) return weights[o].get(R);
    const row = a[o];
    let value = 0n, b = 1n;
    for (let t = 1; t < row.length; ++t) {
      value += row[t] * b;
      b = b * BigInt(R + t) / BigInt(t);
    }
    weights[o].set(R, value);
    return value;
  }

  // La tabelo kontenas nur binomiali, ne nombri di vorti.
  const rows = new Map();
  function choose(n, m) {
    m = Math.min(m, n - m);
    if (m === 0) return 1n;
    if (!rows.has(n)) rows.set(n, [1n]);
    const row = rows.get(n);
    for (let j = row.length; j <= m; ++j) {
      row.push(row[j - 1] * BigInt(n - j + 1) / BigInt(j));
    }
    return row[m];
  }

  return function count(r, o) {
    if (!Array.isArray(r) || r.length !== k ||
        !Number.isInteger(o) || o < 0 || o > k) throw Error('stato ne valida');
    let R = 0, W = 1n;
    for (let j = 0; j < k; ++j) {
      const m = r[j];
      if (!Number.isInteger(m) || m < 0 || m > lengths[j]) throw Error('resto ne valida');
      if (j >= o) {
        if (m !== lengths[j]) throw Error('sufixo chanjita ante aperto');
      } else if (m === 0) {
        if (R !== 0) throw Error('fermo exter la prefixo');
      } else {
        // Singla nova etiketo en la vorto dil apertiti mustas
        // finar laste. Selektez la cetera m-1 pozicioni libere.
        R += m;
        W *= choose(R - 1, m - 1);
      }
    }
    return W * weight(o, R);
  };
}

module.exports = {setupOracle};
