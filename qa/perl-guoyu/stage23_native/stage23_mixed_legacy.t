use v5.40; use utf8;
use strict; use warnings; use Test::More; use Math::BigInt;
use lib 'lib'; use Pastafari::Monster::WeavingPrimitive qw(count_weavings rank_weaving unrank_weaving);
for my $p ([1],[2,2],[2,2,2,2],[2,3,2],[3,1,2],[2,4,3,2]) {
    my @r=@$p; my @legal; my @w;
    my $visit; $visit=sub ($self) { if (!grep {$_} @r) {my (@f,@l); for my $i (0..$#w) {$f[$w[$i]-1] //= $i; $l[$w[$i]-1]=$i} for my $i (1..$#$p) {return if $f[$i]<=$f[$i-1] || $l[$i]<=$l[$i-1]} push @legal, [@w]; return} for my $i (0..$#r) {next unless $r[$i]; --$r[$i]; push @w,$i+1; $self->($self); pop @w; ++$r[$i]}};
    $visit->($visit); my $name=join ',',@$p; is ''.count_weavings($p),scalar(@legal),"輪廓 $name 計數"; for my $i (0..$#legal) {is ''.rank_weaving($p,$legal[$i]),$i+1,"輪廓 $name 排名 $i"; is_deeply unrank_weaving($p,$i+1),$legal[$i],"輪廓 $name 反排名 $i"}
}
is ''.count_weavings([(2)x14]),2674440,'Catalan14 計數'; is ''.rank_weaving([(2)x14],[(1..14),(1..14)]),2674440,'Catalan14 最後序數排名'; is_deeply unrank_weaving([(2)x14],2674440),[(1..14),(1..14)],'Catalan14 最後序數反排名';
for my $p ([(1)x15],[57],[0],[-1],[1.5],['01']) {ok !eval {count_weavings($p);1},'拒絕無效輪廓'}
is ''.count_weavings([56]),1,'56日邊界'; is ''.count_weavings([(1)x14]),1,'14個單例月份邊界';
for my $r (0,3) {ok !eval {unrank_weaving([2,2],$r);1},'拒絕無效序數'}
done_testing;
