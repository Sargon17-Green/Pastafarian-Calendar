"""固定逐行进位服务，只改普通数组乘法的结果下标。"""
from pathlib import Path
from hashlib import sha256
from difflib import unified_diff
from collections import Counter
import re, sys

P = Path("proof")
ROW = "69bf3e1536c9f7ea0943503930c1533f89f19b32c439fe2635f38a4b937b57b4"
FAST = "\nMULTIPLY-H1-H2-FAST-ARRAY.\n"
FWD = "\nMULTIPLY-H1-H2-FAST-ARRAY-FORWARD.\n"
SLOW = "\nMULTIPLY-H1-H2-CURSOR.\n"
changes = (
    ("        MOVE 0 TO WS-CARRY\n        MOVE 1 TO WS-J\n",
     "        MOVE 0 TO WS-CARRY\n        MOVE WS-I TO WS-MUL-FAST-IDX\n        MOVE 1 TO WS-J\n"),
    ("            COMPUTE WS-MUL-FAST-IDX = WS-I + WS-J - 1\n            COMPUTE WS-PRODUCT =\n",
     "            COMPUTE WS-PRODUCT =\n"),
    ("            ADD 1 TO WS-J\n        END-PERFORM\n        COMPUTE WS-MUL-FAST-IDX = WS-I + WS-H2-CHUNKS\n",
     "            ADD 1 TO WS-MUL-FAST-IDX\n            ADD 1 TO WS-J\n        END-PERFORM\n"),
)

def change(raw):
    assert sha256(raw).hexdigest() == ROW
    s = raw.decode()
    assert s.count(FAST) == s.count(FWD) == s.count(SLOW) == 1
    a, b = s.index(FAST)+len(FAST), s.index(FWD)
    old = new = s[a:b]
    for before, after in changes:
        assert new.count(before) == 1
        new = new.replace(before, after)
    assert new.count("MOVE 44 TO LK-STATUS") == 2
    assert "COMPUTE WS-MUL-FAST-IDX" not in new
    back = new
    for before, after in reversed(changes):
        assert back.count(after) == 1
        back = back.replace(after, before)
    assert back == old and (s[:a]+back+s[b:]).encode() == raw
    return s[:a]+new+s[b:]

def generate():
    raw = (P/"row.cob").read_bytes()
    step = change(raw)
    marked = step.replace(FAST, FAST+'    DISPLAY "PATH 1"\n').replace(SLOW, SLOW+'    DISPLAY "PATH 2"\n')
    assert marked.replace('    DISPLAY "PATH 1"\n','').replace('    DISPLAY "PATH 2"\n','') == step
    diff = ''.join(unified_diff(raw.decode().splitlines(True),step.splitlines(True),"row.cob","step.cob"))
    for path, data in (("step.cob",step),("marked.cob",marked),("index.diff",diff)):
        (P/path).write_text(data)
        print(path,sha256(data.encode()).hexdigest())
    # 每个 i 的第 j 次迭代同时覆盖所有 n>=j；所有 n 的尾下标亦逐一核验。
    count = 0
    for i in range(1,1025):
        idx = i
        for j in range(1,1025):
            assert idx == i+j-1 and 1 <= idx <= 2047
            idx += 1
            assert idx == i+j and idx <= 2048
            count += 1
    print("乘积下标及行尾下标各通过",count)

def audit(directory, name):
    root = Path(directory)
    src = (root/(name+".cob")).read_text()
    c, h, local = [(root/(name+ext)).read_text() for ext in (".c",".c.h",".c.l.h")]
    for data in (c,h,local):
        assert "cobc 3.1.2.0" in data and "proof/"+name+".cob" in data
    assert '/* End functions */' in c and '"1000000000"' in h
    assert all(x in local for x in ["b_105[4096]","b_107[4096]","b_109[8192]","b_111[8]","b_135[8]","b_136[4]","b_137[4]"])
    assert ('#include "'+name+'.c.h"') in c and ('#include "'+name+'.c.l.h"') in c
    fast = src[src.index(FAST):src.index(FWD)]
    j = fast.index("PERFORM UNTIL WS-J > WS-H2-CHUNKS OR LK-STATUS NOT = 0")
    start = src[:src.index(FAST)+j].count("\n")+1
    stop = src[:src.index(FAST)+fast.index("ADD 1 TO WS-J", j)].count("\n")+1
    def segment(i):
        return re.search(r"/\* Line:\s*"+str(i)+r"\s+:", c).start()
    inner = c[segment(start):segment(stop)]
    if name == "pool":
        inner, tail = inner.split("cob_add_u64 (b_111, 1);", 1)
        assert tail.count("cob_div_quotient (") == tail.count("cob_div_remainder (") == 1
    counts = Counter(re.findall(r"\b(cob_(?:decimal_\w+|div_\w+))\s*\(",inner))
    expected = Counter(cob_decimal_set_ullint=4,cob_decimal_add=2,cob_decimal_mul=1,
                       cob_decimal_get_field=1,cob_div_quotient=1,cob_div_remainder=1)
    if name != "step":
        expected.update(dict(cob_decimal_set_ullint=2,cob_decimal_add=1,cob_decimal_sub=1,cob_decimal_get_field=1))
    if name == "pool":
        expected.subtract(dict(cob_decimal_set_ullint=1,cob_decimal_add=1))
    assert counts == expected, counts
    if name == "step":
        assert "cob_add_u64 (b_111, 1);" in inner and "cob_decimal_sub" not in inner
        assert "memcpy (b_111, b_126, 8);" in c[c.index("Paragraph MULTIPLY-H1-H2-FAST-ARRAY:"):segment(start)]
    print(name,start,stop,sum(counts.values()),dict(counts))

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("禁止关闭断言")
    if len(sys.argv)==1:
        generate()
    else:
        audit(*sys.argv[1:])
