"""生成仅支持两组新输入的驱动，并从独立数学模型冻结期望收据。"""
import hashlib
import json
from pathlib import Path

def pinned(path, digest):
    data = Path(path).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest, path
    return data.decode()

def replace_section(source, start, end, new):
    assert source.count(start) == source.count(end) == 1
    a = source.index(start)
    b = source.index(end, a)
    return source[:a] + new + source[b:]

assert __debug__
out = Path("proof")
out.mkdir(exist_ok=True)
source = pinned("build/diag-driver.cob","445459cce06928029587ff4a85056513b3475c319348977863e00a265334f252")
source = replace_section(source, '    if diag-mode not = "SMALL"', '        perform fail-probe\n    end-if\n    initialize svc-a',
                         '    if diag-mode not = "FOUR" and diag-mode not = "SIX"\n')
source = replace_section(source, '    if diag-mode = "SMALL"\n        move 3', '    display "DIAG_MODE "', '''    if diag-mode = "FOUR"
        move 4 to rank-month-count
        move 96 to rank-length(1) rank-length(2) rank-length(3) rank-length(4)
        move 384 to diag-total
    else
        move 6 to rank-month-count
        move 72 to rank-length(1)
        move 81 to rank-length(2)
        move 90 to rank-length(3) rank-length(6)
        move 99 to rank-length(4)
        move 108 to rank-length(5)
        move 540 to diag-total
    end-if
''')
source = replace_section(source, '    if (diag-mode = "SMALL"', '        or svc-len not = 1', '    if rank-status not = 0\n')
source = replace_section(source, '    if diag-mode = "SMALL"\n        perform varying', '    compute idx = diag-total + 1', '''    perform varying idx from 1 by 1 until idx > diag-total
        display "QA_WORD " idx " " rank-out-symbol(idx)
    end-perform
''')
assert "SMALL" not in source and "PREFIX" not in source
(out / "paired.cob").write_text(source)
# 只复用已锁定的组合数函数定义，不运行原脚本的任何顶层几何试算。
model = pinned("qa/int02-perf-diagnostic/model.py", "8f1529dad593be5b46e967aa8d752bc8d6779f94f337569c45857be229224a66")
functions, sep, _ = model.partition("\nsmall=analyze(")
assert sep
(out / "combination.py").write_text(functions + "\n")
import sys
sys.path.insert(0, str(out.resolve()))
from combination import analyze
cases = {"FOUR": [96]*4, "SIX": [72,81,90,99,108,90]}
expected = {}
for name, lengths in cases.items():
    record = analyze(lengths, snapshots=True)
    record["lengths"] = lengths
    expected[name] = record
    print(name, sum(lengths), len(record["receipts"]), record["total"]["FREE-A"])
(out / "expected.json").write_text(json.dumps(expected, separators=(",", ":")) + "\n")
