program stage09_patch04
  use iso_fortran_env, only: int64
  use big_integer, only: BigInt, bi_to_string, bi_equal, bi_from_string, bi_mul_small, bi_add_small
  use patch04_stones, only: savePatch, stonePatch, getStoneTableThroughLegacyBuilder
  implicit none

  integer :: i, j
  type(BigInt) :: table(5, 46), legacyRaw(5, 45)
  type(BigInt) :: seed(5), repeatPatched(5), repeatRaw(5)
  type(BigInt) :: m, twoM, threeM, mPlusOne

  table = getStoneTableThroughLegacyBuilder(legacyRaw)

  do i = 1, 46
    write(*, '(A,I0)', advance='no') 'TABLE|', i
    do j = 1, 5
      write(*, '(A)', advance='no') '|' // bi_to_string(table(j, i))
    end do
    write(*, *)
  end do

  do i = 1, 45
    write(*, '(A,I0)', advance='no') 'RAW|', i + 1
    do j = 1, 5
      write(*, '(A)', advance='no') '|' // bi_to_string(legacyRaw(j, i))
    end do
    write(*, *)
  end do

  seed = table(:, 1)
  call stonePatch(2, seed, repeatPatched, repeatRaw)
  do j = 1, 5
    if (.not. bi_equal(seed(j), table(j, 1))) error stop 'stonePatch mutated its input snapshot'
    if (.not. bi_equal(repeatPatched(j), table(j, 2))) error stop 'repeat patch differs from builder row 2'
    if (.not. bi_equal(repeatRaw(j), legacyRaw(j, 1))) error stop 'repeat legacy clone differs from row 2'
  end do

  write(*, '(A)', advance='no') 'REPEAT|2'
  do j = 1, 5
    write(*, '(A)', advance='no') '|' // bi_to_string(repeatPatched(j))
  end do
  write(*, '(A)', advance='no') '|RAW'
  do j = 1, 5
    write(*, '(A)', advance='no') '|' // bi_to_string(repeatRaw(j))
  end do
  write(*, *)

  m = bi_from_string('170141183460469231731687303715884105727')
  twoM = bi_mul_small(m, 2_int64)
  threeM = bi_mul_small(m, 3_int64)
  mPlusOne = bi_add_small(m, 1_int64)
  if (.not. bi_equal(savePatch(m), m)) error stop 'SAVE(M)'
  if (.not. bi_equal(savePatch(twoM), m)) error stop 'SAVE(2M)'
  if (.not. bi_equal(savePatch(threeM), m)) error stop 'SAVE(3M)'
  if (.not. bi_equal(savePatch(mPlusOne), bi_from_string('1'))) error stop 'SAVE(M+1)'

  write(*, '(A)') 'SAVE_BOUNDARIES=4/4'
  write(*, '(A)') 'INPUT_UNCHANGED=1'
  write(*, '(A)') 'STAGE09_PATCH04_NATIVE_PROBE_COMPLETE'
end program stage09_patch04
