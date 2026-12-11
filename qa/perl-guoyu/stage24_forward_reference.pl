use v5.40;
use utf8;
use strict;
use warnings;
use Math::BigInt;

# 獨立前向事件參照：只使用各標籤已出現次數，不使用活躍區間、層索引或 limb。
my @p=@ARGV;
die "月份數超限\n" unless @p>=1 && @p<=15;
my $n=0;
for (@p) { die "月份長度無效\n" unless /\A[1-9][0-9]?\z/; $n+=$_ }
die "日數超限\n" if $n>60;
my %cur=(join(',',(0)x@p)=>Math::BigInt->bone);
my ($states,$edges)=(1,0);
for my $t (1..$n) {
    my %next;
    while (my ($key,$ways)=each %cur) {
        my @used=split /,/,$key;
        for my $j (0..$#p) {
            next if $used[$j]==$p[$j];
            next if !$used[$j] && grep {!$used[$_]} 0..$j-1;
            next if $used[$j]+1==$p[$j] && grep {$used[$_]!=$p[$_]} 0..$j-1;
            my @new=@used; ++$new[$j]; my $k=join(',',@new);
            if (exists $next{$k}) { $next{$k}->badd($ways) }
            else { $next{$k}=$ways->copy }
            ++$edges;
        }
    }
    $states+=keys %next; %cur=%next;
}
my $k=join(',',@p);
die "終點不唯一\n" unless keys(%cur)==1 && exists $cur{$k};
say "PROFILE=@p COUNT=$cur{$k} REACHABLE_STATES=$states EDGES=$edges";
