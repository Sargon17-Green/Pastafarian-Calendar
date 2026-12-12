module patch13_directional_selector
  use discovery13_biased_selector, only: selector_kind, biased_legacy_pick
  implicit none
  private
  integer, parameter :: k = selector_kind
  integer(k), parameter, public :: answer_ring_max = huge(0_k)
  public :: patched_small_pick, select_on_ring

contains

  ! The historical selector over-represents the first mod(M,N) buckets.
  ! Preserve it as the final operation, after rejection, for historical fidelity.
  pure subroutine patched_small_pick(first, step, n, pick, status, limit, accepted_x, offset)
    integer(k), intent(in) :: first, n
    integer, intent(in) :: step
    integer(k), intent(out) :: pick, limit, accepted_x, offset
    integer, intent(out) :: status

    call select_on_ring(answer_ring_max, first, step, n, pick, status, limit, accepted_x, offset)
  end subroutine patched_small_pick

  pure subroutine select_on_ring(m, first, step, n, pick, status, limit, accepted_x, offset)
    integer(k), intent(in) :: m, first, n
    integer, intent(in) :: step
    integer(k), intent(out) :: pick, limit, accepted_x, offset
    integer, intent(out) :: status

    status = 1
    pick = 0_k
    limit = 0_k
    accepted_x = 0_k
    offset = 0_k
    if (m < 1_k) return
    if (n < 1_k .or. n > m) return
    if (first < 1_k .or. first > m) return
    if (step /= -1 .and. step /= 1) return

    ! OPTIMIZATION: skip a possibly enormous suffix of rejected answers in O(1).
    ! EQUIVALENCE: the rejected interval is exactly [limit+1,m]. From inside it,
    ! moving forward first reaches 1 after m-first+1 steps. Moving backward
    ! first reaches limit after first-limit steps. All earlier answers are rejected.
    ! EDGE CASES: first=limit, first=limit+1, first=m, n=1, n=m and both steps.
    ! WHY SAFE: 1 <= limit <= m, so multiplication and both distances fit. Never
    ! form m+1 or first+offset. The accepted answer and stream offset are exact.
    limit = (m / n) * n
    accepted_x = first
    if (first > limit) then
      if (step == 1) then
        offset = (m - first) + 1_k
        accepted_x = 1_k
      else
        offset = first - limit
        accepted_x = limit
      end if
    end if
    pick = biased_legacy_pick(accepted_x, n)
    status = 0
  end subroutine select_on_ring
end module patch13_directional_selector
