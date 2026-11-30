program stage08_discovery04
  use big_integer, only: BigInt, bi_from_string, bi_to_string
  use discovery04_stones, only: mutateStonesWrong
  implicit none
  integer :: i,j,k
  character(len=40) :: input(5)
  type(BigInt) :: S(5)
  do k=1,46
    read(*,*) i,input
    do j=1,5
      S(j)=bi_from_string(trim(input(j)))
    end do
    call mutateStonesWrong(i,S)
    write(*,'(I0)',advance='no') i
    do j=1,5
      write(*,'(A)',advance='no') ' '//bi_to_string(S(j))
    end do
    write(*,*)
  end do
end program
