use v5.40; use utf8; use strict; use warnings; use Test::More; use Math::BigInt;
use lib 'lib'; use Pastafari::Monster::WeavingPrimitive;
open my $fh,'<:encoding(UTF-8)','lib/Pastafari/Monster/WeavingPrimitive.pm' or die $!;
local $/; my $src=<$fh>; my ($block)=$src =~ /# BEGIN exact-add\n(.*?)# END exact-add/s; die '找不到精確加法區塊' unless $block;
my $fn=eval 'sub ($left,$right) { use integer; my $base=1_000_000_000_000_000_000; my ($a,$b,$d)=unpack("Q<3",$left); my ($x,$y,$z)=unpack("Q<3",$right); '.$block.' return pack("Q<3",$a,$b,$d); }'; die $@ unless $fn;
my $base=1_000_000_000_000_000_000; my $limit=Math::BigInt->new(10)->bpow(54);
sub oracle ($digits) {my $n=Math::BigInt->bzero; $n->bmul($base)->badd($_) for reverse @$digits; return $n}
sub random_limb { int(rand(1_000_000_000))*1_000_000_000 + int(rand(1_000_000_000)) }
srand 230029; my @v=([0,0,0],[1,0,0],[$base-1,0,0],[$base-1,$base-1,0],[$base-1,$base-1,$base-1],[0,0,1],map {[map {random_limb()} 1..3]} 1..1000);
for my $i (0..$#v) {my $a=$v[$i]; my $b=$i<6?[1,0,0]:[map {random_limb()} 1..3]; my $x=pack 'Q<3',@$a; my $y=pack 'Q<3',@$b; is length($x),24,'打包寬度'; is ''.Pastafari::Monster::WeavingPrimitive::_as_bigint($x),''.oracle($a),'獨立Horner十進位轉換'; my $sum=oracle($a)->badd(oracle($b)); my $out=eval {$fn->($x,$y)}; if ($sum >= $limit) {ok !defined($out) && $@ =~ /計數超出精確位數/,'拒絕溢位'} else {is ''.Pastafari::Monster::WeavingPrimitive::_as_bigint($out),"$sum",'精確加法'}}
done_testing;
