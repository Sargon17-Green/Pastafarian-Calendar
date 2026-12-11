module discovery12_fixed_successor
  use patch11_order46_latch, only: Patch11OrderMemory, copyOrderAt46Latch
  implicit none
  private

  public :: oldNextBowlFixedName
  public :: queryNextBowlDiscovery12

contains

  integer function oldNextBowlFixedName(id) result(next_id)
    integer, intent(in) :: id

    ! Discovery12 deliberately preserves the legacy fixed numeric-ID ring.
    if (id == 6) then
      next_id = 1
    else
      next_id = id + 1
    end if
  end function oldNextBowlFixedName

  subroutine queryNextBowlDiscovery12(memory, queried_id, next_id, status)
    type(Patch11OrderMemory), intent(in) :: memory
    integer, intent(in) :: queried_id
    integer, intent(out) :: next_id, status
    integer :: latch(6)

    next_id = 0
    call copyOrderAt46Latch(memory, latch, status)
    if (status /= 0) return

    if (.not. isPermutation(latch)) then
      status = 5
      return
    end if
    if (queried_id < 1 .or. queried_id > 6) then
      status = 4
      return
    end if

    ! The latch is checked for validity but is intentionally not searched.
    ! This is the fixed-ID assumption that Discovery12 must expose.
    next_id = oldNextBowlFixedName(queried_id)
    status = 0
  end subroutine queryNextBowlDiscovery12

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

end module discovery12_fixed_successor
