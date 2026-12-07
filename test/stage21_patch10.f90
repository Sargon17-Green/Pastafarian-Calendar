program stage21_patch10
  use iso_fortran_env, only: int64
  use big_integer
  use patch08_permutation_rank, only: orderPatchFromValue
  use patch09_ordered_pours, only: patchedPours
  use discovery10_inplace_stir, only: legacyStirInPlace
  use patch10_snapshot_stir, only: snapshotStir
  implicit none
  type(BigInt) :: m,d,b(6),base(6),s(5),p(6),d0,s0(5),p0(6),legacy(6)
  integer :: f,i,k,j,st,order(6),order0(6)
  integer(int64) :: rank0
  integer, parameter :: small(6)=[11,23,37,53,71,97],off(6)=[2,3,5,7,11,13]
  integer, parameter :: lowstones(5)=[2,3,5,7,11], highstones(5)=[17,19,23,29,31]
  m=bi_from_string('170141183460469231731687303715884105727')
  do f=1,2
    if(f==1)then
      i=1; d=bi_from_int64(13_int64)
      do k=1,6
        base(k)=bi_from_int64(int(small(k),int64))
      end do
      do k=1,5
        s(k)=bi_from_int64(int(lowstones(k),int64))
      end do
    else
      i=46; d=bi_add_small(m,-1_int64)
      do k=1,6
        base(k)=bi_add_small(m,-int(off(k),int64))
      end do
      do k=1,5
        s(k)=bi_from_int64(int(highstones(k),int64))
      end do
    end if
    do j=1,720
      call emit('ROW',j)
    end do
    call emit('REPEAT',1)
    call emit('REPEAT',720)
  end do
  f=2; b=base; order=[1,2,3,4,5,6]
  call patchedPours(i,d,b,s(1:3),order,p,st)
  if(st/=0) error stop 'pour setup'
  p0=p
  call snapshotStir(b,0,d,s,order,p,st)
  call reject('I_LOW',1)
  call snapshotStir(b,47,d,s,order,p,st)
  call reject('I_HIGH',1)
  order(1)=2
  call snapshotStir(b,i,d,s,order,p,st)
  call reject('ORDER_DUP',2)
  order(1)=7
  call snapshotStir(b,i,d,s,order,p,st)
  call reject('ORDER_RANGE',2)
  order(1)=1
  call snapshotStir(b,i,bi_zero(),s,order,p,st)
  call reject('DROP_ZERO',3)
  b(1)=bi_zero()
  call snapshotStir(b,i,d,s,order,p,st)
  if(st/=4.or..not.bi_is_zero(b(1))) error stop 'invalid bowl changed'
  do k=2,6
    if(.not.bi_equal(b(k),base(k))) error stop 'invalid bowl changed others'
  end do
  print '(A)', 'REJECT|BOWL_ZERO|4'
  b=base; s(1)=bi_zero()
  call snapshotStir(b,i,d,s,order,p,st)
  call reject('STONE_ZERO',5)
  s(1)=bi_from_int64(17_int64); p(1)=bi_zero()
  call snapshotStir(b,i,d,s,order,p,st)
  call reject('POUR_ZERO',6)
  p=p0; p(6)=bi_from_int64(1_int64)
  call snapshotStir(b,i,d,s,order,p,st)
  call reject('POUR_TAIL',6)
  print '(A)', 'STAGE21_PROBE_COMPLETE'
contains
  subroutine emit(tag,v)
    character(*), intent(in)::tag
    integer,intent(in)::v
    integer :: t
    b=base
    call orderPatchFromValue(bi_from_int64(int(v,int64)),rank0,order,st)
    if(st/=0.or.rank0/=int(v-1,int64)) error stop 'order failure'
    call patchedPours(i,d,b,s(1:3),order,p,st)
    if(st/=0) error stop 'pour failure'
    d0=d; s0=s; p0=p; order0=order
    legacy=base
    call legacyStirInPlace(legacy,i,d,s,order,p,st)
    if(st/=0) error stop 'legacy comparator failed'
    call snapshotStir(b,i,d,s,order,p,st)
    if(.not.bi_equal(legacy(order(1)),b(order(1)))) error stop 'first position changed'
    do t=2,6
      if(bi_equal(legacy(order(t)),b(order(t)))) error stop 'later position not corrected'
    end do
    if(st/=0.or..not.bi_equal(d,d0).or.any(order/=order0)) error stop 'stir status/input'
    do t=1,5
      if(.not.bi_equal(s(t),s0(t))) error stop 'stone mutation'
    end do
    do t=1,6
      if(.not.bi_equal(p(t),p0(t))) error stop 'pour mutation'
    end do
    write(*,'(A,A,I0,A,I0,6(A,I0))',advance='no') tag,'|',f,'|',v,('|',order(t),t=1,6)
    do t=1,6
      write(*,'(A,A)',advance='no') '|',bi_to_string(p(t))
    end do
    do t=1,6
      write(*,'(A,A)',advance='no') '|',bi_to_string(b(t))
    end do
    write(*,'(A)') ''
  end subroutine
  subroutine reject(tag,want)
    character(*),intent(in)::tag
    integer,intent(in)::want
    integer :: t
    if(st/=want) error stop 'wrong reject status'
    do t=1,6
      if(.not.bi_equal(b(t),base(t))) error stop 'rejected bowl changed'
    end do
    write(*,'(A,A,A,I0)') 'REJECT|',tag,'|',st
  end subroutine
end program
