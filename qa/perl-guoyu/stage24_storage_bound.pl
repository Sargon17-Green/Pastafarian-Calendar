use v5.40;
use strict;
use warnings;
use utf8;
use integer;

# 第一項：固定月份數與已用日數，去除尾端乘積和 E、所有區間乘積和 S 均受支配的點。
sub total_bound () {
    my @front=([[0,0]]);
    my ($max,$checked)=(0,0);
    for my $m (1..15) {
        my (@pool,@next);
        for my $n (0..59) {
            for my $pair (@{$front[$n]//[]}) {
                for my $len (1..60-$n) {
                    my $end=($len-1)*(1+$pair->[0]);
                    my $sum=$pair->[1]+$end;
                    my $old=$pool[$n+$len]{$end};
                    $pool[$n+$len]{$end}=$sum if !defined($old) || $sum>$old;
                }
            }
        }
        for my $n ($m..60) {
            my $best=-1;
            for my $end (sort {$b<=>$a} keys %{$pool[$n]}) {
                my $sum=$pool[$n]{$end};
                next if $sum<=$best;
                $best=$sum;
                push @{$next[$n]},[$end,$sum];
            }
            die "缺少可行輪廓\n" if $best<0;
            ++$checked;
            $max=$best+$m+1 if $best+$m+1>$max;
        }
        @front=@next;
    }
    die "總狀態上界未通過\n" unless $checked==795 && $max==36449419;
    return $max;
}

# 第二項：上界化任兩相鄰層。移除單日月份只擴大非空可行區間集合。
# 固定左右兩端的基數後，對每個區間獨立放寬未知基數，
# 區間外未指定基數各取 1，區間內未指定基數平分餘額。
my %cache;
sub adjacent (@r) {
    die "基數越界\n" if @r>15 || grep {$_<1 || $_>59} @r;
    my @rad=sort {$a<=>$b} grep {$_>1} @r;
    my $key=join(',',@rad);
    return $cache{$key} if exists $cache{$key};
    my @c=(1);
    for my $q (@rad) {
        my (@t,$sum); $sum=0;
        for my $i (0..$#c+$q-1) {
            $sum+=$c[$i]//0;
            $sum-=$c[$i-$q] if $i>=$q;
            $t[$i]=$sum;
        }
        @c=@t;
    }
    my ($top,$prev)=(0,0);
    for my $x (@c) {
        $top=$prev+$x if $prev+$x>$top;
        $prev=$x;
    }
    return $cache{$key}=$top;
}
my @choose=([1]);
for my $n (1..60) {
    my @row=(1);
    push @row,$choose[$n-1][$_-1]+$choose[$n-1][$_] for 1..$n-1;
    push @row,1; push @choose,\@row;
}
my ($visits,$terminal,$worst,$depth,$covered)=(0,0,16,0,0);
sub bound_node ($r,$k,$d,$budget) {
    ++$visits;
    my $left=$k-$d;
    die "未指定區間不可行\n" if $budget<$left || (!$left && $budget);
    my $upper=16;
    for my $i (0..$k-1) {
        my @fixed;
        my $z=0;
        for my $j ($i..$k-1) {
            if ($r->[$j]) { push @fixed,$r->[$j] } else { ++$z }
            if ($z) {
                my $avail=$budget-($left-$z);
                my ($q,$s)=($avail/$z,$avail%$z);
                my @balanced=map {$_<$s ? $q+1 : $q} 0..$z-1;
                die "平分長度不符\n" unless @balanced==$z;
                $upper+=adjacent(@fixed,@balanced);
            } else { $upper+=adjacent(@fixed) }
        }
    }
    if ($upper<=9_000_000) {
        ++$terminal;
        $worst=$upper if $upper>$worst;
        $depth=$d if $d>$depth;
        return $left ? $choose[$budget-1][$left-1] : 1;
    }
    die "相鄰層上界未通過\n" if !$left;
    my $i=$d%2 ? $k-1-$d/2 : $d/2;
    my $count=0;
    for my $x (($left==1?$budget:1)..$budget-$left+1) {
        $r->[$i]=$x;
        $count+=bound_node($r,$k,$d+1,$budget-$x);
    }
    $r->[$i]=0;
    return $count;
}
my $states=total_bound();
for my $k (1..15) {
    %cache=();
    my $count=bound_node([(0)x$k],$k,0,60-$k);
    die "分割覆蓋錯誤\n" unless $count==$choose[60-$k-1][$k-1];
    $covered+=$count;
    say "ACTIVE=$k COVERED=$count";
}

# 每個區間向量和落入某個模三餘數的個數至多為 (乘積+2)/3。
# 終點另外保留一格。剩餘至少 46 日的層只能位於 t=0..14。
# 這些層的正重數前綴數至多 1+1+2+...+8192=16384。
my $saved=($states+2*136)/3+1;
my $payload=16*($saved+$worst)+2*16384*8;
die "靜態資料超限\n" if $payload>325*1024*1024;
say "STATES=$states SAVED=$saved PAIR_CAP=$worst PAYLOAD_BYTES=$payload LIMIT_BYTES=".(325*1024*1024);
say "NODES=$visits LEAVES=$terminal DEPTH=$depth COVERED=$covered";
