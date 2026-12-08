>>SOURCE FORMAT FREE
identification division.
program-id. INT02-CACHE-SMOKE.

environment division.
input-output section.
file-control.
    select oracle-file assign to "synthetic-count.txt"
        organization is line sequential
        file status is oracle-status.

data division.
file section.
fd oracle-file.
01 oracle-record pic x(8192).

working-storage section.
01 oracle-status pic xx.
01 oracle-eof pic 9 value 0.
01 oracle-digits pic 9(18) comp-5.

01 svc-op pic x(16).
01 svc-text pic x(8192).
01 svc-chunk-buffer redefines svc-text.
   02 svc-chunk occurs 2048 times pic 9(9) comp-5.
01 svc-len pic 9(18) comp-5.
01 svc-cmp pic s9(4) comp-5.
01 svc-status pic 9(4) comp-5.

01 bi-a.
   05 bi-a-sign pic s9(4) comp-5.
   05 bi-a-chunks pic 9(18) comp-5.
   05 bi-a-head usage pointer.
   05 bi-a-tail usage pointer.
01 bi-b.
   05 bi-b-sign pic s9(4) comp-5.
   05 bi-b-chunks pic 9(18) comp-5.
   05 bi-b-head usage pointer.
   05 bi-b-tail usage pointer.
01 bi-out.
   05 bi-out-sign pic s9(4) comp-5.
   05 bi-out-chunks pic 9(18) comp-5.
   05 bi-out-head usage pointer.
   05 bi-out-tail usage pointer.
01 bi-rem.
   05 bi-rem-sign pic s9(4) comp-5.
   05 bi-rem-chunks pic 9(18) comp-5.
   05 bi-rem-head usage pointer.
   05 bi-rem-tail usage pointer.

01 rank-op pic x.
01 rank-m binary-short unsigned.
01 rank-lengths.
   05 rank-length occurs 47 times binary-short unsigned.
01 rank-input.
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
01 rank-status binary-short unsigned.

01 word-validation.
   05 word-month occurs 47 times.
      10 word-count binary-long unsigned.
      10 first-position binary-long unsigned.
      10 last-position binary-long unsigned.
01 idx binary-long unsigned.
01 symbol-index binary-long signed.
01 total-days binary-long unsigned value 252.
01 expected-months binary-long unsigned value 3.
01 expected-month-length binary-short unsigned value 84.
01 expected-count-digits binary-long unsigned value 117.
01 expected-count-chunks binary-long unsigned value 13.
01 allocation-limit pic 9(18) comp-5 value 2000000.
01 peak-allocations pic 9(18) comp-5.
01 live-allocations pic 9(18) comp-5.
01 exported-chunks pic 9(18) comp-5.
01 exported-sign pic s9(4) comp-5.
01 fail-reason pic x(80).
01 boundary-size binary-long unsigned.
01 boundary-index binary-long unsigned.
01 boundary-expected binary-long unsigned.
01 boundary-phase binary-long unsigned.
01 rank-case pic 9.
01 expected-rank-chunks pic 9(18) comp-5.

procedure division.
main.
    initialize bi-a bi-b bi-out bi-rem
        rank-lengths rank-input rank-result rank-word-in rank-word-out
        word-validation
    move 3 to rank-m
    perform varying idx from 1 by 1 until idx > expected-months
        move expected-month-length to rank-length(idx)
    end-perform

    perform varying boundary-phase from 1 by 1
        until boundary-phase > 3
        evaluate boundary-phase
            when 1 move 1 to boundary-size
            when 2 move 13 to boundary-size
            when 3 move 1074 to boundary-size
        end-evaluate
        perform packed-boundary-test
    end-perform
    open input oracle-file
    if oracle-status not = "00"
        move "ORACLE_FILE_OPEN" to fail-reason
        perform abort-test
    end-if
    read oracle-file
        at end move 1 to oracle-eof
    end-read
    if oracle-eof = 1 or oracle-status not = "00"
        move "ORACLE_FILE_READ" to fail-reason
        perform abort-test
    end-if
    move spaces to svc-text
    move oracle-record to svc-text
    compute svc-len = function length(
        function trim(oracle-record trailing))
    move svc-len to oracle-digits
    close oracle-file
    if svc-len not = expected-count-digits
        move "ORACLE_DIGIT_COUNT" to fail-reason
        perform abort-test
    end-if

    move "HEAP-PEAK-RESET" to svc-op
    move 0 to svc-len svc-cmp svc-status
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0
        move "HEAP_PEAK_RESET" to fail-reason
        perform abort-test
    end-if

    move oracle-digits to svc-len
    move "INIT-TEXT" to svc-op
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0
        display "INIT_COUNT_BIGINT_STATUS=" svc-status
            " TEXT_LENGTH=" svc-len
        move "INIT_COUNT_BIGINT" to fail-reason
        perform abort-test
    end-if
    if bi-out-sign not = 1 or
       bi-out-chunks not = expected-count-chunks
        move "COUNT_BIGINT_SHAPE" to fail-reason
        perform abort-test
    end-if
    move bi-out-sign to bi-a-sign
    move bi-out-chunks to bi-a-chunks
    set bi-a-head to bi-out-head
    set bi-a-tail to bi-out-tail
    initialize bi-out

    move "EXPORT-CHUNKS" to svc-op
    move 0 to svc-len svc-cmp svc-status
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0
        move "EXPORT_CHUNKS" to fail-reason
        perform abort-test
    end-if
    if svc-len not = expected-count-chunks or svc-cmp not = 1
        move "EXPORT_CHUNKS_SHAPE" to fail-reason
        perform abort-test
    end-if
    move svc-len to exported-chunks
    move svc-cmp to exported-sign

    move "IMPORT-CHUNKS" to svc-op
    move exported-chunks to svc-len
    move 0 to svc-cmp svc-status
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0
        move "IMPORT_CHUNKS" to fail-reason
        perform abort-test
    end-if
    if bi-out-sign not = exported-sign or
       bi-out-chunks not = exported-chunks
        move "IMPORT_CHUNKS_SHAPE" to fail-reason
        perform abort-test
    end-if
    move bi-out-sign to bi-b-sign
    move bi-out-chunks to bi-b-chunks
    set bi-b-head to bi-out-head
    set bi-b-tail to bi-out-tail

    move "CMP" to svc-op
    move 0 to svc-cmp svc-status
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0 or svc-cmp not = 0
        move "EXPORT_IMPORT_VALUE_MISMATCH" to fail-reason
        perform abort-test
    end-if
    display "DIRECT_EXPORT_IMPORT_PASS CHUNKS=" exported-chunks

    move "FREE-A" to svc-op
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-b bi-a bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0
        move "FREE_IMPORTED_HANDLE" to fail-reason
        perform abort-test
    end-if
    initialize bi-out bi-b

    move 1 to rank-case
    move expected-count-chunks to expected-rank-chunks
    perform check-rank-case

    initialize bi-a bi-b bi-out bi-rem
    move "2" to svc-text
    move 1 to svc-len
    move "INIT-TEXT" to svc-op
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0 or bi-out-sign not = 1 or
        bi-out-chunks not = 1
        move "INIT_LOW_RANK" to fail-reason perform abort-test
    end-if
    move bi-out to bi-a
    initialize bi-out
    move 2 to rank-case
    move 1 to expected-rank-chunks
    perform check-rank-case

    move "HEAP-LIVE" to svc-op
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0
        move "HEAP_LIVE_QUERY" to fail-reason
        perform abort-test
    end-if
    move svc-len to live-allocations
    if live-allocations not = 0
        move "HEAP_LIVE_NONZERO" to fail-reason
        perform abort-test
    end-if

    move "HEAP-PEAK" to svc-op
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0
        move "HEAP_PEAK_QUERY" to fail-reason
        perform abort-test
    end-if
    move svc-len to peak-allocations
    if peak-allocations > allocation-limit
        move "HEAP_PEAK_OVER_2000000" to fail-reason
        perform abort-test
    end-if

    display "BIGINT_HEAP_LIVE=" live-allocations
    display "BIGINT_HEAP_PEAK=" peak-allocations
    display "NATIVE_SMOKE_PASS"
    move 0 to return-code
    goback.

check-rank-case.
    initialize word-validation rank-word-in rank-word-out rank-result
    display "RANK_CASE " rank-case
    move bi-a-sign to rank-in-sign
    move bi-a-chunks to rank-in-chunks
    set rank-in-head to bi-a-head
    set rank-in-tail to bi-a-tail

    move "U" to rank-op
    call "CALENDAR-WEAVING-RANK" using
        rank-op rank-m rank-lengths rank-input
        rank-word-in rank-result rank-word-out rank-status
    if rank-status not = 0
        display "UNRANK_STATUS_CODE=" rank-status
        move "UNRANK_STATUS" to fail-reason
        perform abort-test
    end-if
    if rank-result-sign not = 0 or rank-result-chunks not = 0 or
       rank-result-head not = null or rank-result-tail not = null
        move "UNRANK_UNEXPECTED_RESULT_HANDLE" to fail-reason
        perform abort-test
    end-if
    perform validate-word
    display "UNRANK_WORD_VALIDATION_PASS MONTHS=3 DAYS=252"
    perform varying idx from 1 by 1 until idx > total-days
        display "WORD_SYMBOL " rank-case " " idx " " rank-out-symbol(idx)
    end-perform

    move rank-word-out to rank-word-in
    initialize rank-word-out
    move "R" to rank-op
    call "CALENDAR-WEAVING-RANK" using
        rank-op rank-m rank-lengths rank-input
        rank-word-in rank-result rank-word-out rank-status
    if rank-status not = 0
        display "RANK_STATUS_CODE=" rank-status
        move "RANK_STATUS" to fail-reason
        perform abort-test
    end-if
    if rank-result-sign not = 1 or
       rank-result-chunks not = expected-rank-chunks
        move "RANK_RESULT_SHAPE" to fail-reason
        perform abort-test
    end-if

    move rank-result-sign to bi-b-sign
    move rank-result-chunks to bi-b-chunks
    set bi-b-head to rank-result-head
    set bi-b-tail to rank-result-tail
    move "CMP" to svc-op
    move 0 to svc-cmp svc-status
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0 or svc-cmp not = 0
        move "RANK_UNRANK_ROUNDTRIP_MISMATCH" to fail-reason
        perform abort-test
    end-if
    display "RANK_UNRANK_ROUNDTRIP_PASS CASE=" rank-case

    move "FREE-A" to svc-op
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-b bi-a bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0
        move "FREE_RANK_RESULT" to fail-reason
        perform abort-test
    end-if
    initialize rank-result bi-b

    move "FREE-A" to svc-op
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0
        move "FREE_ORACLE_COUNT" to fail-reason
        perform abort-test
    end-if
    initialize rank-input.

packed-boundary-test.
    initialize bi-a bi-b bi-out bi-rem
    perform varying boundary-index from 1 by 1
        until boundary-index > boundary-size
        compute boundary-expected = function mod(
            boundary-index * 7919 + 1234567, 1000000000)
        if boundary-index = 1 move 1 to boundary-expected end-if
        if boundary-index = boundary-size and boundary-size > 1
            move 999999999 to boundary-expected
        end-if
        move boundary-expected to svc-chunk(boundary-index)
    end-perform
    move "IMPORT-CHUNKS" to svc-op
    move boundary-size to svc-len
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0 or bi-out-sign not = 1 or
        bi-out-chunks not = boundary-size
        move "BOUNDARY_IMPORT" to fail-reason perform abort-test
    end-if
    move bi-out to bi-a
    initialize bi-out
    move spaces to svc-text
    move "EXPORT-CHUNKS" to svc-op
    move 0 to svc-len
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0 or svc-len not = boundary-size or
        svc-cmp not = 1
        move "BOUNDARY_EXPORT" to fail-reason perform abort-test
    end-if
    perform varying boundary-index from 1 by 1
        until boundary-index > boundary-size
        compute boundary-expected = function mod(
            boundary-index * 7919 + 1234567, 1000000000)
        if boundary-index = 1 move 1 to boundary-expected end-if
        if boundary-index = boundary-size and boundary-size > 1
            move 999999999 to boundary-expected
        end-if
        if svc-chunk(boundary-index) not = boundary-expected
            move "BOUNDARY_CHUNK_VALUE" to fail-reason
            perform abort-test
        end-if
    end-perform
    move "IMPORT-CHUNKS" to svc-op
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0 or bi-out-sign not = 1 or
        bi-out-chunks not = boundary-size
        move "BOUNDARY_REIMPORT" to fail-reason perform abort-test
    end-if
    move bi-out to bi-b
    initialize bi-out
    move "CMP" to svc-op
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0 or svc-cmp not = 0
        move "BOUNDARY_CMP" to fail-reason perform abort-test
    end-if
    move "FREE-A" to svc-op
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0
        move "BOUNDARY_FREE_A" to fail-reason perform abort-test
    end-if
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-b bi-a bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0
        move "BOUNDARY_FREE_B" to fail-reason perform abort-test
    end-if
    move "HEAP-LIVE" to svc-op
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0 or svc-len not = 0
        move "BOUNDARY_HEAP_LIVE" to fail-reason
        perform abort-test
    end-if
    move "HEAP-PEAK" to svc-op
    call "BIG-INTEGER-SERVICE" using
        svc-op svc-text svc-len bi-a bi-b bi-out bi-rem
        svc-cmp svc-status
    if svc-status not = 0 or svc-len > allocation-limit
        move "BOUNDARY_HEAP_PEAK" to fail-reason
        perform abort-test
    end-if
    display "BOUNDARY_EXPORT_IMPORT_PASS CHUNKS=" boundary-size
        " PEAK=" svc-len.

validate-word.
    perform varying idx from 1 by 1 until idx > total-days
        move rank-out-symbol(idx) to symbol-index
        if symbol-index < 1 or symbol-index > expected-months
            move "WORD_SYMBOL_RANGE" to fail-reason
            perform abort-test
        end-if
        add 1 to word-count(symbol-index)
        if first-position(symbol-index) = 0
            move idx to first-position(symbol-index)
        end-if
        move idx to last-position(symbol-index)
    end-perform
    perform varying idx from total-days by 1
        until idx >= 5778
        if rank-out-symbol(idx + 1) not = 0
            move "WORD_PADDING_NONZERO" to fail-reason
            perform abort-test
        end-if
    end-perform
    perform varying idx from 1 by 1 until idx > expected-months
        if word-count(idx) not = expected-month-length
            move "WORD_MONTH_MULTIPLICITY" to fail-reason
            perform abort-test
        end-if
        if idx > 1
            if first-position(idx - 1) >= first-position(idx) or
               last-position(idx - 1) >= last-position(idx)
                move "WORD_FIRST_LAST_ORDER" to fail-reason
                perform abort-test
            end-if
        end-if
    end-perform.

abort-test.
    display "NATIVE_SMOKE_FAIL=" function trim(fail-reason)
    move 1 to return-code
    stop run.
