program stage28_discovery14
  use iso_fortran_env, only: input_unit, output_unit, iostat_end
  use big_integer, only: BigInt, bi_from_string, bi_to_string, bi_compare, bi_is_positive
  use discovery13_biased_selector, only: k => selector_kind
  use discovery14_short_domain, only: observe_short_domain
  implicit none
  type(BigInt) :: n, ring
  character(len=322) :: count_text
  character(len=48) :: ring_text
  integer(k) :: m, first, limit, pick, position, i
  integer :: step, status, ios, rows, empty_intervals
  logical :: positive_count
  rows = 0
  empty_intervals = 0
  do
    read(input_unit, *, iostat=ios) m, count_text, first, step
    if (ios == iostat_end) exit
    if (ios /= 0) error stop 'Malformed domain observation'
    n = bi_from_string(trim(count_text))
    if (bi_to_string(n) /= trim(count_text)) error stop 'Noncanonical count'
    call observe_short_domain(m, n, first, step, limit, pick, status)
    if (bi_to_string(n) /= trim(count_text)) error stop 'Input count changed'
    positive_count = bi_is_positive(n)
    if (m < 2_k .or. first < 1_k .or. first > m .or. (step /= -1 .and. step /= 1) .or. .not. positive_count) then
      if (status /= 1 .or. limit /= 0_k .or. pick /= 0_k) error stop 'Invalid control accepted'
    else
      write(ring_text, '(I0)') m
      ring = bi_from_string(trim(ring_text))
      if (bi_compare(n, ring) > 0) then
        if (status /= 2 .or. limit /= 0_k .or. pick /= 0_k) error stop 'Missing domain gap'
        empty_intervals = empty_intervals + 1
        if (m <= 8_k) then
          position = first
          do i = 1_k, m
            if (position <= limit) error stop 'Unexpected covered answer'
            position = position + int(step, k)
            if (position < 1_k) position = m
            if (position > m) position = 1_k
          end do
          if (position /= first) error stop 'Incomplete short ring'
        end if
      else
        if (status /= 0 .or. limit < 1_k .or. pick < 1_k .or. pick > limit) error stop 'Short regression'
      end if
    end if
    write(output_unit, '(I0,1X,A,5(1X,I0))') m, trim(count_text), first, step, status, limit, pick
    rows = rows + 1
  end do
  if (empty_intervals == 0) error stop 'Missing out-of-domain vectors'
  write(output_unit, '(A,1X,I0)') 'END', rows
end program stage28_discovery14
