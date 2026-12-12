>>source format free
identification division.
program-id. INT02-FREE-ORDER.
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
01 test-kind binary-long unsigned.
01 size-level binary-long unsigned.
01 batch-size binary-long unsigned.
01 turn-id binary-long unsigned.
01 qa-reverse-order binary-long unsigned.
01 item-idx binary-long unsigned.
01 slot-idx binary-long unsigned.
01 owned-items.
   05 item-value pic x(26) occurs 8192 times.
01 raw-items.
   05 raw-addr usage pointer occurs 8192 times.
01 raw-cell based.
   05 raw-payload pic x(28).
01 raw-current usage pointer.
01 raw-live binary-long unsigned.
01 time-ns pic 9(18) comp-5.
01 start-ns pic 9(18) comp-5.
01 elapsed-ns pic 9(18) comp-5.
01 mem-vsize pic 9(18) comp-5.
01 mem-rss pic 9(18) comp-5.
01 mem-vpeak pic 9(18) comp-5.
01 mem-hwm pic 9(18) comp-5.
01 mem-rc pic s9(9) comp-5.
procedure division.
main.
    initialize svc-a svc-b svc-out svc-rem
    perform read-memory
    perform varying test-kind from 0 by 1 until test-kind > 2
        perform varying size-level from 1 by 1 until size-level > 4
            evaluate size-level
                when 1 move 256 to batch-size
                when 2 move 1024 to batch-size
                when 3 move 4096 to batch-size
                when 4 move 8192 to batch-size
            end-evaluate
            perform varying turn-id from 0 by 1 until turn-id > 1
                compute qa-reverse-order = function mod(size-level + turn-id, 2)
                if test-kind = 0
                    perform raw-test
                else
                    perform service-test
                end-if
                display "TIME " test-kind " " batch-size " " qa-reverse-order
                    " " elapsed-ns
            end-perform
        end-perform
    end-perform
    perform read-memory
    display "DONE"
    move 0 to return-code
    goback.
select-slot.
    if qa-reverse-order = 1
        compute slot-idx = batch-size + 1 - item-idx
    else
        move item-idx to slot-idx
    end-if.
raw-test.
    *> 只调用运行时的分配和释放，不创建服务句柄或登记节点。
    move 0 to raw-live
    perform varying item-idx from 1 by 1 until item-idx > batch-size
        allocate raw-cell initialized
        set raw-addr(item-idx) to address of raw-cell
        if raw-addr(item-idx) = null perform reject-case end-if
        add 1 to raw-live
    end-perform
    display "RAW " raw-live
    perform read-timer
    move time-ns to start-ns
    perform varying item-idx from 1 by 1 until item-idx > batch-size
        perform select-slot
        set raw-current to raw-addr(slot-idx)
        if raw-current = null perform reject-case end-if
        free raw-current
        set raw-addr(slot-idx) to null
        subtract 1 from raw-live
    end-perform
    perform finish-timer
    display "RAW " raw-live.
service-test.
    move "HEAP-PEAK-RESET" to svc-op perform checked-call
    if svc-len not = 0 perform reject-case end-if
    if test-kind = 2
        move "ARENA-BEGIN" to svc-op perform checked-call
    end-if
    perform varying item-idx from 1 by 1 until item-idx > batch-size
        initialize svc-out
        set out-head out-tail to null
        move item-idx to svc-digit(1)
        move 1 to svc-len
        move "IMPORT-CHUNKS" to svc-op perform checked-call
        if out-sign not = 1 or out-count not = 1 or out-head = null
           or out-head not = out-tail perform reject-case end-if
        move svc-out to item-value(item-idx) svc-a
        initialize svc-out
        move 0 to svc-digit(1)
        move "EXPORT-CHUNKS" to svc-op perform checked-call
        if svc-len not = 1 or svc-cmp not = 1 or svc-digit(1) not = item-idx
           or svc-a not = item-value(item-idx) perform reject-case end-if
        initialize svc-a
    end-perform
    perform read-qa-counts
    move "FREE-A" to svc-op
    perform read-timer
    move time-ns to start-ns
    perform varying item-idx from 1 by 1 until item-idx > batch-size
        perform select-slot
        move item-value(slot-idx) to svc-a
        perform checked-call
        if a-sign not = 0 or a-count not = 0 or a-head not = null
           or a-tail not = null perform reject-case end-if
        move svc-a to item-value(slot-idx)
    end-perform
    perform finish-timer
    perform read-qa-counts
    if test-kind = 2
        move "ARENA-END" to svc-op perform checked-call
    end-if.
read-qa-counts.
    move "HEAP-LIVE" to svc-op perform checked-call
    display "LIVE " svc-len
    move "HEAP-ARENA-LIVE" to svc-op perform checked-call
    display "ARENA " svc-len
    move "HEAP-PEAK" to svc-op perform checked-call
    if svc-len > 2000000 perform reject-case end-if
    display "PEAK " svc-len
    move "ARENA-O1-HITS" to svc-op perform checked-call
    display "HITS " svc-len
    move "ARENA-SCAN-STEPS" to svc-op perform checked-call
    display "SCANS " svc-len.
read-timer.
    call static "qa_read_cpu" using by reference time-ns returning mem-rc
    if mem-rc not = 0 perform reject-case end-if.
finish-timer.
    perform read-timer
    if time-ns <= start-ns perform reject-case end-if
    compute elapsed-ns = time-ns - start-ns.
read-memory.
    call static "qa_proc_memory" using by reference mem-vsize
        by reference mem-rss by reference mem-vpeak by reference mem-hwm
        returning mem-rc
    if mem-rc not = 0 perform reject-case end-if
    display "MEM " mem-vsize " " mem-rss " " mem-vpeak " " mem-hwm.
checked-call.
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        svc-a svc-b svc-out svc-rem svc-cmp svc-status
    if svc-status not = 0 perform reject-case end-if.
reject-case.
    display "FAIL " test-kind " " batch-size " " qa-reverse-order
        " " svc-op " " svc-status
    move 1 to return-code
    stop run.
