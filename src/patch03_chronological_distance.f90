module patch03_chronological_distance
  use big_integer, only: BigInt, bi_abs, bi_sub, bi_add, bi_one, bi_equal
  use discovery03_distance, only: Discovery03Context, Discovery03Dispatcher
  implicit none
  private
  type, public :: Patch03Context
    type(Discovery03Context) :: discovery
    type(BigInt) :: legacyDistance, chronologicalDistance, distance
    logical :: corrected = .false.
    integer :: patchCalls = 0
    integer :: phase = 7
    character(len=48) :: branchTrace = ''
  end type
  type, public :: Patch03Dispatcher
    type(Discovery03Dispatcher) :: discovery
  contains
    procedure :: dispatch => dispatchPatch03
  end type
contains
  subroutine dispatchPatch03(self,ctx,cDay,tDay)
    class(Patch03Dispatcher), intent(inout) :: self
    type(Patch03Context), intent(out) :: ctx
    type(BigInt), intent(in) :: cDay,tDay
    call self%discovery%dispatch(ctx%discovery,cDay,tDay)
    ctx%legacyDistance = ctx%discovery%rawDistance
    ctx%chronologicalDistance = bi_abs(bi_sub(tDay,cDay))
    ctx%corrected = .false.
    if (.not. bi_equal(ctx%legacyDistance,ctx%chronologicalDistance)) then
      ctx%legacyDistance = ctx%chronologicalDistance
      ctx%corrected = .true.
    end if
    ctx%distance = bi_add(ctx%legacyDistance,bi_one())
    ctx%patchCalls = ctx%patchCalls + 1
    ctx%phase = 7
    ctx%branchTrace = 'PATCH03_CHRONOLOGICAL_DISTANCE'
  end subroutine
end module
