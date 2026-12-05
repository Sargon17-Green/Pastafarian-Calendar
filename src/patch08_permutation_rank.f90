module patch08_permutation_rank
  use iso_fortran_env, only: int64
  use big_integer, only: BigInt, bi_one, bi_from_int64, bi_sub, bi_mod, bi_add_small, bi_to_int64
  use discovery08_permutation_unrank, only: oldPermutationUnrank0Checked
  implicit none
  private

  integer(int64), parameter :: PERMUTATION_COUNT = 720_int64

  public :: patchOneBasedFromValue
  public :: patchRank0FromValue
  public :: orderPatchFromValue

contains

  integer(int64) function patchOneBasedFromValue(value) result(oneBased)
    type(BigInt), intent(in) :: value
    type(BigInt) :: one, modulus, shifted, residue, oneBasedBig

    ! Patch08: convert the drop value to a one-based residue in 1..720.
    one = bi_one()
    modulus = bi_from_int64(PERMUTATION_COUNT)
    shifted = bi_sub(value, one)
    residue = bi_mod(shifted, modulus)
    oneBasedBig = bi_add_small(residue, 1_int64)
    oneBased = bi_to_int64(oneBasedBig)

    if (oneBased < 1_int64 .or. oneBased > PERMUTATION_COUNT) then
       error stop 'Patch08 one-based rank must be in 1..720'
    end if
  end function patchOneBasedFromValue

  integer(int64) function patchRank0FromValue(value) result(rank0)
    type(BigInt), intent(in) :: value
    integer(int64) :: oneBased

    ! Explicit one-based-to-zero-based correction required by Patch08.
    oneBased = patchOneBasedFromValue(value)
    rank0 = oneBased - 1_int64
  end function patchRank0FromValue

  subroutine orderPatchFromValue(value, rank0, order, status)
    type(BigInt), intent(in) :: value
    integer(int64), intent(out) :: rank0
    integer, intent(out) :: order(6)
    integer, intent(out) :: status

    rank0 = patchRank0FromValue(value)
    call oldPermutationUnrank0Checked(rank0, order, status)
  end subroutine orderPatchFromValue

end module patch08_permutation_rank
