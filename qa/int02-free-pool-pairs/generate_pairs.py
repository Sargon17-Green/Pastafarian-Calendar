"""所有变换只作用于输出目录，固定两个从未进入基线作业的新输入。"""
from pathlib import Path
from hashlib import sha256

out = Path("proof")
out.mkdir(exist_ok=True)
def read(path, digest):
    b=Path(path).read_bytes()
    assert sha256(b).hexdigest()==digest
    return b.decode()

def between(s, start, end, replacement):
    assert s.count(start)==1 and s.count(end)==1
    a=s.index(start)
    b=s.index(end,a)
    return s[:a]+replacement+s[b:]

assert __debug__
driver = read("build/diag-driver.cob","445459cce06928029587ff4a85056513b3475c319348977863e00a265334f252")
driver = between(driver,'    if diag-mode not = "SMALL"','        perform fail-probe\n    end-if\n    initialize svc-a',
                 '    if diag-mode not = "FIVE" and diag-mode not = "EIGHT"\n')
driver = between(driver,'    if diag-mode = "SMALL"\n        move 3','    display "DIAG_MODE "', '''    if diag-mode = "FIVE"
        move 5 to rank-month-count
        perform varying idx from 1 by 1 until idx > 5
            move 60 to rank-length(idx)
        end-perform
        move 300 to diag-total
    else
        move 8 to rank-month-count
        move 80 to rank-length(1)
        move 83 to rank-length(2)
        move 87 to rank-length(3)
        move 91 to rank-length(4)
        move 93 to rank-length(5)
        move 97 to rank-length(6)
        move 101 to rank-length(7)
        move 104 to rank-length(8)
        move 736 to diag-total
    end-if
''')
driver = between(driver,'    if (diag-mode = "SMALL"','        or svc-len not = 1','    if rank-status not = 0\n')
driver = between(driver,'    if diag-mode = "SMALL"\n        perform varying','    compute idx = diag-total + 1','''    perform varying idx from 1 by 1 until idx > diag-total
        display "QA_WORD " idx " " rank-out-symbol(idx)
    end-perform
''')
assert "SMALL" not in driver and "PREFIX" not in driver
(out/"same-host.cob").write_text(driver)
model=read("qa/int02-perf-diagnostic/model.py","8f1529dad593be5b46e967aa8d752bc8d6779f94f337569c45857be229224a66")
definitions, sep, _=model.partition("\nsmall=analyze(")
assert sep
(out/"combination.py").write_text(definitions+"\n")
import sys, json
sys.path.insert(0,str(out.resolve()))
from combination import analyze
cases = {"FIVE":[60,60,60,60,60], "EIGHT":[80,83,87,91,93,97,101,104]}
expected={}
for k, sizes in cases.items():
    r = analyze(sizes, snapshots=True)
    r["lengths"]=sizes
    expected[k]=r
    print(k, sum(sizes), len(r["receipts"]), r["total"]["FREE-A"])
data=(json.dumps(expected,separators=(",",":"))+"\n").encode()
(out/"expected.json").write_bytes(data)
cache=read("qa/int02-free-comparison/cache.py","32fa0bc5acd8300889bfd07ec0ed14ac44e87e5a04a186cbb03fb54a3d332810")
cache=between(cache,"LENGTHS =", "def expected(lengths):",'''LENGTHS = {"FIVE": (60,)*5, "EIGHT": (80,83,87,91,93,97,101,104)}


''')
(out/"cache.py").write_text(cache.replace("FOUR|SIX","FIVE|EIGHT"))
compare=read("qa/int02-free-comparison/compare.py","9933134e68dad7dd5af75067d75bb0ad7be09e84f9e07de2ddd4fd920428b344")
old="ab67dd0d502464ef82273e51ce546bb2ae8911e34a7578c436823bf53a0b7709"
assert compare.count(old)==1 and compare.count('"candidate"')==2
(out/"compare.py").write_text(compare.replace(old,sha256(data).hexdigest()).replace('"candidate"','"pool"'))
