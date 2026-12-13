"""仅在隔离的普通数组乘法中，把相邻两个九位块组成一个十八位数。"""
import sys, hashlib
from pathlib import Path
from difflib import unified_diff
from random import Random

P = Path("proof")
BASE = "9bcdbff7eb0a3dcf9c15c50b388d657b88d85a202bbdf712f40b661db413ac11"
FAST = "\nMULTIPLY-H1-H2-FAST-ARRAY.\n"
FWD = "\nMULTIPLY-H1-H2-FAST-ARRAY-FORWARD.\n"
SLOW = "\nMULTIPLY-H1-H2-CURSOR.\n"
DECL = "01 WS-MUL-FAST-IDX PIC 9(18) COMP-5 VALUE 0.\n"
DATA = """*> 隔离试验。外部仍为九位块，仅本段使用双块逐行进位。
01 QA-DOUBLE-INPUTS.
   05 QA-DA OCCURS 512 TIMES PIC 9(18) COMP-5.
   05 QA-DB OCCURS 512 TIMES PIC 9(18) COMP-5.
01 QA-DOUBLE-OUTPUT.
   05 QA-DR OCCURS 1024 TIMES PIC 9(18).
01 QA-DOUBLE-VIEW REDEFINES QA-DOUBLE-OUTPUT.
   05 QA-DR-PARTS OCCURS 1024 TIMES.
      10 QA-DR-HIGH PIC 9(9).
      10 QA-DR-LOW PIC 9(9).
01 QA-DA-SIZE PIC 9(9) COMP-5.
01 QA-DB-SIZE PIC 9(9) COMP-5.
01 QA-DR-SIZE PIC 9(9) COMP-5.
01 QA-DC PIC 9(18).
01 QA-DP PIC 9(36).
01 QA-DP-VIEW REDEFINES QA-DP.
   05 QA-DP-HIGH PIC 9(18).
   05 QA-DP-LOW PIC 9(18).
"""

def pack(side,handle):
    return f"""    MOVE 0 TO QA-D{side}-SIZE
    MOVE 1 TO WS-I
    PERFORM UNTIL WS-I > WS-H{handle}-CHUNKS
        ADD 1 TO QA-D{side}-SIZE
        MOVE WS-MUL-FAST-{side}-DIGIT(WS-I) TO QA-D{side}(QA-D{side}-SIZE)
        ADD 1 TO WS-I
        IF WS-I <= WS-H{handle}-CHUNKS
            COMPUTE QA-D{side}(QA-D{side}-SIZE) =
                WS-MUL-FAST-{side}-DIGIT(WS-I) * BI-BASE + QA-D{side}(QA-D{side}-SIZE)
            ADD 1 TO WS-I
        END-IF
    END-PERFORM
"""

BODY = pack("A",1)+pack("B",2)+"""    COMPUTE QA-DR-SIZE = QA-DA-SIZE + QA-DB-SIZE
    MOVE 1 TO WS-I
    PERFORM UNTIL WS-I > QA-DR-SIZE
        MOVE 0 TO QA-DR(WS-I)
        ADD 1 TO WS-I
    END-PERFORM
    MOVE 1 TO WS-I
    PERFORM UNTIL WS-I > QA-DA-SIZE OR LK-STATUS NOT = 0
        MOVE 0 TO QA-DC
        MOVE WS-I TO WS-MUL-FAST-IDX
        MOVE 1 TO WS-J
        PERFORM UNTIL WS-J > QA-DB-SIZE OR LK-STATUS NOT = 0
            COMPUTE QA-DP = QA-DA(WS-I) * QA-DB(WS-J)
                + QA-DR(WS-MUL-FAST-IDX) + QA-DC
                ON SIZE ERROR
                    MOVE 44 TO LK-STATUS
                    EXIT PARAGRAPH
            END-COMPUTE
            MOVE QA-DP-LOW TO QA-DR(WS-MUL-FAST-IDX)
            MOVE QA-DP-HIGH TO QA-DC
            ADD 1 TO WS-MUL-FAST-IDX
            ADD 1 TO WS-J
        END-PERFORM
        IF WS-MUL-FAST-IDX > QA-DR-SIZE
            MOVE 44 TO LK-STATUS
            EXIT PERFORM
        END-IF
        IF QA-DR(WS-MUL-FAST-IDX) NOT = 0
            MOVE 44 TO LK-STATUS
            EXIT PERFORM
        END-IF
        MOVE QA-DC TO QA-DR(WS-MUL-FAST-IDX)
        ADD 1 TO WS-I
    END-PERFORM
    IF LK-STATUS NOT = 0 EXIT PARAGRAPH END-IF
    MOVE 1 TO WS-I WS-J
    PERFORM UNTIL WS-I > QA-DR-SIZE
        IF WS-J <= WS-K
            MOVE QA-DR-LOW(WS-I) TO WS-MUL-FAST-R-DIGIT(WS-J)
        ELSE
            IF QA-DR-LOW(WS-I) NOT = 0
                MOVE 44 TO LK-STATUS
                EXIT PARAGRAPH
            END-IF
        END-IF
        ADD 1 TO WS-J
        IF WS-J <= WS-K
            MOVE QA-DR-HIGH(WS-I) TO WS-MUL-FAST-R-DIGIT(WS-J)
        ELSE
            IF QA-DR-HIGH(WS-I) NOT = 0
                MOVE 44 TO LK-STATUS
                EXIT PARAGRAPH
            END-IF
        END-IF
        ADD 1 TO WS-J WS-I
    END-PERFORM
"""

def change(raw):
    assert hashlib.sha256(raw).hexdigest()==BASE
    s=raw.decode()
    assert all(s.count(x)==1 for x in (FAST,FWD,SLOW,DECL))
    a,b=s.index(FAST),s.index(FWD)
    part=s[a:b]
    first="    MOVE 1 TO WS-I\n    PERFORM UNTIL WS-I > WS-K\n"
    last="\n    IF LK-STATUS NOT = 0 EXIT PARAGRAPH END-IF\n    MOVE WS-K TO WS-I\n"
    assert part.count(first)==part.count(last)==1
    old=part[part.index(first):part.index(last)]
    assert s.count(old)==1 and old.count("MOVE 44 TO LK-STATUS")==2
    result=s.replace(old,BODY).replace(DECL,DECL+DATA)
    assert result.count(DATA)==result.count(BODY)==1
    assert result.replace(DATA,"").replace(BODY,old).encode()==raw
    assert result[result.index(FWD):]==s[b:]
    return result

def model():
    # Python 直接整数乘积为判定值，算法模型按十进制位置分开商与余数。
    B=10**9
    D=B**2
    rng=Random(20261213)
    def fold(x,n):
        blocks=[(x//B**j)%B for j in range(n)]
        return [blocks[i]+(B*blocks[i+1] if i+1<n else 0) for i in range(0,n,2)]
    def check(a,b,m,n):
        x,y=fold(a,m),fold(b,n)
        r=[0]*(len(x)+len(y))
        for i,u in enumerate(x):
            c=0
            for j,v in enumerate(y):
                z=u*v+r[i+j]+c
                assert 0<=z<D**2
                dec=f"{z:036d}"
                c,r[i+j]=int(dec[:18]),int(dec[18:])
            assert r[i+len(y)]==0
            r[i+len(y)]=c
        digits=[w for val in r for w in (val%B,val//B)]
        assert not any(digits[m+n:])
        out=0
        for digit in reversed(digits[:m+n]):
            out=out*B+digit
        assert out==a*b
    count=0
    for m in range(1,1025):
        for n in range(1,1025):
            p,q=(m+1)//2,(n+1)//2
            assert p<=512 and q<=512 and p+q<=1024
            assert 2*(p+q)-m-n==m%2+n%2
    for m in range(1,19):
        for n in range(1,19):
            for a in (B**m-1,B**(m-1),rng.randrange(B**(m-1),B**m)):
                for b in (B**n-1,B**(n-1),rng.randrange(B**(n-1),B**n)):
                    check(a,b,m,n)
                    count+=1
    for m in (1023,1024):
        for n in (1023,1024):
            check(B**m-1,B**n-1,m,n)
            count+=1
    print("长度组合通过",1024**2,"双块乘积逐项通过",count)

if __name__=="__main__":
    if not __debug__:
        raise SystemExit("禁止关闭断言")
    raw=(P/"step.cob").read_bytes()
    new=change(raw)
    marked=new.replace(FAST,FAST+'    DISPLAY "PATH 1"\n').replace(SLOW,SLOW+'    DISPLAY "PATH 2"\n')
    assert marked.replace('    DISPLAY "PATH 1"\n','').replace('    DISPLAY "PATH 2"\n','')==new
    diff=''.join(unified_diff(raw.decode().splitlines(True),new.splitlines(True),"step.cob","double.cob"))
    for name,data in (("double.cob",new),("double-trace.cob",marked),("double.diff",diff)):
        (P/name).write_text(data)
        print(name,hashlib.sha256(data.encode()).hexdigest())
    model()
