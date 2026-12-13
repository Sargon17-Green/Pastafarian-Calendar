use v5.40;
use strict;
use warnings;
use utf8;
use integer;
use Math::BigInt;
use Digest::SHA qw(sha256_hex);
use Encode qw(decode);
no warnings 'portable';

# 只從固定雜湊的隔離候選抽取十段實際展開核心，逐一測試各種合法邊分配。
my $path=shift @ARGV;
open my $handle,'<:raw',$path or die $!;
my $raw=do {local $/; <$handle>}; close $handle or die $!;
die "候選來源不符\n" unless sha256_hex($raw) eq '562c9f6f2d7766969ea83797bf968ea8c2bc82d8efbc1f473446f79fec67834e';
my $src=decode('UTF-8',$raw,Encode::FB_CROAK);
my $BASE=100_000_000_000_000_000;
my ($loops,$tested,$overflow)=(0,0,0);
while ($src=~/^sub layer_([1-4])_([1-4]) \(.*?^                        (my \(\$a,\$b,\$c,\$d\)=.*?)(?=^                        \+\+\$pos;)/gms) {
    my ($nw,$w,$body)=($1,$2,$3);
    my $fn=eval 'sub { my ($next_words,$cur_words,$ne,$list,$item,$append,$source_rank,$block_base,$last_base,$dst)=@_; my @rel=@$list; '.$body.' return 1 }';
    die "展開核心載入失敗 $@\n" unless $fn;
    my $limit=Math::BigInt->new($BASE)->bpow($w);
    ++$loops;
    for my $append (0,1) { for my $ne (0..15-$append) { for my $tail (0..15-$append-$ne) {
        next if $tail>14;
        my $degree=$ne+$tail+$append;
        # 三段來源的起點各不相同，起點間的空隙放入非零哨兵。
        my @rel=map {($_-2)*$nw} 0..$ne-1;
        my $item=[[],[],2*$nw,map {$_*$nw} 0..$tail-1];
        for my $maximal (0,1) {
            my @data=(71)x(40*$nw);
            my $expected=Math::BigInt->bzero;
            my @slot=((map {1+$_} 0..$ne-1),(map {18+$_} 0..$tail-1));
            push @slot,37 if $append;
            for my $slot (@slot) {
                my $v=Math::BigInt->bzero;
                for my $m (reverse 0..$nw-1) {
                    my $x=$maximal ? $BASE-1 : 1_000_003*($m+1)+$slot*$slot;
                    $data[$slot*$nw+$m]=$x;
                    $v->bmul($BASE)->badd($x);
                }
                $expected->badd($v);
            }
            my $input=pack('Q>*',@data); my $out=pack('Q>*',(37)x($w+2));
            my $ok=eval { $fn->(\$input,\$out,$ne,\@rel,$item,$append,3*$nw,18*$nw,35*$nw,1) };
            my $err=$@;
            if ($expected->bcmp($limit)>=0) {
                die "未正確拒絕溢位\n" if $ok || $err!~/精確計數溢位/;
                ++$overflow;
            } else {
                die "有效資料遭拒絕 $err\n" unless $ok;
                my @got=unpack('Q>*',$out);
                die "哨兵遭改寫\n" unless @got==$w+2 && shift(@got)==37 && pop(@got)==37;
                my $v=Math::BigInt->bzero;
                for my $x (reverse @got) {
                    die "未正規化\n" if $x>=$BASE;
                    $v->bmul($BASE)->badd($x);
                }
                die "展開核心結果錯誤\n" unless $expected->bcmp($v)==0;
            }
            ++$tested;
        }
    }}}
}
die "展開核心覆蓋錯誤\n" unless $loops==10 && $tested==5100 && $overflow==1004;
say "LOOPS=$loops CASES=$tested OVERFLOW=$overflow";
