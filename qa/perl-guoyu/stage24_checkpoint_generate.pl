use v5.40;
use strict;
use warnings;
use utf8;
use Digest::SHA qw(sha256_hex);
use Fcntl qw(O_WRONLY O_CREAT O_EXCL);
use Encode qw(encode decode);

# 第24階段隔離原型，在鎖定的 V15 緊密版中加入分層檢查點。
die "用法：V15緊密版 新檔\n" unless @ARGV==2;
open my $f,'<:raw',$ARGV[0] or die $!;
my $raw=do { local $/; <$f> };
close $f or die $!;
die "來源雜湊不符\n" unless sha256_hex($raw) eq '562c9f6f2d7766969ea83797bf968ea8c2bc82d8efbc1f473446f79fec67834e';
my $src=decode('UTF-8',$raw,Encode::FB_CROAK);
$src=~s/^my \$mode=shift.*\z//ms or die "找不到入口\n";
$src=~s/^sub count_layered .*\{/sub count_layered (\$p,\$n,\$audit=0,\$book=undef) {/m or die "找不到計數器\n";
my $prepare=<<'PREPARE';
    if ($book) {
        @$book{qw(by w)}=($by,$w);
        my ($bytes,$peak)=storage($cap,$w,$n);
        die "檢查點資料超限\n" if $peak>325*1024*1024;
        @$book{qw(bytes peak)}=($bytes,$peak);
    }
PREPARE
$src=~s/^(    my .*?=layout\(\$p,\$n\);.*\n)/$1$prepare/m or die "找不到配置\n";
my $save=<<'SAVE';
        if ($book && ($t==$n || $t%3==0)) {
            die "檢查點長度錯誤\n" unless length($cur_words)==8*$cap->[$t]*$w->[$t];
            $book->{snap}[$t]=$cur_words;
        }
SAVE
$src=~s/^(        \$next_words=\$cur_words;)/$save$1/m or die "找不到層交替\n";
binmode DATA,':encoding(UTF-8)';
my $bytes=encode('UTF-8',$src.do { local $/; <DATA> });
sysopen(my $out,$ARGV[1],O_WRONLY|O_CREAT|O_EXCL,0600) or die $!;
binmode $out,':raw';
print $out $bytes or die $!;
close $out or die $!;
say sha256_hex($bytes);
__DATA__
# 靜態估計保留資料及兩個工作層，保存當層時另預留一份複本。
sub storage ($cap,$w,$n) {
    my ($kept,$peak,$last)=(0,0,0);
    for my $t (reverse 0..$n) {
        my $size=8*$w->[$t]*$cap->[$t];
        $kept+=$size if $t==$n || $t%3==0;
        my $total=$kept+$last+$size;
        $peak=$total if $total>$peak;
        $last=$size;
    }
    return ($kept,$peak);
}

sub make_index ($profile) {
    die "月份向量無效\n" unless ref($profile) eq 'ARRAY';
    my ($p,$n)=profile(@$profile);
    my $b={p=>$p,n=>$n,snap=>[]};
    my ($v,$s,$e)=count_layered($p,$n,0,$b);
    @$b{qw(total states edges)}=($v,$s,$e);
    return $b;
}
sub count_weavings ($index) { return Math::BigInt->new($index->{total}) }

# 每個區塊只重算前綴能到達的子圖。快取值一律唯讀。
sub suffix ($b,$t,$c,$o,$d,$memo) {
    my $key=join(',',$t,$c,$o,@$d);
    return $memo->{$key} if exists $memo->{$key};
    my $g=$b->{by}{"$t,$c,$o"} // die "缺少群組\n";
    my $v;
    if (defined $b->{snap}[$t]) {
        my $k=$b->{w}[$t];
        my $at=$k*index_of($g,$d);
        die "檢查點索引超限\n" if ($at+$k)*8>length($b->{snap}[$t]);
        my @a=unpack('Q>*',substr($b->{snap}[$t],8*$at,8*$k));
        $v=Math::BigInt->new(decimal(\@a));
    } else {
        die "檢查點遺失\n" if $t%3==0 || $t>=$b->{n};
        $v=Math::BigInt->bzero;
        children($b->{p},$g,$d,sub ($cc,$oo,$x,$label) {
            $v->badd(suffix($b,$t+1,$cc,$oo,$x,$memo));
        });
    }
    return $memo->{$key}=$v;
}

sub walk ($b,$word,$ordinal) {
    my $ranking=defined $word;
    my $rank=Math::BigInt->bone;
    if ($ranking) {
        die "字序長度錯誤\n" unless ref($word) eq 'ARRAY' && @$word==$b->{n};
    } else {
        die "排名格式錯誤\n" unless defined $ordinal && (!ref($ordinal) || ref($ordinal) eq 'Math::BigInt')
            && "$ordinal"=~/\A[1-9][0-9]*\z/ && length("$ordinal")<=length($b->{total});
        $rank=Math::BigInt->new("$ordinal");
        die "排名超限\n" if $rank->bcmp($b->{total})>0;
    }
    my ($c,$o,$d)=(0,0,[]);
    my (@answer,%memo);
    for my $t (0..$b->{n}-1) {
        %memo=() if $t%3==0;
        my $g=$b->{by}{"$t,$c,$o"} // die "缺少字序群組\n";
        my $want=$ranking ? $word->[$t] : undef;
        die "標籤錯誤\n" if $ranking && (!defined($want) || ref($want) ||
              $want!~/\A[1-9][0-9]?\z/ || $want>@{$b->{p}});
        my $found;
        children($b->{p},$g,$d,sub ($cc,$oo,$x,$label) {
            return if $found;
            if ($ranking) {
                return if $label>$want;
                if ($label<$want) { $rank->badd(suffix($b,$t+1,$cc,$oo,$x,\%memo)); return }
            } else {
                my $ways=suffix($b,$t+1,$cc,$oo,$x,\%memo);
                if ($rank->bcmp($ways)>0) { $rank->bsub($ways); return }
            }
            $found=[$cc,$oo,$x,$label];
        });
        die "字序違反重數或首末順序\n" unless $found;
        ($c,$o,$d)=@$found[0..2]; push @answer,$found->[3];
    }
    die "終點不符\n" unless $c==@{$b->{p}} && $c==$o && !@$d;
    die "排名餘數錯誤\n" if !$ranking && !$rank->is_one;
    return $ranking ? $rank : \@answer;
}
sub rank_weaving ($b,$word) { die "缺少字序\n" unless defined $word; return walk($b,$word,undef) }
sub unrank_weaving ($b,$rank) { return walk($b,undef,$rank) }
1;
