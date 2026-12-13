use v5.40;
use strict;
use warnings;
use utf8;
use integer;
use Digest::SHA qw(sha256_hex);

# 固定分割；每次只核對一段，且不讀其他分片或候選的預期答案。
my ($path,$id)=@ARGV;
my $parts=2048;
die "分片參數錯誤\n" unless @ARGV==2 && $id=~/\A(?:0|[1-9][0-9]{0,3})\z/ && $id<$parts;
open my $f,'<:raw',$path or die $!;
my $sha=sha256_hex(do {local $/; <$f>}); close $f or die $!;
die "檢查點來源錯誤\n" unless $sha eq '17ff8ac93cecb5bd8f95a0d8df80a51713f3c7d25b0f3d7ae884ffba32321992';
my $ok=do $path;
die $@ if $@; die $! unless defined $ok; die "載入失敗\n" unless $ok;

# 反射原理。還有 x 次開啟、y 次結束，分支大小為 C(x+y,x)−C(x+y,x−1)。
my @pascal=([1]);
for my $n (1..30) {
    my @row=(1);
    push @row,$pascal[$n-1][$_-1]+$pascal[$n-1][$_] for 1..$n-1;
    push @row,1; push @pascal,\@row;
}
sub ways ($x,$y) {
    return 0 if $x<0 || $y<$x;
    return $pascal[$x+$y][$x]-($x ? $pascal[$x+$y][$x-1] : 0);
}
my $total=ways(15,15);
die "總數不符\n" unless $total==9694845;
my ($lo,$hi)=($id*$total/$parts+1,($id+1)*$total/$parts);
my $index=make_index([(2)x15]);
die "候選計數錯誤\n" unless count_weavings($index)==$total;
my $digest=Digest::SHA->new(256);
my ($checked,@word)=(0);
sub visit ($x,$y,$start) {
    return if $start>$hi || $start+ways($x,$y)-1<$lo;
    if (!$y) {
        die "分片不連續\n" unless $start==$lo+$checked;
        my $copy=join(',',@word);
        die "排名不符 $start\n" unless rank_weaving($index,\@word)==$start;
        die "輸入變動\n" unless $copy eq join(',',@word);
        die "反排名不符 $start\n" unless $copy eq join(',',@{unrank_weaving($index,$start)});
        $digest->add("$start:$copy\n");
        ++$checked; return;
    }
    my $close=ways($x,$y-1);
    if ($close) { push @word,16-$y; visit($x,$y-1,$start); pop @word }
    if ($x) { push @word,16-$x; visit($x-1,$y,$start+$close); pop @word }
}
visit(15,15,1);
die "分片筆數不符\n" unless $checked==$hi-$lo+1;
say "SHARD=$id SHARDS=$parts LO=$lo HI=$hi ORDINALS=$checked RANK=$checked UNRANK=$checked ORACLE_SHA256=".$digest->hexdigest." RESULT=PASS";
