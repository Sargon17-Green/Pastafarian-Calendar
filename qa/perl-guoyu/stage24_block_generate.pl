use v5.40;
use strict;
use warnings;
use utf8;
use Digest::SHA qw(sha256_hex);
use Encode qw(decode encode);
use Fcntl qw(O_WRONLY O_CREAT O_EXCL);

# 隔離產生器。從已鎖定的 V10 讀取共用函式與小型測試，輸出純 Perl 候選。
my %src=(
    array=>'d8b70b6e093ab7f69170f42ce157dbc7044f40faf9d3ea2c3cfbf1606cb2b114',
    packed=>'745248fe5697fde49db8145438f7ce53cbadba138af9066f04f975f30ecec9ef',
);
my %lock=(
    '13-array'=>'ad239551508aab743d51d9f6107d6fa006216608f0e7c6e17c396bdb70465dcb',
    '13-packed'=>'a6e636683298d129faf668ad564422a6b1ef0b8fe17dd02bf3c59b940cad4458',
    '14-array'=>'6863fd7dfaade106160ceea4aff973bd51247356ce9e9228c0923591e071caec',
    '14-packed'=>'ff22cb10616a9d8ced73591b3ec6e055043f1503b3d8c2b809a127cae49e4796',
);
my ($version,$mode,$input,$out)=@ARGV;
die "用法：版本 儲存方式 V10來源 新檔\n" unless @ARGV==4 && exists $lock{"$version-$mode"};
open my $fh,'<:raw',$input or die $!;
my $raw=do { local $/; <$fh> };
close $fh or die $!;
die "V10 雜湊不符\n" unless sha256_hex($raw) eq $src{$mode};
my $v10=decode('UTF-8',$raw,Encode::FB_CROAK);
my ($head)=$v10=~/\A(.*?)^sub sum_edges /ms;
my ($test)=$v10=~/(^# 獨立參照：.*)\z/ms;
die "來源結構錯誤\n" unless defined $head && defined $test;
my $audit= q{elsif ($mode eq 'audit') { my ($p,$n)=profile(@ARGV); my ($c,$s,$e)=count_layered($p,$n,1); say "PROFILE=@$p COUNT=$c STATES=$s EDGES=$e" }};
$test=~s/^else \{ die "未知模式/$audit\nelse { die "未知模式/m or die "缺少入口\n";

# 加總核心與各層實際內嵌的讀寫來自同一份樣板。
sub slot ($src,$i) {
    return $mode eq 'packed' ? 'vec($$'.$src.','.$i.',64)' : '$'.$src.'->['.$i.']';
}
sub kernel ($nw,$w,$inline) {
    my ($src,$dest,$rank)=$inline ? ('next_words','cur_words','$source_rank') : ('src','out','0');
    my @names=qw($a $b $c $d);
    my @reads;
    for my $k (0..$nw-1) {
        push @reads,'    '.$names[$k].'+='.slot($src,$k ? '$i+'.$k : '$i').';';
    }
    my @line=('my ($a,$b,$c,$d)=(0,0,0,0);','for my $e (0..$ne-1) {',
              '    my $i='.$rank.'+$rel[$e];',@reads,'}');
    if ($inline && $version==14) {
        push @line,'for my $j (3..$#$item) {','    my $i=$block_base+$item->[$j];',@reads,'}',
                   'if ($append) {','    my $i=$last_base+$item->[2];',@reads,'}';
    }
    for my $k (0..($nw<4 ? $nw-1 : 2)) {
        my ($x,$y)=@names[$k,$k+1];
        push @line,"if ($x >= \$BASE) { my \$q=$x/\$BASE; $x-=\$q*\$BASE; $y+=\$q }";
    }
    push @line,'die "精確計數溢位\n" if '.join(' || ','$d >= $BASE',@names[$w..3]).';';
    for my $k (0..$w-1) {
        push @line,slot($dest,$k ? '$dst+'.$k : '$dst').'='.$names[$k].';';
    }
    return join("\n",@line);
}
binmode DATA,':encoding(UTF-8)';
my %tpl;
my $key;
while (<DATA>) {
    if (/^@@ (\w+)$/) { $key=$1; next }
    $tpl{$key}.=$_;
}
my $terminal=$tpl{terminal};
$terminal=~s/\$cur_words->\[\$dst\]/vec(\$\$cur_words,\$dst,64)/ if $mode eq 'packed';
my $code=$head.$terminal.($version==14 ? $tpl{helpers} : '');
for my $nw (1..4) {
    for my $w ($nw..4) {
        $code.='sub kernel_'.$nw.'_'.$w.' ($src,$out,$ne,$dst,@rel) {'."\n".kernel($nw,$w,0)."\n}\n";
        my $loop=$tpl{"layer$version"};
        $loop=~s/\$cur_words->\[\$dst\]/vec(\$\$cur_words,\$dst,64)/ if $mode eq 'packed';
        $loop=~s/__NW__/$nw/g;
        $loop=~s/__W__/$w/g;
        $loop=~s/__KERNEL__/kernel($nw,$w,1)/e;
        $code.=$loop;
    }
}
my $dispatch=$tpl{$mode};
$dispatch=~s/^(    my \(\$cap,\$groups,\$by\)=layout)/    %tail_cache=();\n$1/m if $version==14;
$dispatch=~s/__SPACE__/ /g;
my $bytes=encode('UTF-8',$code.$dispatch.$test);
die "產物雜湊不符 ".sha256_hex($bytes)."\n" unless sha256_hex($bytes) eq $lock{"$version-$mode"};
sysopen(my $to,$out,O_WRONLY|O_CREAT|O_EXCL,0600) or die $!;
binmode $to,':raw';
print $to $bytes or die $!;
close $to or die $!;
say sha256_hex($bytes);
__DATA__
@@ terminal
sub layer_0_1 ($p,$n,$audit,$cap,$groups,$by,$t,$next_words,$cur_words) {
my ($states,$edges)=(0,0);
        for my $g (@{$groups->[$t]//[]}) {
            my ($c,$o,$sum,$r,$s)=@$g{qw(c o sum r s)};
            my $same=$by->{($t+1).",$c,$o"};
            my $close=$by->{($t+1).",".($c+1).",$o"};
            my $open=$o<@$p && $p->[$o]>1 ? $by->{($t+1).",$c,".($o+1)} : undef;
            my $single=$o<@$p && $p->[$o]==1 && $c==$o ? $by->{($t+1).",".($c+1).",".($o+1)} : undef;
            my @prefix=map {prefix_coeff($_,$n)} @$s;
            my @oprefix=$open ? map {prefix_coeff($_,$n)} @{$open->{s}} : ();
            my @caps=map {$_-1} @$r;
            my @suffix_after=(0)x@caps; my $suffix_cap=0;
            for (my $i=$#caps; $i>=0; --$i) { $suffix_after[$i]=$suffix_cap; $suffix_cap+=$caps[$i] }
            my @d; my $left=$sum;
            for my $i (0..$#caps) {
                my $v=$left-$suffix_after[$i]; $v=0 if $v<0;
                die "初始向量超限\n" if $v>$caps[$i];
                $d[$i]=$v; $left-=$v;
            }
            die "初始向量總和錯誤\n" if $left;
            my $pos=$g->{offset};
            # 每個前綴保留剩餘和、同區間排名差、開啟排名及合法邊數。
            # 字典序後繼只改動後綴；未變動前綴的相對子索引仍有效。
            my (@rem,@delta,@orank,@edge_count,@rel,@labels);
            ($rem[0],$delta[0],$orank[0],$edge_count[0])=($sum,0,0,0);
            my $changed=0;
            my $dst=$pos*1;
            my $source_rank=0;
            while (1) {
                die "索引非雙射\n" if $audit && index_of($g,\@d)!=$pos;
                my ($actual,$js)=$audit ? ([],[]) : (undef,undef);
                if ($t==$n) { $cur_words->[$dst]=1 }
                else {
                    my $rank=$pos-$g->{offset};
                    my ($remain,$bias,$op,$ne)=($rem[$changed],$delta[$changed],$orank[$changed],$edge_count[$changed]);
                    for (my $i=$changed; $i<@d; ++$i) {
                        my $v=$d[$i]; my $rest=$remain-$v;
                        my $coef=$s->[$i+1]; my $hi=$coef->[$remain+1]//0;
                        if ($v<$caps[$i]) {
                            $rel[$ne]=$same->{offset}+$bias+$hi;
                            $labels[$ne]=$c+$i+1 if $audit; ++$ne;
                        } elsif (!$i) {
                            my $q=$prefix[1];
                            $rel[$ne]=$close->{offset}-($q->[$remain]-$q->[$rest]);
                            $labels[$ne]=$c+1 if $audit; ++$ne;
                        }
                        $bias+=$hi-($coef->[$rest+1]//0);
                        if ($open) { my $q=$oprefix[$i+1]; $op+=$q->[$remain]-$q->[$rest] }
                        $remain=$rest;
                        ($rem[$i+1],$delta[$i+1],$orank[$i+1],$edge_count[$i+1])=($remain,$bias,$op,$ne);
                    }
                    if ($open) {
                        $rel[$ne]=$open->{offset}+$op-$rank;
                        $labels[$ne]=$o+1 if $audit; ++$ne;
                    } elsif ($single) {
                        $rel[$ne]=$single->{offset}-$rank;
                        $labels[$ne]=$o+1 if $audit; ++$ne;
                    }
                    $edges+=$ne;
                    die "合法邊數超限\n" if $ne>15;
                    if ($audit) {
                        for my $e (0..$ne-1) {
                            my $j=$rank+$rel[$e];
                            die "子索引超限\n" if $j<0 || $j>=$cap->[$t+1];
                            push @$js,$j; push @$actual,$labels[$e];
                        }
                    }
                    die "終端層不應有子狀態\n";
                    if ($audit) {
                        my @oracle;
                        children($p,$g,\@d,sub ($cc,$oo,$x,$label) {push @oracle,index_of($by->{($t+1).",$cc,$oo"},$x)});
                        die "增量子索引不一致\n" unless "@oracle" eq "@$js";
                    }
                }
                if ($audit) {
                    my @used=map {$_<$c?$p->[$_]:$_<$o?1+$d[$_-$c]:0} 0..$#$p;
                    my @expected;
                    for my $i (0..$#$p) {
                        next if $used[$i]==$p->[$i];
                        next if !$used[$i] && grep {!$used[$_]} 0..$i-1;
                        next if $used[$i]+1==$p->[$i] && grep {$used[$_]!=$p->[$_]} 0..$i-1;
                        push @expected,$i+1;
                    }
                    die "合法轉移不一致\n" unless "@$actual" eq "@expected";
                }
                ++$pos; ++$states; $dst+=1; $source_rank+=0;
                my $suffix=@d ? $d[-1] : 0;
                my $advanced=0;
                for (my $i=$#d-1; $i>=0; --$i) {
                    if ($d[$i]<$caps[$i] && $suffix>0) {
                        ++$d[$i]; my $remaining=$suffix-1;
                        for (my $k=$i+1; $k<@d; ++$k) {
                            my $v=$remaining-$suffix_after[$k]; $v=0 if $v<0;
                            die "向量後繼超限\n" if $v>$caps[$k];
                            $d[$k]=$v; $remaining-=$v;
                        }
                        die "向量後繼總和錯誤\n" if $remaining;
                        $changed=$i; $advanced=1; last;
                    }
                    $suffix+=$d[$i];
                }
                last unless $advanced;
            }
            die "層容量不一致\n" unless $pos==$g->{offset}+$g->{size};
        }
return ($states,$edges,$cur_words);
}
@@ helpers
# 後綴固定和向量依字典序分桶，每塊至多 256 個向量，保留首位給關閉邊。
my %tail_cache;
sub tails ($r,$cut,$extra,$nw) {
    my @rad=@$r[$cut..$#$r];
    my $key=join(',', $nw,$extra,@rad);
    return $tail_cache{$key} if exists $tail_cache{$key};
    %tail_cache=() if keys(%tail_cache)>=16;
    my (@step,@rank,@seen,@bucket,@flat);
    my $size=1;
    for (my $i=$#rad; $i>=0; --$i) {
        $step[$i]=$size;
        $size*=$rad[$i];
    }
    die "後綴快取超限\n" if $size>256;
    for my $id (0..$size-1) {
        my (@v,$z); $z=0;
        for my $j (0..$#rad) {
            $v[$j]=($id/$step[$j])%$rad[$j];
            $z+=$v[$j];
        }
        # 已列舉的向量中，能以附加一位湊成 z 的向量數。
        my $open=0;
        $open+=$seen[$_]//0 for ($z>$extra ? $z-$extra : 0)..$z;
        $rank[$id]=($seen[$z]//0)*$nw;
        ++$seen[$z];
        my $item=[\@v,[], $open*$nw];
        push @{$bucket[$z]},$item;
        push @flat,$item;
    }
    for my $id (0..$size-1) {
        my $item=$flat[$id];
        for my $j (0..$#rad) {
            next if $item->[0][$j]+1==$rad[$j];
            push @{$item->[1]},$j;
            push @$item,$rank[$id+$step[$j]];
        }
    }
    return $tail_cache{$key}=\@bucket;
}

# 稽核實際兩段迴圈及開啟邊的順序、字組位置和完整重數規則。
sub audit_block ($p,$g,$by,$cap,$t,$nw,$pos,$d,$labels,$addr) {
    die "索引非雙射\n" if index_of($g,$d)!=$pos;
    my ($c,$o)=@$g{qw(c o)};
    my @oracle;
    children($p,$g,$d,sub ($cc,$oo,$x,$label) {
        push @oracle,$nw*index_of($by->{($t+1).",$cc,$oo"},$x);
    });
    die "子索引超限\n" if grep {$_<0 || $_>=$cap->[$t+1]*$nw || $_%$nw} @$addr;
    die "分塊索引不一致\n" unless "@oracle" eq "@$addr";
    my @used=map {$_<$c?$p->[$_]:$_<$o?1+$d->[$_-$c]:0} 0..$#$p;
    my @expected;
    for my $i (0..$#$p) {
        next if $used[$i]==$p->[$i];
        next if !$used[$i] && grep {!$used[$_]} 0..$i-1;
        next if $used[$i]+1==$p->[$i] && grep {$used[$_]!=$p->[$_]} 0..$i-1;
        push @expected,$i+1;
    }
    die "合法轉移不一致\n" unless "@$labels" eq "@expected";
}

@@ layer13
sub layer___NW_____W__ ($p,$n,$audit,$cap,$groups,$by,$t,$next_words,$cur_words) {
my ($states,$edges)=(0,0);
        for my $g (@{$groups->[$t]//[]}) {
            my ($c,$o,$sum,$r,$s)=@$g{qw(c o sum r s)};
            my $same=$by->{($t+1).",$c,$o"};
            my $close=$by->{($t+1).",".($c+1).",$o"};
            my $open=$o<@$p && $p->[$o]>1 ? $by->{($t+1).",$c,".($o+1)} : undef;
            my $single=$o<@$p && $p->[$o]==1 && $c==$o ? $by->{($t+1).",".($c+1).",".($o+1)} : undef;
            my $same_off=$same ? $same->{offset}*__NW__ : undef;
            my $close_off=$close ? $close->{offset}*__NW__ : undef;
            my $open_off=$open ? $open->{offset}*__NW__ : undef;
            my $single_off=$single ? $single->{offset}*__NW__ : undef;
            my $has_open=defined $open_off;
            my $has_single=defined $single_off;
            my @caps=map {$_-1} @$r;
            my (@base,@radix,@high,@diff,@opening);
            my $slots=0;
            for my $i (0..$#caps) {
                my $rad=$radix[$i]=$r->[$i];
                $base[$i]=$slots;
                $slots+=($sum+1)*$rad;
                my $coef=$s->[$i+1];
                my $q=$has_open ? prefix_coeff($open->{s}[$i+1],$sum) : undef;
                for my $x (0..$sum) {
                    my $h=($coef->[$x+1]//0)*__NW__;
                    my $j=$base[$i]+$x*$rad;
                    for my $v (0..($x<$rad ? $x : $rad-1)) {
                        my $k=$j+$v;
                        $high[$k]=$h;
                        $diff[$k]=$h-($coef->[$x-$v+1]//0)*__NW__;
                        $opening[$k]=($q->[$x]-$q->[$x-$v])*__NW__ if $has_open;
                    }
                }
            }
            if ($close) {
                my $q=prefix_coeff($s->[1],$sum);
                $close_off-=($q->[$sum]-$q->[$sum-$caps[0]])*__NW__;
            }
            my @suffix_after=(0)x@caps; my $suffix_cap=0;
            for (my $i=$#caps; $i>=0; --$i) { $suffix_after[$i]=$suffix_cap; $suffix_cap+=$caps[$i] }
            my @d; my $left=$sum;
            for my $i (0..$#caps) {
                my $v=$left-$suffix_after[$i]; $v=0 if $v<0;
                die "初始向量超限\n" if $v>$caps[$i];
                $d[$i]=$v; $left-=$v;
            }
            die "初始向量總和錯誤\n" if $left;
            my $origin=$g->{offset}; my $pos=$origin;
            # 每個前綴保留剩餘和、同區間排名差、開啟排名及合法邊數。
            # 字典序後繼只改動後綴；未變動前綴的相對子索引仍有效。
            my (@rem,@delta,@orank,@edge_count,@rel,@labels);
            ($rem[0],$delta[0],$orank[0],$edge_count[0])=($sum,0,0,0);
            my $changed=0;
            my $dst=$pos*__W__;
            my $source_rank=0;
            while (1) {
                die "索引非雙射\n" if $audit && index_of($g,\@d)!=$pos;
                my ($actual,$js)=$audit ? ([],[]) : (undef,undef);
                if ($t==$n) { $cur_words->[$dst]=1 }
                else {
                    my ($remain,$bias,$op,$ne)=($rem[$changed],$delta[$changed],$orank[$changed],$edge_count[$changed]);
                    for (my $i=$changed; $i<@d; ++$i) {
                        my $v=$d[$i]; my $rest=$remain-$v;
                        my $key=$base[$i]+$remain*$radix[$i]+$v;
                        if ($v<$caps[$i]) {
                            $rel[$ne]=$same_off+$bias+$high[$key];
                            $labels[$ne]=$c+$i+1 if $audit; ++$ne;
                        } elsif (!$i) {
                            $rel[$ne]=$close_off;
                            $labels[$ne]=$c+1 if $audit; ++$ne;
                        }
                        $bias+=$diff[$key];
                        if ($has_open) { $op+=$opening[$key] }
                        $remain=$rest;
                        ($rem[$i+1],$delta[$i+1],$orank[$i+1],$edge_count[$i+1])=($remain,$bias,$op,$ne);
                    }
                    if ($has_open) {
                        $rel[$ne]=$open_off+$op-$source_rank;
                        $labels[$ne]=$o+1 if $audit; ++$ne;
                    } elsif ($has_single) {
                        $rel[$ne]=$single_off-$source_rank;
                        $labels[$ne]=$o+1 if $audit; ++$ne;
                    }
                    $edges+=$ne;
                    die "合法邊數超限\n" if $ne>15;
                    if ($audit) {
                        for my $e (0..$ne-1) {
                            my $j=$pos-$origin+$rel[$e]/__NW__;
                            die "子索引超限\n" if $j<0 || $j>=$cap->[$t+1];
                            push @$js,$j; push @$actual,$labels[$e];
                        }
                    }
                    __KERNEL__
                    if ($audit) {
                        my @oracle;
                        children($p,$g,\@d,sub ($cc,$oo,$x,$label) {push @oracle,index_of($by->{($t+1).",$cc,$oo"},$x)});
                        die "增量子索引不一致\n" unless "@oracle" eq "@$js";
                    }
                }
                if ($audit) {
                    my @used=map {$_<$c?$p->[$_]:$_<$o?1+$d[$_-$c]:0} 0..$#$p;
                    my @expected;
                    for my $i (0..$#$p) {
                        next if $used[$i]==$p->[$i];
                        next if !$used[$i] && grep {!$used[$_]} 0..$i-1;
                        next if $used[$i]+1==$p->[$i] && grep {$used[$_]!=$p->[$_]} 0..$i-1;
                        push @expected,$i+1;
                    }
                    die "合法轉移不一致\n" unless "@$actual" eq "@expected";
                }
                ++$pos; ++$states; $dst+=__W__; $source_rank+=__NW__;
                my $suffix=@d ? $d[-1] : 0;
                my $advanced=0;
                for (my $i=$#d-1; $i>=0; --$i) {
                    if ($d[$i]<$caps[$i] && $suffix>0) {
                        ++$d[$i]; my $remaining=$suffix-1;
                        for (my $k=$i+1; $k<@d; ++$k) {
                            my $v=$remaining-$suffix_after[$k]; $v=0 if $v<0;
                            die "向量後繼超限\n" if $v>$caps[$k];
                            $d[$k]=$v; $remaining-=$v;
                        }
                        die "向量後繼總和錯誤\n" if $remaining;
                        $changed=$i; $advanced=1; last;
                    }
                    $suffix+=$d[$i];
                }
                last unless $advanced;
            }
            die "層容量不一致\n" unless $pos==$g->{offset}+$g->{size};
        }
return ($states,$edges,$cur_words);
}
@@ layer14
sub layer___NW_____W__ ($p,$n,$audit,$cap,$groups,$by,$t,$next_words,$cur_words) {
my ($states,$edges)=(0,0);
        for my $g (@{$groups->[$t]//[]}) {
            my ($c,$o,$sum,$r,$s)=@$g{qw(c o sum r s)};
            my $same=$by->{($t+1).",$c,$o"};
            my $close=$by->{($t+1).",".($c+1).",$o"};
            my $open=$o<@$p && $p->[$o]>1 ? $by->{($t+1).",$c,".($o+1)} : undef;
            my $single=$o<@$p && $p->[$o]==1 && $c==$o ? $by->{($t+1).",".($c+1).",".($o+1)} : undef;
            my $same_off=$same ? $same->{offset}*__NW__ : undef;
            my $close_off=$close ? $close->{offset}*__NW__ : undef;
            my $open_off=$open ? $open->{offset}*__NW__ : undef;
            my $single_off=$single ? $single->{offset}*__NW__ : undef;
            my $has_open=defined $open_off;
            my $has_single=defined $single_off;
            my @caps=map {$_-1} @$r;
            my $cut=@caps; my $span=1;
            while ($cut>1 && $span*$r->[$cut-1]<=256) {
                $span*=$r->[--$cut];
            }
            my $table=tails($r,$cut,$has_open?$p->[$o]-2:0,__NW__);
            my (@base,@radix,@high,@diff,@opening);
            my $slots=0;
            for my $i (0..$cut-1) {
                my $rad=$radix[$i]=$r->[$i];
                $base[$i]=$slots;
                $slots+=($sum+1)*$rad;
                my $coef=$s->[$i+1];
                my $q=$has_open ? prefix_coeff($open->{s}[$i+1],$sum) : undef;
                for my $x (0..$sum) {
                    my $h=($coef->[$x+1]//0)*__NW__;
                    my $j=$base[$i]+$x*$rad;
                    for my $v (0..($x<$rad ? $x : $rad-1)) {
                        my $k=$j+$v;
                        $high[$k]=$h;
                        $diff[$k]=$h-($coef->[$x-$v+1]//0)*__NW__;
                        $opening[$k]=($q->[$x]-$q->[$x-$v])*__NW__ if $has_open;
                    }
                }
            }
            if ($close) {
                my $q=prefix_coeff($s->[1],$sum);
                $close_off-=($q->[$sum]-$q->[$sum-$caps[0]])*__NW__;
            }
            my @suffix_after=(0)x@caps; my $suffix_cap=0;
            for (my $i=$#caps; $i>=0; --$i) { $suffix_after[$i]=$suffix_cap; $suffix_cap+=$caps[$i] }
            my @d; my $left=$sum;
            for my $i (0..$cut-1) {
                my $v=$left-$suffix_after[$i]; $v=0 if $v<0;
                die "初始向量超限\n" if $v>$caps[$i];
                $d[$i]=$v; $left-=$v;
            }
            die "初始後綴不存在\n" unless $table->[$left];
            my $origin=$g->{offset}; my $pos=$origin;
            # 每個前綴保留剩餘和、同區間排名差、開啟排名及合法邊數。
            # 字典序後繼只改動後綴；未變動前綴的相對子索引仍有效。
            my (@rem,@delta,@orank,@edge_count,@rel,@labels);
            ($rem[0],$delta[0],$orank[0],$edge_count[0])=($sum,0,0,0);
            my $changed=0;
            my $dst=$pos*__W__;
            my $source_rank=0;
            while (1) {
                    my ($remain,$bias,$op,$ne)=($rem[$changed],$delta[$changed],$orank[$changed],$edge_count[$changed]);
                    for (my $i=$changed; $i<@d; ++$i) {
                        my $v=$d[$i]; my $rest=$remain-$v;
                        my $key=$base[$i]+$remain*$radix[$i]+$v;
                        if ($v<$caps[$i]) {
                            $rel[$ne]=$same_off+$bias+$high[$key];
                            $labels[$ne]=$c+$i+1 if $audit; ++$ne;
                        } elsif (!$i) {
                            $rel[$ne]=$close_off;
                            $labels[$ne]=$c+1 if $audit; ++$ne;
                        }
                        $bias+=$diff[$key];
                        if ($has_open) { $op+=$opening[$key] }
                        $remain=$rest;
                        ($rem[$i+1],$delta[$i+1],$orank[$i+1],$edge_count[$i+1])=($remain,$bias,$op,$ne);
                    }
                    my $block_base=($same_off//0)+$source_rank+$bias;
                    my $last_base=$has_open ? $open_off+$op : $single_off;
                    my $append=$has_open || $has_single;
                    my $prefix_edges=$ne+$append;
                    my $bucket=$table->[$remain] // die "無效後綴和\n";
                    die "後綴容量不一致\n" unless @$bucket==$s->[$cut][$remain];
                    for my $item (@$bucket) {
                        my $degree=$prefix_edges+$#$item-2;
                        die "合法邊數超限\n" if $degree>15;
                        $edges+=$degree;
                        if ($audit) {
                            my @digits=(@d,@{$item->[0]});
                            my @lab=(@labels[0..$ne-1],map {$c+$cut+$_+1} @{$item->[1]});
                            my @addr=((map {$source_rank+$_} @rel[0..$ne-1]),
                                      (map {$block_base+$_} @$item[3..$#$item]));
                            if ($append) { push @lab,$o+1; push @addr,$last_base+$item->[2] }
                            die "邊數不一致\n" unless @addr==$degree;
                            audit_block($p,$g,$by,$cap,$t,__NW__,$pos,\@digits,\@lab,\@addr);
                        }
                        __KERNEL__
                        ++$pos; ++$states; $dst+=__W__; $source_rank+=__NW__;
                    }
                my $suffix=$remain;
                my $advanced=0;
                for (my $i=$#d; $i>=0; --$i) {
                    if ($d[$i]<$caps[$i] && $suffix>0) {
                        ++$d[$i]; my $remaining=$suffix-1;
                        for (my $k=$i+1; $k<@d; ++$k) {
                            my $v=$remaining-$suffix_after[$k]; $v=0 if $v<0;
                            die "向量後繼超限\n" if $v>$caps[$k];
                            $d[$k]=$v; $remaining-=$v;
                        }
                        die "後繼後綴不存在\n" unless $table->[$remaining];
                        $changed=$i; $advanced=1; last;
                    }
                    $suffix+=$d[$i];
                }
                last unless $advanced;
            }
            die "層容量不一致\n" unless $pos==$g->{offset}+$g->{size};
        }
return ($states,$edges,$cur_words);
}
@@ array
my %layers=("0,1"=>\&layer_0_1,"1,1"=>\&layer_1_1,"1,2"=>\&layer_1_2,"1,3"=>\&layer_1_3,"1,4"=>\&layer_1_4,"2,2"=>\&layer_2_2,"2,3"=>\&layer_2_3,"2,4"=>\&layer_2_4,"3,3"=>\&layer_3_3,"3,4"=>\&layer_3_4,"4,4"=>\&layer_4_4);
sub count_layered ($p,$n,$audit=0) {
    my ($cap,$groups,$by)=layout($p,$n); my $w=widths($n); my $next_words=[];
    my ($states,$edges)=(0,0);
    for my $t (reverse 0..$n) {
        die "計數寬度不單調\n" if $t<$n && $w->[$t]<$w->[$t+1];
        my $next_width=$t==$n ? 0 : $w->[$t+1];
        die "下一層計數資料長度錯誤\n" if $t<$n && @$next_words!=$cap->[$t+1]*$next_width;
        my $cur_words=[(0)x($cap->[$t]*$w->[$t])];
        my $layer=$layers{"$next_width,$w->[$t]"} // die "計數寬度錯誤\n";
        my ($ls,$le,$result)=$layer->($p,$n,$audit,$cap,$groups,$by,$t,$next_words,$cur_words);
        $states+=$ls; $edges+=$le; $cur_words=$result;
        $next_words=$cur_words;
    }
    return (decimal($next_words),$states,$edges);
}
my %kernels=("1,1"=>\&kernel_1_1,"1,2"=>\&kernel_1_2,"1,3"=>\&kernel_1_3,"1,4"=>\&kernel_1_4,"2,2"=>\&kernel_2_2,"2,3"=>\&kernel_2_3,"2,4"=>\&kernel_2_4,"3,3"=>\&kernel_3_3,"3,4"=>\&kernel_3_4,"4,4"=>\&kernel_4_4);
sub check_kernel () {
    my ($cases,$overflow)=(0,0);
    for my $nw (1..4) { for my $w ($nw..4) { for my $ne (0,1,2,15) {
        my @in=($BASE-1)x($nw*$ne); my @rel=map {$_*$nw} 0..$ne-1;
        my $want=Math::BigInt->new($BASE)->bpow($nw)->bdec->bmul($ne);
        my $limit=Math::BigInt->new($BASE)->bpow($w);
        my @out=(0)x$w;
        my $ok=eval {$kernels{"$nw,$w"}->(\@in,\@out,$ne,0,@rel);1};
        if ($want >= $limit) { die "未拒絕核心溢位\n" if $ok; ++$overflow }
        else { die "核心差分不一致\n" unless $ok && decimal(\@out) eq "$want" }
        ++$cases;
    }}}
    say "KERNEL_CASES=$cases KERNEL_OVERFLOW=$overflow";
}
@@ packed
my %layers=("0,1"=>\&layer_0_1,"1,1"=>\&layer_1_1,"1,2"=>\&layer_1_2,"1,3"=>\&layer_1_3,"1,4"=>\&layer_1_4,"2,2"=>\&layer_2_2,"2,3"=>\&layer_2_3,"2,4"=>\&layer_2_4,"3,3"=>\&layer_3_3,"3,4"=>\&layer_3_4,"4,4"=>\&layer_4_4);
sub count_layered ($p,$n,$audit=0) {
    my ($cap,$groups,$by)=layout($p,$n); my $w=widths($n); my $next_words="";
    my ($states,$edges)=(0,0);
    for my $t (reverse 0..$n) {
        die "計數寬度不單調\n" if $t<$n && $w->[$t]<$w->[$t+1];
        my $next_width=$t==$n ? 0 : $w->[$t+1];
        die "下一層計數資料長度錯誤\n" if $t<$n && length($next_words)!=8*$cap->[$t+1]*$next_width;
        my $cur_words="\0"x(8*$cap->[$t]*$w->[$t]);
        my $layer=$layers{"$next_width,$w->[$t]"} // die "計數寬度錯誤\n";
        my ($ls,$le,$result)=$layer->($p,$n,$audit,$cap,$groups,$by,$t,\$next_words,\$cur_words);
        $states+=$ls; $edges+=$le;__SPACE__
        $next_words=$cur_words;
    }
    return (decimal([unpack("Q>*",$next_words)]),$states,$edges);
}
my %kernels=("1,1"=>\&kernel_1_1,"1,2"=>\&kernel_1_2,"1,3"=>\&kernel_1_3,"1,4"=>\&kernel_1_4,"2,2"=>\&kernel_2_2,"2,3"=>\&kernel_2_3,"2,4"=>\&kernel_2_4,"3,3"=>\&kernel_3_3,"3,4"=>\&kernel_3_4,"4,4"=>\&kernel_4_4);
sub check_kernel () {
    my ($cases,$overflow)=(0,0);
    for my $nw (1..4) { for my $w ($nw..4) { for my $ne (0,1,2,15) {
        my @in=($BASE-1)x($nw*$ne); my @rel=map {$_*$nw} 0..$ne-1;
        my $want=Math::BigInt->new($BASE)->bpow($nw)->bdec->bmul($ne);
        my $limit=Math::BigInt->new($BASE)->bpow($w);
        my $src=pack("Q>*",@in); my $out="\0"x(8*$w);
        my $ok=eval {$kernels{"$nw,$w"}->(\$src,\$out,$ne,0,@rel);1};
        my @out=unpack("Q>*",$out);
        if ($want >= $limit) { die "未拒絕核心溢位\n" if $ok; ++$overflow }
        else { die "核心差分不一致\n" unless $ok && decimal(\@out) eq "$want" }
        ++$cases;
    }}}
    say "KERNEL_CASES=$cases KERNEL_OVERFLOW=$overflow";
}
