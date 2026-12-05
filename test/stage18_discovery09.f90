program stage18_discovery09
  use iso_fortran_env, only: int64
  use big_integer
  use patch04_stones, only: savePatch
  use patch08_permutation_rank, only: orderPatchFromValue
  use discovery09_fixed_pours, only: legacyFixedPours
  implicit none
  type(BigInt) :: m, d, b(6), s(3), p(6), d0, b0(6), s0(3), x
  integer :: v, f, i, k, st, order(6), order0(6), n
  integer(int64) :: rank0
  integer, parameter :: offsets(6)=[2,3,5,7,11,13], repeats(3)=[1,720,6]
  integer, parameter :: small(6)=[11,23,37,53,71,97]
  m=bi_from_string('170141183460469231731687303715884105727')
  do f=1,2
    if(f==1)then
      i=1; d=bi_from_int64(13_int64)
      do k=1,6
        b(k)=bi_from_int64(int(small(k),int64))
      end do
      s=[bi_from_int64(2_int64),bi_from_int64(3_int64),bi_from_int64(5_int64)]
    else
      i=46; d=bi_add_small(m,-1_int64)
      do k=1,6
        b(k)=bi_add_small(m,-int(offsets(k),int64))
      end do
      s=[bi_from_int64(17_int64),bi_from_int64(19_int64),bi_from_int64(23_int64)]
    end if
    d0=d; b0=b; s0=s
    do v=1,720
      call emit('ROW',v)
    end do
    do n=1,3
      call emit('REPEAT',repeats(n))
    end do
  end do
  order=[1,2,3,4,5,6]
  call legacyFixedPours(0,d,b,s,order,p,st)
  call reject('I_LOW',1)
  call legacyFixedPours(47,d,b,s,order,p,st)
  call reject('I_HIGH',1)
  order(1)=2
  call legacyFixedPours(i,d,b,s,order,p,st)
  call reject('ORDER_DUP',2)
  order(1)=7
  call legacyFixedPours(i,d,b,s,order,p,st)
  call reject('ORDER_RANGE',2)
  order(1)=1
  call legacyFixedPours(i,bi_zero(),b,s,order,p,st)
  call reject('DROP_ZERO',3)
  call legacyFixedPours(i,bi_add_small(m,1_int64),b,s,order,p,st)
  call reject('DROP_HIGH',3)
  b(6)=bi_zero()
  call legacyFixedPours(i,d,b,s,order,p,st)
  call reject('BOWL_ZERO',4)
  b(6)=bi_add_small(m,1_int64)
  call legacyFixedPours(i,d,b,s,order,p,st)
  call reject('BOWL_HIGH',4)
  b=b0; s(1)=bi_zero()
  call legacyFixedPours(i,d,b,s,order,p,st)
  call reject('STONE_ZERO',5)
  x=bi_zero(); call wrap('ZERO',x)
  x=m; call wrap('M',x)
  x=bi_add_small(m,1_int64); call wrap('M_PLUS_ONE',x)
  x=bi_mul(bi_add_small(m,-1_int64),bi_add_small(m,-1_int64)); call wrap('SQUARE',x)
  print '(A)', 'STAGE18_PROBE_COMPLETE'
contains
  subroutine emit(tag,j)
    character(*),intent(in)::tag
    integer,intent(in)::j
    integer :: t
    call orderPatchFromValue(bi_from_int64(int(j,int64)),rank0,order,st)
    if(st/=0.or.rank0/=int(j-1,int64)) error stop 'Patch08 order failure'
    order0=order
    call legacyFixedPours(i,d,b,s,order,p,st)
    if(st/=0) error stop 'valid input rejected'
    if(.not.bi_equal(d,d0).or.any(order/=order0)) error stop 'input changed'
    do t=1,6
      if(.not.bi_equal(b(t),b0(t))) error stop 'bowl changed'
    end do
    do t=1,3
      if(.not.bi_equal(s(t),s0(t))) error stop 'stone changed'
    end do
    write(*,'(A,A,I0,A,I0,6(A,I0))',advance='no') tag,'|',f,'|',j,('|',order(t),t=1,6)
    do t=1,6
      write(*,'(A,A)',advance='no') '|',bi_to_string(p(t))
    end do
    write(*,'(A)') ''
  end subroutine
  subroutine reject(tag,want)
    character(*),intent(in)::tag
    integer,intent(in)::want
    integer :: t
    if(st/=want) error stop 'wrong invalid input status'
    do t=1,6
      if(.not.bi_is_zero(p(t))) error stop 'invalid input yielded nonzero pours'
    end do
    write(*,'(A,A,A,I0)') 'REJECT|',tag,'|',st
  end subroutine
  subroutine wrap(tag,y)
    character(*),intent(in)::tag
    type(BigInt),intent(in)::y
    write(*,'(A,A,A,A)') 'SAVE|',tag,'|',bi_to_string(savePatch(y))
  end subroutine
end program
