// Stage23 QA-only guarded SAVE overlay generator.
// Usage: node qa/stage23_guarded_overlay.js source_lock/src/bigint.false source_lock/src/monster_bootstrap.false evidence/stage23_guarded_overlay
// Production sources remain immutable. op41 dispatches; op42 is the previously Native-tested fold relocated to its free slot.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");

const SOURCE_BLOB = "1e8de1147ba46cd0eb75a47f24673bbd9783946f";
const BOOTSTRAP_BLOB = "f3e51dabc3c4afc95ad75ea79c572f5024f75a38";
const CANDIDATE_GENERATOR_BLOB = "2c6c927ad5170422675186a6745aa3091632e7de";
const RUNTIME_PIN = "eb3135565a8670cced3f6bbca4dbf7b014c45634";
const EXPECTED_CALL_LINES = [114,117,120,123,126,215,225,282,288,292,293,294,295,296,448,508,527,588,621];
const BASE_Z = 43;
const VARS = "bdefijlmnopqrstuvwxy".split("");
const M = (1n << 127n) - 1n;

function sha256(b) { return crypto.createHash("sha256").update(b).digest("hex"); }
function gitBlob(b) {
  return crypto.createHash("sha1").update("blob " + b.length + "\0").update(b).digest("hex");
}
function digits(x) {
  const a = [];
  do { a.push(Number(x % 512n)); x /= 512n; } while (x);
  return a;
}
function rec(x) { return [x === 0n ? 0 : (x < 0n ? -1 : 1), digits(x < 0n ? -x : x).length, ...digits(x < 0n ? -x : x)]; }
function width(x) { return digits(x).length; }
function oracle(x) { return x === 0n ? 0n : 1n + (x - 1n) % M; }
function lit(n) { return n < 0 ? String(-n) + "_" : String(n); }
function ascii(s) { return Array.from(s, c => c.charCodeAt(0) + ",").join(""); }
function fail(tag) { return ascii(tag) + "0 0/"; }
function finish(tag) {
  return "§z;=~[" + fail("S23_GUARD_PHYSICAL_DEPTH") + "]?\n" +
    "[z;0>][%z;1-z:]#\n§0=~[" + fail("S23_GUARD_NONEMPTY") + "]?\n" +
    ascii(tag + "\n") + "\n";
}
function assertCell(address, value, tag) {
  return String(address) + "g;!" + lit(value) + "=~[" + fail(tag) + "]?\n";
}
function foldPlan(x) {
  let y = x, segments = [], folds = 0;
  while (y > M) {
    const q = Math.max(15, width(y) - 14);
    const next = (y & M) + (y >> 127n);
    const scratch = digits(next);
    while (scratch.length < q + 1) scratch.push(0);
    if (scratch.length !== q + 1 || ++folds > 3) throw Error("fold bound");
    segments.push(...scratch, ...rec(next));
    y = next;
  }
  if (y !== oracle(x)) throw Error("independent fold oracle");
  const result = rec(y);
  return { segments, result, folds, cells: 23 + segments.length + result.length };
}

const GUARD = [
  "{ QA only: op41 dispatches canonical nonnegative 1..32-limb values to op42; valid negative or wider allocated values use unchanged op25. }",
  'z;41=~["S23_GUARD_LAYOUT"0 0/]?',
  "[",
  " k;\\z;2+z:b;a;!d;a;!e;a;!f;a;!i;a;!j;a;!l;a;!m;a;!n;a;!o;a;!p;a;!q;a;!r;a;!s;a;!t;a;!u;a;!v;a;!w;a;!x;a;!y;a;!z;22-k:",
  " k;1+g;!x:x;g;!y:",
  " y;g;!w:y;1+g;!n:",
  " 0q:",
  " w;0<[1q:z;b:y;a;!b;25h;!!r:]?",
  " n;32>[q;0=[1q:z;b:y;a;!b;25h;!!r:]?]?",
  " q;0=[z;b:y;a;!b;42h;!!r:]?",
  " r;a;!k;2+g;!b:k;3+g;!d:k;4+g;!e:k;5+g;!f:k;6+g;!i:k;7+g;!j:k;8+g;!l:k;9+g;!m:k;10+g;!n:k;11+g;!o:k;12+g;!p:k;13+g;!q:k;14+g;!r:k;15+g;!s:k;16+g;!t:k;17+g;!u:k;18+g;!v:k;19+g;!w:k;20+g;!x:k;21+g;!y:k;g;!k:z;1-g;!",
  "]a;!"
].join("\n");

if (!GUARD.includes("a;!z;22-k:")) throw Error("GUARD_FRAME_LAYOUT");

function makeGuardPair(program, first, second, index) {
  let code = program + "\nz;43=~[" + fail("S23_GUARD_BASE") + "]?\n";
  let z = BASE_Z;
  const known = [];
  const push = n => {
    code += lit(n) + "a;!\n";
    known.push([z, n]);
    z++;
  };
  const checkKnown = tag => {
    for (let i = 0; i < known.length; i++) {
      code += assertCell(known[i][0], known[i][1], tag + "_" + i);
    }
  };
  const initialRegs = VARS.map((_, i) => 1000 + 100 * index + i);
  const currentRegs = initialRegs.slice();
  for (let i = 0; i < VARS.length; i++) code += lit(currentRegs[i]) + VARS[i] + ":\n";
  code += "987654c:\n";
  const rows = [];
  const values = [first, second];

  for (let callIndex = 0; callIndex < values.length; callIndex++) {
    const value = values[callIndex];
    const input = z;
    for (const n of rec(value)) push(n);
    push(234567 + index * 2 + callIndex);
    const arg = z;
    push(input);
    const before = z;
    const target = callIndex === 0 ? "r" : "s";
    const targetIndex = VARS.indexOf(target);
    const regsBefore = currentRegs.slice();

    code += String(arg) + " 41h;!!" + target + ":\n";
    code += "c;987654=~[" + fail("S23_GUARD_C_" + callIndex) + "]?\n";
    code += "k;1_=~[" + fail("S23_GUARD_K_" + callIndex) + "]?\n";
    for (let j = 0; j < VARS.length; j++) {
      if (j !== targetIndex) {
        code += VARS[j] + ";" + lit(regsBefore[j]) + "=~[" +
          fail("S23_GUARD_REG_" + callIndex + "_" + VARS[j]) + "]?\n";
      }
    }

    const plan = foldPlan(value);
    if (plan.cells > 160 || plan.cells + 24 > 184) throw Error("guard allocation budget");
    const forwardedArg = before + 22;
    const resultHandle = before + 45 + plan.segments.length;
    const expectedEnd = before + plan.cells + 24;
    code += target + ";" + resultHandle + "=~[" + fail("S23_GUARD_HANDLE_" + callIndex) + "]?\n";
    code += "z;" + expectedEnd + "=~[" + fail("S23_GUARD_CELLS_" + callIndex) + "]?\n";
    const expectedRecord = plan.result;
    for (let j = 0; j < expectedRecord.length; j++) {
      code += assertCell(resultHandle + j, expectedRecord[j], "S23_GUARD_RESULT_" + callIndex + "_" + j);
      known.push([resultHandle + j, expectedRecord[j]]);
    }
    checkKnown("S23_GUARD_PREFIX_" + callIndex);
    currentRegs[targetIndex] = resultHandle;
    z = expectedEnd;
    rows.push({
      input: value.toString(),
      expected: oracle(value).toString(),
      input_handle: input,
      caller_argument_handle: arg,
      forwarded_argument_handle: forwardedArg,
      result_handle: resultHandle,
      folds: plan.folds,
      fold_cells: plan.cells,
      guard_overhead_cells: 24,
      total_cells_per_call_excluding_caller_argument: plan.cells + 24,
      heap_end: expectedEnd
    });
  }

  code += "r;" + rows[0].result_handle + "=~[" + fail("S23_GUARD_FIRST_RESULT_RETAINED") + "]?\n";
  code += "s;" + rows[1].result_handle + "=~[" + fail("S23_GUARD_SECOND_RESULT_RETAINED") + "]?\n";
  code += finish("S23_GUARD_PAIR_OK");
  return { code, rows, totalHeapCells: z };
}

function makeFallback(program, value, index) {
  let code = program + "\nz;43=~[" + fail("S23_GUARD_FALLBACK_BASE") + "]?\n";
  let z = BASE_Z;
  const known = [];
  const push = n => {
    code += lit(n) + "a;!\n";
    known.push([z, n]);
    z++;
  };
  const input = z;
  for (const n of rec(value)) push(n);
  push(765431 + index);
  const argGuard = z;
  push(input);
  const regs = VARS.map((_, i) => 3000 + 100 * index + i);
  for (let i = 0; i < VARS.length; i++) code += lit(regs[i]) + VARS[i] + ":\n";
  code += "987654c:\n";
  code += String(argGuard) + " 41h;!!r:\n";
  code += "c;987654=~[" + fail("S23_GUARD_FALLBACK_C") + "]?\n";
  code += "k;1_=~[" + fail("S23_GUARD_FALLBACK_K") + "]?\n";
  for (let j = 0; j < VARS.length; j++) {
    if (VARS[j] !== "r") {
      code += VARS[j] + ";" + lit(regs[j]) + "=~[" + fail("S23_GUARD_FALLBACK_REG_" + VARS[j]) + "]?\n";
    }
  }
  // Capture the actual post-guard heap end; the fallback has variable allocations.
  code += "z;b:" + lit(input) + "a;!\nb; 25h;!!s:\n";
  code += "c;987654=~[" + fail("S23_GUARD_OLD_C") + "]?\n";
  code += "k;1_=~[" + fail("S23_GUARD_OLD_K") + "]?\n";
  code += "r;g;!w:s;g;!n:w;n;=~[" + fail("S23_GUARD_FALLBACK_SIGN") + "]?\n";
  code += "r;1+g;!w:s;1+g;!n:w;n;=~[" + fail("S23_GUARD_FALLBACK_WIDTH") + "]?\n";
  code += "0i:[i;n;<][r;2+i;+g;!w:s;2+i;+g;!m:w;m;=~[" +
    fail("S23_GUARD_FALLBACK_DIGIT") + "]?i;1+i:]#\n";
  code += "r;s;=[" + fail("S23_GUARD_FALLBACK_ALIAS") + "]?\n";
  for (let j = 0; j < known.length; j++) {
    code += assertCell(known[j][0], known[j][1], "S23_GUARD_FALLBACK_INPUT_" + j);
  }
  code += "b;g;!" + lit(input) + "=~[" + fail("S23_GUARD_FALLBACK_INPUT_" + known.length) + "]?\n";
  code += finish("S23_GUARD_FALLBACK_OK");
  return { code, input: value.toString() };
}

function main() {
  const args = process.argv.slice(2);
  if (args.length !== 3) throw Error("usage: node qa/stage23_guarded_overlay.js bigint.false monster_bootstrap.false output_dir");
  const source = fs.readFileSync(args[0]);
  const bootstrap = fs.readFileSync(args[1]);
  if (gitBlob(source) !== SOURCE_BLOB) throw Error("BIGINT_SOURCE_LOCK");
  if (gitBlob(bootstrap) !== BOOTSTRAP_BLOB) throw Error("BOOTSTRAP_SOURCE_LOCK");

  const candidatePath = path.join(process.cwd(), "qa/stage23_save_fold_candidate.js");
  const candidateSource = fs.readFileSync(candidatePath);
  if (gitBlob(candidateSource) !== CANDIDATE_GENERATOR_BLOB) throw Error("CANDIDATE_GENERATOR_LOCK");
  const candidateMatch = candidateSource.toString("utf8").match(/^const candidate=("(?:\\.|[^"\\])*");$/m);
  if (!candidateMatch) throw Error("CANDIDATE_FUNCTION_EXTRACTION");
  const fold42 = JSON.parse(candidateMatch[1])
    .replace('z;21=~["S23_FOLD_LAYOUT"0 0/]?', 'z;42=~["S23_FOLD_LAYOUT"0 0/]?')
    .replace("op21", "op42");
  if ((fold42.match(/z;42=/g) || []).length !== 1 || fold42.includes("z;21=")) {
    throw Error("FOLD_SLOT_RELOCATION");
  }

  const originalBootstrap = bootstrap.toString("utf8");
  const lines = originalBootstrap.split(/\r?\n/);
  const callLines = lines.map((line, i) => line.includes("25h") ? i + 1 : 0).filter(Boolean);
  if (JSON.stringify(callLines) !== JSON.stringify(EXPECTED_CALL_LINES)) throw Error("SAVE_CALLSITE_AUDIT");
  const redirectedBootstrap = originalBootstrap.replace(/25h/g, "41h");
  if ((redirectedBootstrap.match(/41h/g) || []).length !== 19) throw Error("SAVE_REDIRECT_COUNT");
  if (redirectedBootstrap.replace(/41h/g, "25h") !== originalBootstrap) throw Error("SAVE_REVERSE_DIFF");
  const overlay = redirectedBootstrap + "\n" + GUARD + "\n" + fold42 + "\n";
  if ((overlay.match(/z;41=/g) || []).length !== 1) throw Error("OP41_SLOT");
  if ((overlay.match(/z;42=/g) || []).length !== 1) throw Error("OP42_SLOT");
  if ((overlay.match(/41h/g) || []).length !== 19) throw Error("OVERLAY_REDIRECT_COUNT");
  if ((overlay.match(/25h/g) || []).length !== 2) throw Error("OVERLAY_FALLBACK_COUNT");
  if ((overlay.match(/42h/g) || []).length !== 1) throw Error("OVERLAY_FOLD_CALL_COUNT");

  const out = path.resolve(args[2]);
  const programsDir = path.join(out, "programs");
  fs.mkdirSync(out, { recursive: true });
  fs.mkdirSync(programsDir, { recursive: true });
  fs.writeFileSync(path.join(out, "overlay_monster_bootstrap.false"), overlay);
  const fullProgram = source.toString("utf8") + "\n" + overlay;
  fs.writeFileSync(path.join(out, "overlay_program.false"), fullProgram);

  const tests = [];
  const max = (1n << 288n) - 1n;
  const pairs = [
    [0n, 1n],
    [M - 1n, M],
    [M + 1n, 2n * M],
    [1n << 252n, (1n << 261n) - 1n],
    [1n << 261n, (1n << 270n) - 1n],
    [1n << 279n, max],
    [M * M, M * M - 1n],
    [1n << 128n, (1n << 162n) - 1n]
  ];
  for (let i = 0; i < pairs.length; i++) {
    const made = makeGuardPair(fullProgram, pairs[i][0], pairs[i][1], i);
    const file = "guard_pair_" + String(i).padStart(2, "0") + ".false";
    const bytes = Buffer.from(made.code);
    fs.writeFileSync(path.join(programsDir, file), bytes);
    tests.push({
      file,
      kind: "guard_pair",
      sha256: sha256(bytes),
      expectedStdout: "S23_GUARD_PAIR_OK\n",
      rows: made.rows,
      totalHeapCells: made.totalHeapCells
    });
  }

  const fallbackValues = [-1n, (1n << 288n) + 123n, -((1n << 288n) + 123n)];
  for (let i = 0; i < fallbackValues.length; i++) {
    const made = makeFallback(fullProgram, fallbackValues[i], i);
    const file = "guard_fallback_" + String(i).padStart(2, "0") + ".false";
    const bytes = Buffer.from(made.code);
    fs.writeFileSync(path.join(programsDir, file), bytes);
    tests.push({
      file,
      kind: "fallback_matches_unchanged_op25",
      sha256: sha256(bytes),
      expectedStdout: "S23_GUARD_FALLBACK_OK\n",
      input: made.input
    });
  }

  const manifest = {
    project_id: "PC-BRANCH-FALSE-ARABIC",
    source_blob: SOURCE_BLOB,
    bootstrap_blob: BOOTSTRAP_BLOB,
    candidate_generator_blob: CANDIDATE_GENERATOR_BLOB,
    runtime_pin: RUNTIME_PIN,
    overlay_sha256: sha256(Buffer.from(overlay)),
    overlay_program_sha256: sha256(Buffer.from(fullProgram)),
    op41_guard: "canonical nonnegative 1..32 limbs -> op42; valid negative or >32 limbs -> unchanged op25",
    op42_fold: "previously Native-tested fold candidate relocated from free QA slot 21 to free overlay slot 42",
    redirected_static_save_sites: 19,
    redirected_source_lines: callLines,
    reverse_diff_exact: redirectedBootstrap.replace(/41h/g, "25h") === originalBootstrap,
    production_source_modified: false,
    production_op25_modified: false,
    caller_argument_excluded_from_cell_bound: true,
    guard_overhead_cells: 24,
    fold_cell_limit: 160,
    total_cell_limit_per_call: 184,
    tests
  };
  fs.writeFileSync(path.join(out, "manifest.json"), JSON.stringify(manifest, null, 2) + "\n");
  console.log(JSON.stringify({
    project_id: manifest.project_id,
    redirected_static_save_sites: manifest.redirected_static_save_sites,
    reverse_diff_exact: manifest.reverse_diff_exact,
    op41_guard: manifest.op41_guard,
    op42_fold: manifest.op42_fold,
    tests: tests.length,
    max_cells_per_call: Math.max(...tests.filter(t => t.kind === "guard_pair").flatMap(t => t.rows.map(r => r.total_cells_per_call_excluding_caller_argument)))
  }));
}
main();
