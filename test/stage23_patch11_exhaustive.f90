program stage23_patch11_exhaustive
  use discovery11_order_memory, only: OrderMemory, ORDER_SOURCE_DROP, &
      ORDER_SOURCE_POST_STIR, resetOrderMemory, writeOrderMemory, nextBowlFromOrderMemory
  use patch11_order46_latch, only: Patch11OrderMemory, resetPatch11OrderMemory, &
      writePatch11OrderMemory, nextBowlFromPatch11OrderMemory, inspectPatch11OrderMemory
  implicit none
  integer :: rank0, i, stir, order(6), latch(6), base(6)
  integer :: status_p, status_l, next_id
  integer :: controls, patched_matches, legacy_divergences
  integer :: latch_out(6), current_out(6), drops, post_stirs, writes, last_source, last_index
  logical :: has_latch, initialized
  type(Patch11OrderMemory) :: patched
  type(OrderMemory) :: legacy

  patched_matches = 0
  legacy_divergences = 0
  controls = 0

  do rank0 = 0, 719
    call resetPatch11OrderMemory(patched)
    call resetOrderMemory(legacy)

    call nextBowlFromPatch11OrderMemory(patched, 1, next_id, status_p)
    call require(status_p == 4 .and. next_id == 0, 'pre-latch query')
    call emitControl(rank0, 'PRE_LATCH_QUERY', status_p, next_id, .false., .true.)
    controls = controls + 1

    order = [1, 2, 3, 4, 5, 6]
    call writePatch11OrderMemory(patched, order, 9, 1, status_p)
    call require(status_p == 1, 'invalid source')
    call assertEmpty(patched)
    call emitControl(rank0, 'INVALID_SOURCE', status_p, 0, .false., .true.)
    controls = controls + 1

    order = [1, 2, 3, 4, 5, 5]
    call writePatch11OrderMemory(patched, order, ORDER_SOURCE_DROP, 1, status_p)
    call require(status_p == 2, 'invalid permutation')
    call assertEmpty(patched)
    call emitControl(rank0, 'INVALID_PERMUTATION', status_p, 0, .false., .true.)
    controls = controls + 1

    order = [1, 2, 3, 4, 5, 6]
    call writePatch11OrderMemory(patched, order, ORDER_SOURCE_DROP, 2, status_p)
    call require(status_p == 3, 'out-of-sequence drop')
    call assertEmpty(patched)
    call emitControl(rank0, 'OUT_OF_SEQUENCE_DROP', status_p, 0, .false., .true.)
    controls = controls + 1

    call writePatch11OrderMemory(patched, order, ORDER_SOURCE_POST_STIR, 1, status_p)
    call require(status_p == 3, 'early post-stir')
    call assertEmpty(patched)
    call emitControl(rank0, 'EARLY_POST_STIR', status_p, 0, .false., .true.)
    controls = controls + 1

    call nextBowlFromPatch11OrderMemory(patched, 0, next_id, status_p)
    call require(status_p == 4 .and. next_id == 0, 'invalid query low')
    call assertEmpty(patched)
    call emitControl(rank0, 'INVALID_QUERY_LOW', status_p, next_id, .false., .true.)
    controls = controls + 1

    call nextBowlFromPatch11OrderMemory(patched, 7, next_id, status_p)
    call require(status_p == 4 .and. next_id == 0, 'invalid query high')
    call assertEmpty(patched)
    call emitControl(rank0, 'INVALID_QUERY_HIGH', status_p, next_id, .false., .true.)
    controls = controls + 1

    ! The selected DROP_46 order is the rank being exhaustively covered.
    do i = 1, 46
      if (i == 46) then
        call unrankLexicographic(rank0, latch)
        order = latch
      else
        call unrankLexicographic(modulo(rank0 + 37 * i + 11, 720), order)
      end if
      call writePatch11OrderMemory(patched, order, ORDER_SOURCE_DROP, i, status_p)
      call writeOrderMemory(legacy, order, ORDER_SOURCE_DROP, i, status_l)
      call require(status_p == 0 .and. status_l == 0, 'drop write')
    end do

    call assertPatchState(patched, latch, latch, 46, 0, 46, ORDER_SOURCE_DROP, 46)
    call emitQueries(rank0, 0, latch, patched, legacy, patched_matches, legacy_divergences)

    call writePatch11OrderMemory(patched, latch, ORDER_SOURCE_DROP, 46, status_p)
    call require(status_p == 3, 'duplicate DROP_46')
    call assertPatchState(patched, latch, latch, 46, 0, 46, ORDER_SOURCE_DROP, 46)
    call emitControl(rank0, 'DUPLICATE_DROP46', status_p, 0, .true., .true.)
    controls = controls + 1

    base = latch(6:1:-1)
    do stir = 1, 12
      call rotateOrder(base, stir - 1, order)
      call writePatch11OrderMemory(patched, order, ORDER_SOURCE_POST_STIR, stir, status_p)
      call writeOrderMemory(legacy, order, ORDER_SOURCE_POST_STIR, stir, status_l)
      call require(status_p == 0 .and. status_l == 0, 'post-stir write')

      call inspectPatch11OrderMemory(patched, latch_out, has_latch, current_out, drops, &
          post_stirs, writes, last_source, last_index, initialized)
      if (.not. has_latch .or. .not. initialized) error stop 'latch disappeared'
      if (any(latch_out /= latch)) error stop 'latch was overwritten'
      if (any(current_out /= order)) error stop 'legacy order not updated'
      if (drops /= 46 .or. post_stirs /= stir .or. writes /= 46 + stir) error stop 'lifecycle counters'
      if (last_source /= ORDER_SOURCE_POST_STIR .or. last_index /= stir) error stop 'last write metadata'

      if (stir == 1) then
        call writePatch11OrderMemory(patched, order, ORDER_SOURCE_POST_STIR, 3, status_p)
        call require(status_p == 3, 'out-of-sequence post-stir')
        call assertPatchState(patched, latch, order, 46, 1, 47, ORDER_SOURCE_POST_STIR, 1)
        call emitControl(rank0, 'OUT_OF_SEQUENCE_POST_STIR', status_p, 0, .true., .true.)
        controls = controls + 1
      end if

      call emitQueries(rank0, stir, latch, patched, legacy, patched_matches, legacy_divergences)
    end do

    call resetPatch11OrderMemory(patched)
    call nextBowlFromPatch11OrderMemory(patched, 1, next_id, status_p)
    call require(status_p == 4 .and. next_id == 0, 'reset clears latch')
    call assertEmpty(patched)
    call emitControl(rank0, 'RESET_CLEARS_LATCH', status_p, next_id, .false., .true.)
    controls = controls + 1

    write(*, '("SUMMARY|",I0,"|WRITES|58|PATCHED_MATCHES|78|LEGACY_DIVERGENCES|72|CONTROLS|10")') rank0
  end do

  if (controls /= 7200) error stop 'rejection control count mismatch'
  if (patched_matches /= 56160) error stop 'patched query count mismatch'
  if (legacy_divergences /= 51840) error stop 'legacy divergence count mismatch'
  print '(A)', 'STAGE23_PATCH11_EXHAUSTIVE_PASS|720|41760|56160|51840|7200'

contains

  subroutine emitQueries(rank0, stage, latch, patched, legacy, patch_total, legacy_red_total)
    integer, intent(in) :: rank0, stage, latch(6)
    type(Patch11OrderMemory), intent(in) :: patched
    type(OrderMemory), intent(in) :: legacy
    integer, intent(inout) :: patch_total, legacy_red_total
    integer :: queried_id, expected, pnext, lnext, pstatus, lstatus, pmatch, lmatch

    do queried_id = 1, 6
      expected = successor(latch, queried_id)
      call nextBowlFromPatch11OrderMemory(patched, queried_id, pnext, pstatus)
      call nextBowlFromOrderMemory(legacy, queried_id, lnext, lstatus)
      call require(pstatus == 0 .and. lstatus == 0, 'query status')
      pmatch = merge(1, 0, pnext == expected)
      lmatch = merge(1, 0, lnext == expected)
      if (pmatch /= 1) error stop 'patched query mismatch'
      patch_total = patch_total + pmatch
      if (lmatch == 0) legacy_red_total = legacy_red_total + 1
      write(*, '("Q|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0,"|",I0)') &
          rank0, stage, queried_id, expected, pnext, lnext, pstatus, lstatus, pmatch, lmatch
    end do
  end subroutine emitQueries

  subroutine emitControl(rank0, name, status, next_id, has_latch, unchanged)
    integer, intent(in) :: rank0, status, next_id
    character(len=*), intent(in) :: name
    logical, intent(in) :: has_latch, unchanged
    write(*, '("C|",I0,"|",A,"|",I0,"|",I0,"|",I0,"|",I0)') &
        rank0, name, status, next_id, merge(1, 0, has_latch), merge(1, 0, unchanged)
  end subroutine emitControl

  subroutine assertEmpty(memory)
    type(Patch11OrderMemory), intent(in) :: memory
    integer :: latch(6), current(6), d, p, w, ls, li
    logical :: has_latch, initialized
    call inspectPatch11OrderMemory(memory, latch, has_latch, current, d, p, w, ls, li, initialized)
    if (has_latch .or. initialized) error stop 'empty state initialized'
    if (any(latch /= 0) .or. any(current /= 0)) error stop 'empty state order changed'
    if (d /= 0 .or. p /= 0 .or. w /= 0 .or. ls /= 0 .or. li /= 0) error stop 'empty state counters changed'
  end subroutine assertEmpty

  subroutine assertPatchState(memory, expected_latch, expected_current, d_expected, &
      p_expected, w_expected, source_expected, index_expected)
    type(Patch11OrderMemory), intent(in) :: memory
    integer, intent(in) :: expected_latch(6), expected_current(6)
    integer, intent(in) :: d_expected, p_expected, w_expected, source_expected, index_expected
    integer :: latch(6), current(6), d, p, w, ls, li
    logical :: has_latch, initialized
    call inspectPatch11OrderMemory(memory, latch, has_latch, current, d, p, w, ls, li, initialized)
    if (.not. has_latch .or. .not. initialized) error stop 'expected initialized state'
    if (any(latch /= expected_latch) .or. any(current /= expected_current)) error stop 'order state changed'
    if (d /= d_expected .or. p /= p_expected .or. w /= w_expected) error stop 'counter state changed'
    if (ls /= source_expected .or. li /= index_expected) error stop 'metadata state changed'
  end subroutine assertPatchState

  subroutine rotateOrder(base, shift, result)
    integer, intent(in) :: base(6), shift
    integer, intent(out) :: result(6)
    integer :: k
    do k = 1, 6
      result(k) = base(modulo(k + shift - 1, 6) + 1)
    end do
  end subroutine rotateOrder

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

  subroutine require(condition, label)
    logical, intent(in) :: condition
    character(len=*), intent(in) :: label
    if (.not. condition) then
      write(*, '(A)') 'FAILED: '//label
      error stop 1
    end if
  end subroutine require

end program stage23_patch11_exhaustive
