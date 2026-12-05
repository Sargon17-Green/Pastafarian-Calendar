program stage14_discovery07
  use discovery07_grind_table, only: GrindRow, legacyGrindRow, legacyGrindBounds
  implicit none
  integer :: grind, lower, upper
  type(GrindRow) :: row

  call legacyGrindBounds(lower, upper)
  write(*, '(A,I0,A,I0)') 'LEGACY_BOUNDS|', lower, '|', upper

  do grind = 1, 11
    row = legacyGrindRow(grind)
    write(*, '(A,I0,5(A,I0))') 'LEGACY_ROW|', grind, '|', row%a, '|', row%b, '|', row%c, '|', row%d, '|', row%stone_kind
  end do

  write(*, '(A)') 'STAGE14_DISCOVERY07_PROBE_COMPLETE'
end program stage14_discovery07
