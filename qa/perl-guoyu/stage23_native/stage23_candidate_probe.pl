use v5.40;
use strict;
use warnings;
use lib 'lib';
use Pastafari::Monster::WeavingPrimitive qw(count_weavings rank_weaving unrank_weaving);
my ($operation, $profile_csv, $argument) = @ARGV;
die "缺少操作、輪廓或參數\n" unless defined $operation && defined $profile_csv;
my @profile = split /,/, $profile_csv;
if ($operation eq 'count') {
    die "count 不接受額外參數\n" if defined $argument;
    say count_weavings(\@profile);
} elsif ($operation eq 'unrank') {
    die "unrank 需要序數\n" unless defined $argument;
    my $word = unrank_weaving(\@profile, $argument);
    say join ',', @$word;
} elsif ($operation eq 'rank') {
    die "rank 需要字序檔\n" unless defined $argument;
    open my $fh, '<', $argument or die "無法讀取字序檔：$!\n";
    my $line = <$fh>;
    close $fh;
    die "字序檔為空\n" unless defined $line;
    chomp $line;
    my @word = split /,/, $line;
    say rank_weaving(\@profile, \@word);
} else {
    die "未知操作\n";
}
