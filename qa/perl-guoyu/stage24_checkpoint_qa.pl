use v5.40;
use strict;
use warnings;
use utf8;
use Math::BigInt;
use Digest::SHA qw(sha256_hex);
my $path=shift @ARGV;
die "缺少檢查點候選\n" unless defined $path;
my $loaded=do $path;
die $@ if $@; die $! unless defined $loaded;
die "候選載入錯誤\n" unless $loaded;

# 第二條字典序路徑：完整字序枚舉，僅在葉端判決有效性。
sub brute_words ($p) {
    my @left=@$p;
    my (@w,@words);
    my $go;
    $go=sub () {
        my $done=1;
        for my $i (0..$#left) {
            next unless $left[$i];
            $done=0; --$left[$i]; push @w,$i+1; $go->(); pop @w; ++$left[$i];
        }
        return unless $done;
        my (@f,@l);
        for my $i (0..$#w) { $f[$w[$i]]//=$i; $l[$w[$i]]=$i }
        for my $i (2..@$p) { return if $f[$i-1]>=$f[$i] || $l[$i-1]>=$l[$i] }
        push @words,[@w];
    };
    $go->(); undef $go;
    return \@words;
}

# 全為二日月份時，只依已開啟及已結束數目，按較小標籤優先產生第 k 個字序。
sub ballot ($k) {
    my @dp;
    for my $a (reverse 0..15) { for my $b (reverse 0..$a) {
        $dp[$a][$b]=($a==15 && $b==15) ? 1 :
             ($b<$a?$dp[$a][$b+1]:0)+($a<15?$dp[$a+1][$b]:0);
    }}
    die "二日月份總數錯誤\n" unless $dp[0][0]==9694845;
    my ($a,$b)=(0,0); my @w;
    while ($b<15) {
        my $n=$b<$a ? $dp[$a][$b+1] : 0;
        if ($k<=$n) { push @w,++$b }
        else { $k-=$n; die "參照排名無效\n" if $a==15; push @w,++$a }
    }
    return \@w;
}

sub verify ($b,$k,$expect=undef) {
    my $arg=Math::BigInt->new("$k");
    my $w=unrank_weaving($b,$arg);
    die "輸入排名遭改寫\n" unless "$arg" eq "$k";
    my $copy="@{$w}";
    die "獨立字序不符\n" if defined $expect && $copy ne "@$expect";
    my $r=rank_weaving($b,$w);
    die "反向排名不符\n" unless "$r" eq "$k" && "@$w" eq $copy;
    $w->[0]=0;
    die "共用輸出\n" unless "@{unrank_weaving($b,$arg)}" eq $copy;
    return $copy;
}

sub small_qa () {
    my ($profiles,$ordinals,$reject)=(0,0,0);
    my $visit;
    $visit=sub ($left,@p) {
        if ($left) { $visit->($left-$_,@p,$_) for 1..$left; return }
        my $saved="@p";
        my $words=brute_words(\@p); my $b=make_index(\@p);
        my $cnt=count_weavings($b);
        die "小型總數錯誤\n" unless $cnt==@$words;
        $cnt->binc; die "共用計數\n" unless count_weavings($b)==@$words;
        for my $i (0..$#$words) { verify($b,$i+1,$words->[$i]); ++$ordinals }
        die "輸入遭改寫\n" if $saved ne "@p"; ++$profiles;
    };
    $visit->($_) for 1..7; undef $visit;
    my $b=make_index([(2)x15]);
    die "二日月份計數錯誤\n" unless count_weavings($b)==9694845;
    for my $k (1,2,4847422,4847423,4847424,9694844,9694845) { verify($b,$k,ballot($k)) }
    my $t=make_index([2,2]);
    for my $bad ([],[(1)x16],[61],[0],[-1],[1.5],['01'],[30,31]) {
        die "未拒絕月份\n" if eval {make_index($bad);1}; ++$reject;
    }
    for my $bad (undef,0,-1,'01',1.2,3,Math::BigInt->new(3),[]) {
        die "未拒絕排名\n" if eval {unrank_weaving($t,$bad);1}; ++$reject;
    }
    for my $bad (undef,[],[2,1,1,2],[1,2,2,1],[1,1,1,2],[1,2,3,2],[1,2,'01',2],[1,2,1,0]) {
        die "未拒絕字序\n" if eval {rank_weaving($t,$bad);1}; ++$reject;
    }
    for my $p ([(1)x15],[60]) { my $u=make_index($p); verify($u,1,[map {($_+1)x$p->[$_]} 0..$#$p]) }
    say "PROFILES=$profiles ORDINALS=$ordinals BALLOT=7 REJECT=$reject BOUNDARIES=2";
}

my $mode=shift @ARGV;
if ($mode eq 'small') { small_qa() }
elsif ($mode eq 'capacity') {
    my ($p,$n)=profile(@ARGV);
    my ($cap)=layout($p,$n);
    my ($kept,$peak)=storage($cap,widths($n),$n);
    say "PROFILE=@$p KEPT_BYTES=$kept EST_PEAK_BYTES=$peak";
}
elsif ($mode eq 'probe') {
    my $b=make_index(\@ARGV);
    my $n=count_weavings($b);
    say "PROFILE=@ARGV COUNT=$n STATES=$b->{states} EDGES=$b->{edges}";
    say "KEPT_BYTES=$b->{bytes} EST_PEAK_BYTES=$b->{peak}";
    my $mid=$n->copy->binc->bdiv(2);
    my %seen;
    for my $k (1,2,$mid->copy->bdec,$mid,$mid->copy->binc,$n->copy->bdec,$n) {
        next if $k<1 || $k>$n || $seen{"$k"}++;
        my $word=verify($b,$k);
        say "RANK=$k WORD=$word";
    }
    say 'INVERSE='.scalar(keys %seen);
} else { die "未知模式\n" }
