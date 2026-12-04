#!/usr/bin/env python3
"""Split the independently generated deep CHOOSE.WIDE fixture into one-case Native probes."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


FOOTER = """\
if :CW.DEEP.FAILED [print [CW_DEEP_NATIVE_FAIL] stop]
if :CW.DEEP.CASES <> 1 [print [CW_DEEP_NATIVE_COUNT_FAIL] stop]
if :CW.DEEP.CHECKS <> 5 [print [CW_DEEP_NATIVE_CHECK_COUNT_FAIL] stop]
print sentence [CW_DEEP_NATIVE_CASES] :CW.DEEP.CASES
print sentence [CW_DEEP_NATIVE_CHECKS] :CW.DEEP.CHECKS
print [CW_DEEP_NATIVE_PASS]
"""


def extract_blocks(lines: list[str]) -> tuple[list[str], list[list[str]]]:
    starts = [i for i, line in enumerate(lines) if line.startswith("(cw.deep.valid")]
    if len(starts) != 37:
        raise ValueError(f"expected 37 top-level cases, found {len(starts)}")
    header = lines[: starts[0]]
    blocks: list[list[str]] = []
    for start in starts:
        depth = 0
        end = None
        for i in range(start, len(lines)):
            # The generated fixture contains no parentheses inside string literals.
            depth += lines[i].count("(") - lines[i].count(")")
            if depth == 0:
                end = i + 1
                break
            if depth < 0:
                raise ValueError(f"unbalanced parentheses at line {i + 1}")
        if end is None:
            raise ValueError(f"unterminated case beginning at line {start + 1}")
        blocks.append(lines[start:end])
    return header, blocks


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    lines = args.input.read_text(encoding="utf-8").splitlines()
    header, blocks = extract_blocks(lines)
    header_text = "\n".join(header) + "\n"
    old_load = 'load "qa/logo_choose_wide_candidate.logo'
    new_load = 'load "qa/logo_choose_wide_limb_candidate_v2.logo'
    if header.count(old_load) != 1:
        raise ValueError("expected exactly one original candidate load in fixture header")
    header_text = header_text.replace(old_load, new_load, 1)

    args.output.mkdir(parents=True, exist_ok=True)
    records = []
    for index, block in enumerate(blocks, 1):
        block_text = "\n".join(block) + "\n"
        match = re.search(r"\[v(\d{3})_([^\]]+)\]", block_text)
        if not match or int(match.group(1)) != index:
            raise ValueError(f"case {index} has no matching stable vNNN tag")
        tag = match.group(2)
        name = f"case-{index:03d}-{tag}"
        path = args.output / f"{name}.logo"
        path.write_text(header_text + block_text + FOOTER, encoding="utf-8")
        records.append({"index": index, "tag": tag, "file": path.name})

    (args.output / "cases.json").write_text(
        json.dumps({"case_count": len(records), "assertions_per_case": 5, "cases": records},
                   indent=2) + "\n",
        encoding="utf-8",
    )
    print("CW_ISOLATE_CANDIDATE v2")
    print(f"CW_ISOLATE_GENERATED {len(records)}")
    print("CW_ISOLATE_ASSERTIONS_PER_CASE 5")


if __name__ == "__main__":
    main()
