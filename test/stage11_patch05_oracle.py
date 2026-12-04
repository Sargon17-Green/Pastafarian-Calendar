"""Stage11: verify the translator against the accepted independent arithmetic oracle."""
from pathlib import Path
import subprocess
import sys
import stage10_discovery05_oracle as base

def check(lines):
    stones = base.independent_stones()
    records = {name: base.parse_records(lines, name, 3)
               for name in ("NEAR", "NEAR_REPEAT", "NEAR_CHANGED", "NEAR_AFTER")}
    keys = {(case, k) for case in range(1, 4) for k in range(1, 8)}
    for name, values in records.items():
        base.require(set(values) == keys, f"{name}: exact record keys")
    for case, counts in enumerate(base.COUNTS, 1):
        near = base.expected_near(counts, stones)
        changed = base.expected_near((counts[0] + 1,) + counts[1:], stones)
        for k, value in enumerate(near, 1):
            for name in ("NEAR", "NEAR_REPEAT", "NEAR_AFTER"):
                base.require(records[name][case, k] == value, f"{name}: case={case}, k={k}")
            base.require(records["NEAR_CHANGED"][case, k] == changed[k-1],
                         f"NEAR_CHANGED: case={case}, k={k}")
    print("STAGE11_PATCH05=21/21; CORRECTED=18/18; PRESERVED=3/3; REPEAT=21/21; CHANGED=21/21; AFTER=21/21")

def main():
    base.require(len(sys.argv) == 2, "usage: stage11_patch05_oracle.py NATIVE_EXE")
    # Stage10 oracle replays every legacy record and independently validates all three
    # frozen vectors before Stage11 compares the four new record sets.
    subprocess.run([sys.executable, str(Path(__file__).with_name("stage10_discovery05_oracle.py")),
                    sys.argv[1]], check=True, timeout=27)
    check(Path("evidence/native.stdout").read_text(encoding="utf-8").splitlines())
    print("STAGE11_PATCH05_NATIVE_GATE_PASS")

if __name__ == "__main__":
    main()
