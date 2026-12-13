use v5.40;
use strict;
use warnings;
use utf8;
use Math::BigInt;

# 獨立驗證逐字排名。讀取公開的月份向量、排名及完整字序，不載入候選。
# 每次固定已讀前綴，只累計下一個標籤嚴格較小的合法補全。
my @choose=([1]);
for my $n (1..59) {
    my @row=(1);
    push @row,$choose[$n-1][$_-1]+$choose[$n-1][$_] for 1..$n-1;
    push @row,1; push @choose,\@row;
}
sub smaller ($p,$used,$target) {
    my @old=([Math::BigInt->bone]);
    my $n=0;
    for my $j (0..$#$p) {
        my $r=$p->[$j]-$used->[$j]; next if !$r;
        # 從目標標籤開始，後來插入的標籤一律不得置於最前。
        my $min=$j>=$target ? 1 : 0;
        return Math::BigInt->bzero if !$n && $min;
        my @new;
        if ($used->[$j]) {
            # 此標籤已開啟，首次位置不再受限。只有末次位置 b+r 要追蹤。
            my $cum=Math::BigInt->bzero;
            for my $b (0..$n) {
                $cum->badd($old[0][$b]) if defined $old[0][$b];
                next if $b<$min || $cum->is_zero;
                $new[0][$b+$r]=$cum->copy->bmul($choose[$b-$min+$r-1][$r-1]);
            }
        } else {
            my @cols=map {Math::BigInt->bzero} 0..$n;
            for my $a (0..$n) {
                my $cum=Math::BigInt->bzero;
                for my $b (0..$n) {
                    $cols[$b]->badd($old[$a][$b]) if defined $old[$a][$b];
                    $cum->badd($cols[$b]);
                    next if $a<$min || $b<$a || ($r==1 && $a!=$b) || $cum->is_zero;
                    $new[$a+1][$b+$r]=$r==1 ? $cum->copy : $cum->copy->bmul($choose[$b-$a+$r-2][$r-2]);
                }
            }
        }
        @old=@new; $n+=$r;
    }
    my $value=Math::BigInt->bzero;
    for my $row (@old) {
        next unless $row;
        for my $v (@$row) { $value->badd($v) if defined $v }
    }
    return $value;
}

sub independent_rank ($p,$word) {
    my @used=(0)x@$p;
    my $k=Math::BigInt->bone;
    for my $token (@$word) {
        die "標籤格式錯誤\n" unless $token=~/\A[1-9][0-9]?\z/ && $token<=@$p;
        my $j=$token-1;
        die "標籤過量\n" if $used[$j]>=$p->[$j];
        die "首次順序錯誤\n" if !$used[$j] && grep {!$used[$_]} 0..$j-1;
        my $lower=grep {$used[$_]<$p->[$_]} 0..$j-1;
        die "末次順序錯誤\n" if $lower && $used[$j]+1==$p->[$j];
        $k->badd(smaller($p,\@used,$j)) if $lower;
        ++$used[$j];
    }
    die "重數不符\n" unless "@used" eq "@$p";
    return "$k";
}

my $file=shift @ARGV;
open my $input,'<:raw',$file or die $!;
my $head=<$input>;
die "缺少剖面\n" unless $head=~/\APROFILE=([0-9 ]+) COUNT=([1-9][0-9]*) STATES=\d+ EDGES=\d+\n\z/;
my ($v,$total)=($1,$2);
my @p=split / /,$v;
my $n=0;
die "無效月份\n" if !@p || @p>15 || grep {!/\A[1-9][0-9]?\z/ || ($n+=$_)>60} @p;
my $middle=Math::BigInt->new($total)->binc->bdiv(2);
my %want=map { ("$_" => 1) } (1,2,$middle->copy->bdec,$middle,$middle->copy->binc,
                             Math::BigInt->new($total)->bdec,$total);
my ($checked,$end)=(0,0);
while (<$input>) {
    next if /^KEPT_BYTES=\d+ EST_PEAK_BYTES=\d+$/;
    if (/^INVERSE=(\d+)$/) { $end=$1; last }
    die "證據列無效\n" unless /^RANK=([1-9][0-9]*) WORD=([0-9 ]+)$/;
    my ($k,$w)=($1,$2);
    die "重複或額外排名\n" unless delete $want{$k};
    my @word=split / /,$w;
    my $got=independent_rank(\@p,\@word);
    die "排名不符 $k $got\n" unless $k eq $got;
    ++$checked;
}
die "證據缺漏\n" if $checked!=7 || $end!=7 || keys(%want) || defined <$input>;
close $input or die $!;
say "PROFILE=@p INDEPENDENT_RANKS=$checked";
