"""校验输入、确定性收据及实际资源，按阶段和月份的末次累计值统计耗时。"""
import hashlib
import json
from pathlib import Path
import sys
import cache

p = Path("proof")
sys.path.insert(0, str(Path("qa/int02-free-semantics").resolve()))
from check import resources

def inspect(mode, version):
    key = mode + "-" + version
    def read(suffix):
        return (p / (key + "." + suffix)).read_text()
    assert int(read("exit")) == 0 and not read("err").strip()
    limits = resources(read("time"))
    data = (p / "expected.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == "ab67dd0d502464ef82273e51ce546bb2ae8911e34a7578c436823bf53a0b7709"
    model = json.loads(data)[mode]
    assert tuple(model["lengths"]) == cache.LENGTHS[mode]
    rows = [line.split() for line in read("log").splitlines() if line.strip()]
    def get(tag):
        return [x[1:] for x in rows if x[0] == tag]
    def nums(tag):
        return [list(map(int, r)) for r in get(tag)]
    assert {r[0] for r in rows} == set("""QA_MEMORY QA_BASE DIAG_MODE QA_BEGIN
        DIAG_PHASE DIAG_STAT DIAG_ROW CACHE_ROW CACHE_READ QA_STATUS DIAG_GLOBAL_PEAK
        QA_RETURN_LIVE QA_INPUT_PRESERVED QA_WORD QA_FINAL_LIVE QA_FINAL_ARENA QA_COMPLETE""".split())
    assert get("DIAG_MODE") == [[mode]]
    assert nums("QA_BEGIN") == [[len(model["lengths"]),sum(model["lengths"]),2]]
    for tag in ("QA_STATUS", "QA_FINAL_LIVE", "QA_FINAL_ARENA"):
        assert nums(tag) == [[0]]
    assert nums("QA_BASE") == nums("QA_RETURN_LIVE") == [[1]]
    assert get("QA_INPUT_PRESERVED") == get("QA_COMPLETE") == [[]]
    assert rows[-1] == ["QA_COMPLETE"]
    assert nums("QA_WORD") == [[i,v] for i,v in enumerate(model["word"],1)]
    assert nums("DIAG_ROW") == model["rows"]
    [[peak]] = nums("DIAG_GLOBAL_PEAK")
    assert 0 < peak <= 2000000
    assert [x[0] for x in get("QA_MEMORY")] == ["BASE","RETURN","FINAL"]
    for stage, *values in get("QA_MEMORY"):
        vm, rss, vp, hwm = map(int, values)
        assert 0 < vm <= vp <= 805306368 and 0 < rss <= hwm <= 805306368
    assert nums("DIAG_PHASE") == [r[:4] for r in model["receipts"]]
    actual = {}
    last = {}
    stable = []
    phase = None
    for row in rows:
        if row[0] == "QA_MEMORY":
            continue
        if row[0] == "DIAG_PHASE":
            phase = tuple(map(int,row[1:]))
        if row[0] != "DIAG_STAT":
            stable.append(row)
            continue
        point = tuple(map(int,row[1:5]))
        op = row[5]
        assert point == phase and op not in actual.setdefault(point,{})
        actual[point][op] = list(map(int,row[6:11]))
        ns, top, live, scans = map(int,row[11:])
        group = (*point[:2],op)
        assert ns > 0 and ns >= last.get(group,0)
        assert 0 <= live <= top <= peak and scans == 0
        last[group] = ns
        stable.append(row[:11]+row[12:])
    assert actual == {tuple(r[:4]):r[4] for r in model["receipts"]}
    times = {op:sum(t for (_,_,name), t in last.items() if op==name) for op in model["total"]}
    cache.check(mode,p/(key+".log"))
    fingerprint = hashlib.sha256(json.dumps(stable,separators=(",",":")).encode()).hexdigest()
    result = dict(mode=mode, version=version, phases=len(actual), symbols=len(model["word"]),
                  groups=len(last), peak=peak, service_ns=sum(times.values()), operations_ns=times,
                  stable_sha256=fingerprint, **limits, full_rank_accepted=False)
    other = p / (mode + "-" + ("baseline" if version=="candidate" else "candidate") + ".json")
    if other.exists():
        assert json.loads(other.read_text())["stable_sha256"] == fingerprint
    (p/(key+".json")).write_text(json.dumps(result)+"\n")
    print(json.dumps(result))

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("禁止关闭断言")
    inspect(*sys.argv[1:])
