use v5.40;
use strict;
use warnings;
use utf8;
use Math::BigInt;
use Digest::SHA qw(sha256_hex);
use Fcntl qw(O_WRONLY O_CREAT O_EXCL);
use Encode qw(encode decode);

# 只接受可由純 Perl 產生器重建的 V14 緊密版。
die "用法：V14緊密版 新檔\n" unless @ARGV==2;
open my $f,'<:raw',$ARGV[0] or die $!;
my $raw=do { local $/; <$f> };
close $f or die $!;
die "來源雜湊不符\n" unless sha256_hex($raw) eq 'ff22cb10616a9d8ced73591b3ec6e055043f1503b3d8c2b809a127cae49e4796';
my $src=decode('UTF-8',$raw,Encode::FB_CROAK);

# 放寬首次出現順序，仍要求末次嚴格遞增。最後標籤的末次固定在末位。
# 長度 r、至多 m 種標籤時，對可能的最後標籤重數 q 取最大，不跨重數求和。
my @choose=([1]);
for my $n (1..59) {
    my @row=(1);
    push @row,$choose[$n-1][$_-1]+$choose[$n-1][$_] for 1..$n-1;
    push @row,1; push @choose,\@row;
}
my @best=(Math::BigInt->bone,(map { Math::BigInt->bzero } 1..60));
for my $m (1..15) {
    my @new=(Math::BigInt->bone);
    for my $r (1..60) {
        my $max=Math::BigInt->bzero;
        for my $q (1..$r) {
            my $v=$best[$r-$q]->copy->bmul($choose[$r-1][$q-1]);
            $max=$v if $v->bcmp($max)>0;
        }
        push @new,$max;
    }
    @best=@new;
}
my @limb;
for my $r (0..60) {
    my $w=int((length("$best[$r]")+16)/17);
    die "非單調或寬度超限\n" if $w<1 || $w>4 || ($r && $w<$limb[-1]);
    push @limb,$w;
    say "REMAIN=$r MAX=$best[$r] WIDTH=$w" if !$r || $r==60 || $w!=$limb[$r-1] ||
        ($r<60 && length("$best[$r+1]")>17*$w);
}
my $width='sub widths ($n) { my @limb=('.join(',',@limb).'); return [reverse @limb[0..$n]] }';
$src=~s/^sub widths .*?^}/$width/ms or die "缺少寬度函式\n";

# 以前綴及後綴的合法邊數展開讀取。保留實際邊序、進位、越界與獨立稽核。
sub reads ($nw,$addr) {
    my @name=qw($a $b $c $d);
    my $s='';
    if ($nw>1) { $s.='$idx='.$addr.";\n"; $addr='$idx' }
    for my $k (0..$nw-1) {
        $s.=$name[$k].'+=vec($$next_words,'.$addr.($k ? '+'.$k : '').",64);\n";
    }
    return $s;
}
sub expand ($nw) {
    my $code=$nw>1 ? "my \$idx;\n" : '';
    for my $prefix (1,0) {
        my $z=$prefix ? '$ne' : '$#$item';
        my $limit=$prefix ? 15 : 14;
        for my $j (0..$limit-1) {
            my $offset=$prefix ? $j : $j+3;
            my $addr=$prefix ? '$source_rank+$rel['.$j.']' : '$block_base+$item->['.$offset.']';
            $code.='if ('.$z.'>='.$offset.($prefix ? '+1' : '').") {\n".reads($nw,$addr);
        }
        $code.=('}' x $limit)."\n";
    }
    return $code.'if ($append) {'."\n".reads($nw,'$last_base+$item->[2]')."}\n";
}
sub specialize ($body,$nw) {
    my $insert=expand($nw);
    $body=~s/^for my \$e \(0\.\.\$ne-1\) \{.*?(?=^if \(\$a >= \$BASE\))/$insert/ms or die "未找到加總核心\n";
    return $body;
}
my $n=($src=~s/(^sub layer_([1-4])_[1-4] \(.*?^return .*?\n}\n)/specialize($1,$2)/gmse);
die "專用迴圈數錯誤\n" unless $n==10;
my $bytes=encode('UTF-8',$src);
sysopen(my $out,$ARGV[1],O_WRONLY|O_CREAT|O_EXCL,0600) or die $!;
binmode $out,':raw';
print $out $bytes or die $!;
close $out or die $!;
say "SHA256=".sha256_hex($bytes);
