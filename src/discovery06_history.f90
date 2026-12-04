module discovery06_history
  use big_integer, only: BigInt
  implicit none
  private
  public :: legacyPrior
contains
  function legacyPrior(dropStore, i, back) result(value)
    type(BigInt), intent(in) :: dropStore(:)
    integer, intent(in) :: i, back
    type(BigInt) :: value
    ! Historical positive-only indexing; do not patch here.
    value = dropStore(i-back)
  end function legacyPrior
end module discovery06_history
