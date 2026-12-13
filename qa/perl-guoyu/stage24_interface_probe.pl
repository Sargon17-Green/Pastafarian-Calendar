use v5.40;
use strict;
use warnings;
use utf8;
use Digest::SHA qw(sha256_hex);
use Math::BigInt;
use lib 'lib';
use Pastafari::Monster::WeavingPrimitive qw(count_weavings rank_weaving unrank_weaving);

# 在新建的隔離目錄內經公開介面建立最大狀態索引，核對切換前後的快取行為。
my $file=$INC{'Pastafari/Monster/WeavingPrimitive.pm'};
open my $in,'<:raw',$file or die $!;
my $lock=sha256_hex(do {local $/; <$in>});
close $in or die $!;
die "隔離介面來源不符\n" unless $lock eq '7b184b84da4ab437f0e57d9281d72b59b375716f50cb955f48527fabe5145925';
my @p=(3,4,4,4,(5)x6,4,4,4,3);
my $original="@p";
my $count=count_weavings(\@p);
die "計數型別錯誤\n" unless ref($count) eq 'Math::BigInt';
say "PROFILE=@p COUNT=$count";
my $mid=$count->copy->binc->bdiv(2);
my $checked=0;
for my $k (Math::BigInt->bone,Math::BigInt->new(2),$mid->copy->bdec,$mid,$mid->copy->binc,$count->copy->bdec,$count) {
    my $saved="$k";
    my $w=unrank_weaving(\@p,$k);
    my $text="@$w";
    my $rank=rank_weaving(\@p,$w);
    die "反查錯誤\n" if "$rank" ne $saved || "$k" ne $saved || "@$w" ne $text || "@p" ne $original;
    say "RANK=$k WORD=$text";
    ++$checked;
}
say "INVERSE=$checked";
my $bad=$count->copy->binc;
die "排名超限未拒絕\n" if eval {unrank_weaving(\@p,$bad);1};
die "排名錯誤契約變動\n" unless $@ eq "排名超出範圍\n";
$count->binc;
die "計數共享\n" unless count_weavings(\@p)->binc->bcmp($bad)==0;
die "更換索引失敗\n" unless count_weavings([(2)x15])==9694845;
say "REJECT=1 MUTATION=0 SWITCH=1";
