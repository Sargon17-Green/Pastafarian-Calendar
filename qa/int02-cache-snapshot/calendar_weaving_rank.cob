>>SOURCE FORMAT FREE
identification division.
program-id. CALENDAR-WEAVING-RANK.
data division.
local-storage section.
01 cache-vector.
   02 v occurs 5779 times.
      03 v-sign pic s9(4) comp-5.
      03 v-chunks pic 9(18) comp-5.
      03 v-head usage pointer.
      03 v-tail usage pointer.
*> 仅质量保证：完整前缀行，平坦索引，打包块不占大整数节点。
*> 五千万块是候选容量，不是全域容量证明；超出时明确失败。
01 cache-snapshot-table.
   02 cache-month occurs 47 times.
      03 cache-row-start binary-long unsigned.
      03 cache-row-size binary-long unsigned.
   02 cache-entry occurs 137660 times.
      03 cache-offset binary-long unsigned.
      03 cache-count binary-short unsigned.
01 cache-snapshot-data.
   02 cache-chunk occurs 50000000 times pic 9(9) comp-5.
01 cache-cells-used binary-long unsigned value 0.
01 cache-flat-index binary-long unsigned.
01 cache-read-index binary-long signed.
01 cache-slot binary-long signed.
01 cache-live-slots binary-long signed value 0.
01 cache-row-ready.
   02 cache-ready occurs 47 times pic 9.
01 cache-used binary-long unsigned value 1.
01 cache-cell-index pic 9(4) comp-5.
01 cache-chunk-index pic 9(4) comp-5.
01 cache-end pic 9(18) comp-5.
01 scratch.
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
01 svc-chunk-buffer redefines svc-text.
   02 svc-chunk occurs 2048 times pic 9(9) comp-5.
01 svc-len pic 9(18) comp-5.
01 svc-cmp pic s9(4) comp-5.
01 svc-status pic 9(4) comp-5.
01 first-month binary-short unsigned.
01 first-pos binary-long signed.
01 first-word-done pic 9.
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

01 opened binary-long signed.
01 closed-count binary-long signed.
01 remaining-counts.
   05 rem-count occurs 47 times binary-short unsigned.
01 work-word.
   05 work-symbol occurs 5778 times binary-short unsigned.
01 pos-index binary-long signed.
01 candidate binary-long signed.
01 candidate-max binary-long signed.
01 selected-flag pic 9.
01 p-sum binary-long signed.
01 factor-index binary-long signed.
01 numerator-value binary-long signed.
01 denominator-value binary-long signed.
linkage section.
01 lk-op pic x.
01 lk-m binary-short unsigned.
01 lk-lengths.
   05 lk-length occurs 47 times binary-short unsigned.
01 lk-rank-in.
   05 ri-sign pic s9(4) comp-5.
   05 ri-chunks pic 9(18) comp-5.
   05 ri-head usage pointer.
   05 ri-tail usage pointer.
01 lk-word-in.
   05 lk-in-symbol occurs 5778 times binary-short unsigned.
01 lk-result.
   05 lr-sign pic s9(4) comp-5.
   05 lr-chunks pic 9(18) comp-5.
   05 lr-head usage pointer.
   05 lr-tail usage pointer.
01 lk-word-out.
   05 lk-out-symbol occurs 5778 times binary-short unsigned.
01 lk-status binary-short unsigned.
procedure division using lk-op lk-m lk-lengths lk-rank-in
    lk-word-in lk-result lk-word-out lk-status.
main.
    initialize cache-vector scratch remaining-counts work-word
        cache-snapshot-table cache-row-ready
    move 1 to cache-used
    move 0 to lk-status detached total-days opened closed-count active-sum
    if lk-m < 1 or lk-m > 47 or
        (lk-op not = "R" and lk-op not = "U") or
        lr-sign not = 0 or lr-chunks not = 0 or
        lr-head not = null or lr-tail not = null
        move 22 to lk-status goback
    end-if
    initialize lk-word-out
    perform varying k from 1 by 1 until k > lk-m
        if lk-length(k) < 4 or lk-length(k) > 123
            move 22 to lk-status goback
        end-if
        add lk-length(k) to total-days
        move lk-length(k) to rem-count(k)
    end-perform
    if total-days < 252 or total-days > 5778
        move 22 to lk-status goback
    end-if
    perform varying k from lk-m by 1 until k >= 47
        if lk-length(k + 1) not = 0
            move 22 to lk-status goback
        end-if
    end-perform
    if lk-op = "R"
        perform varying k from total-days by 1 until k >= 5778
            if lk-in-symbol(k + 1) not = 0
                move 22 to lk-status goback
            end-if
        end-perform
    else
        *> 合法排名至多有1074个数块；复制之前拒绝过大输入。
        if ri-sign not = 1 or ri-chunks = 0 or ri-chunks > 1074
            move 22 to lk-status goback
        end-if
    end-if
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
    perform calculate-word
    if lk-status = 0 and lk-op = "R"
        move "ARENA-DETACH" to svc-op
        set address of qa-arg-a to address of h(8)
        set address of qa-arg-b to address of h(6)
        set address of qa-arg-c to address of h(5)
        set address of qa-arg-d to address of h(7)
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        if svc-status = 0 move 1 to detached
        else move svc-status to lk-status end-if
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
            move h(8) to lk-result
        else
            move "FREE-A" to svc-op
            set address of qa-arg-a to address of h(8)
            set address of qa-arg-b to address of h(6)
            set address of qa-arg-c to address of h(5)
            set address of qa-arg-d to address of h(7)
            call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
                qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        end-if
    end-if
    if lk-status = 0 and lk-op = "U"
        move work-word to lk-word-out
    end-if
    goback.
calculate-word.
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
    move "COPY" to svc-op
    set address of qa-arg-a to address of h(1)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(9)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    if lk-op = "R"
    move "COPY" to svc-op
    set address of qa-arg-a to address of h(1)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(8)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    else
    move "COPY" to svc-op
    set address of qa-arg-a to address of lk-rank-in
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(8)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    end-if
    move 0 to first-word-done
    perform try-first-word
    if lk-status not = 0 or first-word-done = 1
        exit paragraph
    end-if
    perform rebuild-cache
    if lk-status not = 0 exit paragraph end-if
    if lk-op = "U"
    move "CMP" to svc-op
    set address of qa-arg-a to address of h(8)
    set address of qa-arg-b to address of v(1)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
        if svc-cmp > 0 move 22 to lk-status exit paragraph end-if
    end-if
    perform varying pos-index from 1 by 1 until pos-index > total-days
        compute candidate-max = function min(lk-m, opened + 1)
        if lk-op = "R" and (lk-in-symbol(pos-index) <= closed-count
            or lk-in-symbol(pos-index) > candidate-max)
            move 22 to lk-status exit paragraph
        end-if
        move 0 to selected-flag
        compute candidate = closed-count + 1
        perform until candidate > candidate-max or selected-flag = 1
            if candidate > opened or rem-count(candidate) > 1
                or candidate = closed-count + 1
                perform child-block
                if lk-status not = 0 exit paragraph end-if
                if lk-op = "R"
                    if candidate = lk-in-symbol(pos-index)
                        move 1 to selected-flag
                    else
                        if candidate > lk-in-symbol(pos-index)
                            move 22 to lk-status exit paragraph
                        end-if
    move "ADD" to svc-op
    set address of qa-arg-a to address of h(8)
    set address of qa-arg-b to address of h(11)
    set address of qa-arg-c to address of h(12)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    move "FREE-A" to svc-op
    set address of qa-arg-a to address of h(8)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    move h(12) to h(8) initialize h(12)
                    end-if
                else
    move "CMP" to svc-op
    set address of qa-arg-a to address of h(8)
    set address of qa-arg-b to address of h(11)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
                    if svc-cmp <= 0
                        move 1 to selected-flag
                    else
    move "SUB" to svc-op
    set address of qa-arg-a to address of h(8)
    set address of qa-arg-b to address of h(11)
    set address of qa-arg-c to address of h(12)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    move "FREE-A" to svc-op
    set address of qa-arg-a to address of h(8)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    move h(12) to h(8) initialize h(12)
                    end-if
                end-if
    move "FREE-A" to svc-op
    set address of qa-arg-a to address of h(11)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
                if selected-flag = 1
                    perform accept-child
                    if lk-status not = 0 exit paragraph end-if
                else
    move "FREE-A" to svc-op
    set address of qa-arg-a to address of h(10)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
                end-if
            end-if
            if selected-flag = 0 add 1 to candidate end-if
        end-perform
        if selected-flag = 0 move 22 to lk-status exit paragraph end-if
        if candidate < 1 or candidate > lk-m
            move 22 to lk-status exit paragraph
        end-if
        compute work-symbol(pos-index) = candidate
            on size error move 22 to lk-status exit paragraph
        end-compute
    end-perform
    if closed-count not = lk-m or active-sum not = 0
        move 22 to lk-status exit paragraph
    end-if
    if lk-op = "U"
    move "CMP" to svc-op
    set address of qa-arg-a to address of h(8)
    set address of qa-arg-b to address of h(1)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
        if svc-cmp not = 0 move 22 to lk-status end-if
    end-if.
try-first-word.
    *> The least legal word is the ordered concatenation of all months.
    *> All geometry, padding, result ownership and rank sign checks precede this.
    if lk-op = "U"
        move "CMP" to svc-op
        set address of qa-arg-a to address of h(8)
        set address of qa-arg-b to address of h(1)
        set address of qa-arg-c to address of h(5)
        set address of qa-arg-d to address of h(7)
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        if svc-status not = 0
            move svc-status to lk-status exit paragraph
        end-if
        if svc-cmp not = 0 exit paragraph end-if
    end-if
    move 0 to first-pos
    perform varying first-month from 1 by 1
        until first-month > lk-m
        perform lk-length(first-month) times
            add 1 to first-pos
            if lk-op = "R"
                if lk-in-symbol(first-pos) not = first-month
                    exit paragraph
                end-if
            else
                move first-month to work-symbol(first-pos)
            end-if
        end-perform
    end-perform
    move 1 to first-word-done.
rebuild-cache.
    *> QA snapshot prototype: build all month rows in the initial pass only.
    if opened not = 0
        move 22 to lk-status
        exit paragraph
    end-if
    initialize cache-snapshot-table cache-row-ready
    move 1 to cache-used
    move 0 to cache-cells-used cache-live-slots
    move active-sum to old-limit
    compute k = opened + 1
    perform until k > lk-m
        compute old-limit = old-limit + lk-length(k) - 1
        add 1 to k
    end-perform
    perform count-kernel.
count-kernel.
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
    perform varying k from lk-m by -1 until k <= opened
        move lk-length(k) to n
        perform save-cache-row
        if lk-status not = 0 exit paragraph end-if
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
save-cache-row.
    *> 变换前的有效向量覆盖完整前缀：下标一至 old-limit+1。
    if opened not = 0 or k < 1 or k > lk-m or cache-ready(k) = 1
        move 22 to lk-status
        exit paragraph
    end-if
    if old-limit < 0 or old-limit > 5735
        or cache-cells-used + old-limit + 1 > 137660
        move 49 to lk-status exit paragraph
    end-if
    compute cache-row-start(k) = cache-cells-used + 1
    compute cache-row-size(k) = old-limit + 1
    perform varying cache-cell-index from 1 by 1
        until cache-cell-index > cache-row-size(k)
        add 1 to cache-cells-used
        move "EXPORT-CHUNKS" to svc-op
        set address of qa-arg-a to address of v(cache-cell-index)
        set address of qa-arg-b to address of h(6)
        set address of qa-arg-c to address of h(5)
        set address of qa-arg-d to address of h(7)
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        if svc-status not = 0
            move svc-status to lk-status
            exit paragraph
        end-if
        if svc-cmp not = 1 or svc-len < 1 or svc-len > 1074
            move 49 to lk-status
            exit paragraph
        end-if
        compute cache-end = cache-used + svc-len - 1
        if cache-end > 50000000
            move 49 to lk-status
            exit paragraph
        end-if
        move cache-used to cache-offset(cache-cells-used)
        compute cache-count(cache-cells-used) = svc-len
            on size error move 49 to lk-status exit paragraph
        end-compute
        perform varying cache-chunk-index from 1 by 1
            until cache-chunk-index > svc-len
            move svc-chunk(cache-chunk-index) to cache-chunk(cache-used)
            if total-days = 252 and lk-m = 3
                display "CACHE_VALUE " k " " cache-cell-index
                    " " cache-chunk-index " " svc-chunk(cache-chunk-index)
            end-if
            add 1 to cache-used
        end-perform
    end-perform
    move 1 to cache-ready(k).

load-cache-row.
    *> 仅检查行描述符，不物化整个行。
    if opened < 1 or opened > lk-m
        move 22 to lk-status exit paragraph
    end-if
    if cache-ready(opened) not = 1 or cache-row-size(opened) < 1
        move 49 to lk-status exit paragraph
    end-if
    display "CACHE_ROW " lk-op " " opened " " cache-row-size(opened).
import-cache-cell.
    *> 每次只导入请求的一个单元格；最多同时保留两个。
    if opened < 1 or opened > lk-m or cache-slot < 1
        or cache-slot > 2 or cache-slot not = cache-live-slots + 1
        move 49 to lk-status exit paragraph
    end-if
    if cache-ready(opened) not = 1 or cache-read-index < 1
        or cache-read-index > cache-row-size(opened)
        move 49 to lk-status exit paragraph
    end-if
    compute cache-flat-index = cache-row-start(opened)
        + cache-read-index - 1
    if cache-flat-index < 1 or cache-flat-index > cache-cells-used
        move 49 to lk-status exit paragraph
    end-if
    if cache-count(cache-flat-index) < 1 or
        cache-count(cache-flat-index) > 1074 or
        cache-offset(cache-flat-index) < 1
        move 49 to lk-status exit paragraph
    end-if
    compute cache-end = cache-offset(cache-flat-index)
        + cache-count(cache-flat-index) - 1
    if cache-end >= cache-used or cache-end > 50000000
        move 49 to lk-status exit paragraph
    end-if
    if v-head(cache-slot) not = null or v-tail(cache-slot) not = null
        or v-chunks(cache-slot) not = 0 or v-sign(cache-slot) not = 0
        move 49 to lk-status exit paragraph
    end-if
    move cache-count(cache-flat-index) to svc-len
    perform varying cache-chunk-index from 1 by 1
        until cache-chunk-index > svc-len
        compute cache-end = cache-offset(cache-flat-index)
            + cache-chunk-index - 1
        move cache-chunk(cache-end) to svc-chunk(cache-chunk-index)
    end-perform
    move "IMPORT-CHUNKS" to svc-op
    set address of qa-arg-a to address of h(6)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of v(cache-slot)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    add 1 to cache-live-slots
    move "EXPORT-CHUNKS" to svc-op
    set address of qa-arg-a to address of v(cache-slot)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0 or svc-cmp not = 1 or
        svc-len not = cache-count(cache-flat-index)
        move 49 to lk-status exit paragraph
    end-if
    perform varying cache-chunk-index from 1 by 1
        until cache-chunk-index > svc-len
        compute cache-end = cache-offset(cache-flat-index)
            + cache-chunk-index - 1
        if svc-chunk(cache-chunk-index) not = cache-chunk(cache-end)
            move 49 to lk-status exit paragraph
        end-if
    end-perform
    display "CACHE_READ " lk-op " " opened " " pos-index " "
        candidate " " active-sum " " cache-read-index " "
        cache-live-slots " " svc-len.
release-cache-cells.
    perform varying cache-slot from 1 by 1
        until cache-slot > cache-live-slots
        move "FREE-A" to svc-op
        set address of qa-arg-a to address of v(cache-slot)
        set address of qa-arg-b to address of h(6)
        set address of qa-arg-c to address of h(5)
        set address of qa-arg-d to address of h(7)
        call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
            qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
        if svc-status not = 0
            move svc-status to lk-status exit paragraph
        end-if
    end-perform
    move 0 to cache-live-slots.

child-block.
    *> h(9) is A; h(10) is candidate active factor (active only).
    *> Opening factor co cancels the exact quotient in the future row:
    *> A*co*(F[S]-F[S-1])/co = A*(F[S]-F[S-1]).
    if opened > 0
        move 1 to cache-slot
        if candidate > opened
            compute cache-read-index = active-sum + 1
        else
            move active-sum to cache-read-index
        end-if
        perform import-cache-cell
        if lk-status not = 0 exit paragraph end-if
        if candidate > opened and active-sum > 0
            move 2 to cache-slot
            move active-sum to cache-read-index
            perform import-cache-cell
            if lk-status not = 0 exit paragraph end-if
        end-if
    else
        *> 初次打开使用构建后剩余的总计数。
        move 1 to cache-live-slots
    end-if
    if candidate > opened
        if active-sum = 0
    move "COPY" to svc-op
    set address of qa-arg-a to address of v(1)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(13)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
        else
    move "SUB" to svc-op
    set address of qa-arg-a to address of v(1)
    set address of qa-arg-b to address of v(2)
    set address of qa-arg-c to address of h(13)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
        end-if
    move "MUL" to svc-op
    set address of qa-arg-a to address of h(9)
    set address of qa-arg-b to address of h(13)
    set address of qa-arg-c to address of h(11)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    move "FREE-A" to svc-op
    set address of qa-arg-a to address of h(13)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    else
    move "COPY" to svc-op
    set address of qa-arg-a to address of h(9)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(10)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
        move 0 to p-sum
        compute factor-index = closed-count + 1
        perform until factor-index > opened
            add rem-count(factor-index) to p-sum
            if factor-index >= candidate and not
                (factor-index = candidate and rem-count(candidate) = 1)
                compute denominator-value = p-sum - 1
                if factor-index = candidate
                    compute numerator-value = rem-count(candidate) - 1
                else
                    compute numerator-value = p-sum - rem-count(factor-index)
                end-if
                if numerator-value not = denominator-value
                    move numerator-value to svc-len
    move "MUL-SMALL-N" to svc-op
    set address of qa-arg-a to address of h(10)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(12)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    move "FREE-A" to svc-op
    set address of qa-arg-a to address of h(10)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
                    move denominator-value to svc-len
    move "DIV-SMALL-N" to svc-op
    set address of qa-arg-a to address of h(12)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(10)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    move "FREE-A" to svc-op
    set address of qa-arg-a to address of h(12)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
                end-if
            end-if
            add 1 to factor-index
        end-perform
    move "MUL" to svc-op
    set address of qa-arg-a to address of h(10)
    set address of qa-arg-b to address of v(1)
    set address of qa-arg-c to address of h(11)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    end-if
    perform release-cache-cells.
accept-child.
    if candidate > opened
        *> New active factor = A * C(S+n-2,n-2).
        compute choose-limit = function min(active-sum, lk-length(candidate) - 2)
    move "COPY" to svc-op
    set address of qa-arg-a to address of h(1)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(14)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
        perform varying choose-index from 1 by 1 until choose-index > choose-limit
            compute svc-len = active-sum + lk-length(candidate) - 2
                - choose-limit + choose-index
    move "MUL-SMALL-N" to svc-op
    set address of qa-arg-a to address of h(14)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(12)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    move "FREE-A" to svc-op
    set address of qa-arg-a to address of h(14)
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
    set address of qa-arg-a to address of h(12)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(14)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    move "FREE-A" to svc-op
    set address of qa-arg-a to address of h(12)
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
    set address of qa-arg-a to address of h(9)
    set address of qa-arg-b to address of h(14)
    set address of qa-arg-c to address of h(12)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    move "FREE-A" to svc-op
    set address of qa-arg-a to address of h(9)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    move h(12) to h(9) initialize h(12)
    move "FREE-A" to svc-op
    set address of qa-arg-a to address of h(14)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
        add 1 to opened
        if candidate not = opened
            move 22 to lk-status
            exit paragraph
        end-if
        subtract 1 from rem-count(candidate)
        add rem-count(candidate) to active-sum
        perform load-cache-row
        if lk-status not = 0 exit paragraph end-if
    else
    move "FREE-A" to svc-op
    set address of qa-arg-a to address of h(9)
    set address of qa-arg-b to address of h(6)
    set address of qa-arg-c to address of h(5)
    set address of qa-arg-d to address of h(7)
    call "BIG-INTEGER-SERVICE" using svc-op svc-text svc-len
        qa-arg-a qa-arg-b qa-arg-c qa-arg-d svc-cmp svc-status
    if svc-status not = 0
        move svc-status to lk-status exit paragraph
    end-if
    move h(10) to h(9) initialize h(10)
        subtract 1 from active-sum rem-count(candidate)
        if rem-count(candidate) = 0 add 1 to closed-count end-if
    end-if.
end program CALENDAR-WEAVING-RANK.
