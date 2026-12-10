use v5.40;
use utf8;
use open qw(:std :encoding(UTF-8));
use strict;
use warnings;
use Test::More;
use Math::BigInt;
use lib 'lib';
use Pastafari::Monster::WeavingPrimitive qw(
    count_weavings rank_weaving unrank_weaving
);
use Pastafari::Monster::MonthOccurrence qw(month_occurrence);

# 獨立 oracle：先列舉完整多重集合排列，再檢查各標籤首次及末次出現順序。
# 不使用正式模組的狀態編碼、DP、剪枝或反排名來產生期待值。
sub exhaustive_words ($profile) {
    my @remaining = @$profile;
    my @prefix;
    my @accepted;
    my $months = scalar @$profile;

    my $visit;
    $visit = sub {
        if (!grep { $_ } @remaining) {
            my (@first, @last);
            for my $i (0 .. $#prefix) {
                my $label = $prefix[$i] - 1;
                $first[$label] = $i if !defined $first[$label];
                $last[$label] = $i;
            }
            for my $j (1 .. $months - 1) {
                return if $first[$j - 1] >= $first[$j];
                return if $last[$j - 1] >= $last[$j];
            }
            push @accepted, [@prefix];
            return;
        }

        for my $label (1 .. $months) {
            next unless $remaining[$label - 1] > 0;
            --$remaining[$label - 1];
            push @prefix, $label;
            $visit->();
            pop @prefix;
            ++$remaining[$label - 1];
        }
    };

    $visit->();
    return \@accepted;
}

sub assert_throws ($code, $expected, $name) {
    my $ok = eval {
        $code->();
        1;
    };
    my $error = $@;
    ok(!$ok, "$name：必須拒絕");
    is($error, $expected, "$name：錯誤文字維持");
}

my $oracle_cases = 0;
for my $profile (
    [2, 2],
    [2, 3, 2],
    [3, 1, 2],
    [(2) x 4],
    [(2) x 5],
) {
    my $oracle = exhaustive_words($profile);
    my $name = join ',', @$profile;

    is(
        ''.count_weavings($profile),
        ''.scalar(@$oracle),
        "舊域輪廓 $name：獨立計數相符"
    );

    for my $i (0 .. $#$oracle) {
        my $rank = $i + 1;
        my $word = $oracle->[$i];

        is_deeply(
            unrank_weaving($profile, $rank),
            $word,
            "舊域輪廓 $name：第 $rank 名反排名相符"
        );
        is(
            ''.rank_weaving($profile, $word),
            "$rank",
            "舊域輪廓 $name：第 $rank 名排名相符"
        );
        ++$oracle_cases;
    }
}
cmp_ok($oracle_cases, '>=', 50, '獨立 oracle 覆蓋至少五十個合法字序');

# Stage22 正式舊域上界：最多 13 個月份，總日數最多 52。
is(''.count_weavings([(1) x 13]), '1', '13 個單日月份仍合法');
is(''.count_weavings([52]), '1', '單月 52 日仍合法');
is(''.count_weavings([40, (1) x 12]), '1', '13 月異質輪廓總計 52 日仍合法');
# 第23階段擴域後，舊拒絕界限內的合法輸入必須接受。
is(''.count_weavings([(1) x 14]), '1', '14 個單日月份合法');
is(''.count_weavings([53]), '1', '單月 53 日合法');
is(''.count_weavings([41, (1) x 12]), '1', '13 月總計 53 日合法');
is(''.count_weavings([56]), '1', '單月 56 日合法');
is(''.count_weavings([43, (1) x 13]), '1', '14 月總計 56 日合法');
# 以下鎖定新拒絕界限及不變的錯誤契約。
assert_throws(
    sub { count_weavings([]) },
    "月份數超出本階段範圍\n",
    '空月份輪廓'
);
assert_throws(
    sub { count_weavings([(1) x 15]) },
    "月份數超出本階段範圍\n",
    '15 個月份'
);
assert_throws(
    sub { count_weavings([57]) },
    "總日數超出本階段範圍\n",
    '單月 57 日'
);
assert_throws(
    sub { count_weavings([44, (1) x 13]) },
    "總日數超出本階段範圍\n",
    '總日數 57 日'
);
assert_throws(
    sub { count_weavings([0]) },
    "月份長度須為正整數\n",
    '零月長'
);
assert_throws(
    sub { count_weavings(['01']) },
    "月份長度須為正整數\n",
    '帶前導零月長'
);
assert_throws(
    sub { count_weavings([1.5]) },
    "月份長度須為正整數\n",
    '非整數月長'
);

# 公開排名與反排名的輸入及錯誤契約。
assert_throws(
    sub { unrank_weaving([2, 2], 'abc') },
    "排名須為正整數\n",
    '非整數排名'
);
assert_throws(
    sub { unrank_weaving([2, 2], 0) },
    "排名超出範圍\n",
    '零排名'
);
assert_throws(
    sub { unrank_weaving([2, 2], 3) },
    "排名超出範圍\n",
    '超出總數的排名'
);
assert_throws(
    sub { rank_weaving([2, 2], undef) },
    "完整月份序列須為陣列參照\n",
    '非陣列字序'
);
assert_throws(
    sub { rank_weaving([2, 2], [1, 2, 1]) },
    "完整月份序列長度不正確\n",
    '字序長度錯誤'
);
assert_throws(
    sub { rank_weaving([2, 2], [1, 0, 2, 2]) },
    "月份序列標籤無效\n",
    '非法月份標籤'
);
assert_throws(
    sub { rank_weaving([2, 2], [2, 1, 1, 2]) },
    "月份序列違反交織次序或數量\n",
    '首次出現順序倒置'
);

# Stage04 呼叫者仍保留自己的 9 月／36 日投影界限。
my $month_edge = month_occurrence([36], 1, 36);
is($month_edge->{monthIndex}, 1, 'Stage04 36 日邊界月份索引');
is(''.$month_edge->{dayInMonth}, '36', 'Stage04 36 日邊界月內日數');
assert_throws(
    sub { month_occurrence([(1) x 10], 1, 1) },
    "月份數超出本投影範圍\n",
    'Stage04 拒絕 10 個月份'
);
assert_throws(
    sub { month_occurrence([37], 1, 1) },
    "總日數超出本投影範圍\n",
    'Stage04 拒絕 37 日'
);

# 輸入陣列及 BigInt 不可被修改；回傳字序須為獨立新陣列。
my $profile = [2, 2];
my $rank = Math::BigInt->new(2);
my $word = unrank_weaving($profile, $rank);
my @expected_word = @$word;

is(join(',', @$profile), '2,2', '反排名不修改輸入輪廓');
is("$rank", '2', '反排名不修改 BigInt 排名');
$word->[0] = 99;
is_deeply(
    unrank_weaving($profile, $rank),
    \@expected_word,
    '修改回傳字序不污染後續反排名'
);
is(join(',', @$profile), '2,2', '修改回傳字序不污染輸入輪廓');

done_testing;
