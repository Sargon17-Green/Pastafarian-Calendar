"""用固定所有权和节点数独立构造期望序列，拒绝缺失、重复和多余收据。"""
from pathlib import Path
import json
import re
import sys

ROOT = Path("proof")
# 零、正数及负数，从块数推导分配量。两个旁观者各有两个块。
SIZES = (0, 1, 2, 13, 1024, 1074, -1, -2)

def expected():
    result = []
    for mode in range(6):
        for index, size in enumerate(SIZES):
            for extra in range(1 + int(size != 0)):
                n = abs(size)
                sign = (size > 0) - (size < 0)
                guards = 2 if mode else 0
                registration = int(mode in (1, 2, 4, 5) and n > 0)
                scans = 2 if mode == 3 and n else 0
                peak = 4 + n + guards + registration
                result.append(["BEFORE", mode, index, extra, sign, n, peak,
                               guards + registration, n + 4, peak, 0, 0])
                result.append(["AFTER", 49 * extra, 4 + guards, guards, 4,
                               peak, registration, scans])
                if mode == 2:
                    result.append(["OUTER", 3, 1, 2])
                result.append(["CLEAN", 0, 0, 0, peak])
    result.append(["DONE", 90])
    return result

def parse(raw):
    return [[row[0], *map(int, row[1:])] for line in raw.splitlines()
            if (row := line.split())]

def verify(log, oracle):
    rows = parse(log)
    assert rows[0][0] == rows[-2][0] == "MEM"
    for _, v, rss, vp, hwm in (rows[0], rows[-2]):
        assert 0 < v <= vp <= 805306368 and 0 < rss <= hwm <= 805306368
    actual = rows[1:-2] + rows[-1:]
    assert len(actual) == len(oracle) == 286
    for i, (a, e) in enumerate(zip(actual, oracle)):
        assert a == e, (i, a, e)
    return actual

def resources(timing):
    def field(label):
        return re.search(re.escape(label) + r":\s*([\d.:]+)", timing)[1]
    assert "terminated by signal" not in timing and int(field("Exit status")) == 0
    rss = int(field("Maximum resident set size (kbytes)"))
    cpu = sum(float(field(t + " time (seconds)")) for t in ("User", "System"))
    wall = 0.0
    for v in field("Elapsed (wall clock) time (h:mm:ss or m:ss)").split(":"):
        wall = 60 * wall + float(v)
    assert 0 < rss * 1024 <= 805306368 and 0 <= cpu <= 55 and 0 <= wall <= 85
    return dict(cpu_s=cpu, wall_s=wall, rss_kib=rss)

def selftest():
    oracle = expected()
    mem = ["MEM", 4096, 1024, 8192, 2048]
    def sample(rows):
        return "\n".join(" ".join(map(str, r)) for r in [mem, *rows[:-1], mem, rows[-1]])
    assert verify(sample(oracle), oracle) == oracle
    corruptions = [oracle[1:], oracle + [oracle[-1]], oracle[::-1]]
    for tag in ("BEFORE", "AFTER", "CLEAN", "OUTER", "DONE"):
        i = next(j for j, row in enumerate(oracle) if row[0] == tag)
        for k in range(1, len(oracle[i])):
            bad = [r[:] for r in oracle]
            bad[i][k] += 1
            corruptions.append(bad)
    for bad in corruptions:
        try:
            verify(sample(bad), oracle)
        except (AssertionError, ValueError, IndexError):
            continue
        raise AssertionError("未拒绝错误收据")
    print("合成收据负测拒绝数", len(corruptions))

def main():
    if not __debug__:
        raise SystemExit("禁止关闭断言")
    mode, = sys.argv[1:]
    if mode == "prepare":
        selftest()
        ROOT.mkdir(exist_ok=True)
        (ROOT / "expected.json").write_text(json.dumps(expected(), separators=(",", ":")) + "\n")
        return
    assert mode in ("baseline", "candidate")
    oracle = json.loads((ROOT / "expected.json").read_text())
    assert oracle == expected()
    def read(ext):
        return (ROOT / (mode + "." + ext)).read_text()
    assert int(read("exit")) == 0 and not read("err").strip()
    rows = verify(read("log"), oracle)
    if mode == "candidate":
        assert rows == verify((ROOT / "baseline.log").read_text(), oracle)
    after = [r for r in rows if r[0] == "AFTER"]
    print(json.dumps(dict(version=mode, cases=len(after),
                          short_49=sum(r[1] == 49 for r in after),
                          hits=sum(r[6] for r in after), scans=sum(r[7] for r in after),
                          peak=max(r[5] for r in after), status="PASS",
                          full_rank_accepted=False, **resources(read("time")))))

if __name__ == "__main__":
    main()
