use v5.40;
use strict;
use warnings;
use utf8;
use integer;
use Digest::SHA qw(sha256_hex);
binmode STDERR,":encoding(UTF-8)";

# 僅讀收據。重新走訪全部合法字序，不載入候選，不用分片程式的組合數或剪枝。
my $n=9694845;
my $parts=2048;
my (@reference,%unique);
my ($elapsed,$max_ns,$peak,$rss,$previous)=(0,0,0,0,0);
die "用法：完整收據檔\n" unless @ARGV==1;
open my $in,'<:raw',$ARGV[0] or die $!;
my $header=<$in>;
die "欄位不符\n" unless $header eq "EXIT\tSTDERR_BYTES\tELAPSED_NS\tRSS_KIB\tVMPEAK_KIB\tVMHWM_KIB\tSTDOUT\n";
for my $i (0..$parts-1) {
    my $row=<$in>;
    die "缺少第 $i 片\n" unless defined $row;
    my ($rc,$err,$ns,$resident,$vm,$hwm,$stdout)=split /\t/,$row,7;
    die "第 $i 片收據無效\n" unless defined $stdout && $rc eq '0' && $err eq '0'
        && !grep {!/\A[1-9][0-9]*\z/} ($ns,$resident,$vm,$hwm);
    die "第 $i 片資源超限\n" if $ns>120_000_000_000 || $vm>393216 || $hwm>$vm;
    my $lo=$i*$n/$parts+1; my $hi=($i+1)*$n/$parts;
    my $q=$hi-$lo+1;
    die "第 $i 片不連續\n" unless $lo==$previous+1;
    die "第 $i 片輸出不符\n" unless $stdout=~/\ASHARD=$i SHARDS=$parts LO=$lo HI=$hi ORDINALS=$q RANK=$q UNRANK=$q ORACLE_SHA256=([0-9a-f]{64}) RESULT=PASS\n\z/;
    my $hash=$1;
    die "摘要重複\n" if $unique{$hash}++;
    push @reference,$hash;
    $elapsed+=$ns;
    $max_ns=$ns if $ns>$max_ns;
    $peak=$vm if $vm>$peak;
    $rss=$resident if $resident>$rss;
    $previous=$hi;
}
die "收據總數錯誤\n" if $previous!=$n || defined <$in>;
close $in or die $!;

# 在首次全部發生後，餘下末次的次序唯一。以字串前綴順次列舉每個葉端。
my @rest=map { join(',',$_+1..15)."\n" } 0..14;
my ($ordinal,$shard,$stop)=(0,0,$n/$parts);
my $digest=Digest::SHA->new(256);
my $global=Digest::SHA->new(256);
sub emit_words ($opened,$closed,$prefix) {
    if ($opened==15) {
        ++$ordinal;
        my $line=$ordinal.':'.$prefix.$rest[$closed];
        $digest->add($line);
        $global->add($line);
        if ($ordinal==$stop) {
            die "第 $shard 片字序摘要不符\n" unless $digest->hexdigest eq $reference[$shard];
            ++$shard;
            $stop=($shard+1)*$n/$parts;
        }
        return;
    }
    emit_words($opened,$closed+1,$prefix.($closed+1).',') if $closed<$opened;
    emit_words($opened+1,$closed,$prefix.($opened+1).',');
}
emit_words(0,0,'');
die "完整列舉未覆蓋\n" unless $shard==$parts && $ordinal==$n;
say "SHARDS=$shard ORDINALS=$ordinal RANK=$ordinal UNRANK=$ordinal VERIFIED_DIGESTS=$shard";
say "SUM_NS=$elapsed MAX_NS=$max_ns MAX_RSS_KIB=$rss MAX_VMPEAK_KIB=$peak";
say 'ORDINAL_STREAM_SHA256='.$global->hexdigest;
