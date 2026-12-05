program stage16_discovery08
  use iso_fortran_env, only: int64
  use big_integer, only: BigInt, bi_from_int64, bi_from_string
  use discovery08_permutation_unrank, only: oldPermutationUnrank0Checked, legacyOrderFromValue
  implicit none

  integer, parameter :: EDGE_COUNT = 8
  character(len=80), parameter :: EDGE_VALUES(EDGE_COUNT) = [character(len=80) :: &
       '0', '-1', '-720', '721', '720', &
       '1000000000000000000000000000000000000000000000000721', &
       '-1000000000000000000000000000000000000000000000000001', &
       '123456789012345678901234567890123456789012345678901234567890']

  type(BigInt) :: value
  integer(int64) :: rank0
  integer :: order(6), status, v, i

  do v = 1, 720
     value = bi_from_int64(int(v, int64))
     call legacyOrderFromValue(value, rank0, order, status)
     if (status /= 0) error stop 'legacy unrank failed for in-range drop value'
     write(*,'(A,I0,A,I0,6(A,I0))') 'LEGACY_ORDER|', v, '|', rank0, &
          '|', order(1), ',', order(2), ',', order(3), ',', order(4), ',', order(5), ',', order(6)
  end do

  do i = 1, EDGE_COUNT
     value = bi_from_string(trim(EDGE_VALUES(i)))
     call legacyOrderFromValue(value, rank0, order, status)
     if (status /= 0) error stop 'legacy unrank failed for BigInt edge value'
     write(*,'(A,A,A,I0,6(A,I0))') 'LEGACY_EDGE|', trim(EDGE_VALUES(i)), '|', rank0, &
          '|', order(1), ',', order(2), ',', order(3), ',', order(4), ',', order(5), ',', order(6)
  end do

  call oldPermutationUnrank0Checked(-1_int64, order, status)
  if (status /= 1 .or. any(order /= -1)) error stop 'rank -1 was not rejected'
  call oldPermutationUnrank0Checked(720_int64, order, status)
  if (status /= 1 .or. any(order /= -1)) error stop 'rank 720 was not rejected'

  write(*,'(A)') 'LEGACY_RANK_BOUNDS=PASS'
  write(*,'(A)') 'STAGE16_DISCOVERY08_PROBE_COMPLETE'
end program stage16_discovery08
