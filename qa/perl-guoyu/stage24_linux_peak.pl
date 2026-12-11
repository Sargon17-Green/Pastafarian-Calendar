use v5.40;
my $script=shift @ARGV;
my $result=do $script;
die $@ if $@; die $! unless defined $result;
open my $f,'<','/proc/self/status' or die $!;
my @lines=grep {/^Vm(?:Peak|HWM):/} <$f>;
open my $out,'>',$ENV{PEAK_FILE} or die $!;
print $out @lines;
close $out or die $!;
