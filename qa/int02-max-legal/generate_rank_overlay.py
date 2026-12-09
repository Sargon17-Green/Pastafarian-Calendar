#!/usr/bin/env python3
"""从已经验收的隔离排名源生成仅含收据的覆盖层；不修改原源。"""
import hashlib
from pathlib import Path
src = Path("qa/int02-cache-snapshot/calendar_weaving_rank.cob")
data = src.read_bytes()
assert hashlib.sha256(data).hexdigest() == "c025ba02910143a6186ace6c914bb7e226e91303030301de2007638a739212bf"
s = data.decode("utf-8")
def replace(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)
replace("    move 1 to cache-ready(k).\n", """    move 1 to cache-ready(k)
    display "QA_ROW " k " " cache-row-size(k)
        " " cache-cells-used " " cache-used.
""")
replace("    perform rebuild-cache\n    if lk-status not = 0 exit paragraph end-if\n", """    perform rebuild-cache
    if lk-status not = 0 exit paragraph end-if
    perform qa-build-receipt
    if lk-status not = 0 exit paragraph end-if
""")
replace("try-first-word.\n    *> The least legal word", """qa-build-receipt.
    move "HEAP-PEAK" to svc-op
    perform qa-heap-query
    if lk-status not = 0 exit paragraph end-if
    display "QA_BUILD_PEAK " svc-len
    if svc-len > 2000000 move 49 to lk-status exit paragraph end-if
    move "HEAP-LIVE" to svc-op
    perform qa-heap-query
    if lk-status not = 0 exit paragraph end-if
    display "QA_BUILD_LIVE " svc-len
    move "HEAP-PEAK-RESET" to svc-op
    perform qa-heap-query
    if lk-status not = 0 exit paragraph end-if
    display "QA_TRAVERSE_BASE " svc-len
    display "QA_BUILD_COMPLETE " cache-cells-used " " cache-used.
qa-heap-query.
    set address of qa-arg-a to address of h(6)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0 move svc-status to lk-status end-if.
try-first-word.
    *> The least legal word""")
out = Path("build/max-legal-rank.cob")
out.parent.mkdir(exist_ok=True)
out.write_text(s, encoding="utf-8")
print("覆盖层 SHA256:", hashlib.sha256(out.read_bytes()).hexdigest())
