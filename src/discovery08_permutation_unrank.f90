module discovery08_permutation_unrank
  use iso_fortran_env, only: int64
  use big_integer, only: BigInt, bi_from_int64, bi_mod, bi_to_int64
  implicit none
  private

  integer, parameter :: ITEM_COUNT = 6
  integer(int64), parameter :: PERMUTATION_COUNT = 720_int64

  public :: oldPermutationUnrank0
  public :: oldPermutationUnrank0Checked
  public :: legacyRankFromValue
  public :: legacyOrderFromValue

contains

  integer(int64) function legacyRankFromValue(value) result(rank0)
    type(BigInt), intent(in) :: value
    type(BigInt) :: modulus, residue

    ! Discovery08 deliberately preserves the legacy call-site defect:
    ! the one-based drop residue is passed directly as a zero-based rank.
    ! Patch08 will add the explicit one-based-to-zero-based correction.
    modulus = bi_from_int64(PERMUTATION_COUNT)
    residue = bi_mod(value, modulus)
    rank0 = bi_to_int64(residue)
  end function legacyRankFromValue

  subroutine legacyOrderFromValue(value, rank0, order, status)
    type(BigInt), intent(in) :: value
    integer(int64), intent(out) :: rank0
    integer, intent(out) :: order(ITEM_COUNT)
    integer, intent(out) :: status

    rank0 = legacyRankFromValue(value)
    order = oldPermutationUnrank0(rank0)
    status = 0
  end subroutine legacyOrderFromValue

  function oldPermutationUnrank0(rank0) result(order)
    integer(int64), intent(in) :: rank0
    integer :: order(ITEM_COUNT)
    integer :: status

    call unrank0_impl(rank0, order, status)
    if (status /= 0) error stop 'oldPermutationUnrank0 rank must be in 0..719'
  end function oldPermutationUnrank0

  subroutine oldPermutationUnrank0Checked(rank0, order, status)
    integer(int64), intent(in) :: rank0
    integer, intent(out) :: order(ITEM_COUNT)
    integer, intent(out) :: status

    call unrank0_impl(rank0, order, status)
  end subroutine oldPermutationUnrank0Checked

  subroutine unrank0_impl(rank0, order, status)
    integer(int64), intent(in) :: rank0
    integer, intent(out) :: order(ITEM_COUNT)
    integer, intent(out) :: status
    integer :: remaining(ITEM_COUNT)
    integer :: slots_left, chosen, j
    integer(int64) :: remainder, block_size, quotient

    order = -1
    status = 1
    if (rank0 < 0_int64 .or. rank0 >= PERMUTATION_COUNT) return

    remaining = [1, 2, 3, 4, 5, 6]
    remainder = rank0

    do slots_left = ITEM_COUNT, 1, -1
       block_size = factorial_small(slots_left - 1)
       quotient = remainder / block_size
       remainder = modulo(remainder, block_size)
       chosen = int(quotient) + 1
       order(ITEM_COUNT - slots_left + 1) = remaining(chosen)
       do j = chosen, slots_left - 1
          remaining(j) = remaining(j + 1)
       end do
    end do

    status = 0
  end subroutine unrank0_impl

  integer(int64) function factorial_small(n) result(value)
    integer, intent(in) :: n
    integer :: i

    value = 1_int64
    do i = 2, n
       value = value * int(i, int64)
    end do
  end function factorial_small

end module discovery08_permutation_unrank
