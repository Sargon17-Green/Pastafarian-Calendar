"""只替换普通 MUL 快速数组段内的进位循环。路径探针只放在单独的副本中。"""
from pathlib import Path
from hashlib import sha256
from difflib import unified_diff

P = Path("proof")
POOL = "741a6e9146ea1599775ad2eb8ad83b2f025f31a04199478470955d0383a67573"
FAST = "\nMULTIPLY-H1-H2-FAST-ARRAY.\n"
FWD = "\nMULTIPLY-H1-H2-FAST-ARRAY-FORWARD.\n"
SLOW = "\nMULTIPLY-H1-H2-CURSOR.\n"
LOOP = """    MOVE 1 TO WS-I
    PERFORM UNTIL WS-I > WS-H1-CHUNKS OR LK-STATUS NOT = 0
        MOVE 0 TO WS-CARRY
        MOVE 1 TO WS-J
        PERFORM UNTIL WS-J > WS-H2-CHUNKS OR LK-STATUS NOT = 0
            COMPUTE WS-MUL-FAST-IDX = WS-I + WS-J - 1
            COMPUTE WS-PRODUCT =
                WS-MUL-FAST-A-DIGIT(WS-I) * WS-MUL-FAST-B-DIGIT(WS-J)
                + WS-MUL-FAST-R-DIGIT(WS-MUL-FAST-IDX) + WS-CARRY
            DIVIDE BI-BASE INTO WS-PRODUCT GIVING WS-CARRY REMAINDER WS-REM-CHUNK
            MOVE WS-REM-CHUNK TO WS-MUL-FAST-R-DIGIT(WS-MUL-FAST-IDX)
            ADD 1 TO WS-J
        END-PERFORM
        COMPUTE WS-MUL-FAST-IDX = WS-I + WS-H2-CHUNKS
        IF WS-MUL-FAST-IDX > WS-K
            MOVE 44 TO LK-STATUS
            EXIT PERFORM
        END-IF
        IF WS-MUL-FAST-R-DIGIT(WS-MUL-FAST-IDX) NOT = 0
            MOVE 44 TO LK-STATUS
            EXIT PERFORM
        END-IF
        MOVE WS-CARRY TO WS-MUL-FAST-R-DIGIT(WS-MUL-FAST-IDX)
        ADD 1 TO WS-I
    END-PERFORM
"""

def change(raw):
    assert sha256(raw).hexdigest() == POOL
    s = raw.decode()
    assert s.count(FAST) == s.count(FWD) == s.count(SLOW) == 1
    a, b = s.index(FAST)+len(FAST), s.index(FWD)
    section = s[a:b]
    begin = "    MOVE 1 TO WS-I\n    PERFORM UNTIL WS-I > WS-H1-CHUNKS OR LK-STATUS NOT = 0\n"
    end = "\n    IF LK-STATUS NOT = 0 EXIT PARAGRAPH END-IF\n"
    assert section.count(begin) == section.count(end) == 1
    old = section[section.index(begin):section.index(end)]
    assert old.count("DIVIDE BI-BASE") == 2 and old.count("MOVE 44 TO LK-STATUS") == 1
    old_note = section[:section.index("    MOVE 1 TO WS-I\n")]
    note = "    *> 最低有效块下标为一。逐行携带进位，行尾写入未触及的高位块。\n"
    part = section.replace(old, LOOP).replace(old_note, note)
    assert part.count(LOOP) == part.count(note) == 1
    new = s[:a]+part+s[b:]
    assert new[:a] == s[:a] and new[new.index(FWD):] == s[b:]
    restored = new.replace(LOOP, old).replace(note, old_note)
    assert restored.encode() == raw
    return new

def main():
    if not __debug__:
        raise SystemExit("禁止关闭断言")
    raw = (P/"pool.cob").read_bytes()
    new = change(raw)
    (P/"row.cob").write_text(new)
    (P/"kernel.diff").write_text("".join(unified_diff(raw.decode().splitlines(True),
        new.splitlines(True), "pool.cob", "row.cob")))
    tr = new
    for anchor, value in ((FAST,1),(SLOW,2)):
        tr = tr.replace(anchor,anchor+f'    DISPLAY "PATH {value}"\n')
    assert tr.replace('    DISPLAY "PATH 1"\n','').replace('    DISPLAY "PATH 2"\n','') == new
    (P/"trace.cob").write_text(tr)
    print("唯一段落、循环及反变换通过，正向路径和后备路径逐字节不变")
    for name in ("row.cob","kernel.diff","trace.cob"):
        print(name, sha256((P/name).read_bytes()).hexdigest())
if __name__ == "__main__":
    main()
