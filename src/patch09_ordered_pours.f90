module patch09_ordered_pours
  use iso_fortran_env, only: int64
  use big_integer, only: BigInt, bi_from_string, bi_compare, bi_is_positive, bi_mul, bi_add, bi_add_small, bi_zero
  use patch04_stones, only: savePatch
  implicit none
  private
  public :: patchedPours
contains
  subroutine patchedPours(i, drop, bowls, stones, order, pours, status)
    integer, intent(in) :: i, order(6)
    type(BigInt), intent(in) :: drop, bowls(6), stones(3)
    type(BigInt), intent(out) :: pours(6)
    integer, intent(out) :: status
    type(BigInt) :: modulus, square
    integer :: k
    integer(int64), parameter :: coeff(3) = [3_int64, 5_int64, 7_int64]
    do k=1,6
      pours(k)=bi_zero()
    end do
    status=1
    if (i<1.or.i>46) return
    status=2
    if (any(order<1).or.any(order>6)) return
    do k=1,6
      if (count(order==k)/=1) return
    end do
    modulus=bi_from_string('170141183460469231731687303715884105727')
    status=3
    if (.not.bi_is_positive(drop).or.bi_compare(drop,modulus)>0) return
    status=4
    do k=1,6
      if (.not.bi_is_positive(bowls(k)).or.bi_compare(bowls(k),modulus)>0) return
    end do
    status=5
    do k=1,3
      if (.not.bi_is_positive(stones(k))) return
    end do
    square=bi_mul(drop,drop)
    do k=1,3
      ! Local immutable order is the temporary alias map; no global state.
      pours(k)=savePatch(bi_add_small(bi_add(square,bi_mul(stones(k),bowlByLegacyPosition(bowls,order,k))),coeff(k)*int(i,int64)))
    end do
    status=0
  end subroutine
  function bowlByLegacyPosition(bowls, order, position) result(bowl)
    type(BigInt), intent(in) :: bowls(6)
    integer, intent(in) :: order(6), position
    type(BigInt) :: bowl
    bowl=bowls(order(position))
  end function
end module
