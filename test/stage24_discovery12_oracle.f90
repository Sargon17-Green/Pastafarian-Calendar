program stage24_discovery12_oracle
  use iso_fortran_env, only: iostat_end
  implicit none
  character(len=1024) :: argument
  integer :: arg_status

  call get_command_argument(1, argument, status=arg_status)
  if (arg_status /= 0 .or. len_trim(argument) == 0) then
    error stop 'expected --self-test or a Native output path'
  end if

  if (trim(argument) == '--self-test') then
    call selfTest()
  else
    call compareNative(trim(argument))
  end if

contains

  subroutine compareNative(path)
    character(len=*), intent(in) :: path
    character(len=1024) :: line, expected
    integer :: unit, io_status, rank0, queried_id
    integer :: permutation(6), fixed_next, circular_next, matches, mismatches, queries
    logical :: has_next

    open(newunit=unit, file=path, status='old', action='read', iostat=io_status)
    if (io_status /= 0) error stop 'could not open Native output'

    call expectLine(unit, 'CONTROL|PRE_LATCH_QUERY|STATUS|4|NEXT|0')
    permutation = [1, 2, 3, 4, 5, 6]
    matches = 0
    mismatches = 0
    queries = 0

    do rank0 = 0, 719
      if (rank0 > 0) then
        call nextPermutation(permutation, has_next)
        if (.not. has_next) error stop 'permutation stream ended early'
      end if

      write(expected, '("ORDER|",I0,6("|",I0))') rank0, permutation
      call expectLine(unit, trim(expected))

      do queried_id = 1, 6
        fixed_next = fixedSuccessor(queried_id)
        write(expected, '("QUERY|",I0,"|",I0,"|",I0,"|0")') &
            rank0, queried_id, fixed_next
        call expectLine(unit, trim(expected))
        circular_next = circularSuccessor(permutation, queried_id)
        if (fixed_next == circular_next) then
          matches = matches + 1
        else
          mismatches = mismatches + 1
        end if
        queries = queries + 1
      end do
    end do

    call expectLine(unit, 'CONTROL|INVALID_QUERY_LOW|STATUS|4|NEXT|0')
    call expectLine(unit, 'CONTROL|INVALID_QUERY_HIGH|STATUS|4|NEXT|0')
    call expectLine(unit, 'CONTROL|REPEAT_QUERY|PASS')
    call expectLine(unit, 'CONTROL|LATCH_UNCHANGED|PASS')
    call expectLine(unit, 'CONTROL|CURRENT_ORDER_UNCHANGED|PASS')
    call expectLine(unit, 'CONTROL|LATCH_DIFFERS_FROM_CURRENT_ORDER|PASS')
    call expectLine(unit, 'STAGE24_DISCOVERY12_NATIVE_COMPLETE|720|4320')

    read(unit, '(A)', iostat=io_status) line
    if (io_status /= iostat_end) error stop 'unexpected trailing Native output'
    close(unit)

    if (queries /= 4320) error stop 'oracle query count mismatch'
    if (matches /= 864 .or. mismatches /= 3456) then
      error stop 'unexpected fixed-ID successor divergence counts'
    end if
    print '(A)', 'STAGE24_DISCOVERY12_ORACLE_PASS|720|4320|3456|864'
  end subroutine compareNative

  subroutine expectLine(unit_in, expected_line)
    integer, intent(in) :: unit_in
    character(len=*), intent(in) :: expected_line
    character(len=1024) :: actual_line
    integer :: status

    read(unit_in, '(A)', iostat=status) actual_line
    if (status /= 0) error stop 'Native output ended before expected line'
    if (trim(actual_line) /= trim(expected_line)) then
      write(*, '(A)') 'EXPECTED: '//trim(expected_line)
      write(*, '(A)') 'ACTUAL:   '//trim(actual_line)
      error stop 'Native output differs from independent oracle'
    end if
  end subroutine expectLine

  integer function fixedSuccessor(id) result(next_id)
    integer, intent(in) :: id
    next_id = modulo(id, 6) + 1
  end function fixedSuccessor

  integer function circularSuccessor(order_in, queried_id) result(next_id)
    integer, intent(in) :: order_in(6), queried_id
    integer :: position, k

    position = 0
    do k = 1, 6
      if (order_in(k) == queried_id) then
        position = k
        exit
      end if
    end do
    if (position == 0) error stop 'oracle query ID absent from permutation'
    next_id = order_in(modulo(position, 6) + 1)
  end function circularSuccessor

  subroutine nextPermutation(values, has_next)
    integer, intent(inout) :: values(6)
    logical, intent(out) :: has_next
    integer :: i, j, temporary, left, right

    i = 5
    do while (i >= 1)
      if (values(i) < values(i + 1)) exit
      i = i - 1
    end do
    if (i == 0) then
      has_next = .false.
      return
    end if

    j = 6
    do while (values(j) <= values(i))
      j = j - 1
    end do
    temporary = values(i)
    values(i) = values(j)
    values(j) = temporary

    left = i + 1
    right = 6
    do while (left < right)
      temporary = values(left)
      values(left) = values(right)
      values(right) = temporary
      left = left + 1
      right = right - 1
    end do
    has_next = .true.
  end subroutine nextPermutation

  integer function matchCount(order_in) result(total)
    integer, intent(in) :: order_in(6)
    integer :: id
    total = 0
    do id = 1, 6
      if (fixedSuccessor(id) == circularSuccessor(order_in, id)) total = total + 1
    end do
  end function matchCount

  logical function validPermutation(order_in) result(valid)
    integer, intent(in) :: order_in(6)
    integer :: id
    valid = .false.
    if (any(order_in < 1) .or. any(order_in > 6)) return
    do id = 1, 6
      if (count(order_in == id) /= 1) return
    end do
    valid = .true.
  end function validPermutation

  subroutine selfTest()
    integer :: identity(6), reverse_order(6), order(6), permutation_count
    integer :: total_matches, total_queries
    logical :: more

    identity = [1, 2, 3, 4, 5, 6]
    reverse_order = [6, 5, 4, 3, 2, 1]
    if (.not. validPermutation(identity)) error stop 'identity permutation self-test'
    if (.not. validPermutation(reverse_order)) error stop 'reverse permutation self-test'
    if (fixedSuccessor(1) /= 2) error stop 'fixed successor lower ID self-test'
    if (fixedSuccessor(6) /= 1) error stop 'fixed successor wrap self-test'
    if (circularSuccessor(identity, 6) /= 1) error stop 'identity circular wrap self-test'
    if (circularSuccessor(reverse_order, 6) /= 5) error stop 'reverse circular successor self-test'
    if (matchCount(identity) /= 6) error stop 'identity match count self-test'
    if (matchCount(reverse_order) /= 0) error stop 'reverse match count self-test'

    order = identity
    permutation_count = 1
    total_matches = matchCount(order)
    total_queries = 6
    do
      call nextPermutation(order, more)
      if (.not. more) exit
      if (.not. validPermutation(order)) error stop 'enumerated permutation invalid'
      permutation_count = permutation_count + 1
      total_matches = total_matches + matchCount(order)
      total_queries = total_queries + 6
    end do
    if (permutation_count /= 720 .or. total_queries /= 4320) then
      error stop 'permutation enumeration count self-test'
    end if
    if (total_matches /= 864) error stop 'aggregate match count self-test'
    print '(A)', 'STAGE24_DISCOVERY12_ORACLE_SELFTEST=9/9'
  end subroutine selfTest

end program stage24_discovery12_oracle
