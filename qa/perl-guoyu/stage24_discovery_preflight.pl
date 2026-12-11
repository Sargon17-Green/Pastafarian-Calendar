use v5.40;
use strict;
use warnings;
use Math::BigInt;

# 精確容量：固定月份數及總日數下，(E,C) 的單調支配剪枝。
my %dp = (0 => [[0, 0, []]]);
my ($max, $max_profile) = (0, []);
for my $m (1..15) {
    my %next;
    for my $n (sort {$a <=> $b} keys %dp) {
        for my $l (1..60-$n) {
            for my $p (@{$dp{$n}}) {
                my $e = ($l-1)*(1+$p->[0]);
                push @{$next{$n+$l}}, [$e, $p->[1]+$e, [@{$p->[2]},$l]];
            }
        }
    }
    %dp = ();
    for my $n (sort {$a <=> $b} keys %next) {
        my $top = -1;
        for my $p (sort {$b->[0]<=>$a->[0] || $b->[1]<=>$a->[1]} @{$next{$n}}) {
            next if $p->[1] <= $top;
            $top = $p->[1];
            push @{$dp{$n}}, $p;
            my $cap = $p->[1]+$m+1;
            ($max,$max_profile) = ($cap,$p->[2]) if $cap>$max;
        }
    }
}
say "MAX_ARENA=$max PROFILE=@$max_profile RAW24=".($max*24);

# 不依賴交織約束的多項式上界：剩餘 r 個標籤，在至多 15 種
# 標籤間平均分配重數時，多項係數最大；交換兩個重數即可證明。
my @fact = (Math::BigInt->bone);
push @fact, $fact[-1]->copy->bmul($_) for 1..60;
my @width;
my @bounds;
for my $r (0..60) {
    my ($q,$s) = (int($r/15),$r%15);
    my $den = $fact[$q]->copy->bpow(15-$s)->bmul($fact[$q+1]->copy->bpow($s));
    my $bound = $fact[$r]->copy->bdiv($den);
    my $digits = length("$bound");
    $bounds[$r] = $bound;
    # 基數 10^18，每個 limb 8 位元組；保證整數進位仍可放入有號 64 位元。
    $width[$r] = 8*int(($digits+17)/18);
}
say "COUNT_BOUND_60=$bounds[60] DIGITS=".length("$bounds[60]")." WIDTH=$width[60]";
say 'WIDTH_BY_REMAINING='.join(',',@width);

# 每個 (已開啟數 o, 已關閉數 c) 活躍區間的混合進位數字，
# 用多項式係數精確分層；不配置實際計數表。
sub layers ($p) {
    my $m = scalar @$p;
    my @prefix = (0);
    push @prefix, $prefix[-1]+$_ for @$p;
    my $n = $prefix[-1];
    my @layer = (0) x ($n+1);
    for my $c (0..$m) {
        my @poly = (1);
        for my $o ($c..$m) {
            if ($o>$c) {
                my $radix = $p->[$o-1]-1;
                last if !$radix;
                my @new = (0) x (@poly+$radix-1);
                for my $i (0..$#poly) {
                    $new[$i+$_] += $poly[$i] for 0..$radix-1;
                }
                @poly = @new;
            }
            my $start = $prefix[$c]+$o-$c;
            $layer[$start+$_] += $poly[$_] for 0..$#poly;
        }
    }
    return \@layer;
}
sub arena ($p) {
    my ($e,$c) = (0,0);
    for my $l (@$p) { $e=($l-1)*(1+$e); $c+=$e }
    return $c+@$p+1;
}
# 小型直接列舉混合進位向量，獨立驗證分層係數及總容量。
sub brute_layers ($p) {
    my $m=scalar @$p;
    my @prefix=(0); push @prefix,$prefix[-1]+$_ for @$p;
    my @a=(0)x($prefix[-1]+1);
    for my $c (0..$m) { for my $o ($c..$m) {
        my $walk;
        $walk=sub ($j,$t) {
            if ($j>$o) { ++$a[$t]; return }
            $walk->($j+1,$t+$_) for 1..$p->[$j-1]-1;
        };
        $walk->($c+1,$prefix[$c]);
    }}
    return \@a;
}
my @small=([1],[2],[3],[1,2],[2,1,3],[3,4,2],[4,1,3,2],[2,2,2,2]);
for my $p (@small) {
    my $a=layers($p); my $b=brute_layers($p);
    die "分層不一致\n" unless join(',',@$a) eq join(',',@$b);
    my $sum=0; $sum+=$_ for @$a;
    die "容量不一致\n" unless $sum==arena($p);
}
say 'SMALL_LAYER_DIFFERENTIAL=8/8';
for my $p ([(4)x15],[(5)x12],$max_profile) {
    my $a=layers($p); my $n=$#$a;
    my ($sum,$packed,$peak,$two)=(0,0,0,0);
    for my $t (0..$n) {
        $sum+=$a->[$t];
        my $bytes=$a->[$t]*$width[$n-$t];
        $packed+=$bytes;
        $peak=$a->[$t] if $a->[$t]>$peak;
        my $pair=$bytes+($t<$n ? $a->[$t+1]*$width[$n-$t-1] : 0);
        $two=$pair if $pair>$two;
    }
    die "容量不一致\n" unless $sum==arena($p);
    say "PROFILE=@$p ARENA=$sum PEAK_LAYER_STATES=$peak PACKED_ALL_BYTES=$packed TWO_LAYER_BYTES=$two";
}
die "基準容量不一致\n" unless arena([(4)x15])==32285032 && arena([(5)x12])==29826157;
# 獨立的二次出現參照：Catalan 公式與 ballot 遞迴交叉核對。
my $cat=$fact[30]->copy->bdiv($fact[15]->copy->bmul($fact[16]));
my %memo;
sub ways ($o,$c) {
    return 1 if $c==15;
    return $memo{"$o,$c"} //= ($c<$o ? ways($o,$c+1):0)+($o<15 ? ways($o+1,$c):0);
}
my $total=ways(0,0);
die "Catalan 不一致\n" unless $total==9694845 && $cat==$total;
for my $rank (1,2,int($total/2),$total-1,$total) {
    my ($o,$c,$r)=(0,0,$rank); my @word;
    while ($c<15) {
        my $w=$c<$o ? ways($o,$c+1):0;
        if ($r<=$w) { push @word,++$c }
        else { $r-=$w; die "無效開啟\n" if $o==15; push @word,++$o }
    }
    die "剩餘排名不正確\n" if $r!=1;
    my ($oo,$cc,$back)=(0,0,1);
    for my $j (@word) {
        if ($cc<$oo && $j==$cc+1) { ++$cc }
        elsif ($oo<15 && $j==$oo+1) { $back+=ways($oo,$cc+1) if $cc<$oo; ++$oo }
        else { die "無效標籤\n" }
    }
    die "排名不一致\n" if $back!=$rank || $cc!=15 || $oo!=15;
    say "RANK=$rank WORD=".join(',',@word)." INVERSE=$back";
}
say "CATALAN15=$total RANK_INVERSES=5/5";
say 'DISCOVERY_PREFLIGHT_PASS';
