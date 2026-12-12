>>source format free
identification division.
program-id. INT02-ROW-CARRY.
data division.
working-storage section.
01 svc-op pic x(16).
01 svc-text pic x(8192).
01 svc-packed redefines svc-text.
   05 svc-digit pic 9(9) comp-5 occurs 2048 times.
01 svc-len pic 9(18) comp-5.
01 svc-a.
   05 a-sign pic s9(4) comp-5.
   05 a-count pic 9(18) comp-5.
   05 a-head usage pointer.
   05 a-tail usage pointer.
01 svc-b.
   05 b-sign pic s9(4) comp-5.
   05 b-count pic 9(18) comp-5.
   05 b-head usage pointer.
   05 b-tail usage pointer.
01 svc-out.
   05 out-sign pic s9(4) comp-5.
   05 out-count pic 9(18) comp-5.
   05 out-head usage pointer.
   05 out-tail usage pointer.
01 svc-rem.
   05 rem-sign pic s9(4) comp-5.
   05 rem-count pic 9(18) comp-5.
   05 rem-head usage pointer.
   05 rem-tail usage pointer.
01 svc-cmp pic s9(4) comp-5.
01 svc-status pic 9(4) comp-5.
01 saved-a pic x(26).
01 saved-b pic x(26).
01 saved-out pic x(26).
01 saved-view pic x(26).
01 input-tag pic x.
01 digit-line pic x(9).
01 index-n binary-long unsigned.
01 sample-id binary-long unsigned value 0.
01 sample-count pic 9(9) comp-5.
01 arena-mode pic x.
01 observation pic x.
01 mem-vsize pic 9(18) comp-5.
01 mem-rss pic 9(18) comp-5.
01 mem-vpeak pic 9(18) comp-5.
01 mem-hwm pic 9(18) comp-5.
01 mem-rc pic s9(9) comp-5.
procedure division.
main.
    initialize svc-a svc-b svc-out svc-rem
    perform read-memory
    accept arena-mode
    perform until arena-mode = "E"
        if arena-mode not = "0" and arena-mode not = "1"
            perform reject-case
        end-if
        add 1 to sample-id
        display "CASE " sample-id " " arena-mode
        perform exercise
        accept arena-mode
    end-perform
    perform read-memory
    display "DONE " sample-id
    move 0 to return-code
    goback.
exercise.
    initialize svc-a svc-b svc-out svc-rem
    set a-head a-tail b-head b-tail out-head out-tail rem-head rem-tail to null
    move "HEAP-PEAK-RESET" to svc-op perform checked-call
    if svc-len not = 0 perform reject-case end-if
    if arena-mode = "1"
        move "ARENA-BEGIN" to svc-op perform checked-call
    end-if
    perform make-input
    move svc-out to saved-a
    perform make-input
    move svc-out to saved-b
    initialize svc-out
    move saved-a to svc-a
    move saved-b to svc-b
    move "MUL" to svc-op perform checked-call
    if svc-a not = saved-a or svc-b not = saved-b
        or rem-sign not = 0 or rem-count not = 0
        or rem-head not = null or rem-tail not = null
        perform reject-case
    end-if
    if out-count > 0 and (out-head = a-head or out-head = b-head
        or out-tail = a-tail or out-tail = b-tail)
        perform reject-case
    end-if
    move svc-out to saved-out
    initialize svc-out svc-b
    move saved-out to svc-a
    move "R" to observation perform emit-value
    perform counters
    move saved-out to svc-a
    perform release-value
    *> 输出已释放，输入必须仍可完整读取和独立释放。
    move saved-a to svc-a
    move "A" to observation perform emit-value
    move saved-b to svc-a
    move "B" to observation perform emit-value
    perform counters
    move saved-a to svc-a perform release-value
    move saved-b to svc-a perform release-value
    perform counters
    if arena-mode = "1"
        move "ARENA-END" to svc-op perform checked-call
    end-if
    perform counters.
make-input.
    initialize svc-a svc-b svc-out
    accept input-tag
    perform read-number
    move svc-digit(1) to sample-count
    if sample-count > 1074 perform reject-case end-if
    if sample-count = 0
        if input-tag not = "0" perform reject-case end-if
        move "0" to svc-text move 1 to svc-len
        move "INIT-TEXT" to svc-op perform checked-call
    else
        if input-tag not = "+" and input-tag not = "-"
            perform reject-case
        end-if
        perform varying index-n from 1 by 1 until index-n > sample-count
            accept digit-line
            if digit-line is not numeric perform reject-case end-if
            compute svc-digit(index-n) = function numval(digit-line)
        end-perform
        move sample-count to svc-len
        move "IMPORT-CHUNKS" to svc-op perform checked-call
        if input-tag = "-"
            move svc-out to svc-b
            initialize svc-out
            move "SUB" to svc-op perform checked-call
            move svc-b to svc-a
            initialize svc-b
            perform release-value
        end-if
    end-if.
read-number.
    accept digit-line
    if digit-line is not numeric perform reject-case end-if
    compute svc-digit(1) = function numval(digit-line).
emit-value.
    display observation " " a-sign " " a-count
    if a-count = 0
        if a-sign not = 0 or a-head not = null or a-tail not = null
            perform reject-case
        end-if
    else
        if (a-sign not = 1 and a-sign not = -1) or a-count > 2048
            or a-head = null or a-tail = null
            perform reject-case
        end-if
        *> 只在本地描述符副本上取绝对值，导出接口只读正数。
        move 1 to a-sign
        move svc-a to saved-view
        move low-values to svc-text
        move "EXPORT-CHUNKS" to svc-op perform checked-call
        if svc-a not = saved-view or svc-cmp not = 1
            or svc-len not = a-count or svc-digit(1) = 0
            perform reject-case
        end-if
        perform varying index-n from 1 by 1 until index-n > svc-len
            if svc-digit(index-n) >= 1000000000 perform reject-case end-if
            display svc-digit(index-n)
        end-perform
    end-if.
release-value.
    move "FREE-A" to svc-op perform checked-call
    if a-sign not = 0 or a-count not = 0
        or a-head not = null or a-tail not = null
        perform reject-case
    end-if.
counters.
    move "HEAP-LIVE" to svc-op perform checked-call
    display "LIVE " svc-len
    move "HEAP-ARENA-LIVE" to svc-op perform checked-call
    display "ARENA " svc-len
    move "HEAP-CHUNK-LIVE" to svc-op perform checked-call
    display "CHUNKS " svc-len
    move "HEAP-PEAK" to svc-op perform checked-call
    if svc-len > 2000000 perform reject-case end-if
    display "PEAK " svc-len.
read-memory.
    call static "qa_proc_memory" using by reference mem-vsize
        by reference mem-rss by reference mem-vpeak by reference mem-hwm
        returning mem-rc
    if mem-rc not = 0 perform reject-case end-if
    display "MEM " mem-vsize " " mem-rss " " mem-vpeak " " mem-hwm.
checked-call.
    perform raw-call
    if svc-status not = 0 perform reject-case end-if.
raw-call.
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        svc-a svc-b svc-out svc-rem svc-cmp svc-status.
reject-case.
    display "FAIL " sample-id " " svc-op " " svc-status " " input-tag
    move 1 to return-code
    stop run.
