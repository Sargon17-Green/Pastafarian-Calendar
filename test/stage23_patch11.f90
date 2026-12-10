program stage23_patch11
  use discovery11_order_memory, only: OrderMemory, ORDER_SOURCE_DROP, &
      ORDER_SOURCE_POST_STIR, resetOrderMemory, writeOrderMemory, &
      nextBowlFromOrderMemory
  use patch11_order46_latch, only: Patch11OrderMemory, resetPatch11OrderMemory, &
      writePatch11OrderMemory, nextBowlFromPatch11OrderMemory, inspectPatch11OrderMemory
  implicit none
  integer, parameter :: EXPECTED_A(3) = [4, 5, 6], EXPECTED_B(3) = [1, 2, 3]
  type(Patch11OrderMemory) :: patched
  type(OrderMemory) :: legacy

  call runFixture(1, patched, legacy, EXPECTED_A)
  call runFixture(2, patched, legacy, EXPECTED_B)
  call runControls(patched)
  print '(A)', 'STAGE23_PATCH11_LATCH_GATE_PASS'

contains

  subroutine runFixture(fixture, patched, legacy, expected_red)
    integer, intent(in) :: fixture, expected_red(3)
    type(Patch11OrderMemory), intent(inout) :: patched
    type(OrderMemory), intent(inout) :: legacy
    integer :: i, stir, rank0, order(6), latch(6), current(6), last_post(6)
    integer :: status_p, status_l, status, drops, post_stirs, writes
    integer :: last_source, last_index, queried_id
    integer :: patch_matches, final_red_count, final_red(6), red_positions(3)
    logical :: has_latch, initialized

    call resetPatch11OrderMemory(patched)
    call resetOrderMemory(legacy)
    patch_matches = 0
    final_red_count = 0
    final_red = 0

    do i = 1, 46
      rank0 = dropRank(fixture, i)
      call unrankLexicographic(rank0, order)
      call writePatch11OrderMemory(patched, order, ORDER_SOURCE_DROP, i, status_p)
      call writeOrderMemory(legacy, order, ORDER_SOURCE_DROP, i, status_l)
      if (status_p /= 0 .or. status_l /= 0) error stop 'DROP write rejected'
      if (i == 46) latch = order
    end do

    call assertState(patched, latch, latch, 46, 0, 46, ORDER_SOURCE_DROP, 46)
    call emitState(fixture, 0, patched)

    do queried_id = 1, 6
      call compareQuery(fixture, 0, queried_id, latch, patched, legacy, &
          patch_matches, final_red_count, final_red)
    end do

    ! A repeated DROP_46 is rejected by the unchanged legacy sequencer.
    call writePatch11OrderMemory(patched, latch, ORDER_SOURCE_DROP, 46, status)
    if (status /= 3) error stop 'duplicate DROP_46 was not rejected'
    call assertState(patched, latch, latch, 46, 0, 46, ORDER_SOURCE_DROP, 46)
    print '(A)', 'CONTROL|DUPLICATE_DROP46|3|0|1|1'

    do stir = 1, 12
      rank0 = postStirRank(fixture, stir)
      call unrankLexicographic(rank0, order)
      call writePatch11OrderMemory(patched, order, ORDER_SOURCE_POST_STIR, stir, status_p)
      call writeOrderMemory(legacy, order, ORDER_SOURCE_POST_STIR, stir, status_l)
      if (status_p /= 0 .or. status_l /= 0) error stop 'post-stir write rejected'
      last_post = order

      call inspectPatch11OrderMemory(patched, current, has_latch, order, drops, &
          post_stirs, writes, last_source, last_index, initialized)
      if (.not. has_latch .or. any(current /= latch)) error stop 'DROP_46 latch changed'
      if (any(order /= last_post)) error stop 'legacy current order did not advance'
      if (drops /= 46 .or. post_stirs /= stir .or. writes /= 46 + stir) then
        error stop 'post-stir counters mismatch'
      end if
      if (last_source /= ORDER_SOURCE_POST_STIR .or. last_index /= stir) then
        error stop 'post-stir metadata mismatch'
      end if
      if (.not. initialized) error stop 'legacy memory unexpectedly uninitialized'
      call emitState(fixture, stir, patched)

      do queried_id = 1, 6
        call compareQuery(fixture, stir, queried_id, latch, patched, legacy, &
            patch_matches, final_red_count, final_red)
      end do
    end do

    if (patch_matches /= 78) error stop 'not all 78 patched queries matched'
    if (final_red_count /= 3) error stop 'unexpected final legacy divergence count'
    if (any(final_red(1:3) /= expected_red)) error stop 'unexpected final legacy divergence IDs'
    red_positions = expected_red
    write(*, '("SUMMARY|",I0,"|PATCHED_MATCHES|78|FINAL_LEGACY_RED|3|FINAL_RED_POSITIONS|",I0,",",I0,",",I0)') &
        fixture, red_positions(1), red_positions(2), red_positions(3)
  end subroutine runFixture

  subroutine compareQuery(fixture, stage, queried_id, latch, patched, legacy, &
      patch_matches, final_red_count, final_red)
    integer, intent(in) :: fixture, stage, queried_id, latch(6)
    type(Patch11OrderMemory), intent(in) :: patched
    type(OrderMemory), intent(in) :: legacy
    integer, intent(inout) :: patch_matches, final_red_count, final_red(6)
    integer :: expected_next, patched_next, legacy_next, patch_status, legacy_status

    expected_next = successor(latch, queried_id)
    call nextBowlFromPatch11OrderMemory(patched, queried_id, patched_next, patch_status)
    call nextBowlFromOrderMemory(legacy, queried_id, legacy_next, legacy_status)
    if (patch_status /= 0 .or. legacy_status /= 0) error stop 'query rejected'
    if (patched_next /= expected_next) error stop 'patched query did not use DROP_46 latch'
    patch_matches = patch_matches + 1
    if (stage == 12 .and. legacy_next /= expected_next) then
      final_red_count = final_red_count + 1
      final_red(final_red_count) = queried_id
    end if
    write(*, '("QUERY|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0)') &
        fixture, stage, queried_id, expected_next, patched_next, legacy_next, &
        patch_status, legacy_status, merge(1, 0, patched_next == expected_next), &
        merge(1, 0, legacy_next == expected_next)
  end subroutine compareQuery

  subroutine assertState(memory, expected_latch, expected_current, expected_drops, &
      expected_post, expected_total, expected_source, expected_index)
    type(Patch11OrderMemory), intent(in) :: memory
    integer, intent(in) :: expected_latch(6), expected_current(6)
    integer, intent(in) :: expected_drops, expected_post, expected_total
    integer, intent(in) :: expected_source, expected_index
    integer :: latch(6), current(6), drops, post_stirs, writes, last_source, last_index
    logical :: has_latch, initialized
    call inspectPatch11OrderMemory(memory, latch, has_latch, current, drops, &
        post_stirs, writes, last_source, last_index, initialized)
    if (.not. has_latch .or. .not. initialized) error stop 'expected initialized latch'
    if (any(latch /= expected_latch) .or. any(current /= expected_current)) error stop 'order state mismatch'
    if (drops /= expected_drops .or. post_stirs /= expected_post .or. writes /= expected_total) then
      error stop 'write count mismatch'
    end if
    if (last_source /= expected_source .or. last_index /= expected_index) error stop 'last write metadata mismatch'
  end subroutine assertState

  subroutine emitState(fixture, stage, memory)
    integer, intent(in) :: fixture, stage
    type(Patch11OrderMemory), intent(in) :: memory
    integer :: latch(6), current(6), drops, post_stirs, writes, last_source, last_index, k
    logical :: has_latch, initialized
    call inspectPatch11OrderMemory(memory, latch, has_latch, current, drops, &
        post_stirs, writes, last_source, last_index, initialized)
    write(*, '("STATE|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0)', advance='no') &
        fixture, stage, drops, post_stirs, writes, last_source, last_index, &
        merge(1, 0, has_latch), merge(1, 0, initialized)
    do k = 1, 6
      write(*, '("|",I0)', advance='no') latch(k)
    end do
    do k = 1, 6
      write(*, '("|",I0)', advance='no') current(k)
    end do
    write(*, '(A)') ''
  end subroutine emitState

  subroutine runControls(memory)
    type(Patch11OrderMemory), intent(inout) :: memory
    integer :: valid(6), duplicate(6), next_id, status
    call resetPatch11OrderMemory(memory)
    valid = [1, 2, 3, 4, 5, 6]
    duplicate = [1, 2, 3, 4, 5, 5]

    call nextBowlFromPatch11OrderMemory(memory, 1, next_id, status)
    if (status /= 4 .or. next_id /= 0) error stop 'pre-latch query was not rejected'
    call emitControl('PRE_LATCH_QUERY', status, next_id, .false., .true.)

    call writePatch11OrderMemory(memory, valid, 9, 1, status)
    if (status /= 1) error stop 'invalid source was not rejected'
    call assertEmpty(memory)
    call emitControl('INVALID_SOURCE', status, 0, .false., .true.)

    call writePatch11OrderMemory(memory, duplicate, ORDER_SOURCE_DROP, 1, status)
    if (status /= 2) error stop 'invalid permutation was not rejected'
    call assertEmpty(memory)
    call emitControl('INVALID_PERMUTATION', status, 0, .false., .true.)

    call writePatch11OrderMemory(memory, valid, ORDER_SOURCE_DROP, 2, status)
    if (status /= 3) error stop 'out-of-sequence drop was not rejected'
    call assertEmpty(memory)
    call emitControl('OUT_OF_SEQUENCE_DROP', status, 0, .false., .true.)

    call writePatch11OrderMemory(memory, valid, ORDER_SOURCE_POST_STIR, 1, status)
    if (status /= 3) error stop 'early post-stir was not rejected'
    call assertEmpty(memory)
    call emitControl('EARLY_POST_STIR', status, 0, .false., .true.)

    call nextBowlFromPatch11OrderMemory(memory, 0, next_id, status)
    if (status /= 4 .or. next_id /= 0) error stop 'lower invalid query was not rejected'
    call assertEmpty(memory)
    call emitControl('INVALID_QUERY_LOW', status, next_id, .false., .true.)

    call nextBowlFromPatch11OrderMemory(memory, 7, next_id, status)
    if (status /= 4 .or. next_id /= 0) error stop 'upper invalid query was not rejected'
    call assertEmpty(memory)
    call emitControl('INVALID_QUERY_HIGH', status, next_id, .false., .true.)

    call writePatch11OrderMemory(memory, valid, ORDER_SOURCE_DROP, 1, status)
    if (status /= 0) error stop 'reset-control setup failed'
    call resetPatch11OrderMemory(memory)
    call nextBowlFromPatch11OrderMemory(memory, 1, next_id, status)
    if (status /= 4 .or. next_id /= 0) error stop 'reset did not clear latch'
    call assertEmpty(memory)
    call emitControl('RESET_CLEARS_LATCH', status, next_id, .false., .true.)
  end subroutine runControls

  subroutine assertEmpty(memory)
    type(Patch11OrderMemory), intent(in) :: memory
    integer :: latch(6), current(6), drops, post_stirs, writes, last_source, last_index
    logical :: has_latch, initialized
    call inspectPatch11OrderMemory(memory, latch, has_latch, current, drops, &
        post_stirs, writes, last_source, last_index, initialized)
    if (has_latch .or. initialized) error stop 'empty state unexpectedly initialized'
    if (any(latch /= 0) .or. any(current /= 0)) error stop 'empty order state mutated'
    if (drops /= 0 .or. post_stirs /= 0 .or. writes /= 0) error stop 'empty counters mutated'
    if (last_source /= 0 .or. last_index /= 0) error stop 'empty metadata mutated'
  end subroutine assertEmpty

  subroutine emitControl(name, status, next_id, has_latch, unchanged)
    character(len=*), intent(in) :: name
    integer, intent(in) :: status, next_id
    logical, intent(in) :: has_latch, unchanged
    write(*, '("CONTROL|",A,"|",I0,"|",I0,"|",I0,"|",I0)') &
        name, status, next_id, merge(1, 0, has_latch), merge(1, 0, unchanged)
  end subroutine emitControl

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

end program stage23_patch11
