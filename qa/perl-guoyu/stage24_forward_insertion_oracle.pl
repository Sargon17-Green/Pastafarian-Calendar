use v5.40;
use strict;
use warnings;
use utf8;
use Math::BigInt;

# 隔離參照。只依首末位置的順序逐月前進，不使用候選的狀態配置或排名。
sub insert_count (@length) {
    my @old=([Math::BigInt->bone]);
    my $n=0;
    for my $m (@length) {
        my (@weight,@cols,@new);
        for my $z (0..$n) {
            $weight[$z]=Math::BigInt->new($z+$m-2)->bnok($m-2) if $m>1;
            $cols[$z]=Math::BigInt->bzero;
        }
        for my $a (0..$n) {
            my $total=Math::BigInt->bzero;
            for my $b (0..$n) {
                # 加入首位恰為 a 的一列，累計首位不大於 a、末位不大於 b 的字序數。
                $cols[$b]->badd($old[$a][$b]) if defined $old[$a][$b];
                $total->badd($cols[$b]);
                next if $b<$a || ($m==1 && $a!=$b) || $total->is_zero;
                # 首次放在第 a 個間隙，末次在第 b 個間隙，其餘 m-2 次弱遞增。
                $new[$a+1][$b+$m]=$m==1 ? $total->copy : $total->copy->bmul($weight[$b-$a]);
            }
        }
        $n+=$m;
        @old=@new;
    }
    my $count=Math::BigInt->bzero;
    for my $row (@old) {
        next unless $row;
        for my $v (@$row) { $count->badd($v) if defined $v }
    }
    return "$count";
}

# 另行計數可達的已用重數向量及可能的下一事件。
# 狀態 0：先前全已完成。1：已有未完成，尚無零。2：已見零。
sub graph_size (@length) {
    my @ways=(1,0,0); my @edges=(0,0,0);
    for my $m (@length) {
        my @w=(0,0,0); my @e=(0,0,0);
        for my $flag (0..2) {
            for my $u (0..$m) {
                next if ($flag==2 && $u>0) || ($flag!=0 && $u==$m);
                my $dest= !$u ? 2 : $u==$m ? 0 : 1;
                my $legal= $u<$m && ($u>0 || $flag!=2) && ($u+1<$m || $flag==0);
                $w[$dest]+=$ways[$flag];
                $e[$dest]+=$edges[$flag]+($legal ? $ways[$flag] : 0);
            }
        }
        @ways=@w; @edges=@e;
    }
    return ($ways[0]+$ways[1]+$ways[2],$edges[0]+$edges[1]+$edges[2]);
}

# 僅用小型完整字序，在葉節點判定首末順序，再收集所有前綴及邊。
sub verify_small () {
    my ($cases,$states,$edges)=(0,0,0);
    my ($visit,$parts);
    $parts=sub ($left,@p) {
        if ($left) { $parts->($left-$_,@p,$_) for 1..$left; return }
        my @left=@p; my (@w,%v,%e); my $n=0;
        $visit=sub () {
            my $done=1;
            for my $j (0..$#p) {
                next unless $left[$j];
                $done=0; --$left[$j]; push @w,$j; $visit->(); pop @w; ++$left[$j];
            }
            return unless $done;
            my (@f,@l);
            for my $j (0..$#w) { $f[$w[$j]]//=$j; $l[$w[$j]]=$j }
            for my $j (1..$#p) { return if $f[$j]<=$f[$j-1] || $l[$j]<=$l[$j-1] }
            ++$n;
            my @u=(0)x@p; $v{"@u"}=1;
            for my $j (@w) { $e{"@u,$j"}=1; ++$u[$j]; $v{"@u"}=1 }
        };
        $visit->(); undef $visit;
        my ($s,$t)=graph_size(@p);
        die "小型獨立窮舉不一致 @p\n" unless insert_count(@p) eq "$n" && $s==keys(%v) && $t==keys(%e);
        ++$cases; $states+=$s; $edges+=$t;
    };
    $parts->($_) for 1..7; undef $parts;
    say "SMALL_PROFILES=$cases STATES=$states EDGES=$edges";
}

if (@ARGV==1 && $ARGV[0] eq 'small') { verify_small() }
else {
    my $sum=0;
    die "月份數超限\n" if !@ARGV || @ARGV>15;
    for (@ARGV) {
        die "月份長度錯誤\n" unless /\A[1-9][0-9]?\z/;
        $sum+=$_; die "日數超限\n" if $sum>60;
    }
    my $v=insert_count(@ARGV);
    my ($s,$e)=graph_size(@ARGV);
    say "PROFILE=@ARGV COUNT=$v STATES=$s EDGES=$e";
}
