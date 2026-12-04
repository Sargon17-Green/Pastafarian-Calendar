>>SOURCE FORMAT FREE
identification division.
program-id. INT02-WIDE-SELECTOR-DRIVER.
data division.
working-storage section.
01 handles.
   02 h occurs 14 times.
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
01 input-number pic 9(4).
01 i binary-long signed.
01 target-d binary-short unsigned.
01 actual-d binary-short unsigned.
01 direction-code binary-short signed.
01 actual-status binary-short unsigned.
01 expected-status binary-short unsigned.
01 expected-d binary-short unsigned.
01 check-count binary-long unsigned.
01 baseline pic 9(18) comp-5.
01 call-baseline pic 9(18) comp-5.
01 case-label pic x(40).
procedure division.
main.
    initialize handles
    move 12 to lhs rhs dst
    move "HEAP-CHUNK-LIVE" to svc-op perform svc
    move svc-len to baseline
    move "1" to svc-text move 1 to svc-len
    move 1 to dst move "INIT-TEXT" to svc-op perform svc
    move "170141183460469231731687303715884105727"
        to svc-text
    move 39 to svc-len move 2 to dst
    move "INIT-TEXT" to svc-op perform svc
    perform varying target-d from 1 by 1 until target-d > 253
        if target-d = 1 or target-d = 2 or
            target-d = 248 or target-d = 253
            perform exact-power-case
        end-if
    end-perform
    *> N=M-1, a1=M: last X is rejected, both wrap directions.
    move "suffix-forward" to case-label
    move 2 to lhs move 1 to rhs move 3 to dst
    move "SUB" to svc-op perform svc
    move 2 to lhs move 4 to dst
    move "COPY" to svc-op perform svc
    move 1 to lhs move 5 to dst
    move "COPY" to svc-op perform svc
    move 1 to direction-code expected-d
    move 0 to expected-status perform check-case
    move 5 to lhs perform free-h
    move "suffix-backward" to case-label
    move 3 to lhs move 5 to dst
    move "COPY" to svc-op perform svc
    move -1 to direction-code perform check-case
    perform free-case-inputs
    *> N=M^2, wrapped answer digits: [M,1] and [1,M].
    move "digit-wrap-forward" to case-label
    move 2 to lhs rhs move 3 to dst
    move "MUL" to svc-op perform svc
    move 2 to lhs move 4 to dst
    move "COPY" to svc-op perform svc
    move 2 to lhs move 5 to dst
    move "COPY" to svc-op perform svc
    move 2 to expected-d move 1 to direction-code
    perform check-case
    move 4 to lhs perform free-h
    move 5 to lhs perform free-h
    move 1 to lhs move 4 to dst
    move "COPY" to svc-op perform svc
    move 3 to lhs move 2 to rhs move 7 to dst
    move "SUB" to svc-op perform svc
    move 7 to lhs move 1 to rhs move 5 to dst
    move "ADD" to svc-op perform svc
    move 7 to lhs perform free-h
    move "digit-wrap-backward" to case-label
    move -1 to direction-code perform check-case
    perform free-case-inputs
    *> M^253+1: no allowed digit width, no detached output.
    move "overflow" to case-label
    move 253 to target-d perform build-power
    move 3 to lhs move 1 to rhs move 7 to dst
    move "ADD" to svc-op perform svc
    move 3 to lhs perform free-h
    move h(7) to h(3) initialize h(7)
    move 1 to lhs move 4 to dst
    move "COPY" to svc-op perform svc
    move 24 to expected-status move 0 to expected-d
    move 1 to direction-code perform check-case
    move -1 to direction-code perform check-case
    perform free-case-inputs
    *> Invalid direction with otherwise valid inputs.
    move "invalid-direction" to case-label
    move 1 to lhs move 3 to dst
    move "COPY" to svc-op perform svc
    move 1 to lhs move 4 to dst
    move "COPY" to svc-op perform svc
    move 22 to expected-status move 0 to direction-code
    perform check-case perform free-case-inputs
    move 1 to lhs perform free-h
    move 2 to lhs perform free-h
    move "HEAP-CHUNK-LIVE" to svc-op perform svc
    if svc-len not = baseline perform fail-test end-if
    display "WIDE_SELECTOR_NATIVE_PASS checks=" check-count
    move 0 to return-code stop run.
build-power.
    move 1 to lhs move 3 to dst
    move "COPY" to svc-op perform svc
    perform target-d times
        move 3 to lhs move 2 to rhs move 7 to dst
        move "MUL" to svc-op perform svc
        move 3 to lhs perform free-h
        move h(7) to h(3) initialize h(7)
    end-perform.
exact-power-case.
    move "exact-power-forward" to case-label
    perform build-power
    move 1 to lhs move 4 to dst
    move "COPY" to svc-op perform svc
    *> Independent descending Horner construction, not selector's
    *> ascending powers or rejected-suffix/modulo calculation.
    *> Expected rank = 1 + sum(i * M**i, i=0..d-1).
    perform varying i from target-d by -1 until i = 0
        compute input-number = i - 1
        move input-number to svc-text move 4 to svc-len
        move 8 to dst move "INIT-TEXT" to svc-op perform svc
        move 5 to lhs move 2 to rhs move 7 to dst
        move "MUL" to svc-op perform svc
        move 5 to lhs perform free-h
        move 7 to lhs move 8 to rhs move 5 to dst
        move "ADD" to svc-op perform svc
        move 7 to lhs perform free-h
        move 8 to lhs perform free-h
    end-perform
    move 5 to lhs move 1 to rhs move 7 to dst
    move "ADD" to svc-op perform svc
    move 5 to lhs perform free-h
    move h(7) to h(5) initialize h(7)
    move target-d to expected-d
    move 0 to expected-status move 1 to direction-code
    perform check-case
    *> Complement of the forward digits: rank B = N + 1 - rank F.
    move "exact-power-backward" to case-label
    move 3 to lhs move 1 to rhs move 7 to dst
    move "ADD" to svc-op perform svc
    move 7 to lhs move 5 to rhs move 8 to dst
    move "SUB" to svc-op perform svc
    move 7 to lhs perform free-h
    move 5 to lhs perform free-h
    move h(8) to h(5) initialize h(8)
    move 4 to lhs perform free-h
    move 2 to lhs move 4 to dst
    move "COPY" to svc-op perform svc
    move -1 to direction-code perform check-case
    perform free-case-inputs.
check-case.
    *> Save exact descriptor and separately owned value copies.
    move h(3) to h(10) move h(4) to h(11)
    move 3 to lhs move 9 to dst
    move "COPY" to svc-op perform svc
    move 4 to lhs move 13 to dst
    move "COPY" to svc-op perform svc
    move "HEAP-CHUNK-LIVE" to svc-op perform svc
    move svc-len to call-baseline
    move 65535 to actual-d actual-status
    set address of qa-arg-a to address of h(3)
    set address of qa-arg-b to address of h(4)
    set address of qa-arg-c to address of h(6)
    call "CALENDAR-WIDE-SELECTOR" using qa-arg-a qa-arg-b
        direction-code qa-arg-c actual-d actual-status
    if h(3) not = h(10) or h(4) not = h(11)
        or actual-status not = expected-status
        or actual-d not = expected-d perform fail-test end-if
    move 3 to lhs move 9 to rhs
    move 12 to dst move "CMP" to svc-op perform svc
    if svc-cmp not = 0 perform fail-test end-if
    move 4 to lhs move 13 to rhs
    move 12 to dst move "CMP" to svc-op perform svc
    if svc-cmp not = 0 perform fail-test end-if
    if expected-status = 0
        move 6 to lhs move 5 to rhs
        move 12 to dst move "CMP" to svc-op perform svc
        if svc-cmp not = 0 or h-sign(6) not = 1
            or h-head(6) = null perform fail-test end-if
        move 6 to lhs perform free-h
    end-if
    if h-sign(6) not = 0 or h-chunks(6) not = 0
        or h-head(6) not = null or h-tail(6) not = null
        perform fail-test end-if
    move "HEAP-CHUNK-LIVE" to svc-op perform svc
    if svc-len not = call-baseline perform fail-test end-if
    initialize h(10) h(11)
    move 9 to lhs perform free-h
    move 13 to lhs perform free-h
    add 1 to check-count
    display "PASS " function trim(case-label)
        " d=" actual-d " status=" actual-status.
free-case-inputs.
    perform varying lhs from 3 by 1 until lhs > 5
        perform free-h
    end-perform.
free-h.
    move "FREE-A" to svc-op move 12 to rhs dst
    perform svc.
svc.
    set address of qa-arg-a to address of h(lhs)
    set address of qa-arg-b to address of h(rhs)
    set address of qa-arg-c to address of h(dst)
    set address of qa-arg-d to address of h(14)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0 perform fail-test end-if.
fail-test.
    display "FAIL " function trim(case-label)
        " op=" svc-op " svc-status=" svc-status
        " actual-status=" actual-status " actual-d=" actual-d
        " expected-status=" expected-status " expected-d=" expected-d
    move 1 to return-code stop run.
end program INT02-WIDE-SELECTOR-DRIVER.
