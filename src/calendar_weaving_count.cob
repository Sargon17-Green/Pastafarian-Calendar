>>SOURCE FORMAT FREE
identification division.
program-id. CALENDAR-WEAVING-COUNT.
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
linkage section.
01 lk-m binary-short unsigned.
01 lk-lengths.
   05 lk-length occurs 47 times binary-short unsigned.
01 lk-result.
   05 lr-sign pic s9(4) comp-5.
   05 lr-chunks pic 9(18) comp-5.
   05 lr-head usage pointer.
   05 lr-tail usage pointer.
01 lk-status binary-short unsigned.
procedure division using lk-m lk-lengths lk-result lk-status.
main.
    move 0 to lk-status detached total-days old-limit
    initialize cache-vector scratch
    if lk-m < 1 or lk-m > 47 or
        lr-sign not = 0 or lr-chunks not = 0 or
        lr-head not = null or lr-tail not = null
        move 22 to lk-status goback
    end-if
    perform varying k from 1 by 1 until k > lk-m
        if lk-length(k) < 4 or lk-length(k) > 123
            move 22 to lk-status goback
        end-if
        add lk-length(k) to total-days
    end-perform
    if total-days < 252 or total-days > 5778
        move 22 to lk-status goback
    end-if
    perform varying k from lk-m by 1 until k >= 47
        if lk-length(k + 1) not = 0
            move 22 to lk-status goback
        end-if
    end-perform
    compute old-limit = total-days - lk-m
    move "SCOPE-BEGIN" to svc-op
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        h(6) h(6) h(5) h(7) svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status goback
    end-if
    perform count-kernel
    if lk-status = 0
        move "ARENA-DETACH" to svc-op
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            v(1) h(6) h(5) h(7) svc-cmp svc-status
        if svc-status = 0
            move 1 to detached
        else
            move svc-status to lk-status
        end-if
    end-if
    move "SCOPE-END" to svc-op
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        h(6) h(6) h(5) h(7) svc-cmp svc-status
    if lk-status = 0 and svc-status not = 0
        move svc-status to lk-status
    end-if
    if detached = 1
        if lk-status = 0
            move v(1) to lk-result
        else
            move "FREE-A" to svc-op
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                v(1) h(6) h(5) h(7) svc-cmp svc-status
        end-if
    end-if
    goback.
count-kernel.
    *> F_(m+1)[s]=1 for all feasible active-occurrence counts.
    move "1" to svc-text move 1 to svc-len
    move "INIT-TEXT" to svc-op
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        h(6) h(6) h(1) h(7) svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    perform varying j from 1 by 1 until j > old-limit + 1
        move "COPY" to svc-op
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            h(1) h(6) v(j) h(7) svc-cmp svc-status
        if svc-status not = 0
            move svc-status to lk-status exit paragraph
        end-if
    end-perform
    perform varying k from lk-m by -1 until k = 0
        move lk-length(k) to n
        compute new-limit = old-limit - n + 1
        *> coefficient C(n+s-2,s) starts at one, then
        *> C_s = C_(s-1)*(n+s-2)/s; division is exact.
        move "COPY" to svc-op
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            h(1) h(6) h(2) h(7) svc-cmp svc-status
        if svc-status not = 0
            move svc-status to lk-status exit paragraph
        end-if
        perform varying s from 0 by 1 until s > new-limit
            if s > 0
                compute svc-len = n + s - 2
                move "MUL-SMALL-N" to svc-op
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    h(2) h(6) h(3) h(7) svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
                move "FREE-A" to svc-op
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    h(2) h(6) h(5) h(7) svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
                move s to svc-len
                move "DIV-SMALL-N" to svc-op
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    h(3) h(6) h(2) h(7) svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
                move "FREE-A" to svc-op
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    h(3) h(6) h(5) h(7) svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
            end-if
            *> index s+1 is overwritten only after reading index n+s.
            compute source-index = n + s
            compute dest-index = s + 1
            move "MUL" to svc-op
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                h(2) v(source-index) h(3) h(7) svc-cmp svc-status
            if svc-status not = 0
                move svc-status to lk-status exit paragraph
            end-if
            if s = 0
                move h(3) to h(4) initialize h(3)
            else
                *> Prefix sum from the already rewritten preceding cell.
                move "ADD" to svc-op
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    v(s) h(3) h(4) h(7) svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
                move "FREE-A" to svc-op
                call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                    h(3) h(6) h(5) h(7) svc-cmp svc-status
                if svc-status not = 0
                    move svc-status to lk-status exit paragraph
                end-if
            end-if
            move "FREE-A" to svc-op
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                v(dest-index) h(6) h(5) h(7) svc-cmp svc-status
            if svc-status not = 0
                move svc-status to lk-status exit paragraph
            end-if
            move h(4) to v(dest-index) initialize h(4)
        end-perform
        move "FREE-A" to svc-op
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            h(2) h(6) h(5) h(7) svc-cmp svc-status
        if svc-status not = 0
            move svc-status to lk-status exit paragraph
        end-if
        compute j = new-limit + 2
        perform until j > old-limit + 1
            move "FREE-A" to svc-op
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                v(j) h(6) h(5) h(7) svc-cmp svc-status
            if svc-status not = 0
                move svc-status to lk-status exit paragraph
            end-if
            add 1 to j
        end-perform
        move new-limit to old-limit
    end-perform.
end program CALENDAR-WEAVING-COUNT.
