>>SOURCE FORMAT FREE
identification division.
program-id. INT02-WEAVING-STATE-DRIVER.
data division.
working-storage section.
01 months binary-short unsigned value 3.
01 lengths.
   05 len occurs 47 times binary-short unsigned.
01 remaining-counts.
   05 rem-count occurs 47 times binary-short unsigned.
01 saved-lengths pic x(94).
01 saved-remaining pic x(94).
01 opened binary-short unsigned.
01 closed binary-short unsigned.
01 saved-open binary-short unsigned.
01 saved-closed binary-short unsigned.
01 handles.
   02 h occurs 4 times.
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
01 actual-status binary-short unsigned.
01 expected-status binary-short unsigned.
01 expected-text pic x(100).
01 baseline pic 9(18) comp-5.
01 checks binary-long unsigned.
procedure division.
main.
    initialize lengths remaining-counts handles
    move 123 to len(1) len(2) rem-count(1) rem-count(2)
    move 6 to len(3) rem-count(3)
    move "HEAP-CHUNK-LIVE" to svc-op
    set address of qa-arg-a to address of h(3)
    set address of qa-arg-b to address of h(3)
    set address of qa-arg-c to address of h(3)
    set address of qa-arg-d to address of h(4)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    perform service-ok
    move svc-len to baseline
    move 0 to opened closed expected-status
    move function concatenate(
        "108339579940792607057557376014385861502422451310"
        "59118829223333146120866657711848624") to expected-text
    perform check-state
    *> Active words over 1,2,3 with residuals [2,2,2]:
    *> directly enumerated ordered last endpoints: 15.
    move 3 to opened move 0 to closed
    move 2 to rem-count(1) rem-count(2) rem-count(3)
    move "15" to expected-text perform check-state
    *> Only symbol 2 and 3 remain, residuals [1,3].
    *> Symbol 3 must finish last; three positions for symbol 2.
    move 1 to closed move 0 to rem-count(1)
    move 1 to rem-count(2) move 3 to rem-count(3)
    move "3" to expected-text perform check-state
    move 3 to closed
    move 0 to rem-count(2) rem-count(3)
    move "1" to expected-text perform check-state
    *> Reject inconsistent closed/unopened/active state.
    move 2 to opened move 22 to expected-status
    perform check-state
    move 3 to opened move 1 to rem-count(1)
    perform check-state
    move 0 to rem-count(1) move 2 to closed
    perform check-state
    move 1 to rem-count(3) rem-count(47)
    perform check-state
    display "WEAVING_STATE_NATIVE_PASS checks=" checks
    move 0 to return-code stop run.
check-state.
    move lengths to saved-lengths
    move remaining-counts to saved-remaining
    move opened to saved-open move closed to saved-closed
    move 65535 to actual-status
    set address of qa-arg-a to address of h(1)
    call "CALENDAR-WEAVING-STATE-COUNT" using months lengths
        opened closed remaining-counts qa-arg-a actual-status
    if actual-status not = expected-status
        or months not = 3 or lengths not = saved-lengths
        or remaining-counts not = saved-remaining
        or opened not = saved-open or closed not = saved-closed
        perform fail-test end-if
    if expected-status = 0
        move expected-text to svc-text
        compute svc-len = function length(function trim(expected-text))
        move "INIT-TEXT" to svc-op
        set address of qa-arg-a to address of h(3)
        set address of qa-arg-b to address of h(3)
        set address of qa-arg-c to address of h(2)
        set address of qa-arg-d to address of h(4)
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        perform service-ok
        move "CMP" to svc-op
        set address of qa-arg-a to address of h(1)
        set address of qa-arg-b to address of h(2)
        set address of qa-arg-c to address of h(3)
        set address of qa-arg-d to address of h(4)
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        perform service-ok
        if svc-cmp not = 0 or h-sign(1) not = 1
            or h-head(1) = null perform fail-test end-if
        move "FREE-A" to svc-op
        set address of qa-arg-a to address of h(1)
        set address of qa-arg-b to address of h(3)
        set address of qa-arg-c to address of h(3)
        set address of qa-arg-d to address of h(4)
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        perform service-ok
        set address of qa-arg-a to address of h(2)
        set address of qa-arg-b to address of h(3)
        set address of qa-arg-c to address of h(3)
        set address of qa-arg-d to address of h(4)
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        perform service-ok
    end-if
    if h-sign(1) not = 0 or h-chunks(1) not = 0
        or h-head(1) not = null or h-tail(1) not = null
        perform fail-test end-if
    move "HEAP-CHUNK-LIVE" to svc-op
    set address of qa-arg-a to address of h(3)
    set address of qa-arg-b to address of h(3)
    set address of qa-arg-c to address of h(3)
    set address of qa-arg-d to address of h(4)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    perform service-ok
    if svc-len not = baseline perform fail-test end-if
    add 1 to checks.
service-ok.
    if svc-status not = 0 perform fail-test end-if.
fail-test.
    display "FAIL check=" checks " status=" actual-status
        " expected=" expected-status " service=" svc-status
        " op=" svc-op
    move 1 to return-code stop run.
end program INT02-WEAVING-STATE-DRIVER.
