module patch05_hidden
  use big_integer, only: BigInt
  implicit none
  private
  public :: hiddenByNearness
contains
  function hiddenByNearness(legacy_hidden, k) result(value)
    type(BigInt), intent(in) :: legacy_hidden(7)
    integer, intent(in) :: k
    type(BigInt) :: value
    if (k < 1 .or. k > 7) error stop 'near hidden index out of range'
    value = legacy_hidden(8 - k)
  end function hiddenByNearness
end module patch05_hidden
