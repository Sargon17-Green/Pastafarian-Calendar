"""只运行新候选。与已认证的历史收据对照，不重新调度任何基线。"""
from pathlib import Path
from hashlib import sha256
import sys
import json
root = Path("proof")
for module in ("semantics","order","comparison"):
    sys.path.insert(0,str(Path("qa/int02-free-"+module).resolve()))
import check
import compare
import verify_order

def main(key):
    if key in ("FOUR","SIX"):
        compare.inspect(key,"pool")
        result = json.loads((root/(key+"-pool.json")).read_text())
        assert result["stable_sha256"] == {
            "FOUR":"d7fa1e92f37399385f11779bd69f32d2ab84bf3fbcdd68faf9a8883d9ccf198b",
            "SIX":"73640d2cd7c383410a4c360d726adb1b089344864442599e53bd30d0e9786321"
        }[key]
        return
    assert key in ("semantics","order")
    def read(ext):
        return (root/(key+"."+ext)).read_text()
    assert int(read("exit")) == 0 and not read("err")
    result = check.resources(read("time"))
    raw = read("log")
    if key == "semantics":
        oracle=json.loads((root/"sem-expected.json").read_text())
        assert oracle == check.expected()
        rows = check.verify(raw,oracle)
        deterministic = [r for r in raw.splitlines(True) if not r.startswith("MEM ")]
        digest = sha256("".join(deterministic).encode()).hexdigest()
        assert digest == "1203357c1047751880d81a5b1be3b81875f3279a1abacfdb0e8c14e4ec186b07"
        result.update(cases=rows[-1][1], stable_sha256=digest)
    else:
        assert json.loads((root/"order-expected.json").read_text())==list(verify_order.predicted())
        result["measurements"]=verify_order.validate(raw)
        assert sum(r["forward_ns"]+r["reverse_ns"] for r in result["measurements"]) <= (result["cpu_s"]+0.03)*1e9
    print(json.dumps(dict(result,version="pool",full_rank_accepted=False)))
if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("禁止关闭断言")
    main(*sys.argv[1:])
