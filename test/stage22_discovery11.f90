program stage22_discovery11
  use discovery11_order_memory, only: OrderMemory, ORDER_SOURCE_DROP, &
      ORDER_SOURCE_POST_STIR, resetOrderMemory, writeOrderMemory, &
      nextBowlFromOrderMemory, inspectOrderMemory
  implicit none
  integer, parameter :: EXPECTED_A(3) = [4, 5, 6], EXPECTED_B(3) = [1, 2, 3]
  type(OrderMemory) :: memory, guard

  call runFixture(1, memory, EXPECTED_A)
  call runFixture(2, memory, EXPECTED_B)
  call runControls(guard)
  print '(A)', 'STAGE22_DISCOVERY11_EXPECTED_RED_CONFIRMED'

contains

  subroutine runFixture(fixture, memory, expected_red)
    integer, intent(in) :: fixture, expected_red(3)
    type(OrderMemory), intent(inout) :: memory
    integer :: i, stir, rank0, order(6), latch(6), last_post(6)
    integer :: status, drops, post_stirs, writes, last_source, last_index
    integer :: queried_id, correct_next, legacy_next, red_count, red_positions(6)
    logical :: initialized

    call resetOrderMemory(memory)
    red_positions = 0
    red_count = 0
    do i = 1, 46
      rank0 = dropRank(fixture, i)
      call unrankLexicographic(rank0, order)
      call writeOrderMemory(memory, order, ORDER_SOURCE_DROP, i, status)
      if (status /= 0) error stop 'drop order write rejected'
      if (i == 46) latch = order
    end do

    call inspectOrderMemory(memory, order, drops, post_stirs, writes, &
        last_source, last_index, initialized)
    if (.not. initialized .or. drops /= 46 .or. post_stirs /= 0 .or. writes /= 46) then
      error stop 'drop lifecycle counters mismatch'
    end if
    if (last_source /= ORDER_SOURCE_DROP .or. last_index /= 46) error stop 'DROP_46 metadata mismatch'
    if (any(order /= latch)) error stop 'memory changed before post-stirs'
    call emitOrder('LATCH', fixture, dropRank(fixture, 46), latch)

    do stir = 1, 12
      rank0 = postStirRank(fixture, stir)
      call unrankLexicographic(rank0, order)
      call writeOrderMemory(memory, order, ORDER_SOURCE_POST_STIR, stir, status)
      if (status /= 0) error stop 'post-stir order write rejected'
      last_post = order
    end do

    call inspectOrderMemory(memory, order, drops, post_stirs, writes, &
        last_source, last_index, initialized)
    if (.not. initialized .or. drops /= 46 .or. post_stirs /= 12 .or. writes /= 58) then
      error stop '58-write lifecycle mismatch'
    end if
    if (last_source /= ORDER_SOURCE_POST_STIR .or. last_index /= 12) error stop 'final source is not STIR_12'
    if (any(order /= last_post)) error stop 'shared memory did not retain STIR_12'
    call emitMemory(fixture, last_source, last_index, order)

    do queried_id = 1, 6
      correct_next = successor(latch, queried_id)
      call nextBowlFromOrderMemory(memory, queried_id, legacy_next, status)
      if (status /= 0) error stop 'legacy next-bowl query failed'
      if (correct_next /= legacy_next) then
        red_count = red_count + 1
        red_positions(red_count) = queried_id
      end if
      call emitQuery(fixture, queried_id, correct_next, legacy_next)
    end do
    if (red_count /= 3) error stop 'unexpected EXPECTED_RED count'
    if (any(red_positions(1:3) /= expected_red)) error stop 'unexpected EXPECTED_RED positions'
    write(*, '("SUMMARY|",I0,"|DROP_WRITES|46|POST_STIR_WRITES|12|TOTAL_WRITES|58|LAST_SOURCE|STIR_12|RED_COUNT|3|RED_POSITIONS|",I0,",",I0,",",I0)') &
        fixture, red_positions(1), red_positions(2), red_positions(3)
  end subroutine runFixture

  subroutine runControls(memory)
    type(OrderMemory), intent(inout) :: memory
    type(OrderMemory) :: early
    integer :: valid(6), duplicate(6), order_out(6), status, next_id
    integer :: drops, post_stirs, writes, last_source, last_index
    logical :: initialized

    call resetOrderMemory(memory)
    valid = [1, 2, 3, 4, 5, 6]
    duplicate = [1, 2, 3, 4, 5, 5]
    call writeOrderMemory(memory, valid, ORDER_SOURCE_DROP, 1, status)
    if (status /= 0) error stop 'control setup failed'

    call writeOrderMemory(memory, duplicate, ORDER_SOURCE_DROP, 2, status)
    if (status /= 2) error stop 'duplicate permutation was not rejected'
    call assertGuardState(memory, valid)
    print '(A)', 'CONTROL|DUPLICATE_ORDER|STATUS|2|UNCHANGED|1'

    call writeOrderMemory(memory, valid, ORDER_SOURCE_DROP, 3, status)
    if (status /= 3) error stop 'out-of-sequence drop was not rejected'
    call assertGuardState(memory, valid)
    print '(A)', 'CONTROL|OUT_OF_SEQUENCE|STATUS|3|UNCHANGED|1'

    call writeOrderMemory(memory, valid, 9, 1, status)
    if (status /= 1) error stop 'invalid source was not rejected'
    call assertGuardState(memory, valid)
    print '(A)', 'CONTROL|INVALID_SOURCE|STATUS|1|UNCHANGED|1'

    call nextBowlFromOrderMemory(memory, 0, next_id, status)
    if (status /= 4 .or. next_id /= 0) error stop 'lower invalid query id was not rejected'
    call assertGuardState(memory, valid)
    print '(A)', 'CONTROL|INVALID_QUERY_LOW|STATUS|4|NEXT|0|UNCHANGED|1'

    call nextBowlFromOrderMemory(memory, 7, next_id, status)
    if (status /= 4 .or. next_id /= 0) error stop 'upper invalid query id was not rejected'
    call assertGuardState(memory, valid)
    print '(A)', 'CONTROL|INVALID_QUERY_HIGH|STATUS|4|NEXT|0|UNCHANGED|1'

    call resetOrderMemory(early)
    call writeOrderMemory(early, valid, ORDER_SOURCE_POST_STIR, 1, status)
    if (status /= 3) error stop 'early post-stir was not rejected'
    call inspectOrderMemory(early, order_out, drops, post_stirs, writes, &
        last_source, last_index, initialized)
    if (initialized .or. any(order_out /= 0) .or. drops /= 0 .or. post_stirs /= 0 .or. writes /= 0) then
      error stop 'early post-stir rejection mutated empty state'
    end if
    if (last_source /= 0 .or. last_index /= 0) error stop 'early post-stir changed metadata'
    print '(A)', 'CONTROL|EARLY_POST_STIR|STATUS|3|UNCHANGED|1'
  end subroutine runControls

  subroutine assertGuardState(memory, expected_order)
    type(OrderMemory), intent(in) :: memory
    integer, intent(in) :: expected_order(6)
    integer :: order_out(6), drops, post_stirs, writes, last_source, last_index
    logical :: initialized
    call inspectOrderMemory(memory, order_out, drops, post_stirs, writes, &
        last_source, last_index, initialized)
    if (.not. initialized .or. any(order_out /= expected_order)) error stop 'guard order mutated'
    if (drops /= 1 .or. post_stirs /= 0 .or. writes /= 1) error stop 'guard counters mutated'
    if (last_source /= ORDER_SOURCE_DROP .or. last_index /= 1) error stop 'guard metadata mutated'
  end subroutine assertGuardState

  integer function dropRank(fixture, round) result(rank0)
    integer, intent(in) :: fixture, round
    if (fixture == 1) then
      if (round == 46) then
        rank0 = 0
      else
        rank0 = modulo(37 * round + 11, 720)
      end if
    else
      if (round == 46) then
        rank0 = 719
      else
        rank0 = modulo(97 * round + 17, 720)
      end if
    end if
  end function dropRank

  integer function postStirRank(fixture, stir) result(rank0)
    integer, intent(in) :: fixture, stir
    if (fixture == 1) then
      if (stir == 12) then
        rank0 = 1
      else
        rank0 = modulo(53 * stir + 101, 720)
      end if
    else
      if (stir == 12) then
        rank0 = 23
      else
        rank0 = modulo(131 * stir + 5, 720)
      end if
    end if
  end function postStirRank

  subroutine unrankLexicographic(rank_in, order_out)
    integer, intent(in) :: rank_in
    integer, intent(out) :: order_out(6)
    integer, parameter :: factorial(6) = [120, 24, 6, 2, 1, 1]
    integer :: available(6), remaining_rank, digit, position, j
    if (rank_in < 0 .or. rank_in > 719) error stop 'rank outside 0..719'
    available = [1, 2, 3, 4, 5, 6]
    remaining_rank = rank_in
    do position = 1, 6
      digit = remaining_rank / factorial(position)
      remaining_rank = modulo(remaining_rank, factorial(position))
      order_out(position) = available(digit + 1)
      do j = digit + 1, 5
        available(j) = available(j + 1)
      end do
    end do
  end subroutine unrankLexicographic

  integer function successor(order_in, queried_id) result(next_id)
    integer, intent(in) :: order_in(6), queried_id
    integer :: position
    do position = 1, 6
      if (order_in(position) == queried_id) then
        next_id = order_in(modulo(position, 6) + 1)
        return
      end if
    end do
    error stop 'queried ID absent from permutation'
  end function successor

  subroutine emitOrder(tag, fixture, rank0, order_in)
    character(len=*), intent(in) :: tag
    integer, intent(in) :: fixture, rank0, order_in(6)
    integer :: k
    write(*, '(A,"|",I0,"|",I0)', advance='no') tag, fixture, rank0
    do k = 1, 6
      write(*, '("|",I0)', advance='no') order_in(k)
    end do
    write(*, '(A)') ''
  end subroutine emitOrder

  subroutine emitMemory(fixture, last_source, last_index, order_in)
    integer, intent(in) :: fixture, last_source, last_index, order_in(6)
    integer :: k
    write(*, '("MEMORY|",I0,"|46|12|58|",I0,"|",I0)', advance='no') &
        fixture, last_source, last_index
    do k = 1, 6
      write(*, '("|",I0)', advance='no') order_in(k)
    end do
    write(*, '(A)') ''
  end subroutine emitMemory

  subroutine emitQuery(fixture, queried_id, correct_next, legacy_next)
    integer, intent(in) :: fixture, queried_id, correct_next, legacy_next
    integer :: match
    match = 1
    if (correct_next /= legacy_next) match = 0
    write(*, '("QUERY|",I0,"|",I0,"|",I0,"|",I0,"|",I0)') &
        fixture, queried_id, correct_next, legacy_next, match
  end subroutine emitQuery

end program stage22_discovery11
