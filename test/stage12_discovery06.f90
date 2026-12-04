program stage12_discovery06
  use iso_fortran_env, only: output_unit
  use big_integer, only: BigInt, bi_from_string, bi_to_string
  use patch05_hidden, only: hiddenByNearness
  use discovery06_history, only: legacyPrior
  implicit none
  type(BigInt) :: dropStore(46), legacyHidden(7), value
  integer :: vector, i, back, j, b, slot
  integer, parameter :: backs(3) = [1,3,7]
  character(32) :: arg
  character(80) :: number
  if (command_argument_count() /= 3) error stop 'three arguments required'
  call get_command_argument(1,arg)
  read(arg,*) vector
  call get_command_argument(2,arg)
  read(arg,*) i
  call get_command_argument(3,arg)
  read(arg,*) back
  if (vector < 1 .or. vector > 2) error stop 'vector'
  do j=1,46
    write(number,'(I1,A,I3.3)') vector, repeat('0',30), j
    dropStore(j)=bi_from_string(trim(number))
  end do
  do j=1,7
    write(number,'(I1,A,I3.3)') vector, repeat('0',30), 108-j
    legacyHidden(j)=bi_from_string(trim(number))
  end do
  if (i==0 .and. back==0) then
    do i=1,46
      do b=1,3
        back=backs(b)
        slot=i-back
        if (slot>=1) then
          value=legacyPrior(dropStore,i,back)
          write(*,'(I0,A,I0,A,I0,A,A)') i,'|',back,'|',slot,'|',bi_to_string(value)
        end if
      end do
    end do
  else
    if (i<1 .or. i>46 .or. .not. any(backs==back)) error stop 'invalid probe'
    slot=i-back
    if (slot>=1 .or. slot< -6) error stop 'not a hidden boundary'
    ! This reference read documents the expected value; it is NOT a fallback.
    value=hiddenByNearness(legacyHidden,1-slot)
    write(*,'(A,I0,A,I0,A,I0,A,A)') 'ATTEMPT|',i,'|',back,'|',slot,'|',bi_to_string(value)
    flush(output_unit)
    value=legacyPrior(dropStore,i,back)
    write(*,'(A,A)') 'UNEXPECTED_RETURN|',bi_to_string(value)
  end if
end program stage12_discovery06
