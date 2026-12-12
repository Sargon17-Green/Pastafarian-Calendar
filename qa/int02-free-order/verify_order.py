"""不设时间比值门槛。先核实每批数量、状态、方向、资源与清理，再列出差值。"""
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path("qa/int02-free-semantics").resolve()))
from check import resources

root = Path("proof")
def predicted():
    for kind in range(3):
        for i, n in enumerate((256,1024,4096,8192)):
            for reverse in ([0,1] if i % 2 else [1,0]):
                if kind == 0:
                    yield ["RAW", n]
                    yield ["RAW", 0]
                else:
                    registered = n if kind == 2 else 0
                    for after in (False,True):
                        yield ["LIVE", 0 if after else n+registered]
                        yield ["ARENA", 0 if after else registered]
                        yield ["PEAK", n+registered]
                        yield ["HITS", registered if after else 0]
                        yield ["SCANS", 0]
                yield ["TIME", kind, n, reverse]
    yield ["DONE"]

def validate(raw):
    lines = [[r[0], *map(int, r[1:])] for line in raw.splitlines() if (r := line.split())]
    for key, v, rss, vp, hwm in (lines[0],lines[-2]):
        assert key == "MEM" and 0 < v <= vp <= 805306368 and 0 < rss <= hwm <= 805306368
    rows = lines[1:-2]+lines[-1:]
    fixed = list(predicted())
    assert [r[:-1] if r[0]=="TIME" else r for r in rows] == fixed
    clock = {}
    for r in rows:
        if r[0] == "TIME":
            _, k, n, reverse, ns = r
            assert ns > 0 and (k,n,reverse) not in clock
            clock[k,n,reverse] = ns
    assert len(clock) == 24
    return [dict(kind=k, n=n, forward_ns=clock[k,n,0], reverse_ns=clock[k,n,1],
                 ratio=round(clock[k,n,0]/clock[k,n,1],3)) for k,n,r in sorted(clock) if not r]

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("禁止关闭断言")
    stored = root / "order-expected.json"
    if sys.argv[1:] == ["prepare"]:
        stored.write_text(json.dumps(list(predicted()), separators=(",",":"))+"\n")
    else:
        assert sys.argv[1:] == ["verify"]
        assert json.loads(stored.read_text()) == list(predicted())
        assert int((root/"order.exit").read_text()) == 0 and not (root/"order.err").read_bytes()
        info = resources((root/"order.time").read_text())
        data = validate((root/"order.log").read_text())
        assert sum(r["forward_ns"]+r["reverse_ns"] for r in data) <= (info["cpu_s"]+0.03)*1e9
        print(json.dumps(dict(measurements=data,**info,full_rank_accepted=False)))
