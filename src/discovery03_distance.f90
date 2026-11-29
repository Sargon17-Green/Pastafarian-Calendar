module discovery03_distance
  use big_integer, only: BigInt, bi_abs, bi_sub
  use patch02_day_tag, only: Patch02Context, Patch02Dispatcher
  implicit none
  private
  type, public :: Discovery03Context
    type(Patch02Context) :: calculation, target
    type(BigInt) :: rawDistance
    integer :: rawCalls = 0
    integer :: phase = 6
    character(len=48) :: branchTrace = ''
  end type
  type, public :: Discovery03Dispatcher
    type(Patch02Dispatcher) :: tags
  contains
    procedure :: dispatch => dispatchDiscovery03
  end type
  public :: oldDistance
contains
  function oldDistance(cTag,tTag) result(distance)
    type(BigInt), intent(in) :: cTag,tTag
    type(BigInt) :: distance
    ! Intentional historical assumption: tag distance is chronological distance.
    distance = bi_abs(bi_sub(cTag,tTag))
  end function
  subroutine dispatchDiscovery03(self,ctx,cDay,tDay)
    class(Discovery03Dispatcher), intent(inout) :: self
    type(Discovery03Context), intent(out) :: ctx
    type(BigInt), intent(in) :: cDay,tDay
    call self%tags%dispatch(ctx%calculation,cDay)
    call self%tags%dispatch(ctx%target,tDay)
    ctx%rawDistance = oldDistance(ctx%calculation%dayTag,ctx%target%dayTag)
    ctx%rawCalls = ctx%rawCalls + 1
    ctx%branchTrace = 'DISCOVERY03_OLD_DISTANCE'
  end subroutine
end module
