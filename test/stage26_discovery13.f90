program stage26_discovery13
  use discovery13_biased_selector, only: selector_kind, biased_legacy_pick
  use iso_fortran_env, only: input_unit, output_unit, iostat_end
  implicit none
  integer(selector_kind) :: m, n, x, pick
  integer :: ios, direction, rows
  rows = 0
  do
    read(input_unit, *, iostat=ios) m, n, x, direction
    if (ios == iostat_end) exit
    if (ios /= 0) error stop 'Invalid fixture record'
    if (m < 1 .or. n < 1 .or. n > m .or. x < 1 .or. x > m) error stop 'Out-of-domain fixture'
    if (direction /= -1 .and. direction /= 1) error stop 'Invalid direction'
    pick = biased_legacy_pick(x, n)
    if (pick < 1 .or. pick > n) error stop 'Legacy result outside range'
    write(output_unit, '(4(I0,1X),I0)') m, n, x, direction, pick
    rows = rows + 1
  end do
  write(output_unit, '(A,1X,I0)') 'END', rows
end program stage26_discovery13
