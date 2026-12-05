program stage15_patch07
  use discovery07_grind_table, only: GrindRow, STONE_NONE
  use patch07_grind_table, only: patch07GrindRow, patch07GrindBounds
  implicit none
  integer :: grind, lower, upper
  type(GrindRow) :: row

  call patch07GrindBounds(lower, upper)
  write(*, '(A,I0,A,I0)') 'PATCH07_BOUNDS|', lower, '|', upper

  row = patch07GrindRow(0)
  if (row%a /= 0 .or. row%b /= 0 .or. row%c /= 0 .or. &
      row%d /= 0 .or. row%stone_kind /= STONE_NONE) then
    error stop 'Patch07 sentinel row changed'
  end if
  write(*, '(A,I0,5(A,I0))') 'PATCH07_SENTINEL|', 0, '|', &
    row%a, '|', row%b, '|', row%c, '|', row%d, '|', row%stone_kind

  ! Preserve the normative consumer loop unchanged: real grinds 1 through 11.
  do grind = 1, 11
    row = patch07GrindRow(grind)
    write(*, '(A,I0,5(A,I0))') 'PATCH07_ROW|', grind, '|', &
      row%a, '|', row%b, '|', row%c, '|', row%d, '|', row%stone_kind
  end do

  write(*, '(A)') 'STAGE15_PATCH07_PROBE_COMPLETE'
end program stage15_patch07
