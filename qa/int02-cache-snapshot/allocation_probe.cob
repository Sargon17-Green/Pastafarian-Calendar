>>SOURCE FORMAT FREE
identification division.
program-id. INT02-ALLOCATION-PROBE.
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

01 probe-count pic 9(4) comp-5 value 0.
01 probe-index pic 9(4) comp-5 value 0.
01 probe-expected pic 9(9) comp-5 value 0.
01 probe-live pic 9(18) comp-5 value 0.
01 probe-peak pic 9(18) comp-5 value 0.
01 probe-chunk-live pic 9(18) comp-5 value 0.
01 probe-arena-live pic 9(18) comp-5 value 0.
01 probe-vsize pic 9(18) comp-5 value 0.
01 probe-rss pic 9(18) comp-5 value 0.
01 probe-vmpeak pic 9(18) comp-5 value 0.
01 probe-vmhwm pic 9(18) comp-5 value 0.
01 probe-usable pic 9(18) comp-5 value 0.
01 probe-pointer usage pointer.
01 probe-saved-head usage pointer.
01 probe-saved-tail usage pointer.
01 probe-saved-sign pic s9(4) comp-5 value 0.
01 probe-saved-chunks pic 9(18) comp-5 value 0.
01 probe-rc pic s9(9) comp-5 value 0.
01 probe-failed pic 9 value 0.
01 probe-message pic x(100) value spaces.

procedure division.
main.
    perform capture-process-memory
    if probe-failed = 1 goback end-if
    display "进程基线：虚拟字节=" probe-vsize
        "，驻留字节=" probe-rss
        "，虚拟峰值字节=" probe-vmpeak
        "，驻留峰值字节=" probe-vmhwm

    move 1 to probe-count
    perform run-boundary-case
    if probe-failed = 1 goback end-if
    move 13 to probe-count
    perform run-boundary-case
    if probe-failed = 1 goback end-if
    move 1074 to probe-count
    perform run-boundary-case
    if probe-failed = 1 goback end-if
    perform run-rejection-case
    if probe-failed = 1 goback end-if

    perform capture-process-memory
    if probe-failed = 0
        display "进程最终：虚拟字节=" probe-vsize
            "，驻留字节=" probe-rss
            "，虚拟峰值字节=" probe-vmpeak
            "，驻留峰值字节=" probe-vmhwm
    end-if
    if probe-failed = 1
        move 1 to return-code
    else
        move 0 to return-code
    end-if
    goback.

run-boundary-case.
    initialize svc-a svc-b svc-out svc-rem
    move spaces to svc-text
    perform varying probe-index from 1 by 1 until probe-index > probe-count
        if probe-index = 1
            move 1 to svc-chunk(probe-index)
        else
            move 999999999 to svc-chunk(probe-index)
        end-if
    end-perform

    move "HEAP-PEAK-RESET" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 0
        move "边界测试开始前服务堆不为空" to probe-message
        perform mark-failure
        exit paragraph
    end-if

    move "SCOPE-BEGIN" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    move "IMPORT-CHUNKS" to svc-op
    move probe-count to svc-len
    perform call-service
    if probe-failed = 1 exit paragraph end-if

    move "HEAP-LIVE" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    compute probe-expected = probe-count + 1
    if svc-len not = probe-expected
        move "导入后的总节点数不等于数块数加登记节点" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    move svc-len to probe-live

    move "HEAP-CHUNK-LIVE" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = probe-count
        move "导入后的数值节点计数错误" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    move svc-len to probe-chunk-live

    move "HEAP-ARENA-LIVE" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 1
        move "导入后应恰有一个登记节点" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    move svc-len to probe-arena-live

    move "HEAP-PEAK" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = probe-live
        move "导入峰值与当前节点数不一致" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    move svc-len to probe-peak
    display "边界分配：数块=" probe-count
        "，数值节点=" probe-chunk-live
        "，登记节点=" probe-arena-live
        "，总节点=" probe-live
        "，峰值=" probe-peak

    if probe-count = 1074
        set probe-pointer to svc-out-head
        call static "qa_malloc_usable_size"
            using by value probe-pointer returning probe-usable
        if probe-usable = 0
            move "无法测量实际数值节点分配大小" to probe-message
            perform mark-failure
            exit paragraph
        end-if
        display "数值节点实际可用字节数=" probe-usable

        move "HEAP-ARENA-HEAD" to svc-op
        perform call-service
        if probe-failed = 1 exit paragraph end-if
        if svc-rem-head = null
            move "登记节点地址为空" to probe-message
            perform mark-failure
            exit paragraph
        end-if
        set probe-pointer to svc-rem-head
        call static "qa_malloc_usable_size"
            using by value probe-pointer returning probe-usable
        if probe-usable = 0
            move "无法测量实际登记节点分配大小" to probe-message
            perform mark-failure
            exit paragraph
        end-if
        display "登记节点实际可用字节数=" probe-usable
        initialize svc-rem
        perform capture-process-memory
        if probe-failed = 1 exit paragraph end-if
        display "1074 块分配后：虚拟字节=" probe-vsize
            "，驻留字节=" probe-rss
            "，虚拟峰值字节=" probe-vmpeak
            "，驻留峰值字节=" probe-vmhwm
    end-if

    move svc-out to svc-a
    move "EXPORT-CHUNKS" to svc-op
    move 0 to svc-len
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = probe-count or svc-cmp not = 1
        move "数块导出长度或符号不匹配" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    perform varying probe-index from 1 by 1 until probe-index > probe-count
        if probe-index = 1
            move 1 to probe-expected
        else
            move 999999999 to probe-expected
        end-if
        if svc-chunk(probe-index) not = probe-expected
            move "数块往返内容不一致" to probe-message
            perform mark-failure
            exit paragraph
        end-if
    end-perform

    move svc-out to svc-a
    move "FREE-A" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    initialize svc-out svc-a svc-rem

    move "HEAP-LIVE" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 0
        move "释放后仍有动态节点存活" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    move "HEAP-CHUNK-LIVE" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 0
        move "释放后仍有数值节点存活" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    move "HEAP-ARENA-LIVE" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 0
        move "释放后仍有登记节点存活" to probe-message
        perform mark-failure
        exit paragraph
    end-if

    move "SCOPE-END" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    move "HEAP-LIVE" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 0
        move "作用域结束后服务堆不为空" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    if probe-count = 1074
        perform capture-process-memory
        if probe-failed = 1 exit paragraph end-if
        display "1074 块释放后：虚拟字节=" probe-vsize
            "，驻留字节=" probe-rss
            "，虚拟峰值字节=" probe-vmpeak
            "，驻留峰值字节=" probe-vmhwm
    end-if
    display "边界往返通过：" probe-count " 块。".

run-rejection-case.
    initialize svc-a svc-b svc-out svc-rem rank-in rank-result
        rank-word-in rank-word-out rank-lengths
    move spaces to svc-text
    move 1075 to probe-count
    perform varying probe-index from 1 by 1 until probe-index > probe-count
        if probe-index = 1
            move 1 to svc-chunk(probe-index)
        else
            move 999999999 to svc-chunk(probe-index)
        end-if
    end-perform
    move "IMPORT-CHUNKS" to svc-op
    move probe-count to svc-len
    perform call-service
    if probe-failed = 1 exit paragraph end-if

    move svc-out to svc-a
    move "EXPORT-CHUNKS" to svc-op
    move 0 to svc-len
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 1075 or svc-cmp not = 1
        move "1075 块拒绝用例不是有效的正整数链" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    perform varying probe-index from 1 by 1 until probe-index > 1075
        if probe-index = 1
            move 1 to probe-expected
        else
            move 999999999 to probe-expected
        end-if
        if svc-chunk(probe-index) not = probe-expected
            move "1075 块输入链往返校验失败" to probe-message
            perform mark-failure
            exit paragraph
        end-if
    end-perform

    move "HEAP-PEAK-RESET" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 1075
        move "拒绝测试基线节点数不等于1075" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    move 1 to rank-in-sign
    move 1075 to rank-in-chunks
    set rank-in-head to svc-out-head
    set rank-in-tail to svc-out-tail
    set probe-saved-head to rank-in-head
    set probe-saved-tail to rank-in-tail
    move rank-in-sign to probe-saved-sign
    move rank-in-chunks to probe-saved-chunks
    move "U" to rank-op
    move 3 to rank-month-count
    move 84 to rank-length(1) rank-length(2) rank-length(3)
    move 0 to rank-status

    call "CALENDAR-WEAVING-RANK" using rank-op rank-month-count
        rank-lengths rank-in rank-word-in rank-result rank-word-out rank-status
    if rank-status not = 22
        move "1075 块排名未在复制前返回状态22" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    if rank-in-sign not = probe-saved-sign
        or rank-in-chunks not = probe-saved-chunks
        or rank-in-head not = probe-saved-head
        or rank-in-tail not = probe-saved-tail
        move "拒绝路径改变了调用者输入所有权" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    if rank-result-sign not = 0 or rank-result-chunks not = 0
        or rank-result-head not = null or rank-result-tail not = null
        move "拒绝路径输出句柄未保持为空" to probe-message
        perform mark-failure
        exit paragraph
    end-if

    perform capture-process-memory
    if probe-failed = 1 exit paragraph end-if
    display "1075 块拒绝后：状态=22，虚拟字节=" probe-vsize
        "，驻留字节=" probe-rss
        "，虚拟峰值字节=" probe-vmpeak
        "，驻留峰值字节=" probe-vmhwm

    move "HEAP-LIVE" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 1075
        move "拒绝路径产生了额外服务节点" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    move "HEAP-PEAK" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 1075
        move "拒绝路径改变了服务堆峰值" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    move "HEAP-CHUNK-LIVE" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 1075
        move "拒绝路径改变了调用者数值节点存活数" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    move "HEAP-ARENA-LIVE" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 0
        move "拒绝路径意外创建了登记节点" to probe-message
        perform mark-failure
        exit paragraph
    end-if

    move svc-out to svc-a
    move "FREE-A" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    initialize svc-out svc-a
    move "HEAP-LIVE" to svc-op
    perform call-service
    if probe-failed = 1 exit paragraph end-if
    if svc-len not = 0
        move "1075 块调用者输入释放后仍有节点存活" to probe-message
        perform mark-failure
        exit paragraph
    end-if
    display "1075 块复制前拒绝通过：输入未变、输出为空、服务节点增量为零。".

capture-process-memory.
    move 0 to probe-vsize probe-rss probe-vmpeak probe-vmhwm probe-rc
    call static "qa_proc_memory" using by reference probe-vsize
        by reference probe-rss by reference probe-vmpeak
        by reference probe-vmhwm returning probe-rc
    if probe-rc not = 0
        move "读取进程内存数据失败" to probe-message
        perform mark-failure
    end-if.

call-service.
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        svc-a svc-b svc-out svc-rem svc-cmp svc-status
    if svc-status not = 0
        display "大整数服务调用失败：操作=" function trim(svc-op)
            "，状态=" svc-status
        move "大整数服务调用失败" to probe-message
        perform mark-failure
    end-if.

mark-failure.
    display "探针失败：" function trim(probe-message)
    move 1 to probe-failed.
