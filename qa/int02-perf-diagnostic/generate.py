#!/usr/bin/env python3
"""生成隔离诊断覆盖层；原源及完整排名工件不变。"""
import hashlib
from pathlib import Path
def load(path, digest=None):
    raw=Path(path).read_bytes()
    if digest: assert hashlib.sha256(raw).hexdigest()==digest,path
    return raw.decode()
def rep(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
def save(name,s):
    Path("build").mkdir(exist_ok=True)
    Path("build",name).write_text(s)
    print(name,hashlib.sha256(s.encode()).hexdigest())
r=load("qa/int02-cache-snapshot/calendar_weaving_rank.cob","c025ba02910143a6186ace6c914bb7e226e91303030301de2007638a739212bf")
r=rep(r,"linkage section.\n","01 diag-rc binary-long signed.\nlinkage section.\n")
r=rep(r,"count-kernel.\n    perform varying j","""count-kernel.
    call static "qa_prof_start" using by value 1 0 returning diag-rc
    perform varying j""")
r=rep(r,"    perform varying k from lk-m by -1 until k <= opened\n","""    call static "qa_prof_emit" using by value j 1 returning diag-rc
    perform varying k from lk-m by -1 until k <= opened
        call static "qa_prof_start" using by value 2 k returning diag-rc
""")
r=rep(r,"        compute new-limit = old-limit - n + 1\n","""        call static "qa_prof_emit" using by value cache-row-size(k) 1
            returning diag-rc
        display "DIAG_ROW " k " " cache-row-size(k)
            " " cache-cells-used " " cache-used
        call static "qa_prof_start" using by value 3 k returning diag-rc
        compute new-limit = old-limit - n + 1
""")
r=rep(r,"            move h(4) to v(dest-index) initialize h(4)\n","""            move h(4) to v(dest-index) initialize h(4)
            if function mod(dest-index, 128) = 0
                call static "qa_prof_emit" using by value dest-index 0
                    returning diag-rc
            end-if
            if lk-m = 47 and total-days = 5778
                and k = 46 and dest-index = 128
                call static "qa_prof_stop" returning diag-rc
                display "DIAG_PREFIX_STOP 46 128"
                move 98 to lk-status
                exit paragraph
            end-if
""")
r=rep(r,"        move new-limit to old-limit\n    end-perform.\n","""        compute dest-index = new-limit + 1
        call static "qa_prof_emit" using by value dest-index 1
            returning diag-rc
        move new-limit to old-limit
    end-perform
    call static "qa_prof_stop" returning diag-rc.
""")
save("diag-rank.cob",r)
b=load("qa/int02-cache-snapshot/big_integer.cob","4f1cfc52c7843ce66a1692820607cea0137c7cd7dd6c21674f37abdefae6d131")
b=rep(b,"LINKAGE SECTION.\n","01 DIAG-RC BINARY-LONG SIGNED.\nLINKAGE SECTION.\n")
b=rep(b,"MAIN.\n    PERFORM RESET-SCRATCH-ENTRY","""MAIN.
    CALL STATIC "qa_prof_begin" USING BY REFERENCE LK-OP
        BY VALUE LK-A-CHUNKS LK-B-CHUNKS BI-ARENA-SCAN-STEPS
        RETURNING DIAG-RC
    PERFORM RESET-SCRATCH-ENTRY""")
b=rep(b,"    GOBACK.\n\nEXPORT-CHUNKS-TO-TEXT.","""    CALL STATIC "qa_prof_end" USING BY VALUE LK-OUT-CHUNKS
        LK-STATUS BI-LIVE-ALLOCATIONS BI-PEAK-ALLOCATIONS
        BI-ARENA-SCAN-STEPS RETURNING DIAG-RC
    GOBACK.

EXPORT-CHUNKS-TO-TEXT.""")
save("diag-bigint.cob",b)
d=load("qa/int02-max-legal/max_legal_probe.cob")
d=rep(d,"program-id. INT02-MAX-LEGAL-PROBE.","program-id. INT02-PERF-DIAGNOSTIC.")
d=rep(d,"procedure division.\nmain.\n","""01 diag-mode pic x(8).
01 diag-total binary-long unsigned.
procedure division.
main.
    accept diag-mode from command-line
    if diag-mode not = "SMALL" and diag-mode not = "PREFIX"
        perform fail-probe
    end-if
""")
d=rep(d,'''    move 47 to rank-month-count
    perform varying idx from 1 by 1 until idx > 46
        move 123 to rank-length(idx)
    end-perform
    move 120 to rank-length(47)
    display "QA_BEGIN 47 5778 2"''','''    if diag-mode = "SMALL"
        move 3 to rank-month-count
        move 84 to rank-length(1) rank-length(2) rank-length(3)
        move 252 to diag-total
    else
        move 47 to rank-month-count
        perform varying idx from 1 by 1 until idx > 46
            move 123 to rank-length(idx)
        end-perform
        move 120 to rank-length(47)
        move 5778 to diag-total
    end-if
    display "DIAG_MODE " function trim(diag-mode)
    display "QA_BEGIN " rank-month-count " " diag-total " 2"''')
d=rep(d,"    if rank-status not = 0 or svc-len not = 1\n",'''    if (diag-mode = "SMALL" and rank-status not = 0)
        or (diag-mode = "PREFIX" and rank-status not = 98)
        or svc-len not = 1
''')
d=rep(d,'''    perform varying idx from 1 by 1 until idx > 5778
        display "QA_WORD " idx " " rank-out-symbol(idx)
    end-perform''','''    if diag-mode = "SMALL"
        perform varying idx from 1 by 1 until idx > diag-total
            display "QA_WORD " idx " " rank-out-symbol(idx)
        end-perform
    else
        move 0 to diag-total
    end-if
    compute idx = diag-total + 1
    perform until idx > 5778
        if rank-out-symbol(idx) not = 0 perform fail-probe end-if
        add 1 to idx
    end-perform''')
d=rep(d,'display "QA_TRAVERSE_PEAK " peak-nodes','display "DIAG_GLOBAL_PEAK " peak-nodes')
save("diag-driver.cob",d)
