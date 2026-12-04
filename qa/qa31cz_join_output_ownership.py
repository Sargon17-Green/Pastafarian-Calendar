#!/usr/bin/env python3
"""Certify the accumulator-to-output relation on the two QA31CZ suffixes."""
import argparse
from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass
import gzip
import hashlib
from itertools import chain, zip_longest
import json
from pathlib import Path
from zipfile import ZipFile

from qa31cz_replay_artifacts import AUDIT_SHA, HEAD, PINS, ROOT, TRACE_ZIP, require, save_report, verify_zip


END = 1_700_017
JOIN = (961, 1050)
DIRECTIONS = {">": (1, 0), "<": (-1, 0), "^": (0, -1), "v": (0, 1)}


@dataclass(frozen=True)
class Interval:
    low: int | None
    high: int | None

    def contains(self, q):
        return (self.low is None or self.low <= q) and (self.high is None or q <= self.high)


@dataclass(frozen=True)
class Affine:
    base: int
    slope: int = 0

    def at(self, q):
        return self.base + self.slope * q

    def constant(self, purpose):
        require(self.slope == 0, f"parameter-dependent {purpose}: {self}")
        return self.base

    def __add__(self, other):
        return Affine(self.base + other.base, self.slope + other.slope)

    def __sub__(self, other):
        return Affine(self.base - other.base, self.slope - other.slope)

    def __mul__(self, other):
        require(self.slope * other.slope == 0, "non-affine product")
        return Affine(self.base * other.base, self.base * other.slope + self.slope * other.base)

    def divide(self, divisor):
        denominator = divisor.constant("divisor")
        if denominator == 0:
            return Affine(0)
        step, remainder = divmod(self.slope, denominator)
        require(remainder == 0, "floor division needs a finer residue class")
        return Affine(self.base // denominator, step)

    def greater(self, other, interval):
        difference = self - other
        if difference.slope == 0:
            return Affine(int(difference.base > 0))
        low, high = interval.low, interval.high
        if difference.slope < 0:
            low, high = high, low
        if low is not None and difference.at(low) > 0:
            return Affine(1)
        require(high is not None and difference.at(high) <= 0, "comparison crosses a threshold")
        return Affine(0)

    def logical_not(self, interval):
        if self.slope == 0:
            return Affine(int(self.base == 0))
        root, remainder = divmod(-self.base, self.slope)
        if interval.low == interval.high == root and remainder == 0:
            return Affine(1)
        require(remainder != 0 or not interval.contains(root), "zero test changes within the interval")
        return Affine(0)


@contextmanager
def trace_rows(archive, label):
    with archive.open(f"candidates/{label}/trace.jsonl.gz") as raw, gzip.open(raw, "rt") as stream:
        yield map(json.loads, stream)


def prefix_at_join(rows, source):
    memory = source.copy()
    visits = 0
    for row in rows:
        tick, pre, _, _, frames, events, landmarks, _, _, _ = row
        if tuple(pre[0]) == JOIN:
            visits += 1
            if visits == 6:
                require([e[1:3] for e in landmarks if e[0] == "join"] == [[5, tick]],
                        "sixth physical JOIN differs from receipt")
                require(len(frames) == 1 and len(frames[0]) == 2 and frames[0][1] == 5,
                        "unexpected JOIN stack")
                return memory, frames[0][0], chain((row,), rows)
        for event in landmarks:
            if event[0] == "synthetic_gate_write":
                cell = tuple(event[3])
                require(memory.get(cell, 32) == event[4], "hook preimage")
                memory[cell] = event[5]
        for event in events:
            if event[0] == "put":
                cell, value = tuple(event[1]), event[2]
                require(memory.get(cell, 32) == event[3], "prefix put preimage")
                if value == 32:
                    memory.pop(cell, None)
                else:
                    memory[cell] = value
    raise ValueError("sixth physical JOIN missing")


class Suffix:
    """Only the instructions and default execution modes present after this JOIN."""

    def __init__(self, memory, differing, bounds, accumulator, interval):
        self.memory = {p: Affine(v) for p, v in memory.items()}
        self.differing = differing.copy()
        self.bounds = bounds
        self.position, self.direction = JOIN, (1, 0)
        self.stack = [accumulator, Affine(5)]
        self.output = []
        self.counts = Counter()
        self.affine_writes = set()
        self.affine_reads = set()
        self.interval = interval
        self.route = hashlib.sha256()
        self.access_order = hashlib.sha256()
        self.written = set()
        self.live_inputs = {}

    def read(self, cell):
        require(cell not in self.differing, f"read of unequal prefix cell before overwrite: {cell}")
        return self.memory.get(cell, Affine(32))

    def vector(self, purpose):
        y = self.stack.pop().constant(purpose)
        x = self.stack.pop().constant(purpose)
        return x, y

    def next_instruction(self):
        x, y = self.position
        dx, dy = self.direction
        require((dx, dy) != (0, 0), "zero movement")
        while True:
            x, y = x + dx, y + dy
            require(0 <= x <= self.bounds[0] and 0 <= y <= self.bounds[1],
                    "suffix requires wrap or bounds extension")
            code = self.read((x, y)).constant("scanned instruction")
            require(code != 59, "unsupported comment scan")
            if code != 32:
                return (x, y)

    def binary(self, op):
        right, left = self.stack.pop(), self.stack.pop()
        if op == "+":
            value = left + right
        elif op == "-":
            value = left - right
        elif op == "*":
            value = left * right
        elif op == "`":
            value = left.greater(right, self.interval)
        elif op == "/":
            value = left.divide(right)
        else:
            value = Affine(0) if right.constant("modulus") == 0 else left - left.divide(right) * right
        self.stack.append(value)

    def step(self, op):
        x, y = self.position
        dx, dy = self.direction
        self.route.update(f"{x},{y},{dx},{dy},{ord(op)}\n".encode("ascii"))
        self.counts[op] += 1
        if op in "0123456789abcdef":
            self.stack.append(Affine(int(op, 16)))
        elif op in "+-*/%`":
            self.binary(op)
        elif op == "!":
            self.stack.append(self.stack.pop().logical_not(self.interval))
        elif op in DIRECTIONS:
            self.direction = DIRECTIONS[op]
        elif op == "x":
            self.direction = self.vector("direction")
        elif op == "g":
            cell = self.vector("g address")
            value = self.read(cell)
            self.access_order.update(f"g {cell[0]} {cell[1]}\n".encode("ascii"))
            if cell not in self.written:
                self.live_inputs[cell] = value.constant("initial data")
            if value.slope:
                self.affine_reads.add(cell)
            self.stack.append(value)
        elif op == "p":
            cell = self.vector("p address")
            require(0 < cell[0] < self.bounds[0] and 0 < cell[1] < self.bounds[1],
                    "noninterior p address")
            value = self.stack.pop()
            self.differing.discard(cell)
            self.memory[cell] = value
            self.written.add(cell)
            self.access_order.update(f"p {cell[0]} {cell[1]}\n".encode("ascii"))
            if value.slope:
                self.affine_writes.add(cell)
        elif op == "k":
            require(self.stack.pop().constant("k count") == 1, "unsupported k count")
            target = self.next_instruction()
            require(self.read(target).constant("k target") == ord("+"), "unsupported k target")
            self.binary("+")
        elif op == ".":
            self.output.append(self.stack.pop())
        elif op == "@":
            self.position = None
            return
        else:
            raise ValueError(f"unsupported suffix opcode {op!r}")
        self.position = self.next_instruction()

    def match(self, state, frames, q):
        if self.position is None:
            require(state is None and frames is None, "HALT state")
            return
        require(state == [list(self.position), list(self.direction), [0, 0], False, False, False],
                "physical state mismatch")
        require(frames == [[v.at(q) for v in self.stack]], "stack differs at interval endpoint")


def day_formula(h0, region):
    # h=q+h0; this is the branch-local day_count reference equation.
    if region.high is not None and region.high < -h0:
        return Affine(-2 * h0, -2)
    require(region.low is not None and region.low >= -h0, "mixed day_count sign class")
    return Affine(2 * h0 + 1, 2)


def prove_integer_domain(memory, differing, bounds, signed, steps, witness):
    """Partition S=2q+r by parity and the two day_count reference thresholds."""
    c, t = signed
    difference = c - t
    modulus = 2**127 - 1
    cases = []
    for parity in (0, 1):
        # Reference days at S and fixed C-T. Floor also specifies odd/even
        # combinations that the original pair of integers cannot naturally supply.
        hc = (parity + difference) // 2 + 15_055_671
        ht = (parity - difference) // 2 + 15_055_671
        cuts = sorted({-hc, -ht})
        lows, highs = [None, *cuts], [*(cut - 1 for cut in cuts), None]
        for low, high in zip(lows, highs):
            region = Interval(low, high)
            model = Suffix(memory, differing, bounds, Affine(parity, 2), region)
            for _ in range(steps):
                require(model.position is not None, "early HALT in integer-domain proof")
                model.step(chr(model.read(model.position).constant("instruction fetch")))
            require(model.position is None and model.route.digest() == witness.route.digest(),
                    "source-computed integer-domain route differs from the physical route")
            require(model.access_order.digest() == witness.access_order.digest() and
                    model.live_inputs == witness.live_inputs, "read/write addresses or initial data differ")
            first, second = day_formula(hc, region), day_formula(ht, region)
            reference = [
                first, second, Affine(abs(difference) + 1), first + second,
                Affine(2 + int(t > c) - int(c > t)),
                Affine(1 + (c - 1) % modulus), Affine(1 + (t - 1) % modulus),
            ]
            require(model.output == reference, "integer-domain reference coefficients")
            cases.append({"accumulator_parity": parity, "q_inclusive": [low, high],
                          "output_base_slope": [[v.base, v.slope] for v in model.output]})
    return cases


def prove_pair(archive, source, bounds, sign):
    labels = [sign + "_healthy", sign + "_forced_mask33"]
    inputs = [archive.read(f"candidates/{label}/input.txt") for label in labels]
    require(inputs[0] == inputs[1], "pair input mismatch")
    sc, mc, st, mt = map(int, inputs[0].split())
    require(sc == st == int(sign == "negative") and (mc, mt) == (909909, 808808), "pair identity")
    signed = ((1 - 2 * sc) * mc, (1 - 2 * st) * mt)
    with trace_rows(archive, labels[0]) as first, trace_rows(archive, labels[1]) as last:
        mem0, acc0, rows0 = prefix_at_join(first, source)
        mem1, acc1, rows1 = prefix_at_join(last, source)
        direction = -2 if sign == "positive" else 2
        acc = Affine(acc0, direction)
        require(acc.at(END) == acc1, "JOIN endpoint accumulator")
        differing = {p for p in mem0.keys() | mem1.keys() if mem0.get(p, 32) != mem1.get(p, 32)}
        # These live outer-face cells survive every strictly interior suffix write.
        # A walk that stays inside their rectangle cannot invoke Lahey-space wrap.
        for axis in (0, 1):
            for edge in (0, bounds[axis]):
                require(any(p[axis] == edge and p not in differing for p in mem0), "missing space bound")
        model = Suffix(mem0, differing, bounds, acc, Interval(0, END))
        starts = None
        steps = 0
        for row0, row1 in zip_longest(rows0, rows1):
            require(row0 is not None and row1 is not None, "unequal suffix length")
            if starts is None:
                starts = [row0[0], row1[0]]
            value = model.read(model.position).constant("instruction fetch")
            for row, q, start in zip((row0, row1), (0, END), starts):
                require(row[0] == start + steps and row[2] == row[3] == value, "tick/fetch mismatch")
                require(not any(e[0] == "synthetic_gate_write" for e in row[6]), "suffix intervention")
                model.match(row[1], row[4], q)
            model.step(chr(value))
            model.match(row0[7], row0[8], 0)
            model.match(row1[7], row1[8], END)
            steps += 1
        require(model.position is None and len(model.output) == 7, "incomplete output or HALT")
        for label, q in zip(labels, (0, END)):
            actual = archive.read(f"candidates/{label}/stdout.txt").decode().split()
            require(actual == [str(value.at(q)) for value in model.output], "stdout endpoint mismatch")
        require([v.slope for v in model.output] == [direction, direction, 0, 2 * direction, 0, 0, 0],
                "unexpected seven-field dependence")
        return {
            "join_ticks": starts, "suffix_steps": steps, "q_inclusive": [0, END],
            "accumulator_base_slope": [acc.base, acc.slope],
            "output_base_slope": [[v.base, v.slope] for v in model.output],
            "prefix_cells_with_different_values": sorted(differing),
            "differing_cells_overwritten_before_read": sorted(differing - model.differing),
            "differing_cells_never_read_or_written": sorted(model.differing),
            "cells_written_with_nonzero_slope": sorted(model.affine_writes),
            "cells_read_by_g_with_nonzero_slope": sorted(model.affine_reads),
            "opcode_counts": dict(sorted(model.counts.items())),
            "physical_route_sha256": model.route.hexdigest(),
            "ordered_pg_addresses_sha256": model.access_order.hexdigest(),
            "data_read_before_first_suffix_write": [[*p, v] for p, v in sorted(model.live_inputs.items())],
            "integer_domain_q_definition": "S = 2*q + accumulator_parity; null bound is unbounded",
            "integer_domain": prove_integer_domain(mem0, differing, bounds, signed, steps, model),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("traces", type=Path, help="Actions artifact 15872282615")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    verify_zip(args.traces, TRACE_ZIP, 78)
    raw = (ROOT / "src/work_counts.b98").read_bytes()
    blob = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    require(blob == PINS["src/work_counts.b98"], "active source pin")
    lines = raw.replace(b"\f", b"").splitlines()
    source = {(x, y): v for y, line in enumerate(lines) for x, v in enumerate(line) if v != 32}
    bounds = (max(map(len, lines)) - 1, len(lines) - 1)
    with ZipFile(args.traces) as archive:
        require(hashlib.sha256(archive.read("final_audit.json")).hexdigest() == AUDIT_SHA,
                "original audit pin")
        pairs = {sign: prove_pair(archive, source, bounds, sign) for sign in ("positive", "negative")}
    result = {"schema": "qa31cz-join-output-ownership-v1", "execution_head": HEAD,
              "source_blob": blob, "trace_zip_sha256": TRACE_ZIP, "pairs": pairs,
              "new_native_runs": 0, "stage1_accepted": False}
    save_report(args.output, (json.dumps(result, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    print(f"QA31CZ JOIN-to-output PASS | every integer accumulator for both captured prefix pairs | "
          f"{sum(len(p['integer_domain']) for p in pairs.values())} symbolic classes | "
          f"suffix steps {[p['suffix_steps'] for p in pairs.values()]}")


if __name__ == "__main__":
    main()
