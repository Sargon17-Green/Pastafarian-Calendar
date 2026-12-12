#!/usr/bin/env python3
"""仅生成隔离的正向释放候选；保留原始诊断覆盖层。"""
import hashlib
from pathlib import Path

OLD = "        WHEN \"FREE-A\"\n            PERFORM LOAD-A-H1\n            PERFORM UNREGISTER-H1-FROM-ARENA\n            PERFORM FREE-H1\n"
NEW = "        WHEN \"FREE-A\"\n            PERFORM LOAD-A-H1-FORWARD\n            PERFORM UNREGISTER-H1-FROM-ARENA\n            PERFORM FREE-H1-FORWARD-CHECKED\n"
PARAGRAPH = "*> 仅用于 FREE-A：反向链接和尾指针不参与释放。\n*> 在有界正向释放循环中检测提前结束，保留状态49。\nFREE-H1-FORWARD-CHECKED.\n    SET WS-PTR-A TO WS-H1-HEAD\n    MOVE 0 TO WS-I\n    PERFORM UNTIL WS-PTR-A = NULL OR WS-I >= WS-H1-CHUNKS\n        SET ADDRESS OF NODE-A TO WS-PTR-A\n        SET WS-PTR-NEXT TO NODE-A-NEXT\n        FREE WS-PTR-A\n        SUBTRACT 1 FROM BI-LIVE-ALLOCATIONS\n        SET WS-PTR-A TO WS-PTR-NEXT\n        ADD 1 TO WS-I\n    END-PERFORM\n    IF WS-I < WS-H1-CHUNKS\n        MOVE 49 TO LK-STATUS\n    END-IF\n    MOVE 0 TO WS-H1-SIGN WS-H1-CHUNKS\n    SET WS-H1-HEAD TO NULL\n    SET WS-H1-TAIL TO NULL.\n\n"
BASE = Path("qa/int02-cache-snapshot/big_integer.cob")
DIAG = Path("build/diag-bigint.cob")
OUT = Path("build/free-forward-bigint.cob")

def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)

def transform(source):
    candidate = replace_once(source, OLD, NEW)
    candidate = replace_once(candidate, "\nFREE-R2.\n", "\n" + PARAGRAPH + "FREE-R2.\n")
    restored = replace_once(candidate, NEW, OLD)
    restored = replace_once(restored, "\n" + PARAGRAPH + "FREE-R2.\n", "\nFREE-R2.\n")
    assert restored == source
    return candidate

def abstract_old(sign, declared, actual, registered):
    # 模型只覆盖可读、无环且独占的正向链；不解引用任意地址。
    if sign == 0:
        declared = actual = 0
    status = 49 if sign != 0 and (declared == 0 or actual == 0 or actual < declared) else 0
    return status, min(declared, actual), int(registered and actual > 0), (0, 0, None, None)

def abstract_new(sign, declared, actual, registered):
    if sign == 0:
        declared = actual = 0
    status = 49 if sign != 0 and (declared == 0 or actual == 0) else 0
    released = 0
    while released < declared and released < actual:
        released += 1
    if released < declared:
        status = 49
    return status, released, int(registered and actual > 0), (0, 0, None, None)

def main():
    raw = BASE.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "4f1cfc52c7843ce66a1692820607cea0137c7cd7dd6c21674f37abdefae6d131"
    cases = 0
    for sign in (-1, 0, 1):
        for declared in range(65):
            for actual in range(65):
                for registered in (False, True):
                    assert abstract_old(sign, declared, actual, registered) == abstract_new(sign, declared, actual, registered)
                    cases += 1
    assert cases == 25350
    print("抽象释放语义模型", cases, "项相等；不是原生测试")
    transform(raw.decode())
    generated = transform(DIAG.read_text()).encode()
    OUT.write_bytes(generated)
    print("候选覆盖层SHA256", hashlib.sha256(generated).hexdigest())

if __name__ == "__main__":
    main()
