module discovery04_stones
  use iso_fortran_env, only: int64
  use big_integer, only: BigInt, bi_from_string, bi_mul, bi_add, bi_add_small, bi_mul_small, bi_mod, bi_is_zero
  implicit none
  private
  public :: mutateStonesWrong
contains
  ! Discovery-local SAVE adapter; historical Patch01 files are untouched.
  function savePatch(x) result(r)
    type(BigInt), intent(in) :: x
    type(BigInt) :: r, modulus
    modulus=bi_from_string('170141183460469231731687303715884105727')
    r=bi_mod(x,modulus)
    if (bi_is_zero(r)) r=modulus
  end function
  subroutine mutateStonesWrong(i,S)
    integer, intent(in) :: i
    type(BigInt), intent(inout) :: S(5)
    if (i < 2 .or. i > 46) error stop 'stone row out of range'
    S(1)=savePatch(bi_add_small(bi_add(bi_mul(S(1),S(1)),bi_mul_small(S(2),3_int64)),int(i,int64)))
    S(2)=savePatch(bi_add(bi_add(bi_mul(S(2),S(2)),bi_mul_small(S(3),5_int64)),S(1)))
    S(3)=savePatch(bi_add(bi_add(bi_mul(S(3),S(3)),bi_mul_small(S(4),7_int64)),S(2)))
    S(4)=savePatch(bi_add(bi_add(bi_mul(S(4),S(4)),bi_mul_small(S(5),11_int64)),S(3)))
    S(5)=savePatch(bi_add(bi_add(bi_mul(S(5),S(5)),bi_mul_small(S(1),13_int64)),S(4)))
  end subroutine
end module
