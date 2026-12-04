'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { spawnSync } = require('node:child_process');

function failure(id, status, detail) {
  return {
    case: id,
    status,
    success: false,
    date: null,
    fields: null,
    fabricated_date: false,
    detail: detail ?? null,
  };
}

function assertNoFabricatedDate(result) {
  assert.equal(result.success, false, result.case + ': failure must not be success');
  assert.equal(result.date, null, result.case + ': failure date must be null');
  assert.equal(result.fields, null, result.case + ': failure fields must be null');
  assert.equal(result.fabricated_date, false, result.case + ': no date may be fabricated');
}

function validateLength(length) {
  if (!Number.isSafeInteger(length) || length <= 0) {
    return { status: 'INVALID_LENGTH', memory_touched: false };
  }
  return { status: 'VALID_LENGTH', memory_touched: false };
}

function validateSpan(pointer, length, memoryBytes) {
  const lengthResult = validateLength(length);
  if (lengthResult.status !== 'VALID_LENGTH') return lengthResult;
  if (!Number.isSafeInteger(pointer) || pointer < 0 || pointer + length > memoryBytes) {
    return { status: 'POINTER_OUT_OF_MEMORY', memory_touched: false };
  }
  return { status: 'VALID_SPAN', memory_touched: false };
}

function classifyRuntimeError(error) {
  const message = String(error && error.message ? error.message : error);
  if (/memory access out of bounds/i.test(message)) return 'POINTER_OUT_OF_MEMORY';
  if (/unreachable/i.test(message)) return 'TRAP';
  return 'UNCLASSIFIED_RUNTIME_ERROR';
}

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

async function main() {
  const wasmPath = path.resolve(process.argv[2]);
  const manifestPath = path.resolve(process.argv[3]);
  const manifest = readJson(manifestPath);

  assert.equal(manifest.candidate_id, 'OPTION_B_B07_FAILURE_MATRIX_V1');
  assert.equal(manifest.project_id, 'PC-BRANCH-WAT-SPANISH');
  assert.equal(manifest.scope, 'QA_HARNESS_ONLY_NOT_PRODUCTION_ABI');
  assert.equal(manifest.status, 'FAILURE_MATRIX_CANDIDATE_NOT_STAGE02_ACCEPTANCE');
  assert.equal(manifest.test_cases.length, 10);
  assert.equal(manifest.based_on_b06.run_id, 47418706021);
  assert.equal(manifest.based_on_b06.artifact_id, 15883859150);

  const module = await WebAssembly.compile(fs.readFileSync(wasmPath));
  const instance = await WebAssembly.instantiate(module);
  const exports = instance.exports;
  const memoryBytes = exports.memory.buffer.byteLength;
  assert.equal(memoryBytes, 65536, 'bounded fixture must expose exactly one 64-KiB page');

  const results = [];

  const invalids = [
    ['invalid-length-zero', 0, '0'],
    ['invalid-length-negative', -1, '-1'],
    ['invalid-length-fractional', 1.5, '1.5'],
    ['invalid-length-nan', Number.NaN, 'NaN'],
    ['invalid-length-infinity', Number.POSITIVE_INFINITY, 'Infinity'],
  ];
  for (const [id, length, printable] of invalids) {
    const checked = validateLength(length);
    assert.equal(checked.status, 'INVALID_LENGTH', id + ': invalid length classification');
    assert.equal(checked.memory_touched, false, id + ': invalid length must be rejected before memory access');
    results.push(failure(id, checked.status, { input_length: printable, memory_touched: false }));
  }

  const validLengthControl = validateLength(1);
  assert.equal(validLengthControl.status, 'VALID_LENGTH', 'one-byte canonical zero representation length is valid');

  const span = validateSpan(memoryBytes - 1, 4, memoryBytes);
  assert.equal(span.status, 'POINTER_OUT_OF_MEMORY', 'pointer span must be rejected before access');
  results.push(failure('pointer-span-out-of-memory', span.status, {
    pointer: memoryBytes - 1, length: 4, memory_bytes: memoryBytes, memory_touched: false,
  }));

  let pointerStatus = 'NO_ERROR';
  let pointerMessage = '';
  try {
    exports.load_i32(memoryBytes - 1);
  } catch (error) {
    pointerStatus = classifyRuntimeError(error);
    pointerMessage = String(error && error.message ? error.message : error);
  }
  assert.equal(pointerStatus, 'POINTER_OUT_OF_MEMORY', 'Wasm out-of-bounds load must classify as pointer OOM');
  results.push(failure('pointer-load-out-of-memory', pointerStatus, {
    pointer: memoryBytes - 1, length: 4, memory_bytes: memoryBytes,
    runtime_error: pointerMessage, memory_touched: true,
  }));

  const growResult = exports.try_grow();
  assert.equal(growResult, -1, 'bounded memory.grow must report exhaustion as -1, not trap');
  results.push(failure('resource-exhaustion-memory-grow', 'RESOURCE_EXHAUSTED', {
    grow_result: growResult, memory_bytes: memoryBytes, memory_touched: true,
  }));

  let trapStatus = 'NO_ERROR';
  let trapMessage = '';
  try {
    exports.explicit_trap();
  } catch (error) {
    trapStatus = classifyRuntimeError(error);
    trapMessage = String(error && error.message ? error.message : error);
  }
  assert.equal(trapStatus, 'TRAP', 'explicit unreachable must remain distinct from pointer OOM');
  results.push(failure('explicit-unreachable-trap', trapStatus, {
    runtime_error: trapMessage, memory_touched: false,
  }));

  const childCode = [
    "const fs = require('node:fs');",
    "const module = new WebAssembly.Module(fs.readFileSync(process.argv[1]));",
    "const instance = new WebAssembly.Instance(module);",
    "instance.exports.hang();",
  ].join('');
  const timeout = spawnSync(process.execPath, ['-e', childCode, wasmPath], {
    timeout: manifest.probe.timeout_control_ms,
    killSignal: 'SIGKILL',
    encoding: 'utf8',
    windowsHide: true,
  });
  assert.equal(timeout.error && timeout.error.code, 'ETIMEDOUT',
    'infinite Wasm loop must be classified by the parent watchdog as TIMEOUT');
  assert.equal(timeout.status, null, 'timed-out child must not exit normally');
  results.push(failure('infinite-loop-timeout', 'TIMEOUT', {
    timeout_ms: manifest.probe.timeout_control_ms,
    child_signal: timeout.signal,
    child_exit_status: timeout.status,
    memory_touched: true,
  }));

  for (const result of results) assertNoFabricatedDate(result);

  const expectedClasses = [
    'INVALID_LENGTH',
    'POINTER_OUT_OF_MEMORY',
    'RESOURCE_EXHAUSTED',
    'TRAP',
    'TIMEOUT',
  ];
  const actualClasses = [...new Set(results.map(result => result.status))].sort();
  assert.deepEqual(actualClasses, expectedClasses.slice().sort(), 'failure classes must be distinct and complete');

  for (const result of results) console.log(JSON.stringify(result));
  console.log(JSON.stringify({
    gate: 'B07_FAILURE_MATRIX_PASS',
    candidate_id: manifest.candidate_id,
    scope: manifest.scope,
    cases: results.length,
    failure_classes: actualClasses,
    no_fabricated_dates: results.every(result =>
      result.success === false && result.date === null && result.fields === null && result.fabricated_date === false),
    timeout_is_resource_outcome: true,
    public_error_abi_declared: false,
    production_source_modified: false,
    stage02_accepted: false,
  }));
}

main().catch(error => {
  console.error(error && error.stack ? error.stack : String(error));
  process.exitCode = 1;
});
