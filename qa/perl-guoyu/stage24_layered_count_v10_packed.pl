use v5.40;
use utf8;
use strict;
use warnings;
use Math::BigInt;
use Config;
use integer;
# 已強制64位元整數；vec 的64位元移植性警告不適用此研究環境。
no warnings 'portable';

# 隔離研究：按消耗日數分層，只保留相鄰兩層；不載入正式模組。
my $BASE = 100_000_000_000_000_000;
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
        $w[$n-$r]=(length("$b")+16)/17;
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
    my $s=join('',map {sprintf('%017d',$_)} reverse @$a);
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
# 固定和、有限上界向量的字典序後繼；免除每個狀態的遞迴 closure/callback。
# 每個狀態最多15條合法邊；15*(10^17-1)+14 < 2^63。
# 依子層固定寬度分派，先加總各位，再傳遞進位；不使用浮點數。
sub sum_edges ($src,$out,$nw,$w,$rank,$rel,$ne,$dst) {
    my ($a,$b,$c,$d)=(0,0,0,0);
    if ($nw==1) {
        for my $e (0..$ne-1) {
            my $i=($rank+$rel->[$e])*1;
            $a+=vec($$src,$i,64);
        }
    }
    elsif ($nw==2) {
        for my $e (0..$ne-1) {
            my $i=($rank+$rel->[$e])*2;
            $a+=vec($$src,$i,64);
            $b+=vec($$src,$i+1,64);
        }
    }
    elsif ($nw==3) {
        for my $e (0..$ne-1) {
            my $i=($rank+$rel->[$e])*3;
            $a+=vec($$src,$i,64);
            $b+=vec($$src,$i+1,64);
            $c+=vec($$src,$i+2,64);
        }
    }
    elsif ($nw==4) {
        for my $e (0..$ne-1) {
            my $i=($rank+$rel->[$e])*4;
            $a+=vec($$src,$i,64);
            $b+=vec($$src,$i+1,64);
            $c+=vec($$src,$i+2,64);
            $d+=vec($$src,$i+3,64);
        }
    }
    else { die "計數寬度錯誤\n" }
    if ($a >= $BASE) { my $q=$a/$BASE; $a-=$q*$BASE; $b+=$q }
    if ($b >= $BASE) { my $q=$b/$BASE; $b-=$q*$BASE; $c+=$q }
    if ($c >= $BASE) { my $q=$c/$BASE; $c-=$q*$BASE; $d+=$q }
    die "精確計數溢位\n" if $d >= $BASE || ($w<4 && $d) || ($w<3 && $c) || ($w<2 && $b);
    vec($$out,$dst,64)=$a; # 第1位
    if ($w>1) { vec($$out,$dst+1,64)=$b; }
    if ($w>2) { vec($$out,$dst+2,64)=$c; }
    if ($w>3) { vec($$out,$dst+3,64)=$d; }
}
sub check_kernel () {
    my ($cases,$overflow)=(0,0);
    for my $nw (1..4) { for my $w ($nw..4) { for my $ne (0,1,2,15) {
        my @in=($BASE-1)x($nw*$ne); my @rel=0..$ne-1;
        my $want=Math::BigInt->new($BASE)->bpow($nw)->bdec->bmul($ne);
        my $limit=Math::BigInt->new($BASE)->bpow($w);
        my $src=pack("Q>*",@in); my $out="\0"x(8*$w);
        my $ok=eval {sum_edges(\$src,\$out,$nw,$w,0,\@rel,$ne,0);1};
        my @out=unpack("Q>*",$out);
        if ($want >= $limit) { die "未拒絕核心溢位\n" if $ok; ++$overflow }
        else { die "核心差分不一致\n" unless $ok && decimal(\@out) eq "$want" }
        ++$cases;
    }}}
    say "KERNEL_CASES=$cases KERNEL_OVERFLOW=$overflow";
}
sub count_layered ($p,$n,$audit=0) {
    my ($cap,$groups,$by)=layout($p,$n); my $w=widths($n); my $next_words="";
    my ($states,$edges)=(0,0);
    for my $t (reverse 0..$n) {
        die "計數寬度不單調\n" if $t<$n && $w->[$t]<$w->[$t+1];
        my $next_width=$t==$n ? 0 : $w->[$t+1];
        die "下一層計數資料長度錯誤\n" if $t<$n && length($next_words)!=8*$cap->[$t+1]*$next_width;
        my $cur_words="\0"x(8*$cap->[$t]*$w->[$t]);
        for my $g (@{$groups->[$t]//[]}) {
            my ($c,$o,$sum,$r,$s)=@$g{qw(c o sum r s)};
            my $same=$by->{($t+1).",$c,$o"};
            my $close=$by->{($t+1).",".($c+1).",$o"};
            my $open=$o<@$p && $p->[$o]>1 ? $by->{($t+1).",$c,".($o+1)} : undef;
            my $single=$o<@$p && $p->[$o]==1 && $c==$o ? $by->{($t+1).",".($c+1).",".($o+1)} : undef;
            my @prefix=map {prefix_coeff($_,$n)} @$s;
            my @oprefix=$open ? map {prefix_coeff($_,$n)} @{$open->{s}} : ();
            my @caps=map {$_-1} @$r;
            my @suffix_after=(0)x@caps; my $suffix_cap=0;
            for (my $i=$#caps; $i>=0; --$i) { $suffix_after[$i]=$suffix_cap; $suffix_cap+=$caps[$i] }
            my @d; my $left=$sum;
            for my $i (0..$#caps) {
                my $v=$left-$suffix_after[$i]; $v=0 if $v<0;
                die "初始向量超限\n" if $v>$caps[$i];
                $d[$i]=$v; $left-=$v;
            }
            die "初始向量總和錯誤\n" if $left;
            my $pos=$g->{offset};
            # 每個前綴保留剩餘和、同區間排名差、開啟排名及合法邊數。
            # 字典序後繼只改動後綴；未變動前綴的相對子索引仍有效。
            my (@rem,@delta,@orank,@edge_count,@rel,@labels);
            ($rem[0],$delta[0],$orank[0],$edge_count[0])=($sum,0,0,0);
            my $changed=0;
            my $width=$w->[$t];
            while (1) {
                die "索引非雙射\n" if $audit && index_of($g,\@d)!=$pos;
                my $dst=$pos*$width;
                my ($actual,$js)=$audit ? ([],[]) : (undef,undef);
                if ($t==$n) { vec($cur_words,$dst,64)=1 }
                else {
                    my $rank=$pos-$g->{offset};
                    my ($remain,$bias,$op,$ne)=($rem[$changed],$delta[$changed],$orank[$changed],$edge_count[$changed]);
                    for (my $i=$changed; $i<@d; ++$i) {
                        my $v=$d[$i]; my $rest=$remain-$v;
                        my $coef=$s->[$i+1]; my $hi=$coef->[$remain+1]//0;
                        if ($v<$caps[$i]) {
                            $rel[$ne]=$same->{offset}+$bias+$hi;
                            $labels[$ne]=$c+$i+1 if $audit; ++$ne;
                        } elsif (!$i) {
                            my $q=$prefix[1];
                            $rel[$ne]=$close->{offset}-($q->[$remain]-$q->[$rest]);
                            $labels[$ne]=$c+1 if $audit; ++$ne;
                        }
                        $bias+=$hi-($coef->[$rest+1]//0);
                        if ($open) { my $q=$oprefix[$i+1]; $op+=$q->[$remain]-$q->[$rest] }
                        $remain=$rest;
                        ($rem[$i+1],$delta[$i+1],$orank[$i+1],$edge_count[$i+1])=($remain,$bias,$op,$ne);
                    }
                    if ($open) {
                        $rel[$ne]=$open->{offset}+$op-$rank;
                        $labels[$ne]=$o+1 if $audit; ++$ne;
                    } elsif ($single) {
                        $rel[$ne]=$single->{offset}-$rank;
                        $labels[$ne]=$o+1 if $audit; ++$ne;
                    }
                    $edges+=$ne;
                    die "合法邊數超限\n" if $ne>15;
                    if ($audit) {
                        for my $e (0..$ne-1) {
                            my $j=$rank+$rel[$e];
                            die "子索引超限\n" if $j<0 || $j>=$cap->[$t+1];
                            push @$js,$j; push @$actual,$labels[$e];
                        }
                    }
                    sum_edges(\$next_words,\$cur_words,$next_width,$width,$rank,\@rel,$ne,$dst);
                    if ($audit) {
                        my @oracle;
                        children($p,$g,\@d,sub ($cc,$oo,$x,$label) {push @oracle,index_of($by->{($t+1).",$cc,$oo"},$x)});
                        die "增量子索引不一致\n" unless "@oracle" eq "@$js";
                    }
                }
                if ($audit) {
                    my @used=map {$_<$c?$p->[$_]:$_<$o?1+$d[$_-$c]:0} 0..$#$p;
                    my @expected;
                    for my $i (0..$#$p) {
                        next if $used[$i]==$p->[$i];
                        next if !$used[$i] && grep {!$used[$_]} 0..$i-1;
                        next if $used[$i]+1==$p->[$i] && grep {$used[$_]!=$p->[$_]} 0..$i-1;
                        push @expected,$i+1;
                    }
                    die "合法轉移不一致\n" unless "@$actual" eq "@expected";
                }
                ++$pos; ++$states;
                my $suffix=@d ? $d[-1] : 0;
                my $advanced=0;
                for (my $i=$#d-1; $i>=0; --$i) {
                    if ($d[$i]<$caps[$i] && $suffix>0) {
                        ++$d[$i]; my $remaining=$suffix-1;
                        for (my $k=$i+1; $k<@d; ++$k) {
                            my $v=$remaining-$suffix_after[$k]; $v=0 if $v<0;
                            die "向量後繼超限\n" if $v>$caps[$k];
                            $d[$k]=$v; $remaining-=$v;
                        }
                        die "向量後繼總和錯誤\n" if $remaining;
                        $changed=$i; $advanced=1; last;
                    }
                    $suffix+=$d[$i];
                }
                last unless $advanced;
            }
            die "層容量不一致\n" unless $pos==$g->{offset}+$g->{size};
        }
        $next_words=$cur_words;
    }
    return (decimal([unpack("Q>*",$next_words)]),$states,$edges);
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
    check_kernel();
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
