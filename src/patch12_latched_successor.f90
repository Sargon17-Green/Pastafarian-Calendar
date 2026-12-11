module patch12_latched_successor
  use patch11_order46_latch, only: Patch11OrderMemory, copyOrderAt46Latch
  implicit none
  private
  public :: queryNextBowlPatch12
contains
  subroutine queryNextBowlPatch12(memory, queried_id, next_id, status)
    type(Patch11OrderMemory), intent(in) :: memory
    integer, intent(in) :: queried_id
    integer, intent(out) :: next_id, status
    integer :: latch(6), k, position
    next_id = 0
    call copyOrderAt46Latch(memory, latch, status)
    if (status /= 0) return
    status = 5
    if (any(latch < 1) .or. any(latch > 6)) return
    do k = 1, 6
      if (count(latch == k) /= 1) return
    end do
    status = 4
    if (queried_id < 1 .or. queried_id > 6) return
    status = 5
    do position = 1, 6
      if (latch(position) /= queried_id) cycle
      next_id = latch(modulo(position, 6) + 1)
      status = 0
      return
    end do
  end subroutine queryNextBowlPatch12
end module patch12_latched_successor
