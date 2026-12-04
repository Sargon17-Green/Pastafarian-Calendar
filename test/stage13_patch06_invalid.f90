program stage13_patch06_invalid
  use big_integer, only: BigInt, bi_from_string, bi_to_string
  use patch06_history, only: priorPatch
  implicit none
  type(BigInt) :: drops(46), shortDrops(45), hidden(7), value
  integer :: mode
  character(32) :: arg

  if (command_argument_count() /= 1) error stop 'one mode argument required'
  call get_command_argument(1, arg)
  read(arg, *) mode
  call seed(1, drops, hidden)
  shortDrops = drops(1:45)

  select case (mode)
  case (1)
    value = priorPatch(drops, hidden, 0, 1)
  case (2)
    value = priorPatch(drops, hidden, 47, 1)
  case (3)
    value = priorPatch(drops, hidden, 1, 2)
  case (4)
    value = priorPatch(shortDrops, hidden, 46, 1)
  case default
    error stop 'invalid test mode'
  end select

  write(*, '(A)') 'UNEXPECTED_RETURN|' // bi_to_string(value)
  error stop 'invalid input unexpectedly returned'
contains
  subroutine seed(vector, drops, hidden)
    integer, intent(in) :: vector
    type(BigInt), intent(out) :: drops(46), hidden(7)
    integer :: j
    character(80) :: number
    do j = 1, 46
      write(number, '(I1,A,I3.3)') vector, repeat('0', 30), j
      drops(j) = bi_from_string(trim(number))
    end do
    do j = 1, 7
      write(number, '(I1,A,I3.3)') vector, repeat('0', 30), 108-j
      hidden(j) = bi_from_string(trim(number))
    end do
  end subroutine seed
end program stage13_patch06_invalid
