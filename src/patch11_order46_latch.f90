module patch11_order46_latch
  use discovery11_order_memory, only: OrderMemory, ORDER_SOURCE_DROP, &
      resetOrderMemory, writeOrderMemory, inspectOrderMemory
  implicit none
  private
  type, public :: Patch11OrderMemory
    private
    type(OrderMemory) :: legacy_memory
    integer :: order_at_46(6) = 0
    logical :: has_order_at_46 = .false.
  end type Patch11OrderMemory
  public :: resetPatch11OrderMemory, writePatch11OrderMemory
  public :: nextBowlFromPatch11OrderMemory, inspectPatch11OrderMemory
contains
  subroutine resetPatch11OrderMemory(memory)
    type(Patch11OrderMemory), intent(out) :: memory
    call resetOrderMemory(memory%legacy_memory)
    memory%order_at_46 = 0
    memory%has_order_at_46 = .false.
  end subroutine
  subroutine writePatch11OrderMemory(memory, order_in, source, source_index, status)
    type(Patch11OrderMemory), intent(inout) :: memory
    integer, intent(in) :: order_in(6), source, source_index
    integer, intent(out) :: status
    call writeOrderMemory(memory%legacy_memory, order_in, source, source_index, status)
    if (status /= 0) return
    if (source == ORDER_SOURCE_DROP .and. source_index == 46) then
      if (.not. memory%has_order_at_46) then
        memory%order_at_46 = order_in
        memory%has_order_at_46 = .true.
      end if
    end if
  end subroutine
  subroutine nextBowlFromPatch11OrderMemory(memory, queried_id, next_id, status)
    type(Patch11OrderMemory), intent(in) :: memory
    integer, intent(in) :: queried_id
    integer, intent(out) :: next_id, status
    integer :: position, k
    next_id = 0
    status = 4
    if (.not. memory%has_order_at_46) return
    if (queried_id < 1 .or. queried_id > 6) return
    position = 0
    do k = 1, 6
      if (memory%order_at_46(k) == queried_id) then
        position = k
        exit
      end if
    end do
    if (position == 0) then
      status = 5
      return
    end if
    next_id = memory%order_at_46(modulo(position, 6) + 1)
    status = 0
  end subroutine
  subroutine inspectPatch11OrderMemory(memory, latch_out, has_latch, current_order_out, &
      drop_count, post_stir_count, total_count, last_source, last_index, initialized)
    type(Patch11OrderMemory), intent(in) :: memory
    integer, intent(out) :: latch_out(6), current_order_out(6)
    integer, intent(out) :: drop_count, post_stir_count, total_count
    integer, intent(out) :: last_source, last_index
    logical, intent(out) :: has_latch, initialized
    latch_out = memory%order_at_46
    has_latch = memory%has_order_at_46
    call inspectOrderMemory(memory%legacy_memory, current_order_out, drop_count, &
        post_stir_count, total_count, last_source, last_index, initialized)
  end subroutine
end module patch11_order46_latch
