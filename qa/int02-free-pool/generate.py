"""仅变换已冻结的诊断大整数服务。禁止将片段写回源文件。"""
from collections import Counter
from pathlib import Path
import hashlib
import re

DATA = """*> 两类节点共享同一有界空闲链。槽内前 42 字节容纳业务字段。
01 QA-POOL-STORAGE.
    02 QA-POOL-SLOT PIC X(48) OCCURS 2000000 TIMES.
01 QA-POOL-VIEW BASED.
    02 QA-POOL-NEXT USAGE POINTER.
    02 FILLER PIC X(34).
    02 QA-POOL-TAG PIC X.
01 QA-POOL-HEAD USAGE POINTER.
01 QA-POOL-PTR USAGE POINTER.
01 QA-POOL-HIGH BINARY-LONG UNSIGNED VALUE 0.
01 QA-POOL-IDLE BINARY-LONG UNSIGNED VALUE 0.
01 QA-POOL-WALK BINARY-LONG UNSIGNED VALUE 0.
01 QA-POOL-SIZE BINARY-LONG UNSIGNED VALUE 0.
"""

CODE = """
QA-POOL-GET.
    IF QA-POOL-HIGH = 0
        COMPUTE QA-POOL-SIZE = FUNCTION LENGTH(QA-POOL-VIEW)
        IF QA-POOL-SIZE NOT = 43 PERFORM QA-POOL-FAIL END-IF
    END-IF
    IF QA-POOL-HEAD = NULL
        IF QA-POOL-HIGH >= 2000000 OR QA-POOL-IDLE NOT = 0
            PERFORM QA-POOL-FAIL
        END-IF
        ADD 1 TO QA-POOL-HIGH
        SET ADDRESS OF QA-POOL-VIEW TO ADDRESS OF QA-POOL-SLOT(QA-POOL-HIGH)
    ELSE
        SET ADDRESS OF QA-POOL-VIEW TO QA-POOL-HEAD
        IF QA-POOL-TAG NOT = "F" OR QA-POOL-IDLE = 0
            PERFORM QA-POOL-FAIL
        END-IF
        SET QA-POOL-HEAD TO QA-POOL-NEXT
        SUBTRACT 1 FROM QA-POOL-IDLE
    END-IF.
QA-POOL-PUT.
    SET QA-POOL-NEXT TO QA-POOL-HEAD
    MOVE "F" TO QA-POOL-TAG
    SET QA-POOL-HEAD TO ADDRESS OF QA-POOL-VIEW
    ADD 1 TO QA-POOL-IDLE.
QA-POOL-VERIFY.
    IF BI-LIVE-ALLOCATIONS + QA-POOL-IDLE NOT = QA-POOL-HIGH
        PERFORM QA-POOL-FAIL
    END-IF
    IF BI-LIVE-ALLOCATIONS = 0 AND LK-OP = "HEAP-LIVE"
        MOVE 0 TO QA-POOL-WALK
        SET QA-POOL-PTR TO QA-POOL-HEAD
        PERFORM UNTIL QA-POOL-PTR = NULL
            IF QA-POOL-WALK >= QA-POOL-HIGH PERFORM QA-POOL-FAIL END-IF
            SET ADDRESS OF QA-POOL-VIEW TO QA-POOL-PTR
            IF QA-POOL-TAG NOT = "F" PERFORM QA-POOL-FAIL END-IF
            SET QA-POOL-PTR TO QA-POOL-NEXT
            ADD 1 TO QA-POOL-WALK
        END-PERFORM
        IF QA-POOL-WALK NOT = QA-POOL-HIGH PERFORM QA-POOL-FAIL END-IF
    END-IF.
QA-POOL-FAIL.
    DISPLAY "QA_POOL_FAIL " QA-POOL-HIGH " " QA-POOL-IDLE " " BI-LIVE-ALLOCATIONS
    MOVE 87 TO RETURN-CODE
    STOP RUN.
"""

def generate(raw):
    assert hashlib.sha256(raw).hexdigest() == "6d57c88f135fc34025dedc8f4378e98d64701c399be22f4b966a32e3d366a4da"
    original = raw.decode()
    changes = {}
    def edit(old, new, count):
        assert original.count(old) == count, old
        changes[old] = new
    edit("01 BI-ARENA-ACTIVE PIC", DATA+"01 BI-ARENA-ACTIVE PIC", 1)
    edit('    CALL STATIC "qa_prof_end"', '    PERFORM QA-POOL-VERIFY\n    CALL STATIC "qa_prof_end"', 1)
    end = "END PROGRAM BIG-INTEGER-SERVICE."
    edit(end, CODE+end, 1)
    for node, tag, count in [("ARENA-NODE","A",1),("NODE-N","N",6)]:
        edit("    ALLOCATE "+node+" INITIALIZED",f"""    PERFORM QA-POOL-GET
    SET ADDRESS OF {node} TO ADDRESS OF QA-POOL-VIEW
    COMPUTE QA-POOL-SIZE = FUNCTION LENGTH({node})
    IF QA-POOL-SIZE > 42 PERFORM QA-POOL-FAIL END-IF
    MOVE "{tag}" TO QA-POOL-TAG
    INITIALIZE {node}""",count)
    pointers = Counter(re.findall(r"^ +FREE (WS-[A-Z-]+)$",original,re.M))
    assert pointers == {"WS-ARENA-PTR":3,"WS-PTR-R":4,"WS-PTR-U":3,
                        "WS-PTR-A":1,"WS-PTR-T":1}
    for ptr, count in pointers.items():
        tag = "A" if ptr=="WS-ARENA-PTR" else "N"
        edit("FREE "+ptr,f"""IF {ptr} = NULL PERFORM QA-POOL-FAIL END-IF
        SET ADDRESS OF QA-POOL-VIEW TO {ptr}
        IF QA-POOL-TAG NOT = "{tag}" PERFORM QA-POOL-FAIL END-IF
        PERFORM QA-POOL-PUT
        SET {ptr} TO NULL""",count)
    result = original
    for old,new in changes.items():
        result = result.replace(old,new)
    assert not re.search(r"^ +(ALLOCATE|FREE) ",result,re.M)
    restored = result
    for old,new in reversed(list(changes.items())):
        restored = restored.replace(new,old)
    assert restored.encode()==raw
    return result.encode()

if __name__=="__main__":
    if not __debug__:
        raise SystemExit("禁止关闭断言")
    b=generate(Path("build/diag-bigint.cob").read_bytes())
    Path("proof/pool.cob").write_bytes(b)
    print("七处分配、十二处释放，反变换与固定基线逐字节相同",hashlib.sha256(b).hexdigest())
