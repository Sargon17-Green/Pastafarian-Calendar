module patch10_snapshot_stir
  use iso_fortran_env, only: int64
  use big_integer, only: BigInt, bi_from_string, bi_compare, bi_is_positive, bi_mul, bi_add, bi_add_small, bi_mul_small, bi_is_zero
  use patch04_stones, only: savePatch
  implicit none
  private
  public :: snapshotStir
contains
  subroutine snapshotStir(b,i,drop,stones,order,pour,status)
    type(BigInt), intent(inout) :: b(6)
    integer, intent(in) :: i,order(6)
    type(BigInt), intent(in) :: drop,stones(5),pour(6)
    integer, intent(out) :: status
    type(BigInt) :: m,x,y,vaultOld(6),pending(6)
    integer :: k,id,prev,nxt
    integer, parameter :: kind(6)=[1,2,3,4,5,1]
    status=1
    if(i<1.or.i>46) return
    status=2
    if(any(order<1).or.any(order>6)) return
    do k=1,6
      if(count(order==k)/=1) return
    end do
    m=bi_from_string('170141183460469231731687303715884105727')
    status=3
    if(.not.bi_is_positive(drop).or.bi_compare(drop,m)>0) return
    status=4
    do k=1,6
      if(.not.bi_is_positive(b(k)).or.bi_compare(b(k),m)>0) return
    end do
    status=5
    do k=1,5
      if(.not.bi_is_positive(stones(k))) return
    end do
    status=6
    do k=1,3
      if(.not.bi_is_positive(pour(k)).or.bi_compare(pour(k),m)>0) return
    end do
    do k=4,6
      if(.not.bi_is_zero(pour(k))) return
    end do
    ! Read only the immutable snapshot; commit all writes after the loop.
    vaultOld=b
    pending=b
    do k=1,6
      id=order(k); prev=order(modulo(k-2,6)+1); nxt=order(modulo(k,6)+1)
      x=bi_add(vaultOld(id),bi_mul_small(vaultOld(prev),2_int64))
      x=bi_add(x,bi_mul_small(vaultOld(nxt),3_int64))
      x=bi_add(bi_add(bi_add(x,pour(k)),drop),stones(kind(k)))
      y=bi_add(bi_mul(x,x),bi_mul_small(bi_mul(vaultOld(prev),vaultOld(nxt)),5_int64))
      pending(id)=savePatch(bi_add_small(y,int(i*k,int64)))
    end do
    b=pending
    status=0
  end subroutine
end module
