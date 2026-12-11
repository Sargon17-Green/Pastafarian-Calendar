use v5.40;
use utf8;
use strict;
use warnings;
use Math::BigInt;
use Config;
use integer;

# 隔離研究：按消耗日數分層，只保留相鄰兩層；不載入正式模組。
my $BASE = 1_000_000_000_000_000_000;
die "需要64位元整數\n" if $Config{ivsize}<8 || $Config{uvsize}<8;
sub profile (@p) {
    die "月份數超限\n" unless @p>=1 && @p<=15;
    my $n=0;
    for (@p) {
        die "月份長度無效\n" unless defined($_) && !ref($_) && /\A[1-9][0-9]?\z/;
        $n+=$_; die "日數超限\n" if $n>60;
    }
    return ([map {0+$_} @p],$n);
}
sub widths ($n) {
    my @f=(Math::BigInt->bone);
    push @f,$f[-1]->copy->bmul($_) for 1..60;
    my @w;
    for my $r (0..$n) {
        my ($q,$s)=($r/15,$r%15);
        my $den=$f[$q]->copy->bpow(15-$s)->bmul($f[$q+1]->copy->bpow($s));
        my $b=$f[$r]->copy->bdiv($den);
        $w[$n-$r]=(length("$b")+17)/18;
    }
    return \@w;
}
sub add_words ($a,$b) {
    my $carry=0;
    for my $i (0..$#$a) {
        my $v=$a->[$i]+($b->[$i]//0)+$carry;
        $carry=($v >= $BASE ? 1:0);
        $a->[$i]=$v-$carry*$BASE;
    }
    die "精確計數溢位\n" if $carry || grep {$_} @$b[@$a..$#$b];
}
sub decimal ($a) {
    my $s=join('',map {sprintf('%018d',$_)} reverse @$a);
    $s=~s/\A0+(?=[0-9])//; return $s;
}
# 後綴係數表：固定活躍區間，每個向量依字典序配置同層位置。
sub layout ($p,$n) {
    my $m=@$p; my @pre=(0); push @pre,$pre[-1]+$_ for @$p;
    my @cap=(0)x($n+1); my (@groups,%by);
    for my $c (0..$m) { for my $o ($c..$m) {
        my @r=map {$p->[$_]-1} $c..$o-1;
        next if grep {$_==0} @r;
        my @s; $s[@r]=[1];
        for my $i (reverse 0..$#r) {
            my @a=(0)x(@{$s[$i+1]}+$r[$i]-1);
            for my $j (0..$#{$s[$i+1]}) { $a[$j+$_]+=$s[$i+1][$j] for 0..$r[$i]-1 }
            $s[$i]=\@a;
        }
        my $shift=$pre[$c]+$o-$c;
        for my $sum (0..$#{$s[0]}) {
            my $t=$shift+$sum; my $k=$s[0][$sum];
            next unless $k;
            my $g={c=>$c,o=>$o,r=>\@r,s=>\@s,sum=>$sum,offset=>$cap[$t],size=>$k};
            push @{$groups[$t]},$g; $by{"$t,$c,$o"}=$g; $cap[$t]+=$k;
        }
    }}
    return (\@cap,\@groups,\%by);
}
sub index_of ($g,$d) {
    die "無效層索引\n" unless $g && @$d==@{$g->{r}};
    my $left=$g->{sum}; my $i0=0;
    for my $i (0..$#$d) {
        my $v=$d->[$i]; die "無效數字\n" if $v<0 || $v>=$g->{r}[$i] || $v>$left;
        my $s=$g->{s}[$i+1];
        for my $x (0..$v-1) { my $k=$left-$x; $i0+=$s->[$k]//0 }
        $left-=$v;
    }
    die "索引超限\n" if $left || $i0>=$g->{size};
    return $g->{offset}+$i0;
}
sub enumerate ($g,$f) {
    my @d; my $walk;
    $walk=sub ($i,$left) {
        if ($i==@{$g->{r}}) { $f->(\@d) unless $left; return }
        for my $v (0..$g->{r}[$i]-1) {
            last if $v>$left;
            next unless $g->{s}[$i+1][$left-$v];
            $d[$i]=$v; $walk->($i+1,$left-$v);
        }
    };
    $walk->(0,$g->{sum}); undef $walk;
}
# 一次恰消耗一個標籤；單日月份同時開啟與關閉。
sub children ($p,$g,$d,$f) {
    my ($c,$o)=@$g{qw(c o)};
    for my $i (0..$#$d) {
        if ($d->[$i]<$g->{r}[$i]-1) { my @x=@$d; ++$x[$i]; $f->($c,$o,\@x,$c+$i+1) }
        elsif (!$i) { my @x=@$d; shift @x; $f->($c+1,$o,\@x,$c+1) }
    }
    if ($o<@$p) {
        if ($p->[$o]>1) { $f->($c,$o+1,[@$d,0],$o+1) }
        elsif ($c==$o) { $f->($c+1,$o+1,[],$o+1) }
    }
}
# 累積係數及增量索引；每個區間只解析一次下一層的群組。
sub prefix_coeff ($s,$n) {
    my @a; my $v=0;
    for my $i (0..$n+1) { $v+=$s->[$i]//0; push @a,$v }
    return \@a;
}
sub count_layered ($p,$n,$audit=0) {
    my ($cap,$groups,$by)=layout($p,$n); my $w=widths($n); my $next='';
    my ($states,$edges)=(0,0);
    for my $t (reverse 0..$n) {
        my $bytes=8*$w->[$t]; my $nb=$t==$n?0:8*$w->[$t+1];
        my $cur="\0" x ($cap->[$t]*$bytes);
        for my $g (@{$groups->[$t]//[]}) {
            my ($c,$o,$sum,$r,$s)=@$g{qw(c o sum r s)};
            my $same=$by->{($t+1).",$c,$o"};
            my $close=$by->{($t+1).",".($c+1).",$o"};
            my $open=$o<@$p && $p->[$o]>1 ? $by->{($t+1).",$c,".($o+1)} : undef;
            my $single=$o<@$p && $p->[$o]==1 && $c==$o ? $by->{($t+1).",".($c+1).",".($o+1)} : undef;
            my @prefix=map {prefix_coeff($_,$n)} @$s;
            my @oprefix=$open ? map {prefix_coeff($_,$n)} @{$open->{s}} : ();
            my $pos=$g->{offset};
            enumerate($g,sub ($d) {
                die "索引非雙射\n" if $audit && index_of($g,$d)!=$pos;
                my @a=(0)x$w->[$t]; my (@actual,@indices);
                if ($t==$n) { $a[0]=1 }
                else {
                    my $rank=$pos-$g->{offset}; my ($left,$delta,$orank)=($sum,0,0);
                    my @js;
                    for my $i (0..$#$d) {
                        my $v=$d->[$i]; my $rest=$left-$v;
                        my $coef=$s->[$i+1]; my $hi=$coef->[$left+1]//0;
                        if ($v<$r->[$i]-1) {
                            my $j=$same->{offset}+$rank+$delta+$hi;
                            die "增量索引超限\n" if $j<$same->{offset} || $j>=$same->{offset}+$same->{size};
                            push @js,$j; push @actual,$c+$i+1 if $audit;
                        } elsif (!$i) {
                            my $q=$prefix[1];
                            my $j=$close->{offset}+$rank-($q->[$left]-$q->[$rest]);
                            die "關閉索引超限\n" if $j<$close->{offset} || $j>=$close->{offset}+$close->{size};
                            push @js,$j; push @actual,$c+1 if $audit;
                        }
                        $delta+=$hi-($coef->[$rest+1]//0);
                        if ($open) { my $q=$oprefix[$i+1]; $orank+=$q->[$left]-$q->[$rest] }
                        $left=$rest;
                    }
                    if ($open) {
                        die "開啟索引超限\n" if $orank<0 || $orank>=$open->{size};
                        push @js,$open->{offset}+$orank; push @actual,$o+1 if $audit;
                    } elsif ($single) { push @js,$single->{offset}; push @actual,$o+1 if $audit }
                    if ($audit) {
                        children($p,$g,$d,sub ($cc,$oo,$x,$label) {push @indices,index_of($by->{($t+1).",$cc,$oo"},$x)});
                        die "增量子索引不一致\n" unless "@indices" eq "@js";
                    }
                    for my $j (@js) {
                        my @b=unpack('Q<*',substr($next,$j*$nb,$nb));
                        add_words(\@a,\@b);
                    }
                    $edges+=@js;
                }
                if ($audit) {
                    my @used=map {$_<$c?$p->[$_]:$_<$o?1+$d->[$_-$c]:0} 0..$#$p;
                    my @expected;
                    for my $i (0..$#$p) {
                        next if $used[$i]==$p->[$i];
                        next if !$used[$i] && grep {!$used[$_]} 0..$i-1;
                        next if $used[$i]+1==$p->[$i] && grep {$used[$_]!=$p->[$_]} 0..$i-1;
                        push @expected,$i+1;
                    }
                    die "合法轉移不一致\n" unless "@actual" eq "@expected";
                }
                substr($cur,$pos*$bytes,$bytes,pack('Q<*',@a)); ++$pos; ++$states;
            });
            die "層容量不一致\n" unless $pos==$g->{offset}+$g->{size};
        }
        $next=$cur;
    }
    return (decimal([unpack('Q<*',$next)]),$states,$edges);
}
# 獨立參照：列舉多重集合排列，只在完整字序檢查首末位置。
sub brute ($p,$n) {
    my @left=@$p; my @word; my $count=0; my $visit;
    $visit=sub () {
        if (@word==$n) {
            my (@first,@last);
            for my $i (0..$#word) { $first[$word[$i]]//=$i; $last[$word[$i]]=$i }
            for my $j (1..$#$p) { return if $first[$j-1]>$first[$j] || $last[$j-1]>$last[$j] }
            ++$count; return;
        }
        for my $j (0..$#$p) { next unless $left[$j]; --$left[$j]; push @word,$j; $visit->(); pop @word; ++$left[$j] }
    }; $visit->(); undef $visit; return $count;
}
sub small () {
    my ($cases,$states,$edges)=(0,0,0); my $compose;
    $compose=sub ($left,@p) {
        if (!$left) {
            my ($v,$n)=profile(@p); my ($c,$s,$e)=count_layered($v,$n,1);
            die "暴力字序差分不一致：@p\n" unless $c eq ''.brute($v,$n);
            ++$cases; $states+=$s; $edges+=$e; return;
        }
        $compose->($left-$_,@p,$_) for 1..$left;
    };
    $compose->($_) for 1..7; undef $compose;
    my @a=($BASE-1,$BASE-1,0); add_words(\@a,[1]); die "進位錯誤\n" unless "@a" eq '0 0 1';
    my @b=($BASE-1); die "未拒絕溢位\n" if eval {add_words(\@b,[1]);1};
    my $reject=0; for my $bad ([],[(1)x16],[61],[0],[-1],[1.5],['x'],[30,31]) { die "未拒絕輸入\n" if eval {profile(@$bad);1}; ++$reject }
    my ($p,$n)=profile((2)x15); my ($cat)=count_layered($p,$n,1); die "Catalan 不一致\n" unless $cat eq '9694845';
    for my $p ([(1)x15],[60]) { my ($v,$n)=profile(@$p); my ($c)=count_layered($v,$n,1); die "邊界不一致\n" unless $c eq '1' }
    say "SMALL_PROFILES=$cases INDEX_STATES=$states LEGAL_EDGES=$edges REJECT=$reject CARRY=PASS OVERFLOW=PASS CATALAN15=$cat BOUNDARIES=2/2";
}
my $mode=shift(@ARGV)//'small';
if ($mode eq 'small') { small() }
elsif ($mode eq 'count') { my ($p,$n)=profile(@ARGV); my ($c,$s,$e)=count_layered($p,$n); say "PROFILE=@$p COUNT=$c STATES=$s EDGES=$e" }
else { die "未知模式\n" }
