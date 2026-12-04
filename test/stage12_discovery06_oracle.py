"""Independent integer-keyed timeline oracle; no Fortran or foreign branch fixtures."""
import re
import subprocess
import sys
from pathlib import Path

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def value(vector, identifier):
    return str(vector * 10**33 + identifier)

def cases():
    # Normative previous, third, seventh positions, not a legacy array index.
    for day in range(1, 47):
        for distance in (1, 3, 7):
            yield day, distance, day-distance

def run(executable, vector, day, distance, label):
    p = subprocess.run([executable, str(vector), str(day), str(distance)],
                       capture_output=True, text=True, timeout=3)
    folder = Path("evidence") / label
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "stdout.txt").write_text(p.stdout, encoding="utf-8")
    (folder / "stderr.txt").write_text(p.stderr, encoding="utf-8")
    (folder / "exit.txt").write_text(str(p.returncode)+"\n", encoding="utf-8")
    return p

def main():
    require(len(sys.argv)==2, "usage: oracle NATIVE_EXE")
    executable = str(Path(sys.argv[1]).resolve())
    positive = [c for c in cases() if c[2] >= 1]
    hidden = [c for c in cases() if c[2] <= 0]
    require(len(positive)==127 and len(hidden)==11, "coverage")
    require({c[2] for c in hidden}==set(range(-6,1)), "all hidden slots")
    for vector, label in ((1,"positive-v1"),(2,"positive-v2"),(1,"repeat-v1")):
        p = run(executable,vector,0,0,label)
        expected = [f"{i}|{b}|{s}|{value(vector,s)}" for i,b,s in positive]
        require(p.returncode==0 and not p.stderr, label+" exit/stderr")
        require(p.stdout.splitlines()==expected, label+" exact ordered output")
    for vector in (1,2):
        for i,b,slot in hidden:
            label=f"negative-v{vector}-i{i}-b{b}"
            p=run(executable,vector,i,b,label)
            expected=f"ATTEMPT|{i}|{b}|{slot}|{value(vector,101-slot)}"
            require(p.stdout.splitlines()==[expected], label+" prior reference/attempt")
            require(p.returncode>0, label+" expected checked bounds failure")
            require(re.search(r"Index\s+'"+str(slot)+r"'[^\n]*below lower bound of 1",p.stderr),label+" exact bounds diagnostic")
            require("discovery06_history.f90" in p.stderr, label+" source location")
    print("STAGE12_EXPECTED_MATCH=254/254; REPEAT=127/127; EXPECTED_RED=22/22; HIDDEN_SLOTS=7/7")
    print("STAGE12_DISCOVERY06_NATIVE_GATE_PASS")

if __name__=="__main__":
    main()
