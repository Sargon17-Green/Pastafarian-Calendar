>>SOURCE FORMAT FREE
identification division.
program-id. CALENDAR-WEAVING-STATE-COUNT.
data division.
local-storage section.
01 cache-vector.
   02 v occurs 5779 times.
      03 v-sign pic s9(4) comp-5.
      03 v-chunks pic 9(18) comp-5.
      03 v-head usage pointer.
      03 v-tail usage pointer.
01 scratch.
   02 h occurs 7 times.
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
01 total-days binary-long signed.
01 old-limit binary-long signed.
01 new-limit binary-long signed.
01 k binary-long signed.
01 n binary-long signed.
01 s binary-long signed.
01 j binary-long signed.
01 source-index binary-long signed.
01 dest-index binary-long signed.
01 detached pic 9.
01 active-sum binary-long signed.
01 prefix-sum binary-long signed.
01 r-count binary-long signed.
01 choose-index binary-long signed.
01 choose-limit binary-long signed.
01 result-index binary-long signed.
linkage section.
01 lk-m binary-short unsigned.
01 lk-lengths.
   05 lk-length occurs 47 times binary-short unsigned.
01 lk-open binary-short unsigned.
01 lk-closed binary-short unsigned.
01 lk-remaining.
   05 lk-rem occurs 47 times binary-short unsigned.
01 lk-result.
   05 lr-sign pic s9(4) comp-5.
   05 lr-chunks pic 9(18) comp-5.
   05 lr-head usage pointer.
   05 lr-tail usage pointer.
01 lk-status binary-short unsigned.
procedure division using lk-m lk-lengths lk-open lk-closed
    lk-remaining lk-result lk-status.
main.
    move 0 to lk-status detached total-days old-limit active-sum
    initialize cache-vector scratch
    if lk-m < 1 or lk-m > 47 or
        lk-closed > lk-open or lk-open > lk-m or
        lr-sign not = 0 or lr-chunks not = 0 or
        lr-head not = null or lr-tail not = null
        move 22 to lk-status goback
    end-if
    perform varying k from 1 by 1 until k > lk-m
        if lk-length(k) < 4 or lk-length(k) > 123
            move 22 to lk-status goback
        end-if
        add lk-length(k) to total-days
        evaluate true
            when k <= lk-closed
                if lk-rem(k) not = 0
                    move 22 to lk-status goback
                end-if
            when k <= lk-open
                if lk-rem(k) < 1 or lk-rem(k) >= lk-length(k)
                    move 22 to lk-status goback
                end-if
                add lk-rem(k) to active-sum
            when other
                if lk-rem(k) not = lk-length(k)
                    move 22 to lk-status goback
                end-if
                compute old-limit = old-limit + lk-length(k) - 1
        end-evaluate
    end-perform
    if total-days < 252 or total-days > 5778
        move 22 to lk-status goback
    end-if
    perform varying k from lk-m by 1 until k >= 47
        if lk-length(k + 1) not = 0 or lk-rem(k + 1) not = 0
            move 22 to lk-status goback
        end-if
    end-perform
    add active-sum to old-limit
    compute result-index = active-sum + 1
    move "SCOPE-BEGIN" to svc-op
    set address of qa-arg-a to address of h(6)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status goback
    end-if
    perform count-kernel
    if lk-status = 0 perform active-factor end-if
    if lk-status = 0
        move "ARENA-DETACH" to svc-op
        set address of qa-arg-a to address of v(result-index)
        set address of qa-arg-b to address of h(6)
        set address of qa-arg-c to address of h(5)
        set address of qa-arg-d to address of h(7)
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        if svc-status = 0
            move 1 to detached
        else
            move svc-status to lk-status
        end-if
    end-if
    move "SCOPE-END" to svc-op
    set address of qa-arg-a to address of h(6)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if lk-status = 0 and svc-status not = 0
        move svc-status to lk-status
    end-if
    if detached = 1
        if lk-status = 0
            move v(result-index) to lk-result
        else
            move "FREE-A" to svc-op
            set address of qa-arg-a to address of v(result-index)
            set address of qa-arg-b to address of h(6)
            set address of qa-arg-c to address of h(5)
            set address of qa-arg-d to address of h(7)
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        end-if
    end-if
    goback.
count-kernel.
    *> F_(m+1)[s]=1 for all feasible active-occurrence counts.
    move "1" to svc-text move 1 to svc-len
    move "INIT-TEXT" to svc-op
    set address of qa-arg-a to address of h(6)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(1)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    perform varying j from 1 by 1 until j > old-limit + 1
        move "COPY" to svc-op
        set address of qa-arg-a to address of h(1)
        set address of qa-arg-b to address of h(6)
        set address of qa-arg-c to address of v(j)
        set address of qa-arg-d to address of h(7)
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        if svc-status not = 0
            move svc-status to lk-status exit paragraph
        end-if
    end-perform
    perform varying k from lk-m by -1 until k <= lk-open
        move lk-length(k) to n
        compute new-limit = old-limit - n + 1
        *> coefficient C(n+s-2,s) starts at one, then
        *> C_s = C_(s-1)*(n+s-2)/s; division is exact.
        move "COPY" to svc-op
        set address of qa-arg-a to address of h(1)
        set address of qa-arg-b to address of h(6)
        set address of qa-arg-c to address of h(2)
        set address of qa-arg-d to address of h(7)
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        if svc-status not = 0
            move svc-status to lk-status exit paragraph
        end-if
        perform varying s from 0 by 1 until s > new-limit
            if s > 0
                compute svc-len = n + s - 2
                move "MUL-SMALL-N" to svc-op
                set address of qa-arg-a to address of h(2)
                set address of qa-arg-b to address of h(6)
                set address of qa-arg-c to address of h(3)
                set address of qa-arg-d to address of h(7)
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
                move "FREE-A" to svc-op
                set address of qa-arg-a to address of h(2)
                set address of qa-arg-b to address of h(6)
                set address of qa-arg-c to address of h(5)
                set address of qa-arg-d to address of h(7)
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
                move s to svc-len
                move "DIV-SMALL-N" to svc-op
                set address of qa-arg-a to address of h(3)
                set address of qa-arg-b to address of h(6)
                set address of qa-arg-c to address of h(2)
                set address of qa-arg-d to address of h(7)
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
                move "FREE-A" to svc-op
                set address of qa-arg-a to address of h(3)
                set address of qa-arg-b to address of h(6)
                set address of qa-arg-c to address of h(5)
                set address of qa-arg-d to address of h(7)
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
            end-if
            *> index s+1 is overwritten only after reading index n+s.
            compute source-index = n + s
            compute dest-index = s + 1
            move "MUL" to svc-op
            set address of qa-arg-a to address of h(2)
            set address of qa-arg-b to address of v(source-index)
            set address of qa-arg-c to address of h(3)
            set address of qa-arg-d to address of h(7)
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
            if svc-status not = 0
                move svc-status to lk-status exit paragraph
            end-if
            if s = 0
                move h(3) to h(4) initialize h(3)
            else
                *> Prefix sum from the already rewritten preceding cell.
                move "ADD" to svc-op
                set address of qa-arg-a to address of v(s)
                set address of qa-arg-b to address of h(3)
                set address of qa-arg-c to address of h(4)
                set address of qa-arg-d to address of h(7)
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
                move "FREE-A" to svc-op
                set address of qa-arg-a to address of h(3)
                set address of qa-arg-b to address of h(6)
                set address of qa-arg-c to address of h(5)
                set address of qa-arg-d to address of h(7)
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
            end-if
            move "FREE-A" to svc-op
            set address of qa-arg-a to address of v(dest-index)
            set address of qa-arg-b to address of h(6)
            set address of qa-arg-c to address of h(5)
            set address of qa-arg-d to address of h(7)
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
            if svc-status not = 0
                move svc-status to lk-status exit paragraph
            end-if
            move h(4) to v(dest-index) initialize h(4)
        end-perform
        move "FREE-A" to svc-op
        set address of qa-arg-a to address of h(2)
        set address of qa-arg-b to address of h(6)
        set address of qa-arg-c to address of h(5)
        set address of qa-arg-d to address of h(7)
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        if svc-status not = 0
            move svc-status to lk-status exit paragraph
        end-if
        compute j = new-limit + 2
        perform until j > old-limit + 1
            move "FREE-A" to svc-op
            set address of qa-arg-a to address of v(j)
            set address of qa-arg-b to address of h(6)
            set address of qa-arg-c to address of h(5)
            set address of qa-arg-d to address of h(7)
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
            if svc-status not = 0
                move svc-status to lk-status exit paragraph
            end-if
            add 1 to j
        end-perform
        move new-limit to old-limit
    end-perform.
active-factor.
    *> Multiply by product C(P_i-1,r_i-1). The first active
    *> month has factor 1; all divisions in the recurrence are exact.
    move 0 to prefix-sum
    compute k = lk-closed + 1
    perform until k > lk-open
        move lk-rem(k) to r-count
        add r-count to prefix-sum
        compute choose-limit = function min(r-count - 1,
            prefix-sum - r-count)
        if choose-limit > 0
            move "COPY" to svc-op
            set address of qa-arg-a to address of h(1)
            set address of qa-arg-b to address of h(6)
            set address of qa-arg-c to address of h(2)
            set address of qa-arg-d to address of h(7)
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
            if svc-status not = 0
                move svc-status to lk-status exit paragraph
            end-if
            perform varying choose-index from 1 by 1
                until choose-index > choose-limit
                compute svc-len = prefix-sum - 1 - choose-limit
                    + choose-index
                move "MUL-SMALL-N" to svc-op
                set address of qa-arg-a to address of h(2)
                set address of qa-arg-b to address of h(6)
                set address of qa-arg-c to address of h(3)
                set address of qa-arg-d to address of h(7)
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
                move "FREE-A" to svc-op
                set address of qa-arg-a to address of h(2)
                set address of qa-arg-b to address of h(6)
                set address of qa-arg-c to address of h(5)
                set address of qa-arg-d to address of h(7)
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
                move choose-index to svc-len
                move "DIV-SMALL-N" to svc-op
                set address of qa-arg-a to address of h(3)
                set address of qa-arg-b to address of h(6)
                set address of qa-arg-c to address of h(2)
                set address of qa-arg-d to address of h(7)
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
                move "FREE-A" to svc-op
                set address of qa-arg-a to address of h(3)
                set address of qa-arg-b to address of h(6)
                set address of qa-arg-c to address of h(5)
                set address of qa-arg-d to address of h(7)
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
            end-perform
            move "MUL" to svc-op
            set address of qa-arg-a to address of v(result-index)
            set address of qa-arg-b to address of h(2)
            set address of qa-arg-c to address of h(3)
            set address of qa-arg-d to address of h(7)
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
            if svc-status not = 0
                move svc-status to lk-status exit paragraph
            end-if
            move "FREE-A" to svc-op
            set address of qa-arg-a to address of v(result-index)
            set address of qa-arg-b to address of h(6)
            set address of qa-arg-c to address of h(5)
            set address of qa-arg-d to address of h(7)
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
            if svc-status not = 0
                move svc-status to lk-status exit paragraph
            end-if
            move h(3) to v(result-index) initialize h(3)
            move "FREE-A" to svc-op
            set address of qa-arg-a to address of h(2)
            set address of qa-arg-b to address of h(6)
            set address of qa-arg-c to address of h(5)
            set address of qa-arg-d to address of h(7)
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
            if svc-status not = 0
                move svc-status to lk-status exit paragraph
            end-if
        end-if
        add 1 to k
    end-perform.
end program CALENDAR-WEAVING-STATE-COUNT.
