package Pastafari::Monster::WeavingPrimitive;
use v5.40;
use utf8;
use strict;
use warnings;
use Exporter 'import';
use Math::BigInt;
use Config;
use Scalar::Util qw(blessed);
our @EXPORT_OK = qw(count_weavings rank_weaving unrank_weaving);

# Stage23 temporary candidate: fourteen months / fifty-six days. No date semantics.
sub _counts ($profile) {
    die "月份長度須為陣列參照\n" if ref($profile) ne 'ARRAY';
    my $m = scalar @$profile;
    die "月份數超出本階段範圍\n" if $m < 1 || $m > 14;
    my (@lengths, $days);
    $days = 0;
    for my $v (@$profile) {
        die "月份長度須為正整數\n" if !defined($v) || ref($v) || "$v" !~ /\A[1-9][0-9]*\z/;
        die "總日數超出本階段範圍\n" if length("$v") > 2;
        my $length = int($v);
        $days += $length;
        die "總日數超出本階段範圍\n" if $days > 56;
        push @lengths, $length;
    }
    return (\@lengths, $days);
}

sub _choices ($remaining, $opened, $closed) {
    my $m = scalar @$remaining;
    my $upper = $opened + 1 <= $m ? $opened + 1 : $m;
    return grep { $remaining->[$_ - 1] > 0
        && ($remaining->[$_ - 1] != 1 || $_ == $closed + 1) } (1 .. $upper);
}

# Active labels form an interval (closed,opened]. Digit zero means the first
# occurrence has happened; digit (length-2) means only the last is left.
# Distinct mixed-radix indices are assigned to all possible active intervals.
sub _solver ($lengths) {
    my $m = scalar @$lengths;
    use integer;
    die "64-bit IV/UV required\n" if $Config{ivsize} < 8 || $Config{uvsize} < 8;
    my $base = 1_000_000_000_000_000_000;
    die "integer packing unavailable\n" unless unpack('Q<',pack('Q<',$base-1)) == $base-1;
    my (@offset, @weight, @sizes);
    my $capacity = 0;
    for my $opened (0 .. $m) {
        for my $closed (0 .. $opened) {
            $offset[$opened][$closed] = $capacity;
            my $size = 1;
            for my $j ($closed + 1 .. $opened) {
                $weight[$opened][$closed][$j] = $size;
                $size *= $lengths->[$j-1] - 1;
            }
            $sizes[$opened][$closed] = $size;
            $capacity += $size;
        }
    }
    # Reverse topological order: open+1, close+1 and greater code are already filled.
    # Lazy construction, so lexicographically first rank need not fill the arena.
    my $memo;
    my $solve = sub ($self, $opened, $closed, $code) {
        if (!defined $memo) {
            $memo = "\0" x ($capacity * 24);
            for my $o (reverse 0 .. $m) {
                for my $c (reverse 0 .. $o) {
                    my $size = $sizes[$o][$c];
                    next unless $size;
                    my $start = $offset[$o][$c] * 24;
                    if ($c == $m) {
                        substr($memo,$start,24,pack('Q<3',1,0,0));
                        next;
                    }
                    my $open_start = -1;
                    my $singleton = 0;
                    if ($o < $m) {
                        if ($lengths->[$o] > 1) { $open_start = $offset[$o+1][$c]*24; }
                        elsif ($o == $c) { $open_start = $offset[$o+1][$c+1]*24; $singleton = 1; }
                    }
                    my @w = map {$weight[$o][$c][$_]} $c+1 .. $o;
                    my @r = map {$lengths->[$_-1]-1} $c+1 .. $o;
                    my @step = map {$_*24} @w;
                    my $close_start = $c < $o ? $offset[$o][$c+1]*24 : 0;
                    for (my $k=$size-1; $k>=0; --$k) {
                        my $pos = $start + $k*24;
                        my ($a,$b,$d) = (0,0,0);
                        if ($open_start >= 0) {
                            ($a,$b,$d) = unpack('Q<3',substr($memo,$open_start+($singleton?0:$k*24),24));
                        }
                        for my $i (0 .. $#w) {
                            my $digit = ($k / $w[$i]) % $r[$i];
                            my $child;
                            if ($digit < $r[$i]-1) { $child=$pos+$step[$i]; }
                            elsif ($i==0) { $child=$close_start+($k/$r[$i])*24; }
                            else { next; }
                            my ($x,$y,$z) = unpack('Q<3',substr($memo,$child,24));
                            # BEGIN exact-add
                            $a += $x; if ($a >= $base) { $a -= $base; ++$b; }
                            $b += $y; if ($b >= $base) { $b -= $base; ++$d; }
                            $d += $z;
                            die "計數超出精確位數\n" if $d >= $base;
                            # END exact-add
                        }
                        substr($memo,$pos,24,pack('Q<3',$a,$b,$d));
                    }
                }
            }
        }
        return substr($memo,($offset[$opened][$closed]+$code)*24,24);
    };
    return ($solve, \@weight);
}

sub _as_bigint ($packed) {
    my ($a,$b,$d) = unpack('Q<3',$packed);
    my $decimal = sprintf('%d%018d%018d',$d,$b,$a);
    $decimal =~ s/\A0+(?=\d)//;
    return Math::BigInt->new($decimal);
}

sub _rank_input ($rank, $max) {
    die "排名須為正整數\n" if !defined($rank)
        || (ref($rank) && !(blessed($rank) && $rank->isa('Math::BigInt')))
        || "$rank" !~ /\A[0-9]+\z/;
    my $r = Math::BigInt->new("$rank");
    die "排名超出範圍\n" if $r < 1 || $r > $max;
    return $r;
}

sub _next_state ($lengths, $weights, $opened, $closed, $code, $j) {
    if ($j == $opened + 1) {
        return $lengths->[$j-1] == 1
            ? ($opened+1,$closed+1,0)
            : ($opened+1,$closed,$code);
    }
    my $radix = $lengths->[$j-1] - 1;
    my $weight = $weights->[$opened][$closed][$j];
    my $digit = int($code/$weight) % $radix;
    return $digit == $radix-1
        ? ($opened,$closed+1,int($code/$radix))
        : ($opened,$closed,$code+$weight);
}

sub count_weavings ($profile) {
    my ($lengths) = _counts($profile);
    my ($solve) = _solver($lengths);
    return _as_bigint($solve->($solve,0,0,0));
}

sub rank_weaving ($profile, $word) {
    my ($lengths, $days) = _counts($profile);
    die "完整月份序列須為陣列參照\n" if ref($word) ne 'ARRAY';
    die "完整月份序列長度不正確\n" if @$word != $days;
    my ($solve, $weights) = _solver($lengths);
    my @remaining = @$lengths;
    my ($opened,$closed,$code) = (0,0,0);
    my $rank = Math::BigInt->bone;
    for my $value (@$word) {
        die "月份序列標籤無效\n" if !defined($value)
            || (ref($value) && !(blessed($value) && $value->isa('Math::BigInt')))
            || "$value" !~ /\A[1-9][0-9]*\z/
            || length("$value") > 2 || $value > @$lengths;
        my $j = int("$value");
        my $valid = 0;
        for my $candidate (_choices(\@remaining,$opened,$closed)) {
            my ($no,$nc,$code2) = _next_state($lengths,$weights,$opened,$closed,$code,$candidate);
            if ($candidate == $j) {
                --$remaining[$j-1];
                ($opened,$closed,$code) = ($no,$nc,$code2);
                $valid = 1;
                last;
            }
            $rank->badd(_as_bigint($solve->($solve,$no,$nc,$code2)));
        }
        die "月份序列違反交織次序或數量\n" if !$valid;
    }
    return $rank;
}

sub unrank_weaving ($profile, $rank) {
    my ($lengths, $days) = _counts($profile);
    my ($solve, $weights) = _solver($lengths);
    my $remaining_rank = _rank_input($rank,_as_bigint($solve->($solve,0,0,0)));
    my @remaining = @$lengths;
    my ($opened,$closed,$code) = (0,0,0);
    my @word;
    for (1 .. $days) {
        my $chosen = 0;
        for my $j (_choices(\@remaining,$opened,$closed)) {
            my ($no,$nc,$code2) = _next_state($lengths,$weights,$opened,$closed,$code,$j);
            my $ways = _as_bigint($solve->($solve,$no,$nc,$code2));
            if ($remaining_rank <= $ways) {
                push @word, $j;
                --$remaining[$j-1];
                ($opened,$closed,$code) = ($no,$nc,$code2);
                $chosen = 1;
                last;
            }
            $remaining_rank->bsub($ways);
        }
        die "排名回推失敗\n" if !$chosen;
    }
    return \@word;
}
1;
