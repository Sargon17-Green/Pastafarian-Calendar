program stage07_patch03
  use iso_fortran_env, only: int64
  use big_integer
  use normative_oracle_core, only: day_count
  use patch03_chronological_distance
  implicit none
  type(Patch03Dispatcher) :: dispatcher
  type(Patch03Context) :: a,b
  integer :: i,corrected,unchanged
  type(BigInt) :: c,t,raw,chronological,inclusive
  character(len=48), parameter :: cDays(20) = [character(len=48) :: &
    '-15055671', &
    '-15055672', &
    '-15055670', &
    '-15055672', &
    '-15055671', &
    '-15055673', &
    '-15055669', &
    '-15055678', &
    '-15055668', &
    '-15055681', &
    '-15055662', &
    '-15055686', &
    '-15055651', &
    '-15055771', &
    '-15055670', &
    '-10000000000000000000000000000000015055671', &
    '9999999999999999999999999999999984944329', &
    '-10000000000000000000000000000000015055671', &
    '9999999999999999999999999999999984944329', &
    '-10000000000000000000000000000000015043326']
  character(len=48), parameter :: tDays(20) = [character(len=48) :: &
    '-15055671', &
    '-15055672', &
    '-15055670', &
    '-15055671', &
    '-15055670', &
    '-15055669', &
    '-15055673', &
    '-15055668', &
    '-15055678', &
    '-15055680', &
    '-15055661', &
    '-15055651', &
    '-15055686', &
    '-15055672', &
    '-15055571', &
    '9999999999999999999999999999999984944329', &
    '-10000000000000000000000000000000015055671', &
    '-10000000000000000000000000000000015055670', &
    '9999999999999999999999999999999984944330', &
    '9999999999999999999999999999999984890008']
  character(len=48), parameter :: cTags(20) = [character(len=48) :: &
    '1', &
    '2', &
    '3', &
    '2', &
    '1', &
    '4', &
    '5', &
    '14', &
    '7', &
    '20', &
    '19', &
    '30', &
    '41', &
    '200', &
    '3', &
    '20000000000000000000000000000000000000000', &
    '20000000000000000000000000000000000000001', &
    '20000000000000000000000000000000000000000', &
    '20000000000000000000000000000000000000001', &
    '19999999999999999999999999999999999975310']
  character(len=48), parameter :: tTags(20) = [character(len=48) :: &
    '1', &
    '2', &
    '3', &
    '1', &
    '3', &
    '5', &
    '4', &
    '7', &
    '14', &
    '18', &
    '21', &
    '41', &
    '30', &
    '2', &
    '201', &
    '20000000000000000000000000000000000000001', &
    '20000000000000000000000000000000000000000', &
    '19999999999999999999999999999999999999998', &
    '20000000000000000000000000000000000000003', &
    '19999999999999999999999999999999999891359']
  character(len=48), parameter :: raws(20) = [character(len=48) :: &
    '0', &
    '0', &
    '0', &
    '1', &
    '2', &
    '1', &
    '1', &
    '7', &
    '7', &
    '2', &
    '2', &
    '11', &
    '11', &
    '198', &
    '198', &
    '1', &
    '1', &
    '2', &
    '2', &
    '83951']
  character(len=48), parameter :: chronos(20) = [character(len=48) :: &
    '0', &
    '0', &
    '0', &
    '1', &
    '1', &
    '4', &
    '4', &
    '10', &
    '10', &
    '1', &
    '1', &
    '35', &
    '35', &
    '99', &
    '99', &
    '20000000000000000000000000000000000000000', &
    '20000000000000000000000000000000000000000', &
    '1', &
    '1', &
    '19999999999999999999999999999999999933334']
  character(len=48), parameter :: inclusives(20) = [character(len=48) :: &
    '1', &
    '1', &
    '1', &
    '2', &
    '2', &
    '5', &
    '5', &
    '11', &
    '11', &
    '2', &
    '2', &
    '36', &
    '36', &
    '100', &
    '100', &
    '20000000000000000000000000000000000000001', &
    '20000000000000000000000000000000000000001', &
    '2', &
    '2', &
    '19999999999999999999999999999999999933335']

  corrected=0
  unchanged=0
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
    if (a%corrected) then
      corrected=corrected+1
    else
      unchanged=unchanged+1
    end if
    write(*,'(A,I0,13A,L1)') 'CASE=',i,' C=',bi_to_string(c),' T=',bi_to_string(t), &
      ' RAW=',bi_to_string(a%discovery%rawDistance),' CHRONO=',bi_to_string(a%chronologicalDistance), &
      ' EFFECTIVE=',bi_to_string(a%legacyDistance),' DISTANCE=',bi_to_string(a%distance), &
      ' CORRECTED=',a%corrected
  end do

  call dispatcher%dispatch(a,bi_from_string(trim(cDays(16))),bi_from_string(trim(tDays(16))))
  call dispatcher%dispatch(b,bi_from_string(trim(cDays(1))),bi_from_string(trim(tDays(1))))
  call check_route(a,16)
  call check_route(b,1)
  call dispatcher%dispatch(b,bi_from_string(trim(cDays(17))),bi_from_string(trim(tDays(17))))
  call check_route(a,16)
  call check_route(b,17)

  if (dispatcher%discovery%tags%discovery%base%metrics%dispatchCalls /= 46_int64 .or. &
      dispatcher%discovery%tags%discovery%base%metrics%validationCalls /= 46_int64 .or. &
      dispatcher%discovery%tags%discovery%base%metrics%wrappedErrors /= 0_int64) error stop 'Metrics'
  if (corrected /= 16 .or. unchanged /= 4) error stop 'Correction census'
  write(*,'(A)') 'STAGE07_PATCH03 CASES=20 CORRECTED=16 UNCHANGED=4 ISOLATION=2 METRICS=1'
  write(*,'(A)') 'STAGE07_PATCH03_NATIVE_GATE_PASS'
contains
  subroutine check_route(ctx,j)
    type(Patch03Context), intent(in) :: ctx
    integer, intent(in) :: j
    type(BigInt) :: expectedRaw,expectedChronological,expectedInclusive
    logical :: shouldCorrect

    expectedRaw=bi_from_string(trim(raws(j)))
    expectedChronological=bi_from_string(trim(chronos(j)))
    expectedInclusive=bi_from_string(trim(inclusives(j)))
    shouldCorrect=.not. bi_equal(expectedRaw,expectedChronological)

    if (.not. bi_equal(ctx%discovery%calculation%discovery%input,bi_from_string(trim(cDays(j))))) error stop 'Calculation input'
    if (.not. bi_equal(ctx%discovery%target%discovery%input,bi_from_string(trim(tDays(j))))) error stop 'Target input'
    if (.not. bi_equal(ctx%discovery%calculation%dayTag,bi_from_string(trim(cTags(j))))) error stop 'Calculation tag'
    if (.not. bi_equal(ctx%discovery%target%dayTag,bi_from_string(trim(tTags(j))))) error stop 'Target tag'
    if (.not. bi_equal(ctx%discovery%rawDistance,expectedRaw)) error stop 'Raw Discovery03 distance'
    if (ctx%discovery%rawCalls /= 1 .or. ctx%discovery%phase /= 6 .or. &
        ctx%discovery%branchTrace /= 'DISCOVERY03_OLD_DISTANCE') error stop 'Discovery03 trace'
    if (ctx%discovery%calculation%patchCalls /= 1 .or. ctx%discovery%target%patchCalls /= 1 .or. &
        ctx%discovery%calculation%discovery%rawCalls /= 1 .or. &
        ctx%discovery%target%discovery%rawCalls /= 1) error stop 'Prior calls'
    if (ctx%discovery%calculation%discovery%base%phase /= 5 .or. &
        ctx%discovery%target%discovery%base%phase /= 5 .or. &
        ctx%discovery%calculation%discovery%base%subPhase /= 2 .or. &
        ctx%discovery%target%discovery%base%subPhase /= 2 .or. &
        ctx%discovery%calculation%discovery%base%traceCount /= 3 .or. &
        ctx%discovery%target%discovery%base%traceCount /= 3) error stop 'Prior phase'
    if (ctx%discovery%calculation%discovery%base%branchTrace(3) /= 'PATCH02_SIGN_AWARE_DAY_TAG' .or. &
        ctx%discovery%target%discovery%base%branchTrace(3) /= 'PATCH02_SIGN_AWARE_DAY_TAG') error stop 'Prior trace'
    if (.not. bi_equal(ctx%chronologicalDistance,expectedChronological)) error stop 'Chronological distance'
    if (.not. bi_equal(ctx%legacyDistance,expectedChronological)) error stop 'Corrected legacy distance'
    if (.not. bi_equal(ctx%distance,expectedInclusive)) error stop 'Inclusive distance'
    if (ctx%corrected .neqv. shouldCorrect) error stop 'Correction flag'
    if (ctx%patchCalls /= 1 .or. ctx%phase /= 7 .or. &
        ctx%branchTrace /= 'PATCH03_CHRONOLOGICAL_DISTANCE') error stop 'Patch03 trace'
  end subroutine
end program
