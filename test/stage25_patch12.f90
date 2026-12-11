program stage25_patch12
  use discovery11_order_memory, only: ORDER_SOURCE_DROP, ORDER_SOURCE_POST_STIR
  use patch11_order46_latch, only: Patch11OrderMemory, resetPatch11OrderMemory, &
      writePatch11OrderMemory, inspectPatch11OrderMemory
  use discovery12_fixed_successor, only: oldNextBowlFixedName, queryNextBowlDiscovery12
  use patch12_latched_successor, only: queryNextBowlPatch12
  implicit none
  type(Patch11OrderMemory) :: memory
  integer :: rank0, order(6), reversed(6), prior(6), id, actual, legacy, status, old_status, k, q
  integer :: changed, preserved, pre_latch, invalid_id, pre_stir, states
  integer, parameter :: identity(6) = [1,2,3,4,5,6]
  pre_latch = 0
  invalid_id = 0
  pre_stir = 0
  states = 0
  q = 0
  changed = 0
  preserved = 0
  do rank0 = 0, 719
    call unrank(rank0, order)
    reversed = order(6:1:-1)
    call resetPatch11OrderMemory(memory)
    call reject(1)
    do k = 1, 45
      call writePatch11OrderMemory(memory, identity, ORDER_SOURCE_DROP, k, status)
      if (status /= 0) error stop 'drop prefix rejected'
    end do
    call reject(1)
    call writePatch11OrderMemory(memory, order, ORDER_SOURCE_DROP, 46, status)
    if (status /= 0) error stop 'DROP_46 rejected'
    call check_state(order, 0)
    do id = 1, 6
      call queryNextBowlPatch12(memory, id, prior(id), status)
      if (status /= 0) error stop 'valid DROP_46 query rejected'
      pre_stir = pre_stir + 1
    end do
    do k = 1, 12
      call writePatch11OrderMemory(memory, reversed, ORDER_SOURCE_POST_STIR, k, status)
      if (status /= 0) error stop 'post-stir rejected'
      call check_state(reversed, k)
    end do
    call reject(0)
    call reject(7)
    write(*,'("ORDER|",I0,6("|",I0))') rank0, order
    do id = 1, 6
      call queryNextBowlPatch12(memory, id, actual, status)
      call queryNextBowlDiscovery12(memory, id, legacy, old_status)
      if (status /= 0 .or. old_status /= 0) error stop 'valid query rejected'
      if (actual /= prior(id)) error stop 'post-stir changed successor'
      if (legacy /= oldNextBowlFixedName(id)) error stop 'legacy route changed'
      if (actual == legacy) then
        preserved = preserved + 1
      else
        changed = changed + 1
      end if
      write(*,'("QUERY|",I0,4("|",I0))') rank0, id, actual, legacy, status
      q = q + 1
      call check_state(reversed, 12)
    end do
  end do
  if (q /= 4320 .or. changed /= 3456 .or. preserved /= 864) error stop 'count mismatch'
  if (pre_latch /= 1440 .or. invalid_id /= 1440 .or. pre_stir /= 4320 .or. states /= 13680) &
      error stop 'control count mismatch'
  write(*,'("CONTROLS|PRE_LATCH|",I0,"|INVALID_ID|",I0,"|PRE_STIR|",I0,"|STATE|",I0)') &
      pre_latch, invalid_id, pre_stir, states
  write(*,'("STAGE25_PATCH12_NATIVE_COMPLETE|720|",I0,"|",I0,"|",I0)') q, changed, preserved
contains
  subroutine reject(query)
    integer, intent(in) :: query
    call queryNextBowlPatch12(memory, query, actual, status)
    if (status /= 4 .or. actual /= 0) error stop 'rejection control failed'
    if (query == 1) then
      pre_latch = pre_latch + 1
    else
      invalid_id = invalid_id + 1
    end if
  end subroutine reject
  subroutine check_state(expected_current, stir_count)
    integer, intent(in) :: expected_current(6), stir_count
    integer :: latch(6), current(6), drops, stirs, writes, source, index
    logical :: present, initialized
    call inspectPatch11OrderMemory(memory, latch, present, current, drops, stirs, writes, source, index, initialized)
    if (.not. present .or. .not. initialized) error stop 'missing latch'
    if (any(latch /= order) .or. any(current /= expected_current)) error stop 'state changed'
    if (drops /= 46 .or. stirs /= stir_count .or. writes /= 46+stir_count) error stop 'counter mismatch'
    if (stir_count == 0) then
      if (source /= ORDER_SOURCE_DROP .or. index /= 46) error stop 'bad DROP_46 source'
    else
      if (source /= ORDER_SOURCE_POST_STIR .or. index /= stir_count) error stop 'bad post-stir source'
    end if
    states = states + 1
  end subroutine check_state
  subroutine unrank(rank_in, result)
    integer, intent(in) :: rank_in
    integer, intent(out) :: result(6)
    integer, parameter :: fact(6) = [120,24,6,2,1,1]
    integer :: remaining(6), r, digit, pos, j
    remaining = identity
    r = rank_in
    do pos = 1, 6
      digit = r / fact(pos)
      r = modulo(r, fact(pos))
      result(pos) = remaining(digit+1)
      do j = digit+1, 5
        remaining(j) = remaining(j+1)
      end do
    end do
  end subroutine unrank
end program stage25_patch12
