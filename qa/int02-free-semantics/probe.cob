>>source format free
identification division.
program-id. INT02-FREE-SEMANTICS.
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
01 handle-size binary-long unsigned.
01 saved-first pic x(26).
01 saved-last pic x(26).
01 saved-target pic x(26).
01 arena-mode binary-long unsigned.
01 sample-id binary-long unsigned.
01 extra-count binary-long unsigned.
01 sample-count pic 9(18) comp-5.
01 sample-sign pic s9(4) comp-5.
01 pos-idx binary-long unsigned.
01 seen-cases binary-long unsigned value 0.
01 observed-status pic 9(4) comp-5.
01 obs-live pic 9(18) comp-5.
01 obs-arena pic 9(18) comp-5.
01 obs-chunks pic 9(18) comp-5.
01 obs-peak pic 9(18) comp-5.
01 obs-hits pic 9(18) comp-5.
01 obs-scans pic 9(18) comp-5.
01 mem-vsize pic 9(18) comp-5.
01 mem-rss pic 9(18) comp-5.
01 mem-vpeak pic 9(18) comp-5.
01 mem-hwm pic 9(18) comp-5.
01 mem-rc pic s9(9) comp-5.
procedure division.
main.
    compute handle-size = function length(svc-a)
    if handle-size not = 26 perform reject-case end-if
    perform read-memory
    perform varying arena-mode from 0 by 1 until arena-mode > 5
        perform varying sample-id from 0 by 1 until sample-id > 7
            move 0 to extra-count
            perform exercise
            if sample-id > 0
                move 1 to extra-count
                perform exercise
            end-if
        end-perform
    end-perform
    perform read-memory
    display "DONE " seen-cases
    move 0 to return-code
    goback.
exercise.
    initialize svc-a svc-b svc-out svc-rem
    set a-head a-tail b-head b-tail out-head out-tail rem-head rem-tail to null
    move "HEAP-PEAK-RESET" to svc-op
    perform checked-call
    if svc-len not = 0 perform reject-case end-if
    *> 模式3先建立未登记目标，模式5先登记目标，使其位于登记链尾。
    if arena-mode = 3 perform make-target end-if
    if arena-mode = 2
        move "SCOPE-BEGIN" to svc-op perform checked-call
    else
        if arena-mode not = 0
            move "ARENA-BEGIN" to svc-op perform checked-call
        end-if
    end-if
    if arena-mode = 5 perform make-target end-if
    move "1000000000" to svc-text
    move 10 to svc-len
    move "INIT-TEXT" to svc-op perform checked-call
    move svc-out to saved-first
    initialize svc-out
    if arena-mode = 2
        move "SCOPE-BEGIN" to svc-op perform checked-call
    end-if
    if arena-mode < 3 perform make-target end-if
    move "-7000000009" to svc-text
    move 11 to svc-len
    move "INIT-TEXT" to svc-op perform checked-call
    move svc-out to saved-last
    initialize svc-out
    if arena-mode = 4 perform make-target end-if
    perform check-first
    perform check-last
    perform read-counters
    display "BEFORE " arena-mode " " sample-id " " extra-count
        " " sample-sign " " sample-count " " obs-live " " obs-arena
        " " obs-chunks " " obs-peak " " obs-hits " " obs-scans
    move saved-target to svc-a
    move saved-first to svc-b
    move saved-last to svc-out
    *> 仅增加声明块数。实际链仍以空指针终止，不构造悬空指针。
    add extra-count to a-count
    if arena-mode = 4 set a-tail to null end-if
    move "FREE-A" to svc-op
    perform raw-call
    move svc-status to observed-status
    if (extra-count = 0 and observed-status not = 0)
       or (extra-count = 1 and observed-status not = 49)
       or a-sign not = 0 or a-count not = 0
       or a-head not = null or a-tail not = null
       or svc-b not = saved-first or svc-out not = saved-last
       or rem-sign not = 0 or rem-count not = 0
       or rem-head not = null or rem-tail not = null
        perform reject-case
    end-if
    initialize svc-b svc-out
    move low-values to saved-target
    perform read-counters
    display "AFTER " observed-status " " obs-live " " obs-arena
        " " obs-chunks " " obs-peak " " obs-hits " " obs-scans
    perform check-first
    perform check-last
    evaluate arena-mode
        when 0
            move saved-last to svc-a
            move "FREE-A" to svc-op perform checked-call
            perform check-first
            move saved-first to svc-a
            move "FREE-A" to svc-op perform checked-call
        when 2
            move "SCOPE-END" to svc-op perform checked-call
            perform read-counters
            display "OUTER " obs-live " " obs-arena " " obs-chunks
            perform check-first
            move "SCOPE-END" to svc-op perform checked-call
        when other
            move "ARENA-END" to svc-op perform checked-call
    end-evaluate
    perform read-counters
    if obs-live not = 0 or obs-arena not = 0 or obs-chunks not = 0
        perform reject-case
    end-if
    display "CLEAN " obs-live " " obs-arena " " obs-chunks " " obs-peak
    add 1 to seen-cases.
make-target.
    initialize svc-a svc-out
    set out-head out-tail to null
    move 1 to sample-sign
    evaluate sample-id
        when 0 move 0 to sample-count sample-sign
        when 1 move 1 to sample-count
        when 2 move 2 to sample-count
        when 3 move 13 to sample-count
        when 4 move 1024 to sample-count
        when 5 move 1074 to sample-count
        when 6 move 1 to sample-count move -1 to sample-sign
        when 7 move 2 to sample-count move -1 to sample-sign
    end-evaluate
    evaluate sample-sign
        when 1
            perform varying pos-idx from 1 by 1 until pos-idx > sample-count
                compute svc-digit(pos-idx) = 999999999 - pos-idx
            end-perform
            move sample-count to svc-len
            move "IMPORT-CHUNKS" to svc-op perform checked-call
        when -1
            if sample-id = 6
                move "-9" to svc-text move 2 to svc-len
            else
                move "-1000000001" to svc-text move 11 to svc-len
            end-if
            move "INIT-TEXT" to svc-op perform checked-call
    end-evaluate
    if out-count not = sample-count or out-sign not = sample-sign
        perform reject-case
    end-if
    if sample-count > 0 and (out-head = null or out-tail = null)
        perform reject-case
    end-if
    if sample-count = 0 and (out-head not = null or out-tail not = null)
        perform reject-case
    end-if
    move svc-out to saved-target svc-a
    initialize svc-out
    if sample-sign = 1
        move low-values to svc-text
        move "EXPORT-CHUNKS" to svc-op perform checked-call
        if svc-len not = sample-count or svc-cmp not = 1
            perform reject-case
        end-if
        perform varying pos-idx from 1 by 1 until pos-idx > sample-count
            if svc-digit(pos-idx) not = 999999999 - pos-idx
                perform reject-case
            end-if
        end-perform
    else
        move "TO-TEXT" to svc-op perform checked-call
        if (sample-id = 0 and svc-text not = "0")
           or (sample-id = 6 and svc-text not = "-9")
           or (sample-id = 7 and svc-text not = "-1000000001")
            perform reject-case
        end-if
    end-if
    if svc-a not = saved-target perform reject-case end-if
    initialize svc-a.
check-first.
    move saved-first to svc-a
    move "TO-TEXT" to svc-op perform checked-call
    if svc-a not = saved-first or a-count not = 2 or a-sign not = 1
       or svc-text not = "1000000000" or svc-len not = 10
        perform reject-case
    end-if
    initialize svc-a.
check-last.
    move saved-last to svc-a
    move "TO-TEXT" to svc-op perform checked-call
    if svc-a not = saved-last or a-count not = 2 or a-sign not = -1
       or svc-text not = "-7000000009" or svc-len not = 11
        perform reject-case
    end-if
    initialize svc-a.
read-counters.
    move "HEAP-LIVE" to svc-op perform checked-call
    move svc-len to obs-live
    move "HEAP-ARENA-LIVE" to svc-op perform checked-call
    move svc-len to obs-arena
    move "HEAP-CHUNK-LIVE" to svc-op perform checked-call
    move svc-len to obs-chunks
    move "HEAP-PEAK" to svc-op perform checked-call
    move svc-len to obs-peak
    if obs-peak > 2000000 perform reject-case end-if
    move "ARENA-O1-HITS" to svc-op perform checked-call
    move svc-len to obs-hits
    move "ARENA-SCAN-STEPS" to svc-op perform checked-call
    move svc-len to obs-scans.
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
    display "FAIL " arena-mode " " sample-id " " extra-count
        " " svc-op " " svc-status
    move 1 to return-code
    stop run.
