module patch04_stones
  use iso_fortran_env, only: int64
  use big_integer, only: BigInt, bi_from_string, bi_is_zero, bi_mul, bi_add, bi_add_small, bi_mul_small
  use discovery01_remainder, only: oldRemainder
  use discovery04_stones, only: mutateStonesWrong
  implicit none
  private

  character(len=*), parameter :: M_OLD_DECIMAL = '170141183460469231731687303715884105727'

  public :: savePatch, stonePatch, getStoneTableThroughLegacyBuilder

contains

  ! Patch01 semantics: retain the historical remainder except that zero maps to M.
  function savePatch(x) result(r)
    type(BigInt), intent(in) :: x
    type(BigInt) :: r

    r = oldRemainder(x)
    if (bi_is_zero(r)) r = bi_from_string(M_OLD_DECIMAL)
  end function savePatch

  subroutine stonePatch(i, S, patched, legacyRaw)
    integer, intent(in) :: i
    type(BigInt), intent(in) :: S(5)
    type(BigInt), intent(out) :: patched(5)
    type(BigInt), intent(out), optional :: legacyRaw(5)
    type(BigInt) :: old(5), garbage(5)

    ! Keep two independent deep copies: old is the immutable formula snapshot;
    ! garbage is the clone passed through the real in-place legacy routine.
    old = S
    garbage = S
    call mutateStonesWrong(i, garbage)

    ! Expose the actual legacy clone result for the independent Native oracle.
    if (present(legacyRaw)) legacyRaw = garbage

    ! Overwrite every field, and read every right-hand side only from old.
    garbage(1) = savePatch(bi_add_small(bi_add(bi_mul(old(1), old(1)), &
        bi_mul_small(old(2), 3_int64)), int(i, int64)))
    garbage(2) = savePatch(bi_add(bi_add(bi_mul(old(2), old(2)), &
        bi_mul_small(old(3), 5_int64)), old(1)))
    garbage(3) = savePatch(bi_add(bi_add(bi_mul(old(3), old(3)), &
        bi_mul_small(old(4), 7_int64)), old(2)))
    garbage(4) = savePatch(bi_add(bi_add(bi_mul(old(4), old(4)), &
        bi_mul_small(old(5), 11_int64)), old(3)))
    garbage(5) = savePatch(bi_add(bi_add(bi_mul(old(5), old(5)), &
        bi_mul_small(old(1), 13_int64)), old(4)))

    patched = garbage
  end subroutine stonePatch

  function getStoneTableThroughLegacyBuilder(legacyRawRows) result(table)
    type(BigInt), intent(out), optional :: legacyRawRows(5, 45)
    type(BigInt) :: table(5, 46)
    type(BigInt) :: current(5), next(5), raw(5)
    integer :: i

    current(1) = bi_from_string('17')
    current(2) = bi_from_string('29')
    current(3) = bi_from_string('43')
    current(4) = bi_from_string('71')
    current(5) = bi_from_string('101')
    table(:, 1) = current

    do i = 2, 46
      call stonePatch(i, current, next, raw)
      current = next
      table(:, i) = current
      if (present(legacyRawRows)) legacyRawRows(:, i - 1) = raw
    end do
  end function getStoneTableThroughLegacyBuilder

end module patch04_stones
