use v5.40;
use strict;
use warnings;
use utf8;
use Fcntl qw(O_WRONLY O_CREAT O_EXCL);
use Digest::SHA qw(sha256_hex);
use Encode qw(encode decode);

# 一般小型狀態圖。沿用分層計數、檢查點、合法轉移及輸入拒絕。
sub read_source ($path,$expected) {
    open my $f,'<:raw',$path or die $!;
    my $raw=do {local $/; <$f>}; close $f or die $!;
    die "輸入雜湊不符\n" if sha256_hex($raw) ne $expected;
    return decode('UTF-8',$raw,Encode::FB_CROAK);
}
sub save_source ($path,$source) {
    my $raw=encode('UTF-8',$source);
    sysopen(my $h,$path,O_WRONLY|O_CREAT|O_EXCL,0600) or die $!;
    binmode $h,':raw'; print $h $raw or die $!; close $h or die $!;
    return sha256_hex($raw);
}
die "用法：檢查點程式 分片程式 新候選 新分片程式\n" unless @ARGV==4;
my $old='17ff8ac93cecb5bd8f95a0d8df80a51713f3c7d25b0f3d7ae884ffba32321992';
my $cp=read_source($ARGV[0],$old);
my $run=read_source($ARGV[1],'d7c8fc5bdcc70c1a7af053153fe756a0807e9fe58d6e99035c7fc991a135adfc');
$cp=~s/^sub make_index \(/sub layered_index (/m or die "索引入口不符\n";
$cp=~s/^sub rank_weaving .*?\z//ms or die "查詢入口不符\n";
binmode DATA,':encoding(UTF-8)';
$cp.=do {local $/; <DATA>};
my $sha=save_source($ARGV[2],$cp);
$run=~s/\Q$old\E/$sha/ or die "原始鎖不符\n";
$run=~s/^(my \$index=make_index.*\n)/$1die "未建立小型查表\\n" unless \$index->{fast};\n/m or die "分片入口不符\n";
say "CANDIDATE_SHA256=$sha";
say "SHARD_SHA256=".save_source($ARGV[3],$run);
__DATA__
# 僅以狀態數和總數分派，沒有特定輪廓或特定答案。
sub make_index ($profile) {
    my $b=layered_index($profile);
    return $b if $b->{states}>2048 || length($b->{total})>10 || $b->{total}>2_147_483_647;
    my (@queue,@table,%id,%memo);
    my $resolve=sub ($t,$c,$o,$d) {
        my $key=join(',',$t,$c,$o,@$d);
        return $id{$key} if exists $id{$key};
        push @queue,[$t,$c,$o,$d];
        return $id{$key}=$#queue;
    };
    $resolve->(0,0,0,[]);
    my $edges=0;
    for (my $i=0; $i<@queue; ++$i) {
        my ($t,$c,$o,$d)=@{$queue[$i]};
        my $g=$b->{by}{"$t,$c,$o"} // die "查表群組不存在\n";
        my ($bound,@row)=(0);
        children($b->{p},$g,$d,sub ($cc,$oo,$x,$label) {
            my $size=suffix($b,$t+1,$cc,$oo,$x,\%memo);
            die "子區間無效\n" unless $size->is_pos && $size<=$b->{total};
            $bound+=0+"$size";
            my $child=$resolve->($t+1,$cc,$oo,$x);
            push @row,[$label,$bound,$child];
            ++$edges;
        });
        if ($t==$b->{n}) { die "終點有邊\n" if @row }
        else { die "區間未覆蓋\n" unless $bound==suffix($b,$t,$c,$o,$d,\%memo) }
        push @table,\@row;
    }
    die "圖容量不符\n" unless @table==$b->{states} && $edges==$b->{edges};
    $b->{fast}=\@table;
    return $b;
}

sub rank_weaving ($b,$word) {
    die "缺少字序\n" unless defined $word;
    my $table=$b->{fast};
    return walk($b,$word,undef) unless $table;
    die "字序長度錯誤\n" unless ref($word) eq 'ARRAY' && @$word==$b->{n};
    my ($state,$k)=(0,1);
    TOKEN: for my $v (@$word) {
        die "標籤錯誤\n" unless defined $v && !ref($v) && $v=~/\A[1-9][0-9]?\z/;
        my $below=0;
        for my $edge (@{$table->[$state]}) {
            if ($edge->[0]==$v) { $k+=$below; $state=$edge->[2]; next TOKEN }
            $below=$edge->[1];
        }
        die "非法字序\n";
    }
    return Math::BigInt->new($k);
}
sub unrank_weaving ($b,$rank) {
    my $table=$b->{fast};
    return walk($b,undef,$rank) unless $table;
    die "排名錯誤\n" unless defined $rank && (!ref($rank) || ref($rank) eq 'Math::BigInt')
        && "$rank"=~/\A[1-9][0-9]{0,9}\z/ && $rank<=$b->{total};
    my ($state,$k,@word)=(0,0+"$rank");
    SLOT: for (1..$b->{n}) {
        my $below=0;
        for my $edge (@{$table->[$state]}) {
            if ($k<=$edge->[1]) {
                push @word,$edge->[0]; $state=$edge->[2]; $k-=$below; next SLOT;
            }
            $below=$edge->[1];
        }
        die "排名區間錯誤\n";
    }
    die "排名餘數錯誤\n" if $k!=1;
    return \@word;
}
1;
