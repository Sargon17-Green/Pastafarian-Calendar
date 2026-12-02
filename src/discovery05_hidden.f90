module discovery05_hidden
  use iso_fortran_env, only: int64
  use big_integer, only: BigInt, bi_add, bi_add_small, bi_mul, bi_mul_small
  use patch04_stones, only: savePatch
  implicit none
  private

  ! Legacy catalog is physically ordered farthest-to-nearest.
  ! The lookup below selects the coefficient row for the requested near-first k.
  integer(int64), parameter :: LEGACY_HIDDEN_COEFF_REVERSED(4, 7) = reshape([ &
      15_int64, 22_int64, 30_int64, 32_int64, &
      13_int64, 19_int64, 26_int64, 28_int64, &
      11_int64, 16_int64, 22_int64, 24_int64, &
       9_int64, 13_int64, 18_int64, 20_int64, &
       7_int64, 10_int64, 14_int64, 16_int64, &
       5_int64,  7_int64, 10_int64, 12_int64, &
       3_int64,  4_int64,  6_int64,  8_int64  &
    ], [4, 7])

  ! WHEAT, BARLEY, SALT, BITTER, RED, WHEAT, BARLEY.
  integer, parameter :: HIDDEN_GRIND_STONE(7) = [1, 2, 3, 4, 5, 1, 2]

  public :: buildHiddenWithBackwardStorage, readHiddenDirect

contains

  function makeHiddenNearFirst(k, counts, stones) result(value)
    integer, intent(in) :: k
    type(BigInt), intent(in) :: counts(5)
    type(BigInt), intent(in) :: stones(5, 7)
    type(BigInt) :: value, term
    integer(int64) :: coeff(4)
    integer :: j, grind, stone_kind

    if (k < 1 .or. k > 7) error stop 'hidden k out of range'
    coeff = LEGACY_HIDDEN_COEFF_REVERSED(:, 8 - k)

    ! counts = action, target, distance, connection, direction.
    value = counts(1)
    value = bi_add(value, bi_mul_small(counts(2), coeff(1)))
    value = bi_add(value, bi_mul_small(counts(3), coeff(2)))
    value = bi_add(value, bi_mul_small(counts(4), coeff(3)))
    value = bi_add(value, bi_mul_small(counts(5), coeff(4)))

    do j = 1, 5
      value = bi_add(value, stones(j, k))
    end do
    value = savePatch(value)

    do grind = 1, 7
      stone_kind = HIDDEN_GRIND_STONE(grind)
      term = bi_add(bi_mul(value, value), bi_mul_small(value, 3_int64))
      term = bi_add(term, stones(stone_kind, k))
      term = bi_add_small(term, int(grind, int64))
      value = savePatch(term)
    end do
  end function makeHiddenNearFirst

  subroutine buildHiddenWithBackwardStorage(counts, stones, legacy_hidden)
    type(BigInt), intent(in) :: counts(5)
    type(BigInt), intent(in) :: stones(5, 7)
    type(BigInt), intent(out) :: legacy_hidden(7)
    integer :: k

    ! This is the actual legacy write: hidden7, hidden6, ..., hidden1.
    ! Stage10 deliberately exposes the wrong direct 1-based reader unchanged.
    do k = 1, 7
      legacy_hidden(8 - k) = makeHiddenNearFirst(k, counts, stones)
    end do
  end subroutine buildHiddenWithBackwardStorage

  function readHiddenDirect(legacy_hidden, index) result(value)
    type(BigInt), intent(in) :: legacy_hidden(7)
    integer, intent(in) :: index
    type(BigInt) :: value

    if (index < 1 .or. index > 7) error stop 'direct hidden index out of range'
    value = legacy_hidden(index)
  end function readHiddenDirect

end module discovery05_hidden
