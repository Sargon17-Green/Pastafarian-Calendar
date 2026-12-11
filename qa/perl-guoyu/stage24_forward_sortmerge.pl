use v5.40;
use strict;
use warnings;
use Math::BigInt;

# 獨立前向參照：狀態是每月已使用次數的原始位元組向量；不使用候選活躍區間、後綴係數或索引。
# 每個標籤各自產生一條保持字典序的子狀態串流，再以最小堆合併同鍵事件。
sub profile (@p) {
    die "月份數超限\n" unless @p>=1 && @p<=15;
    my $n=0;
    for (@p) {
        die "月份長度無效\n" unless defined($_) && !ref($_) && /\A[1-9][0-9]?\z/;
        $n+=$_; die "日數超限\n" if $n>60;
    }
    return ([map {0+$_} @p],$n);
}
sub legal_masks ($keys,$p) {
    my $m=@$p; my $blob=''; my $index=0;
    for my $key (@$keys) {
        my $first_zero=index($key,"\0");
        $first_zero=$m if $first_zero<0;
        my $first_open=$m;
        for my $i (0..$m-1) {
            if (ord(substr($key,$i,1)) != $p->[$i]) { $first_open=$i; last }
        }
        my $mask=0;
        for my $i (0..$m-1) {
            my $used=ord(substr($key,$i,1));
            next if $used==$p->[$i];
            next if !$used && $first_zero<$i;
            next if $used+1==$p->[$i] && $first_open<$i;
            $mask |= 1 << $i;
        }
        vec($blob, $index++, 16)=$mask; # 兩位元組／狀態，不保留 Perl 數值陣列。
    }
    return $blob;
}
sub next_event ($label,$start,$keys,$masks) {
    my $n=@$keys;
    for (my $i=$start; $i<$n; ++$i) {
        next unless vec($masks,$i,16) & (1 << $label);
        my $child=$keys->[$i];
        my $used=ord(substr($child,$label,1));
        substr($child,$label,1,chr($used+1));
        return ($child,$i);
    }
    return;
}
sub before ($a,$b) {
    my $cmp=$a->[0] cmp $b->[0];
    return $cmp<0 || (!$cmp && $a->[1]<$b->[1]);
}
sub heap_push ($heap,$node) {
    my $i=@$heap; push @$heap,$node;
    while ($i) {
        my $p=($i-1)>>1;
        last unless before($heap->[$i],$heap->[$p]);
        @$heap[$i,$p]=@$heap[$p,$i]; $i=$p;
    }
}
sub heap_pop ($heap) {
    my $root=$heap->[0]; my $last=pop @$heap;
    if (@$heap) {
        $heap->[0]=$last; my $i=0; my $n=@$heap;
        while (1) {
            my $l=$i*2+1; last if $l>=$n;
            my $r=$l+1; my $c=$r<$n && before($heap->[$r],$heap->[$l]) ? $r : $l;
            last unless before($heap->[$c],$heap->[$i]);
            @$heap[$i,$c]=@$heap[$c,$i]; $i=$c;
        }
    }
    return $root;
}
sub forward_sortmerge ($p,$n) {
    my $m=@$p;
    my @keys=(pack('C*',(0)x$m));
    my @ways=(Math::BigInt->bone);
    my ($states,$edges)=(1,0);
    for my $day (1..$n) {
        my $masks=legal_masks(\@keys,$p);
        my @heap;
        for my $label (0..$m-1) {
            my ($key,$idx)=next_event($label,0,\@keys,$masks);
            if (defined $idx) { heap_push(\@heap,[$key,$label,$idx]); ++$edges }
        }
        my (@next_keys,@next_ways);
        while (@heap) {
            my $event=heap_pop(\@heap);
            my ($key,$label,$idx)=@$event;
            my $sum=$ways[$idx]->copy;
            my ($child,$next_idx)=next_event($label,$idx+1,\@keys,$masks);
            if (defined $next_idx) { heap_push(\@heap,[$child,$label,$next_idx]); ++$edges }
            while (@heap && $heap[0][0] eq $key) {
                my $same=heap_pop(\@heap);
                my ($same_label,$same_idx)=@$same[1,2];
                $sum->badd($ways[$same_idx]);
                my ($following,$following_idx)=next_event($same_label,$same_idx+1,\@keys,$masks);
                if (defined $following_idx) { heap_push(\@heap,[$following,$same_label,$following_idx]); ++$edges }
            }
            push @next_keys,$key;
            push @next_ways,$sum;
        }
        @keys=@next_keys; @ways=@next_ways;
        $states+=@keys;
        die "層空集合：$day\n" unless @keys;
    }
    my $target=pack('C*',@$p);
    die "終點不唯一或缺失\n" unless @keys==1 && $keys[0] eq $target;
    return ($ways[0]->bstr,$states,$edges);
}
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
    };
    $visit->(); undef $visit; return $count;
}
sub small () {
    my $cases=0;
    my $compose;
    $compose=sub ($left,@p) {
        if (!$left) {
            my ($v,$n)=profile(@p);
            my ($c)=forward_sortmerge($v,$n);
            die "小型暴力字序差分不一致：@p\n" unless $c eq ''.brute($v,$n);
            ++$cases; return;
        }
        $compose->($left-$_,@p,$_) for 1..$left;
    };
    $compose->($_) for 1..7;
    my ($one)=forward_sortmerge([(1)x15],15);
    die "單日月份邊界錯誤\n" unless $one eq '1';
    my ($one_big)=forward_sortmerge([60],60);
    die "單月邊界錯誤\n" unless $one_big eq '1';
    say "SORT_MERGE_SMALL_PROFILES=$cases SINGLE_DAY=PASS SINGLE_MONTH=PASS";
}
my $mode=shift(@ARGV)//'count';
if ($mode eq 'small') { small() }
elsif ($mode eq 'count') {
    my ($p,$n)=profile(@ARGV);
    my ($count,$states,$edges)=forward_sortmerge($p,$n);
    say "PROFILE=@$p COUNT=$count REACHABLE_STATES=$states EDGES=$edges";
}
else { die "未知模式\n" }
