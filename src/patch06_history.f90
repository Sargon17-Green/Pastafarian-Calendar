module patch06_history
  use big_integer, only: BigInt
  use discovery06_history, only: legacyPrior
  use patch05_hidden, only: hiddenByNearness
  implicit none
  private
  public :: priorPatch
contains
  function priorPatch(dropStore, legacyHidden, i, back) result(value)
    type(BigInt), intent(in) :: dropStore(:)
    type(BigInt), intent(in) :: legacyHidden(7)
    integer, intent(in) :: i, back
    type(BigInt) :: value
    integer :: slot, hiddenK

    if (i < 1 .or. i > 46) error stop 'priorPatch i must be 1..46'
    if (.not. any(back == [1, 3, 7])) error stop 'priorPatch back must be 1,3,7'
    if (size(dropStore) /= 46) error stop 'priorPatch dropStore must have 46 entries'

    slot = i - back
    if (slot >= 1) then
      value = legacyPrior(dropStore, i, back)
    else
      hiddenK = 1 - slot
      value = hiddenByNearness(legacyHidden, hiddenK)
    end if
  end function priorPatch
end module patch06_history
