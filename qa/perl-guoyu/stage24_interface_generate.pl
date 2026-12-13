use v5.40;
use strict;
use warnings;
use utf8;
use Fcntl qw(O_WRONLY O_CREAT O_EXCL);
use File::Path qw(make_path);
use Digest::SHA qw(sha256_hex);
use Encode qw(encode decode);

# 僅供隔離研究。建立全新目錄，不改正式檔案及舊測試。
sub checked ($name,$lock) {
    open my $in,'<:raw',$name or die $!;
    my $bytes=do {local $/; <$in>}; close $in or die $!;
    die "來源鎖不符 $name\n" unless sha256_hex($bytes) eq $lock;
    return decode('UTF-8',$bytes,Encode::FB_CROAK);
}
sub save ($file,$content) {
    my $bytes=encode('UTF-8',$content);
    sysopen(my $out,$file,O_WRONLY|O_CREAT|O_EXCL,0600) or die $!;
    binmode $out,':raw'; print $out $bytes or die $!; close $out or die $!;
    say sha256_hex($bytes)."  $file";
}
my ($candidate,$root)=@ARGV;
die "用法：小型圖候選 全新隔離目錄\n" unless @ARGV==2 && length($root) && !-e $root;
my $index=checked($candidate,'02ca1e10ab20bad065b6c7e4498550e9ddbcd03d9b405ea733a6356155d41c2f');
my $path='lib/Pastafari/Monster';
my $legacy=checked("$path/WeavingPrimitive.pm",'a7cb7aabe8d5d09c9578014e6374dbdaaee52f87d72461ef5d4110fbc9d3d1be');
my $month=checked("$path/MonthOccurrence.pm",'431ca1f63585cefc06ddd1835fee7c9949aa582d311c12a4a5739fcdcc794331');
my $test=checked('t/97_stage23_formal_compatibility.t','aace8b47b18d5540dbecb1f4eb175a907f9198807426c960e06de4f03aa445da');

# 直接沿用舊版公開輸入檢查與精確錯誤文字。只更動隔離副本兩個上限。
my ($header)=$legacy=~/\A(.*?)^# Stage23/ms;
my ($limits)=$legacy=~/(^sub _counts .*?^}\n)/ms;
my ($rank)=$legacy=~/(^sub _rank_input .*?^}\n)/ms;
die "來源結構錯誤\n" unless defined $header && defined $limits && defined $rank;
$limits=~s/\$m > 14/\$m > 15/ or die "未找到月份限制\n";
$limits=~s/\$days > 56/\$days > 60/ or die "未找到日數限制\n";
binmode DATA,':encoding(UTF-8)';
my $public=do {local $/; <DATA>};
my $module="package Pastafari::Monster::Stage24Index;\n".$index."\n".$header."\nno integer;\nuse warnings 'portable';\n".$limits.$rank.$public;

# 讓舊測試在新目錄內驗證新界限。正式第23階段測試保持原樣。
$test=~s/\[\(1\) x 15\]/[(1) x 16]/ or die "月份拒絕案例遺失\n";
$test=~s/\[57\]/[61]/ or die "單月拒絕案例遺失\n";
$test=~s/\[44, \(1\) x 13\]/[48, (1) x 13]/ or die "總和拒絕案例遺失\n";
$test=~s/15 個月份/16 個月份/g;
$test=~s/57 日/61 日/g;
$test=~s/^done_testing;.*\z//ms or die "缺少測試結尾\n";
$test.=<<'TEST';
for my $p ([(1)x15],[57],[60],[44,(1)x13],[46,(1)x14]) {
    is(''.count_weavings($p),'1','新邊界計數');
    my $w=[map {($_+1)x$p->[$_]} 0..$#$p];
    is_deeply(unrank_weaving($p,1),$w,'新邊界反排名');
    is(''.rank_weaving($p,$w),'1','新邊界排名');
}
my $p2=[(2)x15];
my $max=Math::BigInt->new('9694845');
my $w2=[1..15,1..15];
my $big=[map {Math::BigInt->new($_)} @$w2];
isa_ok(count_weavings($p2),'Math::BigInt');
isa_ok(rank_weaving($p2,$big),'Math::BigInt');
is(''.rank_weaving($p2,$big),'9694845','接受大整數標籤');
is_deeply(unrank_weaving($p2,$max),$w2,'雙日月份最後名次');
is("$max",'9694845','輸入排名不變');
is("@$big","@$w2",'大整數字序不變');
is_deeply(unrank_weaving([2,2],'0002'),[1,2,1,2],'維持數字排名前導零相容性');
assert_throws(sub { unrank_weaving($p2,9694846) },"排名超出範圍\n",'第十五個雙日月份超界');
assert_throws(sub { rank_weaving([2,2],[1,2,2,1]) },"月份序列違反交織次序或數量\n",'末次順序錯誤');
assert_throws(sub { rank_weaving([2,2],[1,1,1,2]) },"月份序列違反交織次序或數量\n",'重數錯誤');
assert_throws(sub { count_weavings([Math::BigInt->new(2)]) },"月份長度須為正整數\n",'月份長度保持純量限制');
my $mutable=[2,2];
is(''.count_weavings($mutable),'2','建立第一個索引');
$mutable->[1]=1;
is(''.count_weavings($mutable),'1','修改同一參照後重建索引');
$mutable->[1]=2;
is(''.count_weavings($mutable),'2','切回先前月份組合');
my $medium=[(4)x10];
my $large=Math::BigInt->new('4971032496120057390920');
is(''.count_weavings($medium),"$large",'舊域較大計數');
my $final_word=unrank_weaving($medium,$large);
is(''.rank_weaving($medium,$final_word),"$large",'非查表路徑反向還原');
is("$large",'4971032496120057390920','大整數保持不變');
done_testing;
1;
TEST
mkdir $root,0700 or die $!;
make_path("$root/$path");
save("$root/$path/WeavingPrimitive.pm",$module);
save("$root/$path/MonthOccurrence.pm",$month);
save("$root/compatibility.t",$test);
__DATA__
# 僅保留一個月份向量的不可見索引。更換向量先釋放，失敗不得重用舊資料。
my ($saved_key,$saved_index);
sub _index ($p) {
    my $key=join(',',@$p);
    return $saved_index if defined $saved_index && $saved_key eq $key;
    undef $saved_index;
    $saved_index=Pastafari::Monster::Stage24Index::make_index($p);
    $saved_key=$key;
    return $saved_index;
}

sub count_weavings ($profile) {
    my ($p)=_counts($profile);
    return Pastafari::Monster::Stage24Index::count_weavings(_index($p));
}
sub rank_weaving ($profile,$word) {
    my ($p,$days)=_counts($profile);
    die "完整月份序列須為陣列參照\n" unless ref($word) eq 'ARRAY';
    die "完整月份序列長度不正確\n" unless @$word==$days;
    my @left=@$p;
    my ($opened,$closed)=(0,0);
    my @w;
    for my $v (@$word) {
        die "月份序列標籤無效\n" if !defined($v)
            || (ref($v) && !(blessed($v) && $v->isa('Math::BigInt')))
            || "$v"!~/\A[1-9][0-9]*\z/ || length("$v")>2 || $v>@$p;
        my $j=int("$v");
        die "月份序列違反交織次序或數量\n" if $j>$opened+1 || !$left[$j-1]
            || ($left[$j-1]==1 && $j!=$closed+1);
        ++$opened if $j==$opened+1;
        ++$closed if --$left[$j-1]==0;
        push @w,$j;
    }
    return Pastafari::Monster::Stage24Index::rank_weaving(_index($p),\@w);
}
sub unrank_weaving ($profile,$rank) {
    my ($p)=_counts($profile);
    my $b=_index($p);
    my $r=_rank_input($rank,Pastafari::Monster::Stage24Index::count_weavings($b));
    return Pastafari::Monster::Stage24Index::unrank_weaving($b,$r);
}
1;
