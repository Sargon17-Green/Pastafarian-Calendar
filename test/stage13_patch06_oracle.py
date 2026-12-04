"""Independent integer-timeline oracle for Stage13 Patch06; no Fortran implementation imports."""
from pathlib import Path
import subprocess
import sys

BACKS = (1, 3, 7)
PASSES = ((1, 1), (2, 2), (3, 1))


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def timeline_value(vector, slot):
    if slot >= 1:
        return str(vector * 10**33 + slot)
    return str(vector * 10**33 + 101 - slot)


def expected_lines():
    lines = []
    for pass_id, vector in PASSES:
        lines.append(f"DATASET|{pass_id}|{vector}")
        for day in range(1, 47):
            for back in BACKS:
                slot = day - back
                kind = "VISIBLE" if slot >= 1 else "HIDDEN"
                lines.append(
                    f"RESULT|{pass_id}|{vector}|{day}|{back}|{slot}|{kind}|{timeline_value(vector, slot)}"
                )
        lines.append(f"INPUTS_UNCHANGED|{pass_id}|PASS")
    lines.append("STAGE13_PATCH06_NATIVE_PROBE_COMPLETE")
    return lines


def self_test():
    cases = [(day, back, day-back) for day in range(1, 47) for back in BACKS]
    positive = [c for c in cases if c[2] >= 1]
    hidden = [c for c in cases if c[2] <= 0]
    require(len(cases) == 138 and len(positive) == 127 and len(hidden) == 11, "case partition")
    require({c[2] for c in hidden} == set(range(-6, 1)), "all hidden slots")
    require(timeline_value(1, 1) == str(10**33 + 1), "visible anchor")
    require(timeline_value(1, 0) == str(10**33 + 101), "hidden1 anchor")
    require(timeline_value(1, -6) == str(10**33 + 107), "hidden7 anchor")
    require(timeline_value(2, -6) == str(2*10**33 + 107), "second vector anchor")
    lines = expected_lines()
    require(len(lines) == 3 * (138 + 2) + 1, "ordered record count")
    print("STAGE13_PATCH06_ORACLE_SELFTEST=414/414; VISIBLE=381/381; HIDDEN=33/33; HIDDEN_SLOTS=7/7")


def run_native(executable):
    p = subprocess.run([executable], capture_output=True, text=True, timeout=3)
    evidence = Path("evidence")
    evidence.mkdir(exist_ok=True)
    (evidence / "native.stdout").write_text(p.stdout, encoding="utf-8")
    (evidence / "native.stderr").write_text(p.stderr, encoding="utf-8")
    (evidence / "native-exit.txt").write_text(str(p.returncode) + "\n", encoding="utf-8")
    require(p.returncode == 0, f"native exit={p.returncode}")
    require(p.stderr == "", "native stderr must be empty")
    expected = expected_lines()
    actual = p.stdout.splitlines()
    require(actual == expected, "exact ordered native timeline output")

    positive = sum(1 for day in range(1, 47) for back in BACKS if day-back >= 1)
    hidden = sum(1 for day in range(1, 47) for back in BACKS if day-back <= 0)
    require(positive == 127 and hidden == 11, "independent case counts")
    first = [x for x in actual if x.startswith("RESULT|1|")]
    repeat = [x for x in actual if x.startswith("RESULT|3|")]
    require(len(first) == 138 and len(repeat) == 138, "repeat record counts")
    first_values = [x.split("|", 6)[6] for x in first]
    repeat_values = [x.split("|", 6)[6] for x in repeat]
    require(first_values == repeat_values, "repeat after changed input")
    markers = [x for x in actual if x.startswith("INPUTS_UNCHANGED|")]
    require(markers == ["INPUTS_UNCHANGED|1|PASS", "INPUTS_UNCHANGED|2|PASS", "INPUTS_UNCHANGED|3|PASS"],
            "input isolation markers")


def run_invalid(executable):
    controls = (
        ("i-low", "1", "priorPatch i must be 1..46"),
        ("i-high", "2", "priorPatch i must be 1..46"),
        ("back-invalid", "3", "priorPatch back must be 1,3,7"),
        ("short-store", "4", "priorPatch dropStore must have 46 entries"),
    )
    for name, mode, diagnostic in controls:
        p = subprocess.run([executable, mode], capture_output=True, text=True, timeout=3)
        folder = Path("evidence") / f"negative-{name}"
        folder.mkdir(parents=True, exist_ok=False)
        (folder / "stdout.txt").write_text(p.stdout, encoding="utf-8")
        (folder / "stderr.txt").write_text(p.stderr, encoding="utf-8")
        (folder / "exit.txt").write_text(str(p.returncode) + "\n", encoding="utf-8")
        combined = p.stdout + p.stderr
        require(p.returncode != 0, f"{name}: expected nonzero exit")
        require(diagnostic in combined, f"{name}: exact diagnostic")
        require("UNEXPECTED_RETURN" not in combined, f"{name}: unexpected success")


def main():
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        self_test()
        return
    require(len(sys.argv) == 3, "usage: stage13_patch06_oracle.py NATIVE_EXE INVALID_EXE")
    run_native(str(Path(sys.argv[1]).resolve()))
    run_invalid(str(Path(sys.argv[2]).resolve()))
    print("STAGE13_PATCH06=414/414; VISIBLE=381/381; HIDDEN=33/33; REPEAT=138/138; INPUT_ISOLATION=3/3; INVALID=4/4; HIDDEN_SLOTS=7/7")
    print("STAGE13_PATCH06_NATIVE_GATE_PASS")


if __name__ == "__main__":
    main()
