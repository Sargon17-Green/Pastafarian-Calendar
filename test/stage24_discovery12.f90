program stage24_discovery12
  use discovery11_order_memory, only: ORDER_SOURCE_DROP, ORDER_SOURCE_POST_STIR
  use patch11_order46_latch, only: Patch11OrderMemory, resetPatch11OrderMemory, &
      writePatch11OrderMemory, copyOrderAt46Latch, inspectPatch11OrderMemory
  use discovery12_fixed_successor, only: queryNextBowlDiscovery12
  implicit none

  integer, parameter :: PERMUTATION_COUNT = 720
  type(Patch11OrderMemory) :: memory
  integer :: rank0, permutation(6), latch(6), current_order(6)
  integer :: queried_id, next_id, status, query_count
  integer :: drops, post_stirs, writes, last_source, last_index
  integer :: first_next, second_next, first_status, second_status
  logical :: has_latch, initialized

  query_count = 0
  call resetPatch11OrderMemory(memory)
  call queryNextBowlDiscovery12(memory, 1, next_id, status)
  if (status /= 4 .or. next_id /= 0) error stop 'pre-latch query was not rejected'
  print '(A)', 'CONTROL|PRE_LATCH_QUERY|STATUS|4|NEXT|0'

  do rank0 = 0, PERMUTATION_COUNT - 1
    call unrankLexicographic(rank0, permutation)
    call buildLatchedLifecycle(memory, permutation)
    call inspectPatch11OrderMemory(memory, latch, has_latch, current_order, drops, &
        post_stirs, writes, last_source, last_index, initialized)
    if (.not. has_latch .or. .not. initialized) error stop 'latch or memory missing'
    if (any(latch /= permutation)) error stop 'DROP_46 latch mismatch'
    if (all(current_order == latch)) error stop 'post-stir order did not differ from latch'
    if (any(current_order /= permutation(6:1:-1))) error stop 'post-stir order mismatch'
    if (drops /= 46 .or. post_stirs /= 12 .or. writes /= 58) then
      error stop 'lifecycle counters mismatch'
    end if
    if (last_source /= ORDER_SOURCE_POST_STIR .or. last_index /= 12) then
      error stop 'final lifecycle source is not STIR_12'
    end if

    call emitOrder(rank0, permutation)
    do queried_id = 1, 6
      call queryNextBowlDiscovery12(memory, queried_id, next_id, status)
      if (status /= 0) error stop 'valid fixed-ID query was rejected'
      call emitQuery(rank0, queried_id, next_id, status)
      query_count = query_count + 1
    end do

    call inspectPatch11OrderMemory(memory, latch, has_latch, current_order, drops, &
        post_stirs, writes, last_source, last_index, initialized)
    if (.not. has_latch .or. .not. initialized) error stop 'query changed latch presence'
    if (any(latch /= permutation)) error stop 'query changed DROP_46 latch'
    if (any(current_order /= permutation(6:1:-1))) error stop 'query changed current order'
    if (drops /= 46 .or. post_stirs /= 12 .or. writes /= 58) then
      error stop 'query changed lifecycle counters'
    end if
  end do

  call queryNextBowlDiscovery12(memory, 0, next_id, status)
  if (status /= 4 .or. next_id /= 0) error stop 'lower invalid query was not rejected'
  print '(A)', 'CONTROL|INVALID_QUERY_LOW|STATUS|4|NEXT|0'

  call queryNextBowlDiscovery12(memory, 7, next_id, status)
  if (status /= 4 .or. next_id /= 0) error stop 'upper invalid query was not rejected'
  print '(A)', 'CONTROL|INVALID_QUERY_HIGH|STATUS|4|NEXT|0'

  call queryNextBowlDiscovery12(memory, 3, first_next, first_status)
  call queryNextBowlDiscovery12(memory, 3, second_next, second_status)
  if (first_status /= 0 .or. second_status /= 0 .or. first_next /= second_next) then
    error stop 'repeated query was not deterministic'
  end if
  print '(A)', 'CONTROL|REPEAT_QUERY|PASS'

  call inspectPatch11OrderMemory(memory, latch, has_latch, current_order, drops, &
      post_stirs, writes, last_source, last_index, initialized)
  if (.not. has_latch .or. any(latch /= permutation)) error stop 'final latch changed'
  print '(A)', 'CONTROL|LATCH_UNCHANGED|PASS'
  if (any(current_order /= permutation(6:1:-1))) error stop 'queries changed current order'
  print '(A)', 'CONTROL|CURRENT_ORDER_UNCHANGED|PASS'
  if (all(current_order == latch)) error stop 'current order unexpectedly equals latch'
  print '(A)', 'CONTROL|LATCH_DIFFERS_FROM_CURRENT_ORDER|PASS'

  if (query_count /= PERMUTATION_COUNT * 6) error stop 'query count mismatch'
  write(*, '("STAGE24_DISCOVERY12_NATIVE_COMPLETE|",I0,"|",I0)') &
      PERMUTATION_COUNT, query_count

contains

  subroutine buildLatchedLifecycle(memory, drop46_order)
    type(Patch11OrderMemory), intent(inout) :: memory
    integer, intent(in) :: drop46_order(6)
    integer :: identity(6), post_order(6), status, i

    identity = [1, 2, 3, 4, 5, 6]
    post_order = drop46_order(6:1:-1)
    call resetPatch11OrderMemory(memory)
    do i = 1, 45
      call writePatch11OrderMemory(memory, identity, ORDER_SOURCE_DROP, i, status)
      if (status /= 0) error stop 'drop prefix write rejected'
    end do
    call writePatch11OrderMemory(memory, drop46_order, ORDER_SOURCE_DROP, 46, status)
    if (status /= 0) error stop 'DROP_46 write rejected'
    do i = 1, 12
      call writePatch11OrderMemory(memory, post_order, ORDER_SOURCE_POST_STIR, i, status)
      if (status /= 0) error stop 'post-stir write rejected'
    end do
  end subroutine buildLatchedLifecycle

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

  subroutine emitOrder(rank_in, order_in)
    integer, intent(in) :: rank_in, order_in(6)
    integer :: k

    write(*, '("ORDER|",I0)', advance='no') rank_in
    do k = 1, 6
      write(*, '("|",I0)', advance='no') order_in(k)
    end do
    write(*, '(A)') ''
  end subroutine emitOrder

  subroutine emitQuery(rank_in, queried_id, next_id, status)
    integer, intent(in) :: rank_in, queried_id, next_id, status
    write(*, '("QUERY|",I0,"|",I0,"|",I0,"|",I0)') &
        rank_in, queried_id, next_id, status
  end subroutine emitQuery

end program stage24_discovery12
