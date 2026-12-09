use v5.40;
use strict; use warnings;
use Digest::SHA qw();
use Pastafari::Monster::WeavingPrimitive qw(count_weavings rank_weaving unrank_weaving);
my ($shard,$shards)=@ARGV;
die "usage: shard-index shard-count\n" unless @ARGV==2 && $shard =~ /\A[0-9]+\z/ && $shards =~ /\A[1-9][0-9]*\z/ && $shards<=2674440 && $shard<$shards;
my $n=14;
# Independent Dyck-path oracle: lexical close before open.
my @dp;
for my $a (0..$n) { for my $b ($a..$n) {
    $dp[$a][$b] = $a==0 ? 1 : ($dp[$a-1][$b] + ($b>$a ? $dp[$a][$b-1] : 0));
}}
my $total=$dp[$n][$n]; die "oracle total\n" unless $total==2674440;
my $lo=int($total*$shard/$shards)+1; my $hi=int($total*($shard+1)/$shards);
my $p=[(2)x$n]; die "count mismatch\n" unless ''.count_weavings($p) eq "$total";
my $hash=Digest::SHA->new(256); my $tested=0;
for my $r ($lo..$hi) {
    my ($a,$b,$k)=($n,$n,$r); my @w;
    while ($b) {
        my $close=$b>$a ? $dp[$a][$b-1] : 0;
        if ($k<=$close) { push @w,$n-$b+1; --$b; }
        else { die "oracle rank $r\n" unless $a; $k-=$close; push @w,$n-$a+1; --$a; }
    }
    die "oracle residual $r\n" unless $k==1;
    my $rank=rank_weaving($p,\@w); die "rank mismatch $r: $rank\n" unless "$rank" eq "$r";
    my $word=unrank_weaving($p,$r); die "unrank mismatch $r\n" unless join(',',@$word) eq join(',',@w);
    $hash->add("$r:".join(',',@w)."\n"); ++$tested;
}
printf "SHARD=%d SHARDS=%d LO=%d HI=%d ORDINALS=%d RANK=%d UNRANK=%d ORACLE_SHA256=%s RESULT=PASS\n",$shard,$shards,$lo,$hi,$tested,$tested,$tested,$hash->hexdigest;
