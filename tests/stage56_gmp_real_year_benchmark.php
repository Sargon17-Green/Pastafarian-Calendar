<?php
declare(strict_types=1);

use Pastafari\Stage01\BigInt;
use Pastafari\Stage01\Patches\MonthWeavingInterleaving56;
use Pastafari\Stage01\Patches\MonthWeavingRanker56;

function s56BenchFail(string $message): never
{
    throw new RuntimeException('STAGE56_REAL_YEAR_BENCHMARK_' . $message);
}

function s56BenchRequire(bool $condition, string $message): void
{
    if (!$condition) s56BenchFail($message);
}

function s56BenchCanonicalize(mixed $value): mixed
{
    if (!is_array($value)) return $value;
    if (array_is_list($value)) {
        return array_map('s56BenchCanonicalize', $value);
    }
    ksort($value, SORT_STRING);
    foreach ($value as $key => $item) {
        $value[$key] = s56BenchCanonicalize($item);
    }
    return $value;
}

function s56BenchCanonicalSha(mixed $value): string
{
    $encoded = json_encode(
        s56BenchCanonicalize($value),
        JSON_THROW_ON_ERROR | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE
    );
    return hash('sha256', $encoded . "\n");
}

/** @return array<string,mixed> */
function s56BenchLoadInput(string $path, string $expectedSha, int $requestedYear): array
{
    $bytes = @file_get_contents($path);
    s56BenchRequire(is_string($bytes), 'INPUT_READ');
    s56BenchRequire(hash_equals($expectedSha, hash('sha256', $bytes)), 'INPUT_SHA');

    $input = json_decode($bytes, true, 512, JSON_THROW_ON_ERROR);
    s56BenchRequire(is_array($input), 'INPUT_OBJECT');
    s56BenchRequire(($input['project_id'] ?? null) === 'PC-BRANCH-PHP-MALAY', 'PROJECT_ID');
    s56BenchRequire(($input['status'] ?? null) === 'EXTERNAL_REFERENCE_NOT_PHP_PROVIDER', 'SOURCE_STATUS');
    s56BenchRequire(($input['calculation_jdn'] ?? null) === -13334246, 'CALCULATION_JDN');

    $source = $input['source'] ?? null;
    s56BenchRequire(is_array($source), 'SOURCE_OBJECT');
    s56BenchRequire(($source['kind'] ?? null) === 'external_canonical_reference', 'SOURCE_KIND');
    s56BenchRequire(($source['repository'] ?? null) === 'Sargon17-Green/pastafari-calendar', 'SOURCE_REPOSITORY');
    s56BenchRequire(($source['source_commit'] ?? null) === 'cc2cf0b422757a5e7c33218ce30cffa8f99c6786', 'SOURCE_COMMIT');

    $provider = $source['provider'] ?? null;
    s56BenchRequire(is_array($provider), 'PROVIDER_BINDING');
    s56BenchRequire(($provider['path'] ?? null) === 'implementations/python/pastafari_calendar/core.py', 'PROVIDER_PATH');
    s56BenchRequire(($provider['git_blob_sha1'] ?? null) === 'e99f6a6b2413bed2f972ef24360a466df59e34cd', 'PROVIDER_BLOB');
    s56BenchRequire(is_string($provider['sha256'] ?? null) &&
        preg_match('/\A[a-f0-9]{64}\z/D', $provider['sha256']) === 1, 'PROVIDER_SHA');

    $js = $source['independent_js_reference'] ?? null;
    s56BenchRequire(is_array($js), 'JS_BINDING');
    s56BenchRequire(($js['path'] ?? null) === 'browser/pastafari-calendar-fast.js', 'JS_PATH');
    s56BenchRequire(($js['git_blob_sha1'] ?? null) === '014eca6908ed726c6c760204580bf18119015bbc', 'JS_BLOB');
    s56BenchRequire(($js['sha256'] ?? null) === '9855be62ebe9e9e24d301f849dc010e8195fa8cf7857b45c492b60a2bb0c60ef', 'JS_SHA');

    $anchor = $input['year5000_anchor'] ?? null;
    s56BenchRequire(is_array($anchor), 'ANCHOR_OBJECT');
    s56BenchRequire(($anchor['number'] ?? null) === 5000, 'ANCHOR_YEAR');
    s56BenchRequire(($anchor['calculation_jdn'] ?? null) === -13334246, 'ANCHOR_CONTEXT');
    s56BenchRequire(is_int($anchor['open_gate_index'] ?? null) &&
        is_int($anchor['close_gate_index'] ?? null) &&
        is_int($anchor['open_gate_day'] ?? null), 'ANCHOR_FIELDS');
    s56BenchRequire(($source['anchor_sha256'] ?? null) === s56BenchCanonicalSha($anchor), 'ANCHOR_SHA');

    $years = $input['years'] ?? null;
    s56BenchRequire(is_array($years) && array_is_list($years) && count($years) === 3, 'YEARS_SHAPE');
    $expectedYears = [4999, 5000, 5001];
    $lastClose = null;
    $selected = null;

    foreach ($expectedYears as $index => $yearNumber) {
        $record = $years[$index];
        s56BenchRequire(is_array($record), 'YEAR_RECORD_' . $yearNumber);
        s56BenchRequire(($record['number'] ?? null) === $yearNumber, 'YEAR_NUMBER_' . $yearNumber);
        $open = $record['open_gate_day'] ?? null;
        $close = $record['close_gate_day'] ?? null;
        s56BenchRequire(is_int($open) && is_int($close) && $close > $open, 'YEAR_BOUNDS_' . $yearNumber);
        s56BenchRequire($close - $open >= 252 && $close - $open <= 5778, 'YEAR_DAYS_' . $yearNumber);
        if ($lastClose !== null) {
            s56BenchRequire($open === $lastClose, 'YEAR_ADJACENCY_' . $yearNumber);
        }
        $lastClose = $close;

        $lengths = $record['month_lengths'] ?? null;
        $word = $record['month_weaving'] ?? null;
        s56BenchRequire(is_array($lengths) && array_is_list($lengths), 'MONTH_LENGTHS_' . $yearNumber);
        s56BenchRequire(is_array($word) && array_is_list($word), 'MONTH_WEAVING_' . $yearNumber);
        $monthCount = count($lengths);
        $dayCount = $close - $open;
        s56BenchRequire($monthCount >= 3 && $monthCount <= 47, 'MONTH_COUNT_' . $yearNumber);
        s56BenchRequire(count($word) === $dayCount, 'WORD_LENGTH_' . $yearNumber);

        $total = 0;
        foreach ($lengths as $length) {
            s56BenchRequire(is_int($length) && $length >= 4 && $length <= 123, 'MONTH_LENGTH_RANGE_' . $yearNumber);
            $total += $length;
        }
        s56BenchRequire($total === $dayCount, 'MONTH_LENGTH_SUM_' . $yearNumber);

        $counts = array_fill(1, $monthCount, 0);
        $first = [];
        $last = [];
        foreach ($word as $position => $monthId) {
            s56BenchRequire(is_int($monthId) && $monthId >= 1 && $monthId <= $monthCount, 'MONTH_ID_' . $yearNumber);
            if (!array_key_exists($monthId, $first)) $first[$monthId] = $position;
            $last[$monthId] = $position;
            ++$counts[$monthId];
        }
        for ($monthId = 1; $monthId <= $monthCount; ++$monthId) {
            s56BenchRequire($counts[$monthId] === $lengths[$monthId - 1], 'MONTH_FREQUENCY_' . $yearNumber);
            if ($monthId > 1) {
                s56BenchRequire($first[$monthId] > $first[$monthId - 1] &&
                    $last[$monthId] > $last[$monthId - 1], 'MONTH_ORDER_' . $yearNumber);
            }
        }

        if ($yearNumber === 5000) {
            s56BenchRequire($anchor['open_gate_day'] === $open, 'ANCHOR_OPEN_DAY');
            $selected = $record;
        }
    }

    s56BenchRequire(is_array($selected), 'SELECTED_YEAR');
    return ['input' => $input, 'year' => $selected];
}

function s56BenchMain(array $argv): int
{
    s56BenchRequire(count($argv) === 8, 'USAGE');
    $inputPath = $argv[1];
    $inputSha = strtolower($argv[2]);
    $year = filter_var($argv[3], FILTER_VALIDATE_INT);
    $mode = $argv[4];
    $repetition = filter_var($argv[5], FILTER_VALIDATE_INT);
    $pairOrder = filter_var($argv[6], FILTER_VALIDATE_INT);
    $benchmarkSourceSha = strtolower($argv[7]);

    s56BenchRequire(preg_match('/\A[a-f0-9]{64}\z/D', $inputSha) === 1, 'INPUT_SHA_FORMAT');
    s56BenchRequire(in_array($year, [4999, 5000, 5001], true), 'YEAR_ARGUMENT');
    s56BenchRequire(in_array($mode, ['bigint', 'gmp'], true), 'MODE_ARGUMENT');
    s56BenchRequire(in_array($repetition, [1, 2, 3], true), 'REPETITION_ARGUMENT');
    s56BenchRequire(in_array($pairOrder, [1, 2], true), 'PAIR_ORDER_ARGUMENT');
    s56BenchRequire(preg_match('/\A[a-f0-9]{40}\z/D', $benchmarkSourceSha) === 1, 'BENCHMARK_SOURCE_SHA');

    s56BenchRequire(PHP_VERSION === '8.3.37', 'PHP_VERSION');
    s56BenchRequire(PHP_INT_SIZE === 8, 'PHP_INT_SIZE');
    s56BenchRequire(extension_loaded('gmp'), 'GMP_EXTENSION');
    $gmpVersion = phpversion('gmp');
    s56BenchRequire(is_string($gmpVersion) && $gmpVersion !== '', 'GMP_VERSION');
    s56BenchRequire(ini_get('memory_limit') === '512M', 'MEMORY_LIMIT');
    s56BenchRequire(ini_get('opcache.enable_cli') === '0', 'OPCACHE_CLI');

    $loaded = s56BenchLoadInput($inputPath, $inputSha, $year);
    $record = $loaded['year'];
    $lengths = $record['month_lengths'];
    $word = $record['month_weaving'];
    $useGmp = $mode === 'gmp';

    require_once dirname(__DIR__) . '/src/BigInt.php';
    require_once dirname(__DIR__) . '/src/Patches/MonthWeavingFrontier56.php';
    require_once dirname(__DIR__) . '/src/Patches/MonthWeavingAdjoint56.php';
    require_once dirname(__DIR__) . '/src/Patches/MonthWeavingRanker56.php';

    $ranker = new MonthWeavingRanker56(null, $useGmp);
    $start = hrtime(true);
    $count = $ranker->count($lengths);
    $afterCount = hrtime(true);
    $rank = $ranker->rank($lengths, $word);
    $afterRank = hrtime(true);
    $unranked = $ranker->unrank($lengths, $rank);
    $afterUnrank = hrtime(true);

    s56BenchRequire($count->compare(BigInt::zero()) > 0, 'COUNT_NONPOSITIVE');
    s56BenchRequire($rank->compare(BigInt::one()) >= 0 && $rank->compare($count) <= 0, 'RANK_RANGE');
    s56BenchRequire($unranked === $word, 'ROUNDTRIP_MISMATCH');

    $rankerEngine = new ReflectionProperty(MonthWeavingRanker56::class, 'fastEngine');
    $engine = $rankerEngine->getValue($ranker);
    s56BenchRequire($engine instanceof MonthWeavingInterleaving56, 'FAST_ENGINE_NOT_USED');
    $engineFlag = new ReflectionProperty(MonthWeavingInterleaving56::class, 'gmpRowExperiment');
    $actualGmpFlag = $engineFlag->getValue($engine);
    s56BenchRequire($actualGmpFlag === $useGmp, 'GMP_MODE_FALLBACK');

    $countDecimal = $count->toString();
    $rankDecimal = $rank->toString();
    $unrankJson = json_encode($unranked, JSON_THROW_ON_ERROR);
    $phpPeakBytes = memory_get_peak_usage(true);
    s56BenchRequire($phpPeakBytes <= 536870912, 'PHP_PEAK_RSS_LIMIT');

    $result = [
        'project_id' => 'PC-BRANCH-PHP-MALAY',
        'status' => 'PASS',
        'benchmark_source_sha' => $benchmarkSourceSha,
        'input_sha256' => $inputSha,
        'source_commit' => $loaded['input']['source']['source_commit'],
        'calculation_jdn' => $loaded['input']['calculation_jdn'],
        'year' => $year,
        'mode' => $mode,
        'repetition' => $repetition,
        'pair_order' => $pairOrder,
        'php_version' => PHP_VERSION,
        'php_int_size' => PHP_INT_SIZE,
        'gmp_extension_loaded' => true,
        'gmp_version' => $gmpVersion,
        'gmp_row_experiment' => $actualGmpFlag,
        'fallback_used' => false,
        'engine_path' => 'MonthWeavingInterleaving56_suffix_dp',
        'month_count' => count($lengths),
        'day_count' => count($word),
        'count_decimal' => $countDecimal,
        'rank_decimal' => $rankDecimal,
        'count_sha256' => hash('sha256', $countDecimal),
        'rank_sha256' => hash('sha256', $rankDecimal),
        'unrank_sha256' => hash('sha256', $unrankJson),
        'roundtrip' => true,
        'count_seconds' => ($afterCount - $start) / 1e9,
        'rank_seconds' => ($afterRank - $afterCount) / 1e9,
        'unrank_seconds' => ($afterUnrank - $afterRank) / 1e9,
        'total_seconds' => ($afterUnrank - $start) / 1e9,
        'peak_php_bytes' => $phpPeakBytes,
        'memory_limit' => ini_get('memory_limit'),
        'opcache_enable_cli' => ini_get('opcache.enable_cli'),
    ];
    echo json_encode($result, JSON_THROW_ON_ERROR | JSON_UNESCAPED_SLASHES) . "\n";
    return 0;
}

try {
    exit(s56BenchMain($argv));
} catch (Throwable $error) {
    fwrite(STDERR, get_class($error) . ': ' . $error->getMessage() . "\n");
    exit(1);
}
