program stage27_patch13
  use iso_fortran_env, only: input_unit, output_unit, iostat_end
  use discovery13_biased_selector, only: k => selector_kind
  use patch13_directional_selector, only: answer_ring_max, patched_small_pick, select_on_ring
  implicit none
  integer(k) :: m, n, first, pick, limit, accepted_x, offset
  integer :: step, status, ios, rows

  if (bit_size(0_k) /= 128 .or. answer_ring_max /= 170141183460469231731687303715884105727_k) &
    error stop 'The checked selector needs the signed 128-bit ring'
  rows = 0
  do
    read(input_unit, *, iostat=ios) m, n, first, step
    if (ios == iostat_end) exit
    if (ios /= 0) error stop 'Invalid fixture record'
    if (m == answer_ring_max) then
      call patched_small_pick(first, step, n, pick, status, limit, accepted_x, offset)
    else
      call select_on_ring(m, first, step, n, pick, status, limit, accepted_x, offset)
    end if
    if (m < 1_k .or. n < 1_k .or. n > m .or. first < 1_k .or. first > m .or. &
        (step /= -1 .and. step /= 1)) then
      if (status /= 1 .or. any([limit, accepted_x, offset, pick] /= 0_k)) error stop 'Unsafe invalid result'
    else
      if (status /= 0 .or. limit /= m - modulo(m, n)) error stop 'Wrong valid status or limit'
      if (accepted_x < 1_k .or. accepted_x > limit) error stop 'Acceptance outside interval'
      if (offset < 0_k .or. offset > m - limit) error stop 'Offset outside rejected suffix'
      if (pick < 1_k .or. pick > n) error stop 'Selection outside bucket range'
      if (m <= 20_k) call walk_small_ring()
    end if
    write(output_unit, '(8(I0,1X),I0)') m, n, first, step, status, limit, accepted_x, offset, pick
    rows = rows + 1
  end do
  write(output_unit, '(A,1X,I0)') 'END', rows

contains

  ! Literal unit steps give an independent small-domain regression for the shortcut.
  subroutine walk_small_ring()
    integer(k) :: y, count, expected_pick

    y = first
    count = 0_k
    do while (y > limit)
      if (count >= m) error stop 'No acceptable answer within one lap'
      y = y + int(step, k)
      if (y > m) y = 1_k
      if (y < 1_k) y = m
      count = count + 1_k
    end do
    expected_pick = y
    do while (expected_pick > n)
      expected_pick = expected_pick - n
    end do
    if (y /= accepted_x .or. count /= offset .or. expected_pick /= pick) error stop 'Small ring disagreement'
  end subroutine walk_small_ring
end program stage27_patch13
