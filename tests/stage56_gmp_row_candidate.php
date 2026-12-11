<?php
declare(strict_types=1);

ob_start();
require_once __DIR__ . '/stage56_weaving_frontier.php';
$frontierOutput = ob_get_clean();
$expectedFrontierOutput = "STAGE56_WEAVING_FRONTIER_B1 vectors=120 prefixes=18302 words=3940 rejected=6 status=PASS\n";
if ($frontierOutput !== $expectedFrontierOutput) {
    fwrite(STDERR, 'STAGE56_GMP_FRONTIER_OUTPUT_MISMATCH: ' . json_encode($frontierOutput, JSON_THROW_ON_ERROR) . "\n");
    exit(1);
}
require_once dirname(__DIR__) . '/src/Patches/MonthWeavingInterleaving56.php';
require_once dirname(__DIR__) . '/src/Patches/MonthWeavingAdjoint56.php';
require_once dirname(__DIR__) . '/src/Patches/MonthWeavingRanker56.php';

use Pastafari\Stage01\BigInt;
use Pastafari\Stage01\Patches\MonthWeavingInterleaving56;
use Pastafari\Stage01\Patches\MonthWeavingRanker56;

if (!extension_loaded('gmp')) {
    fwrite(STDERR, "STAGE56_GMP_ROW_NOT_RUN_GMP_EXTENSION_MISSING\n");
    exit(2);
}

function stage56GmpReject(callable $operation, string $label): void
{
    try {
        $operation();
    } catch (InvalidArgumentException) {
        return;
    }
    throw new RuntimeException('STAGE56_GMP_EXPECTED_REJECTION_' . $label);
}

/** @param list<BigInt|GMP> $row */
function stage56GmpRowRecord(int $index, int $qMax, array $row, bool $gmp): array
{
    $hash = hash_init('sha256');
    foreach ($row as $cell) {
        $decimal = $gmp ? gmp_strval($cell, 10) : $cell->toString();
        hash_update($hash, strlen($decimal) . ':' . $decimal . "\n");
    }
    return [
        'index' => $index,
        'qmax' => $qMax,
        'cells' => count($row),
        'sha256' => hash_final($hash),
    ];
}

/**
 * Force each exact full DP row to be materialized, then read its cached or
 * checkpoint representation. Reflection is confined to this QA test.
 *
 * @param list<int> $lengths
 * @return list<array{index:int,qmax:int,cells:int,sha256:string}>
 */
function stage56GmpCollectRows(MonthWeavingInterleaving56 $engine, array $lengths, bool $gmp): array
{
    $method = new ReflectionMethod(MonthWeavingInterleaving56::class, 'suffixCount');
    $method->setAccessible(true);
    $cacheName = $gmp ? 'gmpSuffixCache' : 'suffixCache';
    $checkpointName = $gmp ? 'gmpSuffixCheckpoints' : 'suffixCheckpoints';
    $cacheProperty = new ReflectionProperty(MonthWeavingInterleaving56::class, $cacheName);
    $checkpointProperty = new ReflectionProperty(MonthWeavingInterleaving56::class, $checkpointName);
    $cacheProperty->setAccessible(true);
    $checkpointProperty->setAccessible(true);

    $rows = [];
    $qMax = $lengths[0];
    $monthCount = count($lengths);
    for ($index = 0; $index < $monthCount - 1; ++$index) {
        $method->invoke($engine, $index, $qMax);
        $cache = $cacheProperty->getValue($engine);
        $checkpoints = $checkpointProperty->getValue($engine);
        $row = $cache[$index] ?? $checkpoints[$index] ?? null;
        if (!is_array($row) || count($row) !== $qMax + 1) {
            throw new RuntimeException('STAGE56_GMP_ROW_MISSING_' . $index);
        }
        $rows[] = stage56GmpRowRecord($index, $qMax, $row, $gmp);
        $qMax += $lengths[$index + 1] - 1;
    }

    $terminal = array_fill(0, $qMax + 1, $gmp ? gmp_init(1) : BigInt::one());
    $rows[] = stage56GmpRowRecord($monthCount - 1, $qMax, $terminal, $gmp);
    return $rows;
}

/** @param list<int> $lengths */
function stage56GmpEmitRowSet(string $id, array $lengths, BigInt $total, array $rows): void
{
    echo json_encode([
        'type' => 'row_set',
        'id' => $id,
        'lengths' => $lengths,
        'total' => $total->toString(),
        'rows' => $rows,
    ], JSON_THROW_ON_ERROR) . "\n";
}

/** @param list<int> $counts */
function stage56GmpCompareSmallVector(array $counts, int &$wordCount, int &$cellCount): void
{
    $oracle = enumerate56($counts);
    usort($oracle, static function (array $a, array $b): int {
        foreach ($a as $i => $value) {
            if ($value !== $b[$i]) return $value <=> $b[$i];
        }
        return 0;
    });

    $baseline = new MonthWeavingInterleaving56($counts);
    $candidate = new MonthWeavingInterleaving56($counts, false, false, true);
    $baselineTotal = $baseline->count();
    $candidateTotal = $candidate->count();
    if (!$baselineTotal->equals($candidateTotal) ||
        $candidateTotal->toString() !== (string) count($oracle)) {
        throw new RuntimeException('STAGE56_GMP_SMALL_COUNT_' . implode(',', $counts));
    }

    $smallRanker = new MonthWeavingRanker56();
    foreach ($oracle as $index => $word) {
        $expected = BigInt::fromInt($index + 1);
        if (!$smallRanker->rank($counts, $word)->equals($expected) ||
            $smallRanker->unrank($counts, $expected) !== $word) {
            throw new RuntimeException('STAGE56_GMP_SMALL_ORACLE_RANK_UNRANK_' . implode(',', $counts) . '_' . $index);
        }
        ++$wordCount;
    }

    $baselineRows = stage56GmpCollectRows($baseline, $counts, false);
    $candidateRows = stage56GmpCollectRows($candidate, $counts, true);
    if ($baselineRows !== $candidateRows) {
        throw new RuntimeException('STAGE56_GMP_SMALL_DP_CELL_MISMATCH_' . implode(',', $counts));
    }
    foreach ($candidateRows as $row) $cellCount += $row['cells'];
    stage56GmpEmitRowSet('small_' . count($counts) . '_' . implode('_', $counts), $counts, $candidateTotal, $candidateRows);
}

$smallVectors = 0;
$smallWords = 0;
$smallCells = 0;
for ($m = 1; $m <= 4; ++$m) {
    $vectors = [[]];
    for ($slot = 0; $slot < $m; ++$slot) {
        $next = [];
        foreach ($vectors as $partial) {
            foreach ([1, 2, 3] as $count) $next[] = [...$partial, $count];
        }
        $vectors = $next;
    }
    foreach ($vectors as $counts) {
        stage56GmpCompareSmallVector($counts, $smallWords, $smallCells);
        ++$smallVectors;
    }
}

$monthShapes = [
    'months34' => array_fill(0, 34, 4),
    'months45' => array_fill(0, 45, 4),
    'months46' => array_fill(0, 46, 4),
];
$shapeSamples = 0;
foreach ($monthShapes as $id => $lengths) {
    $baseline = new MonthWeavingInterleaving56($lengths);
    $candidate = new MonthWeavingInterleaving56($lengths, false, false, true);
    $baselineTotal = $baseline->count();
    $candidateTotal = $candidate->count();
    if (!$baselineTotal->equals($candidateTotal)) {
        throw new RuntimeException('STAGE56_GMP_MONTH_SHAPE_COUNT_' . $id);
    }
    $half = $candidateTotal->divMod(BigInt::fromInt(2))[0];
    $samples = [BigInt::one(), $half, $candidateTotal];
    foreach ($samples as $rank) {
        $expectedWord = $baseline->unrank($rank);
        $candidateWord = $candidate->unrank($rank);
        if ($candidateWord !== $expectedWord ||
            !$candidate->rank($candidateWord)->equals($rank) ||
            !$baseline->rank($candidateWord)->equals($rank)) {
            throw new RuntimeException('STAGE56_GMP_MONTH_SHAPE_RANK_UNRANK_' . $id);
        }
        ++$shapeSamples;
    }
    $firstWord = [];
    foreach ($lengths as $month => $length) {
        for ($i = 0; $i < $length; ++$i) $firstWord[] = $month;
    }
    if ($candidate->unrank(BigInt::one()) !== $firstWord) {
        throw new RuntimeException('STAGE56_GMP_MONTH_SHAPE_FIRST_' . $id);
    }
    $rows = stage56GmpCollectRows($candidate, $lengths, true);
    stage56GmpEmitRowSet($id, $lengths, $candidateTotal, $rows);
}

$largeDayShapes = [
    'synthetic_days4126_months34' => [...array_fill(0, 33, 123), 67],
    'synthetic_days4244_months45' => [...array_fill(0, 44, 94), 108],
    'synthetic_days5567_months46' => [...array_fill(0, 45, 121), 122],
];
foreach ($largeDayShapes as $id => $lengths) {
    $candidate = new MonthWeavingInterleaving56($lengths, false, false, true);
    $total = $candidate->count();
    $rows = stage56GmpCollectRows($candidate, $lengths, true);
    stage56GmpEmitRowSet($id, $lengths, $total, $rows);
}

$maxLengths = [...array_fill(0, 44, 123), 122, 122, 122];
if (array_sum($maxLengths) !== 5778) {
    throw new RuntimeException('STAGE56_GMP_MAX_VECTOR_CONSTRUCTION');
}
$maxCandidate = new MonthWeavingInterleaving56($maxLengths, false, false, true);
$maxTotal = $maxCandidate->count();
stage56GmpReject(
    static fn() => $maxCandidate->unrank(BigInt::zero()),
    'MAX_ZERO_RANK'
);
stage56GmpReject(
    static fn() => $maxCandidate->unrank($maxTotal->add(BigInt::one())),
    'MAX_PAST_END_RANK'
);
$tooLargeLengths = [...array_fill(0, 45, 123), 122, 122];
if (count($tooLargeLengths) !== 47 || array_sum($tooLargeLengths) !== 5779) {
    throw new RuntimeException('STAGE56_GMP_5779_VECTOR_CONSTRUCTION');
}
stage56GmpReject(
    static fn() => new MonthWeavingInterleaving56($tooLargeLengths, false, false, true),
    'MAX_PLUS_ONE_DAYS'
);
$maxRows = stage56GmpCollectRows($maxCandidate, $maxLengths, true);
stage56GmpEmitRowSet('maximum_5778_days', $maxLengths, $maxTotal, $maxRows);

$wrapperCounts = [4, 4, 4];
$wrapperOracle = enumerate56($wrapperCounts);
usort($wrapperOracle, static function (array $a, array $b): int {
    foreach ($a as $i => $value) {
        if ($value !== $b[$i]) return $value <=> $b[$i];
    }
    return 0;
});
$baselineWrapper = new MonthWeavingRanker56();
$candidateWrapper = new MonthWeavingRanker56(null, true);
foreach ($wrapperOracle as $index => $word) {
    $rank = BigInt::fromInt($index + 1);
    if (!$baselineWrapper->rank($wrapperCounts, $word)->equals($rank) ||
        !$candidateWrapper->rank($wrapperCounts, $word)->equals($rank) ||
        $baselineWrapper->unrank($wrapperCounts, $rank) !== $word ||
        $candidateWrapper->unrank($wrapperCounts, $rank) !== $word) {
        throw new RuntimeException('STAGE56_GMP_RANKER_WRAPPER');
    }
}

echo json_encode([
    'type' => 'summary',
    'small_vectors' => $smallVectors,
    'small_words' => $smallWords,
    'small_dp_cells_compared' => $smallCells,
    'month_shape_samples' => $shapeSamples,
    'max_days' => 5778,
    'ranker_wrapper_words' => count($wrapperOracle),
    'status' => 'PASS',
], JSON_THROW_ON_ERROR) . "\n";
