>>SOURCE FORMAT FREE
identification division.
program-id. INT02-MAX-LEGAL-PROBE.
data division.
working-storage section.
01 svc-op pic x(16) value spaces.
01 svc-text pic x(8192) value spaces.
01 svc-chunk-buffer redefines svc-text.
   02 svc-chunk occurs 2048 times pic 9(9) comp-5.
01 svc-len pic 9(18) comp-5 value 0.
01 svc-a.
   05 svc-a-sign pic s9(4) comp-5.
   05 svc-a-chunks pic 9(18) comp-5.
   05 svc-a-head usage pointer.
   05 svc-a-tail usage pointer.
01 svc-b.
   05 svc-b-sign pic s9(4) comp-5.
   05 svc-b-chunks pic 9(18) comp-5.
   05 svc-b-head usage pointer.
   05 svc-b-tail usage pointer.
01 svc-out.
   05 svc-out-sign pic s9(4) comp-5.
   05 svc-out-chunks pic 9(18) comp-5.
   05 svc-out-head usage pointer.
   05 svc-out-tail usage pointer.
01 svc-rem.
   05 svc-rem-sign pic s9(4) comp-5.
   05 svc-rem-chunks pic 9(18) comp-5.
   05 svc-rem-head usage pointer.
   05 svc-rem-tail usage pointer.
01 svc-cmp pic s9(4) comp-5 value 0.
01 svc-status pic 9(4) comp-5 value 0.

01 rank-op pic x value space.
01 rank-month-count binary-short unsigned value 0.
01 rank-lengths.
   05 rank-length occurs 47 times binary-short unsigned.
01 rank-in.
   05 rank-in-sign pic s9(4) comp-5.
   05 rank-in-chunks pic 9(18) comp-5.
   05 rank-in-head usage pointer.
   05 rank-in-tail usage pointer.
01 rank-word-in.
   05 rank-in-symbol occurs 5778 times binary-short unsigned.
01 rank-result.
   05 rank-result-sign pic s9(4) comp-5.
   05 rank-result-chunks pic 9(18) comp-5.
   05 rank-result-head usage pointer.
   05 rank-result-tail usage pointer.
01 rank-word-out.
   05 rank-out-symbol occurs 5778 times binary-short unsigned.
01 rank-status binary-short unsigned value 0.

01 idx binary-long unsigned.
01 peak-nodes pic 9(18) comp-5.
01 mem-vsize pic 9(18) comp-5.
01 mem-rss pic 9(18) comp-5.
01 mem-vpeak pic 9(18) comp-5.
01 mem-hwm pic 9(18) comp-5.
01 mem-rc pic s9(9) comp-5.
01 saved-head usage pointer.
01 saved-tail usage pointer.
01 phase-name pic x(16).
procedure division.
main.
    initialize svc-a svc-b svc-out svc-rem rank-in rank-result
        rank-word-in rank-word-out rank-lengths
    move "BASE" to phase-name
    perform memory-receipt
    move "HEAP-LIVE" to svc-op
    perform service-call
    if svc-len not = 0 perform fail-probe end-if
    move "INIT-TEXT" to svc-op
    move "2" to svc-text
    move 1 to svc-len
    perform service-call
    if svc-out-sign not = 1 or svc-out-chunks not = 1
        perform fail-probe
    end-if
    move svc-out to rank-in
    set saved-head to rank-in-head
    set saved-tail to rank-in-tail
    move "HEAP-PEAK-RESET" to svc-op
    perform service-call
    if svc-len not = 1 perform fail-probe end-if
    display "QA_BASE " svc-len
    move "U" to rank-op
    move 47 to rank-month-count
    perform varying idx from 1 by 1 until idx > 46
        move 123 to rank-length(idx)
    end-perform
    move 120 to rank-length(47)
    display "QA_BEGIN 47 5778 2"
    call "CALENDAR-WEAVING-RANK" using rank-op rank-month-count
        rank-lengths rank-in rank-word-in rank-result rank-word-out rank-status
    display "QA_STATUS " rank-status
    move "RETURN" to phase-name
    perform memory-receipt
    move "HEAP-PEAK" to svc-op
    perform service-call
    move svc-len to peak-nodes
    display "QA_TRAVERSE_PEAK " peak-nodes
    move "HEAP-LIVE" to svc-op
    perform service-call
    display "QA_RETURN_LIVE " svc-len
    if rank-status not = 0 or svc-len not = 1
        or peak-nodes > 2000000
        or rank-in-sign not = 1 or rank-in-chunks not = 1
        or rank-in-head not = saved-head or rank-in-tail not = saved-tail
        or rank-result-sign not = 0 or rank-result-chunks not = 0
        or rank-result-head not = null or rank-result-tail not = null
        perform fail-probe
    end-if
    move rank-in to svc-a
    move "EXPORT-CHUNKS" to svc-op
    perform service-call
    if svc-len not = 1 or svc-cmp not = 1 or svc-chunk(1) not = 2
        perform fail-probe
    end-if
    display "QA_INPUT_PRESERVED"
    perform varying idx from 1 by 1 until idx > 5778
        display "QA_WORD " idx " " rank-out-symbol(idx)
    end-perform
    move rank-in to svc-a
    move "FREE-A" to svc-op
    perform service-call
    initialize svc-out rank-in
    move "HEAP-LIVE" to svc-op
    perform service-call
    display "QA_FINAL_LIVE " svc-len
    if svc-len not = 0 perform fail-probe end-if
    move "HEAP-ARENA-LIVE" to svc-op
    perform service-call
    if svc-len not = 0 perform fail-probe end-if
    display "QA_FINAL_ARENA " svc-len
    move "FINAL" to phase-name
    perform memory-receipt
    display "QA_COMPLETE"
    move 0 to return-code
    goback.
service-call.
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        svc-a svc-b svc-out svc-rem svc-cmp svc-status
    if svc-status not = 0
        display "QA_SERVICE_ERROR " svc-op " " svc-status
        perform fail-probe
    end-if.
memory-receipt.
    call static "qa_proc_memory" using by reference mem-vsize
        by reference mem-rss by reference mem-vpeak by reference mem-hwm
        returning mem-rc
    if mem-rc not = 0 perform fail-probe end-if
    display "QA_MEMORY " function trim(phase-name) " " mem-vsize
        " " mem-rss " " mem-vpeak " " mem-hwm.
fail-probe.
    display "QA_FAIL"
    move 1 to return-code
    stop run.
