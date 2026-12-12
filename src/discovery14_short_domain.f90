module discovery14_short_domain
  use big_integer, only: BigInt, bi_is_positive, bi_is_zero, bi_from_string, bi_floor_div, bi_to_string
  use discovery13_biased_selector, only: k => selector_kind
  use patch13_directional_selector, only: patched_small_pick, select_on_ring, answer_ring_max
  implicit none
  private
  public :: observe_short_domain
contains
  subroutine observe_short_domain(m, n, first, step, limit, pick, status)
    integer(k), intent(in) :: m, first
    type(BigInt), intent(in) :: n
    integer, intent(in) :: step
    integer(k), intent(out) :: limit, pick
    integer, intent(out) :: status
    type(BigInt) :: ring, blocks
    character(len=48) :: decimal
    integer(k) :: count, accepted_x, offset

    status = 1
    limit = 0_k
    pick = 0_k
    if (m < 2_k .or. first < 1_k .or. first > m) return
    if (step /= -1 .and. step /= 1) return
    if (.not. bi_is_positive(n)) return
    write(decimal, '(I0)') m
    ring = bi_from_string(trim(decimal))
    blocks = bi_floor_div(ring, n)
    ! The legacy short path presupposes at least one complete block.
    ! Zero blocks means every answer in 1..m exceeds the covered limit.
    ! Status 2 records the empty interval without attempting an infinite search.
    if (bi_is_zero(blocks)) then
      status = 2
      return
    end if

    ! Only after proving 1 <= n <= m can we narrow the count for Patch13.
    decimal = bi_to_string(n)
    read(decimal, *) count
    if (m == answer_ring_max) then
      call patched_small_pick(first, step, count, pick, status, limit, accepted_x, offset)
    else
      call select_on_ring(m, first, step, count, pick, status, limit, accepted_x, offset)
    end if
  end subroutine observe_short_domain
end module discovery14_short_domain
