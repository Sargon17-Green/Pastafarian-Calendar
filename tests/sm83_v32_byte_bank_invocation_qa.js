"use strict";
const fs = require("fs");
const path = require("path");
function fail(message) { throw new Error(message); }
function assert(condition, message) { if (!condition) fail(message); }
const BANK = 8192;

class Pool {
  constructor() {
    this.mem = Array.from({ length: 16 }, () => new Uint8Array(BANK).fill(0xA5));
    this.owner = Array(16).fill(0);
    this.owner.fill(2, 0, 3);
    this.selected = 0;
    this.switches = 0;
  }
  alloc(id, count) {
    if (!Number.isInteger(id) || id < 1 || id > 253 || !Number.isInteger(count) || count < 1 || count > 13) return 2;
    if (this.owner.includes(id + 2)) return 3;
    const free = this.owner.map((value, bank) => value === 0 ? bank : -1).filter(bank => bank >= 3);
    if (free.length < count) return 1;
    for (const bank of free.slice(0, count)) {
      this.mem[bank].fill(0);
      if (this.selected !== bank) this.switches++;
      this.selected = bank;
      this.owner[bank] = id + 2;
    }
    return 0;
  }
  select(id, index) {
    if (!Number.isInteger(id) || id < 1 || id > 253 || !Number.isInteger(index) || index < 0 || index >= 13) return 2;
    const banks = this.owner.map((value, bank) => value === id + 2 ? bank : -1).filter(bank => bank >= 3);
    if (index >= banks.length) return 3;
    const bank = banks[index];
    if (this.selected !== bank) this.switches++;
    this.selected = bank;
    return 0;
  }
  release(id) {
    if (!Number.isInteger(id) || id < 1 || id > 253) return 2;
    let found = false;
    for (let bank = 3; bank < 16; bank++) {
      if (this.owner[bank] !== id + 2) continue;
      if (this.selected !== bank) this.switches++;
      this.selected = bank;
      this.mem[bank].fill(0);
      this.owner[bank] = 0;
      found = true;
    }
    if (found) {
      if (this.selected !== 0) this.switches++;
      this.selected = 0;
    }
    return found ? 0 : 3;
  }
}
function bitLength(x) { return x === 0n ? 0 : x.toString(2).length; }
function byteLength(x) { return Math.ceil(bitLength(x) / 8); }
function encodeLE(value, length) {
  assert(value >= 0n, "negative little-endian value");
  const out = new Uint8Array(length);
  for (let i = 0; i < length; i++) { out[i] = Number(value & 255n); value >>= 8n; }
  assert(value === 0n, "little-endian value overflow");
  return out;
}
function decodeLE(bytes) {
  let value = 0n;
  for (let i = bytes.length - 1; i >= 0; i--) value = (value << 8n) + BigInt(bytes[i]);
  return value;
}
function fromHex(hex) {
  assert(typeof hex === "string" && hex.length % 2 === 0 && /^[0-9a-f]*$/i.test(hex), "invalid hex bytes");
  return Uint8Array.from(Buffer.from(hex, "hex"));
}
function pack6(word) {
  const out = new Uint8Array(Math.ceil(word.length * 6 / 8));
  let bit = 0;
  for (const value of word) {
    assert(Number.isInteger(value) && value >= 0 && value < 47, "word label outside 0..46");
    const byte = bit >> 3, shift = bit & 7, v = value << shift;
    out[byte] |= v & 255;
    if (shift > 2) out[byte + 1] |= (v >> 8) & 255;
    bit += 6;
  }
  return out;
}
function unpack6(bytes, count) {
  const out = [];
  let accumulator = 0, bits = 0, cursor = 0;
  while (out.length < count) {
    while (bits < 6) {
      assert(cursor < bytes.length, "packed output ended early");
      accumulator |= bytes[cursor++] << bits;
      bits += 8;
    }
    out.push(accumulator & 63);
    accumulator >>>= 6;
    bits -= 6;
  }
  assert(cursor === bytes.length && accumulator === 0, "packed output length/padding mismatch");
  return out;
}
function verifyWord(word, lengths) {
  assert(Array.isArray(word) && word.length === lengths.reduce((a, b) => a + b, 0), "word length mismatch");
  const frequency = Array(lengths.length).fill(0), first = Array(lengths.length).fill(-1), last = Array(lengths.length).fill(-1);
  for (let i = 0; i < word.length; i++) {
    const label = word[i];
    assert(Number.isInteger(label) && label >= 0 && label < lengths.length, "word label outside alphabet");
    frequency[label]++;
    if (first[label] < 0) first[label] = i;
    last[label] = i;
  }
  assert(frequency.every((value, i) => value === lengths[i]), "word multiplicities mismatch");
  for (let i = 1; i < lengths.length; i++) {
    assert(first[i - 1] < first[i] && last[i - 1] < last[i], "first/last occurrence order violated");
  }
}
function createArena(pool, rankLength, outputLength) {
  const rankOffset = rankLength, rankEnd = rankOffset + rankLength;
  const segments = [
    { owner: 41, index: 0, offset: 0, bytes: rankOffset },
    { owner: 41, index: 0, offset: rankEnd, bytes: BANK - rankEnd },
    { owner: 42, index: 0, offset: outputLength, bytes: BANK - outputLength },
    ...Array.from({ length: 11 }, (_, index) => ({ owner: 43, index, offset: 0, bytes: BANK }))
  ];
  let capacity = 0;
  for (const segment of segments) { segment.start = capacity; capacity += segment.bytes; }
  const expected = 11 * BANK + (BANK - rankLength) + (BANK - outputLength);
  assert(capacity === expected, "simultaneous workspace capacity mismatch");
  let used = 0, crossings = 0;
  function address(logical) {
    assert(Number.isInteger(logical) && logical >= 0 && logical < capacity, "arena address outside capacity");
    const segment = segments.find(s => logical >= s.start && logical < s.start + s.bytes);
    assert(segment && pool.select(segment.owner, segment.index) === 0, "owner/index mapping failed");
    return [pool.mem[pool.selected], segment.offset + logical - segment.start];
  }
  function get(logical) { const [memory, offset] = address(logical); return memory[offset]; }
  function set(logical, value) {
    assert(Number.isInteger(value) && value >= 0 && value < 256, "byte value outside range");
    const [memory, offset] = address(logical); memory[offset] = value;
  }
  function slot(length) {
    assert(Number.isInteger(length) && length >= 0 && used + length <= capacity, "scratch slot exceeds workspace");
    const result = { address: used, length }; used += length;
    if (length && segments.filter(s => result.address < s.start + s.bytes && result.address + length > s.start).length > 1) crossings++;
    return result;
  }
  return { get, set, slot, capacity, used: () => used, crossings: () => crossings };
}
function writeSlot(arena, slot, value) {
  assert(value >= 0n, "negative scratch integer");
  for (let i = 0; i < slot.length; i++) { arena.set(slot.address + i, Number(value & 255n)); value >>= 8n; }
  assert(value === 0n, "scratch slot overflow");
}
function readSlot(arena, slot) {
  let value = 0n;
  for (let i = slot.length - 1; i >= 0; i--) value = (value << 8n) + BigInt(arena.get(slot.address + i));
  return value;
}
function addmul(arena, destination, x, y, stats) {
  assert(destination.address + destination.length <= x.address || x.address + x.length <= destination.address, "MAC aliases x");
  assert(destination.address + destination.length <= y.address || y.address + y.length <= destination.address, "MAC aliases y");
  for (let i = 0; i < x.length; i++) {
    const u = arena.get(x.address + i);
    if (!u) continue;
    let carry = 0;
    for (let j = 0; j < y.length; j++) {
      const k = i + j;
      const value = u * arena.get(y.address + j) + carry + (k < destination.length ? arena.get(destination.address + k) : 0);
      stats.bytePairs++;
      if (k >= destination.length) assert(value === 0, "MAC overflow");
      else arena.set(destination.address + k, value & 255);
      carry = value >>> 8;
      if (carry) stats.carrySteps++;
    }
    let k = i + y.length;
    while (carry) {
      assert(k < destination.length, "carry propagated beyond destination");
      const value = arena.get(destination.address + k) + carry;
      arena.set(destination.address + k, value & 255);
      carry = value >>> 8;
      stats.carrySteps++;
      k++;
    }
  }
}
function sameBytes(a, b) {
  if (a.length !== b.length) return false;
  for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
  return true;
}
function snapshotBanks(pool) { return pool.mem.slice(0, 3).map(bank => bank.slice()); }
function assertReserved(pool, snapshot) {
  for (let i = 0; i < 3; i++) assert(sameBytes(pool.mem[i], snapshot[i]), "reserved SRAM bank modified: " + i);
}
function makeOutput(data) {
  if (Array.isArray(data.word)) { verifyWord(data.word, data.lengths); return pack6(data.word); }
  const output = new Uint8Array(data.outputBytes);
  for (let i = 0; i < output.length; i++) output[i] = (i * 73 + 19) & 255;
  return output;
}
function runTransaction(data, faultAt) {
  const pool = new Pool(), reservedBefore = snapshotBanks(pool), memoryBefore = pool.mem.map(bank => bank.slice());
  const callerState = Uint8Array.from([0x13, 0x37, 0x5A, 0xC3, 0xE1, 0x08, 0x91]), callerBefore = callerState.slice();
  const acquired = new Set();
  function allocate(id, count) {
    const before = pool.owner.slice(), status = pool.alloc(id, count);
    if (status === 0) for (let bank = 3; bank < 16; bank++) if (before[bank] === 0 && pool.owner[bank] === id + 2) acquired.add(bank);
    return status;
  }
  const N = BigInt(data.count), rank = BigInt(data.rank), B = byteLength(N), rankLength = B + 16;
  assert(2 * B + 96 <= BANK, "ring input/rank/scratch exceeds one 8 KiB bank");
  const rankBytes = data.ringRankBytes ? fromHex(data.ringRankBytes) : encodeLE(rank, rankLength);
  assert(rankBytes.length === rankLength && decodeLE(rankBytes) === rank, "ring rank byte encoding mismatch");
  assert(rank >= 1n && rank <= N, "rank outside [1,N]");
  assert(allocate(41, 1) === 0, "ring owner allocation failed");
  const ringBank = pool.mem[3];
  assert(pool.select(41, 0) === 0, "ring bank selection failed");
  ringBank.set(encodeLE(N, B), 0);
  ringBank.set(encodeLE(BigInt(data.firstMinusOne || "0"), 16), B);
  ringBank.set(rankBytes, B + 16);
  const scratchStart = 2 * B + 32;
  ringBank.fill(0, scratchStart, scratchStart + 64);
  assert(decodeLE(ringBank.subarray(B + 16, B + 16 + rankLength)) === rank, "rank lost in ring layout");
  if (faultAt === "after-ring") return abort("after-ring");
  assert(allocate(42, 1) === 0, "output owner allocation failed");
  const output = makeOutput(data);
  assert(output.length <= 4334 && output.length <= BANK, "output exceeds maximum packed word");
  assert(pool.select(42, 0) === 0, "output bank selection failed");
  pool.mem[4].set(output, 0);
  if (faultAt === "after-output") return abort("after-output");
  assert(allocate(43, 11) === 0, "11-bank scratch owner allocation failed");
  const selectedBeforeInvalid = pool.selected;
  assert(pool.select(43, 11) === 3 && pool.selected === selectedBeforeInvalid, "failed owner selection changed mapped bank");
  if (faultAt === "after-scratch") return abort("after-scratch");
  const arena = createArena(pool, rankLength, output.length);
  const x = arena.slot(rankLength), y = arena.slot(97), destination = arena.slot(rankLength + 98);
  const rankBefore = ringBank.slice(B + 16, B + 16 + rankLength);
  const multiplier = (1n << 776n) - 1n;
  const accumulator = (1n << (8n * BigInt(destination.length - 1))) - 1n;
  const stats = { bytePairs: 0, carrySteps: 0 }, switchesBefore = pool.switches;
  writeSlot(arena, x, rank);
  writeSlot(arena, y, multiplier);
  writeSlot(arena, destination, accumulator);
  addmul(arena, destination, x, y, stats);
  const macSwitches = pool.switches - switchesBefore;
  assert(readSlot(arena, destination) === accumulator + rank * multiplier, "segmented byte MAC differs from BigInt oracle");
  assert(sameBytes(ringBank.slice(B + 16, B + 16 + rankLength), rankBefore), "ring rank changed during scratch use");
  if (faultAt === "after-mac") return abort("after-mac");
  if (Array.isArray(data.word)) {
    const decoded = unpack6(pool.mem[4].subarray(0, output.length), data.word.length);
    assert(decoded.length === data.word.length && decoded.every((value, i) => value === data.word[i]), "packed whole-word output round-trip mismatch");
  }
  pool.mem[4].fill(0, output.length);
  assert(pool.mem[4].subarray(output.length).every(value => value === 0), "output tail not scrubbed before commit");
  if (faultAt === "after-unrank") return abort("after-unrank");
  const outputBeforeRelease = pool.mem[4].slice(0, output.length);
  assert(pool.release(41) === 0 && pool.release(43) === 0, "successful scratch owner release failed");
  assert(pool.selected === 0 && pool.owner[4] === 44, "output owner not retained or bank 0 not selected");
  assert(pool.mem[3].every(value => value === 0) && pool.mem.slice(5).every(bank => bank.every(value => value === 0)), "scratch release did not scrub leases");
  assert(sameBytes(pool.mem[4].slice(0, output.length), outputBeforeRelease), "published output changed on scratch release");
  assert(pool.mem[4].subarray(output.length).every(value => value === 0), "output tail dirty after commit");
  assertReserved(pool, reservedBefore);
  assert(sameBytes(callerState, callerBefore), "caller state changed during successful invocation");
  const result = { aborted:false, rankBytes:rankLength, outputBytes:output.length, scratchCapacity:arena.capacity,
    scratchUsed:arena.used(), segmentCrossings:arena.crossings(), bytePairs:stats.bytePairs,
    carrySteps:stats.carrySteps, macBankSwitches:macSwitches, totalBankSwitches:pool.switches };
  assert(pool.release(42) === 0 && pool.owner[4] === 0 && pool.mem[4].every(value => value === 0), "consumer output release failed");
  assert(pool.selected === 0, "consumer release did not select bank 0");
  return result;
  function abort(stage) {
    for (const id of [43, 42, 41]) if (pool.owner.includes(id + 2)) assert(pool.release(id) === 0, "abort release failed for owner " + id);
    assert(pool.owner.slice(0, 3).every(value => value === 2) && pool.owner.slice(3).every(value => value === 0), "abort leaked owner");
    for (let bank = 3; bank < 16; bank++) {
      if (acquired.has(bank)) assert(pool.mem[bank].every(value => value === 0), "abort did not scrub acquired bank " + bank);
      else assert(sameBytes(pool.mem[bank], memoryBefore[bank]), "abort changed unacquired bank " + bank);
    }
    assert(pool.selected === 0, "abort did not select canonical bank 0");
    assertReserved(pool, reservedBefore);
    assert(sameBytes(callerState, callerBefore), "caller state changed during abort");
    return { aborted:true, stage, bankSwitches:pool.switches };
  }
}
function allocationFailureQA() {
  const pool = new Pool(), reserved = snapshotBanks(pool);
  assert(pool.alloc(41, 1) === 0 && pool.alloc(42, 1) === 0 && pool.alloc(44, 1) === 0, "failure setup");
  const owners = pool.owner.slice(), selected = pool.selected, memory = pool.mem.map(bank => bank.slice());
  assert(pool.alloc(43, 11) === 1, "insufficient-bank allocation did not fail");
  assert(pool.owner.every((value, i) => value === owners[i]) && pool.selected === selected, "failed allocation mutated owner/selection");
  assert(pool.mem.every((bank, i) => sameBytes(bank, memory[i])), "failed allocation mutated SRAM");
  assert(pool.release(41) === 0 && pool.release(42) === 0 && pool.release(44) === 0, "failure cleanup");
  assert(pool.owner.slice(3).every(value => value === 0) && pool.selected === 0, "failure cleanup leaked lease");
  assertReserved(pool, reserved);
}
function sourceContractQA() {
  const owner = fs.readFileSync(path.join(__dirname, "../src/runtime/sram_owner.asm"), "utf8");
  const lease = fs.readFileSync(path.join(__dirname, "../src/runtime/sram_lease.asm"), "utf8");
  for (const token of ["OwnerLeaseAlloc::", "OwnerLeaseSelectBank::", "OwnerLeaseRelease::", "call LeaseAlloc", "call SRAMZero8KiB", "call SRAMSelectBank", "wLeaseTable + 3", "cp 16"])
    assert(owner.includes(token), "owner source anchor missing: " + token);
  for (const token of ["LeaseAlloc::", "LeaseFree::", "call SRAMZero8KiB", "Banks 3..15", "selected bank on return"])
    assert(lease.includes(token), "lease source anchor missing: " + token);
}
const inputPath = process.argv[2];
assert(inputPath, "missing adaptive whole-word JSON input");
const input = JSON.parse(fs.readFileSync(inputPath, "utf8"));
assert(input.schema === "sm83-v32-byte-bank-input-v1", "unexpected input schema");
assert(Array.isArray(input.actualPaths) && input.actualPaths.length === 6 && input.latePath && input.fullBound, "missing six actual, late or full-bound data");
sourceContractQA();
let pairs = 0, switches = 0, carries = 0, minCapacity = Number.MAX_SAFE_INTEGER, maxRankBytes = 0, maxOutputBytes = 0;
const success = [];
for (const data of [...input.actualPaths, input.latePath]) {
  const result = runTransaction(data, null);
  assert(!result.aborted, "successful whole-word transaction aborted");
  success.push(result); pairs += result.bytePairs; switches += result.totalBankSwitches; carries += result.carrySteps;
  minCapacity = Math.min(minCapacity, result.scratchCapacity); maxRankBytes = Math.max(maxRankBytes, result.rankBytes); maxOutputBytes = Math.max(maxOutputBytes, result.outputBytes);
}
const full = input.fullBound, fullCount = BigInt(full.count);
assert(byteLength(fullCount) === 4012 && full.outputBytes === 4334, "full-bound dimensions changed");
for (const data of [
  { count:full.count, rank:full.acceptedRank, ringRankBytes:full.acceptedRankBytes, firstMinusOne:full.firstAcceptedMinusOne, outputBytes:full.outputBytes },
  { count:full.count, rank:full.otherRank, ringRankBytes:full.otherRankBytes, firstMinusOne:full.firstOtherMinusOne, outputBytes:full.outputBytes }
]) {
  const result = runTransaction(data, null);
  assert(!result.aborted, "full-bound transaction aborted");
  success.push(result); pairs += result.bytePairs; switches += result.totalBankSwitches; carries += result.carrySteps;
  minCapacity = Math.min(minCapacity, result.scratchCapacity); maxRankBytes = Math.max(maxRankBytes, result.rankBytes); maxOutputBytes = Math.max(maxOutputBytes, result.outputBytes);
}
const abortStages = ["after-ring", "after-output", "after-scratch", "after-mac", "after-unrank"];
const aborts = abortStages.map(stage => {
  const result = runTransaction(input.actualPaths[2], stage);
  assert(result.aborted && result.stage === stage, "abort injection failed at " + stage);
  return result;
});
allocationFailureQA();
const report = {
  actualWholeWords:input.actualPaths.length, lateStartWholeWord:true, fullBoundCases:2, successTransactions:success.length,
  abortStages:aborts.map(x => x.stage), allocationFailureAtomic:true, minScratchCapacityBytes:minCapacity,
  maxRankBytes, maxOutputBytes, totalBytePairs:pairs, totalCarrySteps:carries,
  totalBankSwitches:switches + aborts.reduce((sum, item) => sum + item.bankSwitches, 0),
  successOutputRetainedAndTailScrubbed:true, abortTemporaryLeasesScrubbed:true,
  reservedBanksUntouched:true, callerStateUnchanged:true, ownerIdsSynthetic:true, nativeExecution:false
};
console.log("HOST_V32_BYTE_BANK_INVOCATION=" + JSON.stringify(report));
