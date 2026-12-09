module discovery11_order_memory
  implicit none
  private

  integer, parameter, public :: ORDER_SOURCE_DROP = 1
  integer, parameter, public :: ORDER_SOURCE_POST_STIR = 2

  type, public :: OrderMemory
    private
    integer :: current_order(6) = 0
    integer :: drop_writes = 0
    integer :: post_stir_writes = 0
    integer :: write_count = 0
    integer :: last_source = 0
    integer :: last_index = 0
    logical :: initialized = .false.
  end type OrderMemory

  public :: resetOrderMemory
  public :: writeOrderMemory
  public :: nextBowlFromOrderMemory
  public :: inspectOrderMemory

contains

  subroutine resetOrderMemory(memory)
    type(OrderMemory), intent(out) :: memory
    memory%current_order = 0
    memory%drop_writes = 0
    memory%post_stir_writes = 0
    memory%write_count = 0
    memory%last_source = 0
    memory%last_index = 0
    memory%initialized = .false.
  end subroutine resetOrderMemory

  subroutine writeOrderMemory(memory, order_in, source, source_index, status)
    type(OrderMemory), intent(inout) :: memory
    integer, intent(in) :: order_in(6), source, source_index
    integer, intent(out) :: status

    status = 1
    if (source /= ORDER_SOURCE_DROP .and. source /= ORDER_SOURCE_POST_STIR) return

    status = 2
    if (.not. isPermutation(order_in)) return

    status = 3
    if (source == ORDER_SOURCE_DROP) then
      if (source_index < 1 .or. source_index > 46) return
      if (memory%post_stir_writes /= 0) return
      if (source_index /= memory%drop_writes + 1) return
    else
      if (source_index < 1 .or. source_index > 12) return
      if (memory%drop_writes /= 46) return
      if (source_index /= memory%post_stir_writes + 1) return
    end if

    ! Discovery11 deliberately models one shared, overwritable order field.
    ! It does not preserve the order captured after drop 46.
    memory%current_order = order_in
    memory%write_count = memory%write_count + 1
    memory%last_source = source
    memory%last_index = source_index
    if (source == ORDER_SOURCE_DROP) then
      memory%drop_writes = memory%drop_writes + 1
    else
      memory%post_stir_writes = memory%post_stir_writes + 1
    end if
    memory%initialized = .true.
    status = 0
  end subroutine writeOrderMemory

  subroutine nextBowlFromOrderMemory(memory, queried_id, next_id, status)
    type(OrderMemory), intent(in) :: memory
    integer, intent(in) :: queried_id
    integer, intent(out) :: next_id, status
    integer :: position, k

    next_id = 0
    status = 4
    if (.not. memory%initialized) return
    if (queried_id < 1 .or. queried_id > 6) return

    position = 0
    do k = 1, 6
      if (memory%current_order(k) == queried_id) then
        position = k
        exit
      end if
    end do
    if (position == 0) then
      status = 5
      return
    end if

    next_id = memory%current_order(modulo(position, 6) + 1)
    status = 0
  end subroutine nextBowlFromOrderMemory

  subroutine inspectOrderMemory(memory, order_out, drop_count, post_stir_count, &
      total_count, last_source, last_index, initialized)
    type(OrderMemory), intent(in) :: memory
    integer, intent(out) :: order_out(6), drop_count, post_stir_count
    integer, intent(out) :: total_count, last_source, last_index
    logical, intent(out) :: initialized

    order_out = memory%current_order
    drop_count = memory%drop_writes
    post_stir_count = memory%post_stir_writes
    total_count = memory%write_count
    last_source = memory%last_source
    last_index = memory%last_index
    initialized = memory%initialized
  end subroutine inspectOrderMemory

  logical function isPermutation(order_in)
    integer, intent(in) :: order_in(6)
    integer :: k

    isPermutation = .false.
    if (any(order_in < 1) .or. any(order_in > 6)) return
    do k = 1, 6
      if (count(order_in == k) /= 1) return
    end do
    isPermutation = .true.
  end function isPermutation

end module discovery11_order_memory
