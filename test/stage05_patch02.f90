program stage05_patch02
  use iso_fortran_env, only: int64
  use big_integer
  use normative_oracle_core, only: day_count
  use patch02_day_tag
  implicit none
  type(Patch02Dispatcher) :: dispatcher
  type(Patch02Context) :: a,b
  type(BigInt) :: x,rank,raw,decoded,half,f,observed(17)
  integer :: i,corrected,preserved,pairs
  character(len=48), parameter :: days(17) = [character(len=48) :: &
    '-15055671', &
    '-15055672', &
    '-15055670', &
    '-15055673', &
    '-15055669', &
    '-15055674', &
    '-15055668', &
    '-29832820', &
    '-278522', &
    '-2162539319', &
    '2132427977', &
    '-9223372036869831479', &
    '9223372036839720137', &
    '-170141183460469231731687303715899161399', &
    '170141183460469231731687303715869050057', &
    '-10000000000000000000000000000000015055671', &
    '9999999999999999999999999999999984944329']
  character(len=48), parameter :: ranks(17) = [character(len=48) :: &
    '1', &
    '2', &
    '3', &
    '4', &
    '5', &
    '6', &
    '7', &
    '29554298', &
    '29554299', &
    '4294967296', &
    '4294967297', &
    '18446744073709551616', &
    '18446744073709551617', &
    '340282366920938463463374607431768211456', &
    '340282366920938463463374607431768211457', &
    '20000000000000000000000000000000000000000', &
    '20000000000000000000000000000000000000001']
  character(len=48), parameter :: raws(17) = [character(len=48) :: &
    '0', &
    '2', &
    '2', &
    '4', &
    '4', &
    '6', &
    '6', &
    '29554298', &
    '29554298', &
    '4294967296', &
    '4294967296', &
    '18446744073709551616', &
    '18446744073709551616', &
    '340282366920938463463374607431768211456', &
    '340282366920938463463374607431768211456', &
    '20000000000000000000000000000000000000000', &
    '20000000000000000000000000000000000000000']

  f=bi_from_string('-15055671')
  corrected=0; preserved=0; pairs=0
  do i=1,17
    x=bi_from_string(trim(days(i)))
    rank=bi_from_string(trim(ranks(i)))
    raw=bi_from_string(trim(raws(i)))
    half=bi_floor_div(rank,bi_from_string('2'))
    if (bi_is_zero(bi_mod(rank,bi_from_string('2')))) then
      decoded=bi_sub(f,half)
    else
      decoded=bi_add(f,half)
    end if
    if (.not. bi_equal(decoded,x)) error stop 'Inverse rank'
    if (.not. bi_equal(day_count(x),rank)) error stop 'Clean oracle'
    call dispatcher%dispatch(a,x)
    call check_route(a,x,raw,rank)
    observed(i)=a%dayTag
    if (bi_equal(raw,rank)) then
      preserved=preserved+1
    else
      if (.not. bi_equal(bi_sub(rank,raw),bi_one())) error stop 'Delta'
      corrected=corrected+1
    end if
    write(*,'(A,I0,6A)') 'CASE=',i,' DAY=',bi_to_string(x), &
      ' RAW=',bi_to_string(a%discovery%rawDayTag),' TAG=',bi_to_string(a%dayTag)
  end do
  do i=2,16,2
    if (.not. bi_equal(bi_sub(observed(i+1),observed(i)),bi_one())) error stop 'Mirrored ranks'
    pairs=pairs+1
  end do
  call dispatcher%dispatch(a,f)
  call dispatcher%dispatch(b,bi_from_string(trim(days(17))))
  call check_route(a,f,bi_zero(),bi_one())
  call check_route(b,bi_from_string(trim(days(17))),bi_from_string(trim(raws(17))),bi_from_string(trim(ranks(17))))
  call dispatcher%dispatch(b,bi_from_string(trim(days(2))))
  call check_route(a,f,bi_zero(),bi_one())
  call check_route(b,bi_from_string(trim(days(2))),bi_from_string(trim(raws(2))),bi_from_string(trim(ranks(2))))
  if (dispatcher%discovery%base%metrics%dispatchCalls /= 20_int64 .or. &
      dispatcher%discovery%base%metrics%validationCalls /= 20_int64 .or. &
      dispatcher%discovery%base%metrics%wrappedErrors /= 0_int64) error stop 'Metrics'
  if (corrected /= 9 .or. preserved /= 8 .or. pairs /= 8) error stop 'Census'
  write(*,'(A)') 'STAGE05_PATCH02 CASES=17 CORRECTED=9 PRESERVED=8 PAIRS=8 ISOLATION=2 METRICS=1'
  write(*,'(A)') 'STAGE05_PATCH02_NATIVE_GATE_PASS'
contains
  subroutine check_route(ctx,day,raw,rank)
    type(Patch02Context), intent(in) :: ctx
    type(BigInt), intent(in) :: day,raw,rank
    if (.not. bi_equal(ctx%discovery%input,day)) error stop 'Input'
    if (.not. bi_equal(ctx%discovery%rawDayTag,raw)) error stop 'Raw preserved'
    if (.not. bi_equal(ctx%dayTag,rank)) error stop 'Corrected rank'
    if (ctx%discovery%rawCalls /= 1 .or. ctx%patchCalls /= 1) error stop 'Calls'
    if (ctx%discovery%base%phase /= 5 .or. ctx%discovery%base%subPhase /= 2 .or. &
        ctx%discovery%base%traceCount /= 3) error stop 'Route'
    if (ctx%discovery%base%branchTrace(1) /= 'BOOTSTRAP_BASE_DISPATCH' .or. &
        ctx%discovery%base%branchTrace(2) /= 'DISCOVERY02_OLD_DAY_TAG' .or. &
        ctx%discovery%base%branchTrace(3) /= 'PATCH02_SIGN_AWARE_DAY_TAG') error stop 'Trace'
  end subroutine
end program
