#!/usr/bin/env python3
"""Finite synthetic end-to-end direct p/g/x/j receipt regression.

No PyFunge invocation, production source, or stack-lineage proof.
Each variant is rehashed and has freshly computed event counts.
"""
import argparse
import copy
import json
from qa31cy_fixed_successor_regression import audit, ip


def fixture(op):
    # Prefix literals supply the recorded operands; the core does not yet
    # independently verify their stack lineage. All selected endpoints are
    # adjacent executable cells, so scanner event completeness is out of scope.
    if op == "p":
        raw, prefix = b"900p@@\n", "900"
        pre, after, post = ip(3), ip(3), ip(4)
        stack, result = [9, 0, 0], []
        b = [[0, 0], [5, 0], True]
        middle = [["put", [0, 0], 9, 57, b],
                  ["dict_set", [0, 0], 57, 9],
                  ["put_after", [0, 0], 9, b]]
        wrong = ip(5)
    elif op == "g":
        raw, prefix = b"00g@@\n", "00"
        pre, after, post = ip(2), ip(2), ip(3)
        stack, result = [0, 0], [48]
        middle = [["get", [0, 0], 48]]
        wrong = ip(4)
    elif op == "x":
        raw, prefix = b"01x@@\n@@@@@\n@@@@@\n", "01"
        pre, after, post = ip(2), ip(2, d=(0, 1)), ip(2, 1, (0, 1))
        stack, result, middle = [0, 1], [], []
        wrong = ip(2, 2, (0, 1))
    elif op == "j":
        raw, prefix = b"1j@@@\n", "1"
        pre, after, post = ip(1), ip(2), ip(3)
        stack, result = [1], []
        middle = [["normalize", [2, 0], [1, 0], [[0, 0], [4, 0], True], [2, 0]]]
        wrong = ip(4)
    else:
        raise ValueError(op)
    events = [["command", op, pre, stack, 1, None], *middle,
              ["return", op, after, result, 1, None]]
    rows = [[i + 1, ip(i), ord(c), [], ip(i + 1)] for i, c in enumerate(prefix)]
    rows += [[len(rows) + 1, pre, ord(op), events, post],
             [len(rows) + 2, post, 64, [], None]]
    return raw, rows, wrong


def mutations(rows, wrong):
    def make(name, fn):
        fake = copy.deepcopy(rows)
        fn(fake)
        return name, fake

    def set_post(r, post):
        r[-2][4] = post
        r[-1][1] = post

    def early_halt(r):
        r.pop()
        r[-1][4] = None

    def pre_drift(r):
        # Preserve offset and internally consistent local command/return.
        # Only direct dispatch entry binding catches this x-coordinate drift.
        r[-2][3][0][2] = copy.deepcopy(r[-2][3][0][2])
        r[-2][3][0][2][0][0] += 1
        r[-2][3][-1][2] = copy.deepcopy(r[-2][3][-1][2])
        r[-2][3][-1][2][0][0] += 1
        if r[-2][2] == ord("j"):
            r[-2][3][1][1][0] += 1
            r[-2][3][1][4][0] += 1

    return [make("early_halt", early_halt),
            make("wrong_executable_endpoint", lambda r: set_post(r, wrong)),
            make("post_queue", lambda r: set_post(r, [*r[-2][4][:4], True, False])),
            make("post_invert", lambda r: set_post(r, [*r[-2][4][:5], True])),
            make("post_string", lambda r: set_post(r, [*r[-2][4][:3], True, False, False])),
            make("post_delta", lambda r: set_post(r, [r[-2][4][0], [-1, 0], *r[-2][4][2:]])),
            make("missing_dispatch", lambda r: r[-2].__setitem__(3, [])),
            make("dispatch_pre_drift", pre_drift)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    positives = 0
    rejected = []
    survived = []
    for op in "pgxj":
        raw, rows, wrong = fixture(op)
        audit(raw, rows)
        positives += 1
        for name, fake in mutations(rows, wrong):
            try:
                audit(raw, fake)
            except ValueError as exc:
                rejected.append([op, name, str(exc)])
            else:
                survived.append([op, name])
    print(json.dumps(dict(positive=positives, hostile_rejected=len(rejected),
                          hostile_survived=survived, rejections=rejected,
                          stage1_accepted=False), sort_keys=True))
    if survived and not args.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
