module patch14_wide_selector
  use big_integer, only: BigInt, bi_zero, bi_one, bi_compare, bi_is_positive, bi_from_string, bi_to_string, &
       bi_add, bi_sub, bi_mul, bi_floor_div, bi_mod
  use discovery13_biased_selector, only: k => selector_kind
  use patch13_directional_selector, only: answer_ring_max, patched_small_pick, select_on_ring
  implicit none
  private
  public :: patched_pick, pick_on_ring, selection_trace

  type :: selection_trace
    integer :: status = 1
    integer :: places = 0
    type(BigInt) :: space, initial, limit, offset, accepted, pick
  end type selection_trace

contains
  function as_big(v) result(value)
    integer(k), intent(in) :: v
    type(BigInt) :: value
    character(len=48) :: text
    write(text, '(I0)') v
    value = bi_from_string(trim(text))
  end function as_big

  subroutine patched_pick(first, step, n, result)
    integer(k), intent(in) :: first
    integer, intent(in) :: step
    type(BigInt), intent(in) :: n
    type(selection_trace), intent(out) :: result
    call pick_on_ring(answer_ring_max, first, step, n, result)
  end subroutine patched_pick

  subroutine pick_on_ring(m, first, step, n, result)
    integer(k), intent(in) :: m, first
    integer, intent(in) :: step
    type(BigInt), intent(in) :: n
    type(selection_trace), intent(out) :: result
    type(BigInt) :: ring
    integer(k) :: small_n, pick, limit, accepted, offset
    integer :: status
    character(len=48) :: text

    result%status = 1
    result%places = 0
    result%space = bi_zero()
    result%initial = bi_zero()
    result%limit = bi_zero()
    result%offset = bi_zero()
    result%accepted = bi_zero()
    result%pick = bi_zero()
    if (m < 2_k .or. first < 1_k .or. first > m) return
    if (step /= -1 .and. step /= 1) return
    if (.not. bi_is_positive(n)) return

    ! Legacy assumes a complete short block exists. Keep Patch13 intact and
    ! enter the detour only where no short answer could ever be accepted.
    ring = as_big(m)
    if (bi_compare(n, ring) > 0) then
      call wide_detour(m, ring, first, step, n, result)
      return
    end if
    ! Only now is the narrowing exact.
    text = bi_to_string(n)
    read(text, *) small_n
    if (m == answer_ring_max) then
      call patched_small_pick(first, step, small_n, pick, status, limit, accepted, offset)
    else
      call select_on_ring(m, first, step, small_n, pick, status, limit, accepted, offset)
    end if
    if (status /= 0) error stop 'Valid short selection rejected'
    result%places = 1
    result%space = ring
    result%initial = as_big(first)
    result%limit = as_big(limit)
    result%accepted = as_big(accepted)
    result%offset = as_big(offset)
    result%pick = as_big(pick)
    result%status = 0
  end subroutine pick_on_ring

  subroutine wide_detour(m, ring, first, step, n, result)
    integer(k), intent(in) :: m, first
    type(BigInt), intent(in) :: ring, n
    integer, intent(in) :: step
    type(selection_trace), intent(inout) :: result
    type(BigInt) :: weight, one
    integer(k) :: digit
    integer :: j

    one = bi_one()
    result%places = 1
    result%space = ring
    do while (bi_compare(result%space, n) < 0)
      result%space = bi_mul(result%space, ring)
      result%places = result%places + 1
    end do

    ! Index zero is the least significant digit. Advance only between reads.
    ! The zero-based digit never exceeds m-1, even at the signed maximum.
    digit = first - 1_k
    weight = one
    result%initial = one
    do j = 1, result%places
      result%initial = bi_add(result%initial, bi_mul(as_big(digit), weight))
      if (j == result%places) exit
      weight = bi_mul(weight, ring)
      if (step == 1) then
        digit = digit + 1_k
        if (digit == m) digit = 0_k
      else
        if (digit == 0_k) digit = m
        digit = digit - 1_k
      end if
    end do
    result%limit = bi_mul(bi_floor_div(result%space, n), n)
    result%accepted = result%initial
    ! OPTIMIZATION: collapse consecutive rejected unit steps on this one word.
    ! EQUIVALENCE: from Y in (L,S], moving forward rejects Y through S before
    ! reaching 1. Moving backward rejects Y through L+1 before reaching L.
    ! EDGE CASES: Y=L, Y=L+1, Y=S, L=S and offsets beyond signed 128 bits.
    ! WHY SAFE: 1 <= L <= S. Every earlier coordinate is outside [1,L].
    ! The exact offset is retained, with no fresh digit or stream mutation.
    if (bi_compare(result%initial, result%limit) > 0) then
      if (step == 1) then
        result%offset = bi_add(bi_sub(result%space, result%initial), one)
        result%accepted = one
      else
        result%offset = bi_sub(result%initial, result%limit)
        result%accepted = result%limit
      end if
    end if
    result%pick = biased_legacy_pick_big(result%accepted, n)
    result%status = 0
  end subroutine wide_detour

  ! BigInt adapter for the unchanged one-based legacy modulo rule.
  ! Neither argument can be narrowed in general. Only accepted words enter.
  function biased_legacy_pick_big(x, n) result(pick)
    type(BigInt), intent(in) :: x, n
    type(BigInt) :: pick
    pick = bi_add(bi_mod(bi_sub(x, bi_one()), n), bi_one())
  end function biased_legacy_pick_big
end module patch14_wide_selector
