program stage11_patch05
  use iso_fortran_env, only: int64
  use big_integer, only: BigInt, bi_from_string, bi_to_string, bi_add_small, bi_mul_small, bi_equal
  use patch04_stones, only: savePatch, getStoneTableThroughLegacyBuilder
  use discovery05_hidden, only: buildHiddenWithBackwardStorage, readHiddenDirect
  use patch05_hidden, only: hiddenByNearness
  implicit none

  integer :: case_id, row, field, slot, different_count
  type(BigInt) :: table(5, 46), stones(5, 7), counts(5), counts_before(5)
  type(BigInt) :: changed_counts(5), hidden(7), repeat_hidden(7), changed_hidden(7)
  type(BigInt) :: snapshot(7), near_value, direct_value, m, two_m, three_m, m_plus_one

  table = getStoneTableThroughLegacyBuilder()
  stones = table(:, 1:7)

  do row = 1, 7
    write(*, '(A,I0)', advance='no') 'STONE|', row
    do field = 1, 5
      write(*, '(A)', advance='no') '|' // bi_to_string(stones(field, row))
    end do
    write(*, *)
  end do

  do case_id = 1, 3
    select case (case_id)
    case (1)
      counts = [bi_from_string('1'), bi_from_string('1'), bi_from_string('1'), &
                bi_from_string('1'), bi_from_string('1')]
    case (2)
      counts = [bi_from_string('3'), bi_from_string('5'), bi_from_string('7'), &
                bi_from_string('11'), bi_from_string('13')]
    case (3)
      counts = [bi_from_string('170141183460469231731687303715884105727'), &
                bi_from_string('170141183460469231731687303715884105726'), &
                bi_from_string('1'), bi_from_string('2'), bi_from_string('3')]
    end select

    counts_before = counts
    write(*, '(A,I0)', advance='no') 'COUNTS|', case_id
    do field = 1, 5
      write(*, '(A)', advance='no') '|' // bi_to_string(counts(field))
    end do
    write(*, *)

    call buildHiddenWithBackwardStorage(counts, stones, hidden)
    do field = 1, 5
      if (.not. bi_equal(counts(field), counts_before(field))) error stop 'counts input mutated'
    end do
    do row = 1, 7
      do field = 1, 5
        if (.not. bi_equal(stones(field, row), table(field, row))) error stop 'stone input mutated'
      end do
    end do

    snapshot = hidden
    do slot = 1, 7
      write(*, '(A,I0,A,I0,A,A)') 'RAW|', case_id, '|', slot, '|', bi_to_string(hidden(slot))
      direct_value = readHiddenDirect(hidden, slot)
      write(*, '(A,I0,A,I0,A,A)') 'DIRECT|', case_id, '|', slot, '|', bi_to_string(direct_value)
      near_value = hiddenByNearness(hidden, slot)
      write(*, '(A,I0,A,I0,A,A)') 'NEAR|', case_id, '|', slot, '|', bi_to_string(near_value)
    end do
    do slot = 1, 7
      if (.not. bi_equal(hidden(slot), snapshot(slot))) error stop 'accessor changed physical array'
    end do

    call buildHiddenWithBackwardStorage(counts, stones, repeat_hidden)
    do slot = 1, 7
      if (.not. bi_equal(hidden(slot), repeat_hidden(slot))) error stop 'repeat output differs'
      write(*, '(A,I0,A,I0,A,A)') 'REPEAT|', case_id, '|', slot, '|', bi_to_string(repeat_hidden(slot))
      near_value = hiddenByNearness(repeat_hidden, slot)
      write(*, '(A,I0,A,I0,A,A)') 'NEAR_REPEAT|', case_id, '|', slot, '|', bi_to_string(near_value)
    end do

    changed_counts = counts
    changed_counts(1) = bi_add_small(changed_counts(1), 1_int64)
    call buildHiddenWithBackwardStorage(changed_counts, stones, changed_hidden)
    different_count = 0
    do slot = 1, 7
      if (.not. bi_equal(hidden(slot), changed_hidden(slot))) different_count = different_count + 1
      write(*, '(A,I0,A,I0,A,A)') 'CHANGED|', case_id, '|', slot, '|', bi_to_string(changed_hidden(slot))
      direct_value = readHiddenDirect(changed_hidden, slot)
      write(*, '(A,I0,A,I0,A,A)') 'CHANGED_DIRECT|', case_id, '|', slot, '|', bi_to_string(direct_value)
      near_value = hiddenByNearness(changed_hidden, slot)
      write(*, '(A,I0,A,I0,A,A)') 'NEAR_CHANGED|', case_id, '|', slot, '|', bi_to_string(near_value)
    end do
    do slot = 1, 7
      near_value = hiddenByNearness(hidden, slot)
      write(*, '(A,I0,A,I0,A,A)') 'NEAR_AFTER|', case_id, '|', slot, '|', bi_to_string(near_value)
      if (.not. bi_equal(hidden(slot), snapshot(slot))) error stop 'original physical array changed'
    end do
    if (different_count < 1) error stop 'changed input did not change hidden output'
    do field = 1, 5
      if (.not. bi_equal(counts(field), counts_before(field))) error stop 'original counts changed'
    end do
  end do

  m = bi_from_string('170141183460469231731687303715884105727')
  two_m = bi_mul_small(m, 2_int64)
  three_m = bi_mul_small(m, 3_int64)
  m_plus_one = bi_add_small(m, 1_int64)
  if (.not. bi_equal(savePatch(m), m)) error stop 'SAVE(M)'
  if (.not. bi_equal(savePatch(two_m), m)) error stop 'SAVE(2M)'
  if (.not. bi_equal(savePatch(three_m), m)) error stop 'SAVE(3M)'
  if (.not. bi_equal(savePatch(m_plus_one), bi_from_string('1'))) error stop 'SAVE(M+1)'

  write(*, '(A)') 'NATIVE_INPUT_ISOLATION=3/3'
  write(*, '(A)') 'NATIVE_REPEAT=3/3'
  write(*, '(A)') 'NATIVE_CHANGED_INPUT=3/3'
  write(*, '(A)') 'SAVE_BOUNDARIES=4/4'
  write(*, '(A)') 'STAGE10_DISCOVERY05_NATIVE_PROBE_COMPLETE'
end program stage11_patch05
