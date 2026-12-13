program stage29_patch14
  use iso_fortran_env, only: input_unit, output_unit, iostat_end
  use big_integer, only: BigInt, bi_from_string, bi_to_string, bi_is_positive, bi_compare, bi_to_int64
  use discovery13_biased_selector, only: k => selector_kind
  use patch13_directional_selector, only: answer_ring_max
  use patch14_wide_selector, only: selection_trace, patched_pick, pick_on_ring
  implicit none
  type(BigInt) :: n
  type(selection_trace) :: trace
  integer(k) :: m, first
  integer :: step, ios, rows
  character(len=322) :: count_text
  character(len=*), parameter :: fmt = '(I0,1X,A,1X,I0,1X,I0,1X,I0,1X,I0,6(1X,A))'

  if (bit_size(0_k) /= 128 .or. answer_ring_max /= 170141183460469231731687303715884105727_k) &
    error stop 'Expected the signed 128-bit ring'
  rows = 0
  do
    read(input_unit, *, iostat=ios) m, count_text, first, step
    if (ios == iostat_end) exit
    if (ios /= 0) error stop 'Malformed selection input'
    n = bi_from_string(trim(count_text))
    if (bi_to_string(n) /= trim(count_text)) error stop 'Noncanonical count'
    if (m == answer_ring_max) then
      call patched_pick(first, step, n, trace)
    else
      call pick_on_ring(m, first, step, n, trace)
    end if
    if (bi_to_string(n) /= trim(count_text)) error stop 'Count changed'
    if (m < 2_k .or. first < 1_k .or. first > m .or. (step /= -1 .and. step /= 1)) then
      call check_invalid()
    else if (.not. bi_is_positive(n)) then
      call check_invalid()
    else
      if (trace%status /= 0 .or. trace%places < 1) error stop 'Missing selection'
      if (bi_compare(trace%space, n) < 0) error stop 'Insufficient space'
      if (.not. bi_is_positive(trace%pick)) error stop 'Nonpositive rank'
      if (bi_compare(trace%pick, n) > 0) error stop 'Rank too large'
      if (bi_compare(trace%accepted, trace%limit) > 0) error stop 'Uncovered answer'
      if (m <= 8_k .and. trace%places <= 4) call literal_walk()
    end if
    write(output_unit, fmt) m, trim(count_text), first, step, trace%status, trace%places, &
      bi_to_string(trace%space), bi_to_string(trace%initial), bi_to_string(trace%limit), &
      bi_to_string(trace%offset), bi_to_string(trace%accepted), bi_to_string(trace%pick)
    rows = rows + 1
  end do
  write(output_unit, '(A,1X,I0)') 'END', rows

contains
  subroutine check_invalid()
    if (trace%status /= 1 .or. trace%places /= 0) error stop 'Invalid control accepted'
    if (bi_to_string(trace%space) /= '0') error stop 'Invalid space'
    if (bi_to_string(trace%initial) /= '0') error stop 'Invalid initial word'
    if (bi_to_string(trace%limit) /= '0') error stop 'Invalid coverage'
    if (bi_to_string(trace%offset) /= '0') error stop 'Invalid offset'
    if (bi_to_string(trace%accepted) /= '0') error stop 'Invalid acceptance'
    if (bi_to_string(trace%pick) /= '0') error stop 'Invalid pick'
  end subroutine check_invalid

  subroutine literal_walk()
    integer(k) :: y, space, count, limit, distance, rank, digit
    integer :: i

    count = int(bi_to_int64(n), k)
    space = m ** trace%places
    if (space < count) error stop 'Small space too narrow'
    if (trace%places > 1 .and. space / m >= count) error stop 'Small space too wide'
    y = 0_k
    do i = trace%places - 1, 0, -1
      digit = modulo(first - 1_k + int(i, k) * int(step, k), m)
      y = m * y + digit
    end do
    y = y + 1_k
    limit = space - modulo(space, count)
    distance = 0_k
    do while (y > limit)
      if (distance >= space) error stop 'Literal walk exceeded one lap'
      y = y + int(step, k)
      if (y > space) y = 1_k
      if (y < 1_k) y = space
      distance = distance + 1_k
    end do
    rank = y
    do while (rank > count)
      rank = rank - count
    end do
    if (int(bi_to_int64(trace%accepted), k) /= y) error stop 'Literal position mismatch'
    if (int(bi_to_int64(trace%offset), k) /= distance) error stop 'Literal distance mismatch'
    if (int(bi_to_int64(trace%pick), k) /= rank) error stop 'Literal rank mismatch'
  end subroutine literal_walk
end program stage29_patch14
