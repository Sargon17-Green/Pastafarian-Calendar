program stage17_patch08
  use iso_fortran_env, only: int64
  use big_integer, only: BigInt, bi_from_int64, bi_from_string
  use discovery08_permutation_unrank, only: legacyOrderFromValue, oldPermutationUnrank0Checked
  use patch08_permutation_rank, only: patchOneBasedFromValue, patchRank0FromValue, orderPatchFromValue
  implicit none

  integer, parameter :: EDGE_COUNT = 8
  character(len=80), parameter :: EDGE_VALUES(EDGE_COUNT) = [character(len=80) :: &
       '0', '-1', '-720', '721', '720', &
       '1000000000000000000000000000000000000000000000000721', &
       '-1000000000000000000000000000000000000000000000000001', &
       '123456789012345678901234567890123456789012345678901234567890']

  type(BigInt) :: value
  integer(int64) :: oneBased, rank0, legacyRank0
  integer :: order(6), legacyOrder(6), status, legacyStatus, v, i

  do v = 1, 720
     value = bi_from_int64(int(v, int64))
     oneBased = patchOneBasedFromValue(value)
     rank0 = patchRank0FromValue(value)
     call orderPatchFromValue(value, rank0, order, status)
     call legacyOrderFromValue(value, legacyRank0, legacyOrder, legacyStatus)

     if (status /= 0) error stop 'Patch08 unrank failed for in-range drop value'
     if (legacyStatus /= 0) error stop 'Stage16 legacy unrank failed for in-range drop value'
     if (oneBased /= int(v, int64)) error stop 'Patch08 one-based rank mismatch'
     if (rank0 /= int(v - 1, int64)) error stop 'Patch08 zero-based rank mismatch'
     if (legacyRank0 /= modulo(int(v, int64), 720_int64)) error stop 'Stage16 legacy rank changed'
     if (rank0 == legacyRank0 .or. all(order == legacyOrder)) then
        error stop 'Patch08 did not correct the Stage16 one-based/zero-based offset'
     end if

     write(*,'(A,I0,A,I0,A,I0,6(A,I0))') 'PATCH08_ORDER|', v, '|', oneBased, '|', rank0, &
          '|', order(1), ',', order(2), ',', order(3), ',', order(4), ',', order(5), ',', order(6)
  end do

  do i = 1, EDGE_COUNT
     value = bi_from_string(trim(EDGE_VALUES(i)))
     oneBased = patchOneBasedFromValue(value)
     rank0 = patchRank0FromValue(value)
     call orderPatchFromValue(value, rank0, order, status)
     call legacyOrderFromValue(value, legacyRank0, legacyOrder, legacyStatus)

     if (status /= 0) error stop 'Patch08 unrank failed for BigInt edge value'
     if (legacyStatus /= 0) error stop 'Stage16 legacy unrank failed for BigInt edge value'
     if (oneBased < 1_int64 .or. oneBased > 720_int64) error stop 'Patch08 one-based edge outside 1..720'
     if (rank0 /= oneBased - 1_int64) error stop 'Patch08 edge rank conversion mismatch'
     if (rank0 == legacyRank0 .or. all(order == legacyOrder)) then
        error stop 'Patch08 edge did not correct the Stage16 legacy offset'
     end if

     write(*,'(A,A,A,I0,A,I0,6(A,I0))') 'PATCH08_EDGE|', trim(EDGE_VALUES(i)), '|', oneBased, '|', rank0, &
          '|', order(1), ',', order(2), ',', order(3), ',', order(4), ',', order(5), ',', order(6)
  end do

  call oldPermutationUnrank0Checked(-1_int64, legacyOrder, status)
  if (status /= 1 .or. any(legacyOrder /= -1)) error stop 'rank -1 was not rejected'
  call oldPermutationUnrank0Checked(720_int64, legacyOrder, status)
  if (status /= 1 .or. any(legacyOrder /= -1)) error stop 'rank 720 was not rejected'

  write(*,'(A)') 'PATCH08_RANK_BOUNDS=PASS'
  write(*,'(A)') 'PATCH08_PROBE_COMPLETE'
end program stage17_patch08
