#!/usr/bin/env python3
"""Independent exhaustive oracle for reconstructed wrong-caller evidence."""
import itertools
import re
import sys
from pathlib import Path

def main():
    permutations = [",".join(map(str, p)) for p in itertools.permutations(range(1, 7))]
    pattern = re.compile(r"RECON08 rank1=([0-9]+) legacy=(ERR|[1-6](?:,[1-6]){5}) corrected=([1-6](?:,[1-6]){5})")
    seen = set()
    shifted = rejected = 0
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        if "RECON08 rank1=" not in line:
            continue
        # libtest may prefix its first stdout line with the test name.
        match = pattern.fullmatch("RECON08 rank1=" + line.split("RECON08 rank1=", 1)[1])
        if match is None:
            raise SystemExit("malformed observation: " + line)
        rank, legacy, corrected = match.groups()
        rank = int(rank)
        if not 1 <= rank <= 720 or rank in seen:
            raise SystemExit("invalid or duplicate rank")
        seen.add(rank)
        expected_legacy = permutations[rank] if rank < 720 else "ERR"
        if corrected != permutations[rank - 1] or legacy != expected_legacy or legacy == corrected:
            raise SystemExit(f"oracle mismatch at {rank}")
        shifted += legacy != "ERR"
        rejected += legacy == "ERR"
    if seen != set(range(1, 721)) or (shifted, rejected) != (719, 1):
        raise SystemExit("incomplete evidence")
    print("RECON08_ORACLE=PASS ROWS=720 SHIFTED=719 REJECTED=1 CORRECTED=720")

if __name__ == "__main__":
    main()
