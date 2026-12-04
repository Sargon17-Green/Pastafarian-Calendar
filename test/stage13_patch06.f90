program stage13_patch06
  use big_integer, only: BigInt, bi_from_string, bi_to_string, bi_equal
  use patch06_history, only: priorPatch
  implicit none
  integer, parameter :: BACKS(3) = [1, 3, 7]
  integer, parameter :: VECTORS(3) = [1, 2, 1]
  type(BigInt) :: dropStore(46), legacyHidden(7), dropBefore(46), hiddenBefore(7), value
  integer :: passId, vector, i, j, back, slot

  do passId = 1, 3
    vector = VECTORS(passId)
    call seed(vector, dropStore, legacyHidden)
    dropBefore = dropStore
    hiddenBefore = legacyHidden
    write(*, '(A,I0,A,I0)') 'DATASET|', passId, '|', vector

    do i = 1, 46
      do j = 1, 3
        back = BACKS(j)
        slot = i - back
        value = priorPatch(dropStore, legacyHidden, i, back)
        if (slot >= 1) then
          write(*, '(A,I0,A,I0,A,I0,A,I0,A,I0,A,A,A,A)') &
            'RESULT|', passId, '|', vector, '|', i, '|', back, '|', slot, '|', 'VISIBLE', '|', bi_to_string(value)
        else
          write(*, '(A,I0,A,I0,A,I0,A,I0,A,I0,A,A,A,A)') &
            'RESULT|', passId, '|', vector, '|', i, '|', back, '|', slot, '|', 'HIDDEN', '|', bi_to_string(value)
        end if
      end do
    end do

    do j = 1, 46
      if (.not. bi_equal(dropStore(j), dropBefore(j))) error stop 'dropStore input mutated'
    end do
    do j = 1, 7
      if (.not. bi_equal(legacyHidden(j), hiddenBefore(j))) error stop 'legacyHidden input mutated'
    end do
    write(*, '(A,I0,A,A)') 'INPUTS_UNCHANGED|', passId, '|', 'PASS'
  end do

  write(*, '(A)') 'STAGE13_PATCH06_NATIVE_PROBE_COMPLETE'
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
end program stage13_patch06
