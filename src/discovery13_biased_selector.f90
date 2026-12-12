module discovery13_biased_selector
  implicit none
  private
  integer, parameter, public :: selector_kind = selected_int_kind(38)
  public :: biased_legacy_pick
contains
  ! Historical selector: the caller supplies 1 <= x <= M and 1 <= n <= M.
  ! No rejection or correction is performed in Discovery13.
  pure function biased_legacy_pick(x, n) result(pick)
    integer(selector_kind), intent(in) :: x, n
    integer(selector_kind) :: pick
    pick = modulo(x - 1_selector_kind, n) + 1_selector_kind
  end function biased_legacy_pick
end module discovery13_biased_selector
