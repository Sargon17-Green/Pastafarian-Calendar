module patch02_day_tag
  use big_integer, only: BigInt, bi_from_string, bi_compare, bi_add, bi_one
  use discovery02_day_tag, only: Discovery02Context, Discovery02Dispatcher
  implicit none
  private
  type, public :: Patch02Context
    type(Discovery02Context) :: discovery
    type(BigInt) :: dayTag
    integer :: patchCalls = 0
  end type
  type, public :: Patch02Dispatcher
    type(Discovery02Dispatcher) :: discovery
  contains
    procedure :: dispatch => dispatchPatch02
  end type
contains
  subroutine dispatchPatch02(self,ctx,day)
    class(Patch02Dispatcher), intent(inout) :: self
    type(Patch02Context), intent(out) :: ctx
    type(BigInt), intent(in) :: day
    call self%discovery%dispatch(ctx%discovery,day)
    ctx%dayTag = ctx%discovery%rawDayTag
    if (bi_compare(day,bi_from_string('-15055671')) >= 0) then
      ctx%dayTag = bi_add(ctx%dayTag,bi_one())
    end if
    ! Retain the mandatory redundant foundation scar from Patch02.
    if (bi_compare(day,bi_from_string('-15055671')) == 0 .and. bi_compare(ctx%dayTag,bi_one()) /= 0) then
      ctx%dayTag = bi_one()
    end if
    ctx%patchCalls = ctx%patchCalls + 1
    ctx%discovery%base%phase = 5
    ctx%discovery%base%traceCount = 3
    ctx%discovery%base%branchTrace(3) = 'PATCH02_SIGN_AWARE_DAY_TAG'
  end subroutine
end module
