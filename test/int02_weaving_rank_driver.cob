>>SOURCE FORMAT FREE
identification division.
program-id. INT02-WEAVING-RANK-DRIVER.
data division.
working-storage section.
01 handles.
   02 h occurs 6 times.
      03 h-sign pic s9(4) comp-5.
      03 h-chunks pic 9(18) comp-5.
      03 h-head usage pointer.
      03 h-tail usage pointer.
01 qa-arg-a based.
   05 qa-a-sign pic s9(4) comp-5.
   05 qa-a-chunks pic 9(18) comp-5.
   05 qa-a-head usage pointer.
   05 qa-a-tail usage pointer.
01 qa-arg-b based.
   05 qa-b-sign pic s9(4) comp-5.
   05 qa-b-chunks pic 9(18) comp-5.
   05 qa-b-head usage pointer.
   05 qa-b-tail usage pointer.
01 qa-arg-c based.
   05 qa-c-sign pic s9(4) comp-5.
   05 qa-c-chunks pic 9(18) comp-5.
   05 qa-c-head usage pointer.
   05 qa-c-tail usage pointer.
01 qa-arg-d based.
   05 qa-d-sign pic s9(4) comp-5.
   05 qa-d-chunks pic 9(18) comp-5.
   05 qa-d-head usage pointer.
   05 qa-d-tail usage pointer.
01 svc-op pic x(16).
01 svc-text pic x(8192).
01 svc-len pic 9(18) comp-5.
01 svc-cmp pic s9(4) comp-5.
01 svc-status pic 9(4) comp-5.
01 lhs binary-long.
01 rhs binary-long.
01 dst binary-long.
01 op-code pic x.
01 saved-op pic x.
01 months binary-short unsigned.
01 saved-months binary-short unsigned.
01 lengths.
   05 len occurs 47 times binary-short unsigned.
01 saved-lengths pic x(94).
01 word-in.
   05 in-symbol occurs 5778 times binary-short unsigned.
01 saved-word pic x(11556).
01 word-out.
   05 out-symbol occurs 5778 times binary-short unsigned.
01 zero-word pic x(11556).
01 total-days binary-long.
01 i binary-long.
01 padding-symbol binary-short unsigned.
01 actual-status binary-short unsigned.
01 expected-status binary-short unsigned.
01 baseline pic 9(18) comp-5.
01 call-baseline pic 9(18) comp-5.
01 case-count binary-long.
01 checks binary-long.
01 case-label pic x(80).
procedure division.
main.
    initialize handles word-out
    move word-out to zero-word
    move 5 to lhs rhs dst
    move "HEAP-CHUNK-LIVE" to svc-op perform svc
    move svc-len to baseline
    accept case-count
    if case-count < 1 or case-count > 100 perform fail-test end-if
    perform case-count times
        perform read-case
        perform check-case
    end-perform
    display "WEAVING_RANK_NATIVE_PASS checks=" checks
    move 0 to return-code stop run.
read-case.
    initialize lengths word-in word-out
    move 0 to total-days
    accept case-label
    accept op-code
    accept months
    if months < 1 or months > 47 perform fail-test end-if
    perform varying i from 1 by 1 until i > 47
        accept len(i)
        if i <= months add len(i) to total-days end-if
    end-perform
    if total-days < 252 or total-days > 5778 perform fail-test end-if
    accept expected-status
    accept svc-text
    compute svc-len = function length(function trim(svc-text))
    move 1 to dst move 5 to lhs rhs
    move "INIT-TEXT" to svc-op perform svc
    perform varying i from 1 by 1 until i > total-days
        accept in-symbol(i)
    end-perform
    accept padding-symbol
    if total-days < 5778
        move padding-symbol to in-symbol(total-days + 1)
    else
        if padding-symbol not = 0 perform fail-test end-if
    end-if.
check-case.
    move op-code to saved-op
    move months to saved-months
    move lengths to saved-lengths
    move word-in to saved-word
    move h(1) to h(4)
    move 1 to lhs move 3 to dst move 5 to rhs
    move "COPY" to svc-op perform svc
    move 5 to lhs rhs dst
    move "HEAP-CHUNK-LIVE" to svc-op perform svc
    move svc-len to call-baseline
    move 65535 to actual-status
    set address of qa-arg-a to address of h(1)
    set address of qa-arg-b to address of h(2)
    call "CALENDAR-WEAVING-RANK" using op-code months lengths
        qa-arg-a word-in qa-arg-b word-out actual-status
    if actual-status not = expected-status or op-code not = saved-op
        or months not = saved-months or lengths not = saved-lengths
        or word-in not = saved-word or h(1) not = h(4)
        perform fail-test end-if
    move 1 to lhs move 3 to rhs move 5 to dst
    move "CMP" to svc-op perform svc
    if svc-cmp not = 0 perform fail-test end-if
    if expected-status = 0 and op-code = "R"
        if h-sign(2) not = 1 or h-head(2) = null
            or h-head(2) = h-head(1) perform fail-test end-if
        move 2 to lhs move 3 to rhs
        move "CMP" to svc-op perform svc
        if svc-cmp not = 0 perform fail-test end-if
        move 2 to lhs perform free-h
    end-if
    if h-sign(2) not = 0 or h-chunks(2) not = 0
        or h-head(2) not = null or h-tail(2) not = null
        perform fail-test end-if
    if expected-status = 0 and op-code = "U"
        if word-out not = word-in perform fail-test end-if
    else
        if word-out not = zero-word perform fail-test end-if
    end-if
    move 5 to lhs rhs dst
    move "HEAP-CHUNK-LIVE" to svc-op perform svc
    if svc-len not = call-baseline perform fail-test end-if
    initialize h(4)
    move 1 to lhs perform free-h
    move 3 to lhs perform free-h
    move 5 to lhs rhs dst
    move "HEAP-CHUNK-LIVE" to svc-op perform svc
    if svc-len not = baseline perform fail-test end-if
    move "HEAP-PEAK" to svc-op perform svc
    display "PEAK_TOTAL_ALLOCATIONS=" svc-len
    if svc-len > 2000000 perform fail-test end-if
    move "HEAP-CHUNK-LIVE" to svc-op perform svc
    add 1 to checks
    display "PASS " function trim(case-label)
        " status=" actual-status " live=" svc-len.
free-h.
    move 5 to rhs dst
    move "FREE-A" to svc-op perform svc.
svc.
    set address of qa-arg-a to address of h(lhs)
    set address of qa-arg-b to address of h(rhs)
    set address of qa-arg-c to address of h(dst)
    set address of qa-arg-d to address of h(6)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0 perform fail-test end-if.
fail-test.
    display "FAIL " function trim(case-label)
        " actual=" actual-status " expected=" expected-status
        " service=" svc-status " op=" svc-op
    move 1 to return-code stop run.
end program INT02-WEAVING-RANK-DRIVER.
