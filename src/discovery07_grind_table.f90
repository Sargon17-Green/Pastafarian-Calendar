module discovery07_grind_table
  implicit none
  private

  integer, parameter, public :: STONE_NONE = 0
  integer, parameter, public :: STONE_WHEAT = 1
  integer, parameter, public :: STONE_BARLEY = 2
  integer, parameter, public :: STONE_SALT = 3
  integer, parameter, public :: STONE_BITTER = 4
  integer, parameter, public :: STONE_RED = 5

  type, public :: GrindRow
    integer :: a, b, c, d, stone_kind
  end type GrindRow

  ! Discovery07 deliberately preserves the legacy zero-based 0:10 table.
  ! The historical consumer still requests grind indices 1:11; no sentinel
  ! is added here because that is the separate Patch07 stage.
  type(GrindRow), parameter :: legacy_grind_table(0:10) = [ &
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

  public :: legacyGrindRow, legacyGrindBounds
contains
  function legacyGrindRow(grind) result(row)
    integer, intent(in) :: grind
    type(GrindRow) :: row
    ! The off-by-one access is the Stage14 discovery target; do not normalize.
    row = legacy_grind_table(grind)
  end function legacyGrindRow

  subroutine legacyGrindBounds(lower, upper)
    integer, intent(out) :: lower, upper
    lower = lbound(legacy_grind_table, 1)
    upper = ubound(legacy_grind_table, 1)
  end subroutine legacyGrindBounds
end module discovery07_grind_table
