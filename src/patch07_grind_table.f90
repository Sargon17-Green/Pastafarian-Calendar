module patch07_grind_table
  use discovery07_grind_table, only: GrindRow, STONE_NONE, STONE_WHEAT, &
    STONE_BARLEY, STONE_SALT, STONE_BITTER, STONE_RED
  implicit none
  private

  ! Patch07 compatibility layer: preserve the historical 1:11 consumer
  ! indices by reserving physical index 0 for a permanent sentinel row.
  ! Discovery07's original 0:10 table remains untouched as historical evidence.
  type(GrindRow), parameter :: grind_table_with_sentinel(0:11) = [ &
    GrindRow( 0,  0,  0,  0, STONE_NONE  ), &
    GrindRow( 3,  5,  7, 11, STONE_WHEAT ), &
    GrindRow( 5,  7, 11, 13, STONE_BARLEY), &
    GrindRow( 7, 11, 13, 17, STONE_SALT  ), &
    GrindRow(11, 13, 17, 19, STONE_BITTER), &
    GrindRow(13, 17, 19, 23, STONE_RED   ), &
    GrindRow(17, 19, 23, 29, STONE_WHEAT ), &
    GrindRow(19, 23, 29, 31, STONE_BARLEY), &
    GrindRow(23, 29, 31, 37, STONE_SALT  ), &
    GrindRow(29, 31, 37, 41, STONE_BITTER), &
    GrindRow(31, 37, 41, 43, STONE_RED   ), &
    GrindRow(37, 41, 43, 47, STONE_WHEAT )  &
  ]

  public :: patch07GrindRow, patch07GrindBounds
contains
  function patch07GrindRow(grind) result(row)
    integer, intent(in) :: grind
    type(GrindRow) :: row
    ! Keep the exact 0:11 table indexing; the consumer uses 1:11.
    row = grind_table_with_sentinel(grind)
  end function patch07GrindRow

  subroutine patch07GrindBounds(lower, upper)
    integer, intent(out) :: lower, upper
    lower = lbound(grind_table_with_sentinel, 1)
    upper = ubound(grind_table_with_sentinel, 1)
  end subroutine patch07GrindBounds
end module patch07_grind_table
