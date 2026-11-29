program stage06_discovery03
  use iso_fortran_env, only: int64
  use big_integer
  use normative_oracle_core, only: day_count
  use discovery03_distance
  implicit none
  type(Discovery03Dispatcher) :: dispatcher
  type(Discovery03Context) :: a,b
  integer :: i,red,matches,chronoRed
  type(BigInt) :: raw,chronological,inclusive,c,t
  character(len=48), parameter :: cDays(20) = [character(len=48) :: &
    '-15055671', &
    '-15055671', &
    '-15055670', &
    '-15055672', &
    '-15055671', &
    '-15055672', &
    '-15055670', &
    '-15055673', &
    '-15055670', &
    '-15055674', &
    '-15055672', &
    '-15055673', &
    '-15055674', &
    '-15055673', &
    '-10000000000000000000000000000000015055671', &
    '9999999999999999999999999999999984944329', &
    '-10000000000000000000000000000000015055671', &
    '-10000000000000000000000000000000015055671', &
    '-15055671', &
    '9999999999999999999999999999999984944329']
  character(len=48), parameter :: tDays(20) = [character(len=48) :: &
    '-15055671', &
    '-15055670', &
    '-15055671', &
    '-15055671', &
    '-15055672', &
    '-15055670', &
    '-15055672', &
    '-15055672', &
    '-15055669', &
    '-15055670', &
    '-15055668', &
    '-15055669', &
    '-15055669', &
    '-15055668', &
    '9999999999999999999999999999999984944329', &
    '9999999999999999999999999999999984944330', &
    '-10000000000000000000000000000000015055672', &
    '-15055671', &
    '9999999999999999999999999999999984944329', &
    '-10000000000000000000000000000000015055671']
  character(len=48), parameter :: cTags(20) = [character(len=48) :: &
    '1', &
    '1', &
    '3', &
    '2', &
    '1', &
    '2', &
    '3', &
    '4', &
    '3', &
    '6', &
    '2', &
    '4', &
    '6', &
    '4', &
    '20000000000000000000000000000000000000000', &
    '20000000000000000000000000000000000000001', &
    '20000000000000000000000000000000000000000', &
    '20000000000000000000000000000000000000000', &
    '1', &
    '20000000000000000000000000000000000000001']
  character(len=48), parameter :: tTags(20) = [character(len=48) :: &
    '1', &
    '3', &
    '1', &
    '1', &
    '2', &
    '3', &
    '2', &
    '2', &
    '5', &
    '3', &
    '7', &
    '5', &
    '5', &
    '7', &
    '20000000000000000000000000000000000000001', &
    '20000000000000000000000000000000000000003', &
    '20000000000000000000000000000000000000002', &
    '1', &
    '20000000000000000000000000000000000000001', &
    '20000000000000000000000000000000000000000']
  character(len=48), parameter :: raws(20) = [character(len=48) :: &
    '0', &
    '2', &
    '2', &
    '1', &
    '1', &
    '1', &
    '1', &
    '2', &
    '2', &
    '3', &
    '5', &
    '1', &
    '1', &
    '3', &
    '1', &
    '2', &
    '2', &
    '19999999999999999999999999999999999999999', &
    '20000000000000000000000000000000000000000', &
    '1']
  character(len=48), parameter :: chronos(20) = [character(len=48) :: &
    '0', &
    '1', &
    '1', &
    '1', &
    '1', &
    '2', &
    '2', &
    '1', &
    '1', &
    '4', &
    '4', &
    '4', &
    '5', &
    '5', &
    '20000000000000000000000000000000000000000', &
    '1', &
    '1', &
    '10000000000000000000000000000000000000000', &
    '10000000000000000000000000000000000000000', &
    '20000000000000000000000000000000000000000']
  character(len=48), parameter :: inclusives(20) = [character(len=48) :: &
    '1', &
    '2', &
    '2', &
    '2', &
    '2', &
    '3', &
    '3', &
    '2', &
    '2', &
    '5', &
    '5', &
    '5', &
    '6', &
    '6', &
    '20000000000000000000000000000000000000001', &
    '2', &
    '2', &
    '10000000000000000000000000000000000000001', &
    '10000000000000000000000000000000000000001', &
    '20000000000000000000000000000000000000001']

  red=0; matches=0; chronoRed=0
  do i=1,20
    c=bi_from_string(trim(cDays(i)))
    t=bi_from_string(trim(tDays(i)))
    raw=bi_from_string(trim(raws(i)))
    chronological=bi_from_string(trim(chronos(i)))
    inclusive=bi_from_string(trim(inclusives(i)))
    if (.not. bi_equal(bi_abs(bi_sub(t,c)),chronological)) error stop 'Chronological oracle'
    if (.not. bi_equal(bi_add(chronological,bi_one()),inclusive)) error stop 'Inclusive oracle'
    if (.not. bi_equal(day_count(c),bi_from_string(trim(cTags(i))))) error stop 'Clean calculation tag'
    if (.not. bi_equal(day_count(t),bi_from_string(trim(tTags(i))))) error stop 'Clean target tag'
    call dispatcher%dispatch(a,c,t)
    call check_route(a,i)
    if (.not. bi_equal(a%rawDistance,chronological)) chronoRed=chronoRed+1
    if (bi_equal(a%rawDistance,inclusive)) then
      matches=matches+1
    else
      red=red+1
    end if
    write(*,'(A,I0,10A)') 'CASE=',i,' C=',bi_to_string(c),' T=',bi_to_string(t), &
      ' RAW=',bi_to_string(a%rawDistance),' CHRONO=',bi_to_string(chronological),' INCLUSIVE=',bi_to_string(inclusive)
  end do
  call dispatcher%dispatch(a,bi_from_string(trim(cDays(15))),bi_from_string(trim(tDays(15))))
  call dispatcher%dispatch(b,bi_from_string(trim(cDays(1))),bi_from_string(trim(tDays(1))))
  call check_route(a,15)
  call check_route(b,1)
  call dispatcher%dispatch(b,bi_from_string(trim(cDays(16))),bi_from_string(trim(tDays(16))))
  call check_route(a,15)
  call check_route(b,16)
  if (dispatcher%tags%discovery%base%metrics%dispatchCalls /= 46_int64 .or. &
      dispatcher%tags%discovery%base%metrics%validationCalls /= 46_int64 .or. &
      dispatcher%tags%discovery%base%metrics%wrappedErrors /= 0_int64) error stop 'Metrics'
  if (red /= 13 .or. matches /= 7 .or. chronoRed /= 17) error stop 'Census'
  write(*,'(A)') 'STAGE06_DISCOVERY03 CASES=20 RED=13 MATCH=7 CHRONO_RED=17 ISOLATION=2 METRICS=1'
  write(*,'(A)') 'STAGE06_DISCOVERY03_NATIVE_OBSERVATION_PASS'
contains
  subroutine check_route(ctx,j)
    type(Discovery03Context), intent(in) :: ctx
    integer, intent(in) :: j
    if (.not. bi_equal(ctx%calculation%discovery%input,bi_from_string(trim(cDays(j))))) error stop 'Calculation input'
    if (.not. bi_equal(ctx%target%discovery%input,bi_from_string(trim(tDays(j))))) error stop 'Target input'
    if (.not. bi_equal(ctx%calculation%dayTag,bi_from_string(trim(cTags(j))))) error stop 'Calculation tag'
    if (.not. bi_equal(ctx%target%dayTag,bi_from_string(trim(tTags(j))))) error stop 'Target tag'
    if (.not. bi_equal(ctx%rawDistance,bi_from_string(trim(raws(j))))) error stop 'Legacy raw'
    if (ctx%rawCalls /= 1 .or. ctx%phase /= 6 .or. &
        ctx%branchTrace /= 'DISCOVERY03_OLD_DISTANCE') error stop 'Discovery trace'
    if (ctx%calculation%patchCalls /= 1 .or. ctx%target%patchCalls /= 1 .or. &
        ctx%calculation%discovery%rawCalls /= 1 .or. ctx%target%discovery%rawCalls /= 1) error stop 'Prior calls'
    if (ctx%calculation%discovery%base%branchTrace(3) /= 'PATCH02_SIGN_AWARE_DAY_TAG' .or. &
        ctx%target%discovery%base%branchTrace(3) /= 'PATCH02_SIGN_AWARE_DAY_TAG') error stop 'Prior trace'
  end subroutine
end program
