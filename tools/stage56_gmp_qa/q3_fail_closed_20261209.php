<?php
declare(strict_types=1);

use Pastafari\Stage01\BigInt;
use Pastafari\Stage01\BootstrapKernel;
use Pastafari\Stage01\Patches\CanonicalJdnBoundary56;
use Pastafari\Stage01\Patches\DateTuplePatch23;
use Pastafari\Stage01\Patches\MonthWeavingRanker56;
use Pastafari\Stage01\Patches\YearStructureProvider56;

function q3Wajib(bool $ok, string $kod): void
{
    if (!$ok) {
        throw new RuntimeException('Q3_' . $kod);
    }
}

function q3Jangka(string $kelas, string $mesej, callable $operasi, string $kod): void
{
    try {
        $operasi();
    } catch (Throwable $e) {
        if ($e::class !== $kelas || $e->getMessage() !== $mesej) {
            throw new RuntimeException(
                'Q3_PENGECUALIAN_TIDAK_SEPADAN_' . $kod . '_' . $e::class . '_' . $e->getMessage()
            );
        }
        return;
    }
    throw new RuntimeException('Q3_PENGECUALIAN_TIADA_' . $kod);
}

function q3JangkaAwalan(string $kelas, string $awalan, callable $operasi, string $kod): void
{
    try {
        $operasi();
    } catch (Throwable $e) {
        if ($e::class !== $kelas || !str_starts_with($e->getMessage(), $awalan)) {
            throw new RuntimeException(
                'Q3_AWALAN_PENGECUALIAN_TIDAK_SEPADAN_' . $kod . '_' . $e::class . '_' . $e->getMessage()
            );
        }
        return;
    }
    throw new RuntimeException('Q3_PENGECUALIAN_TIADA_' . $kod);
}

q3Wajib(count($argv) === 6, 'PENGGUNAAN_ROOT_INPUT_DUA_JANGKAAN_LAPORAN');
$root = realpath($argv[1]);
q3Wajib(is_string($root), 'ROOT');
$inputRaw = file_get_contents($argv[2]);
q3Wajib(is_string($inputRaw) &&
    hash('sha256', $inputRaw) === 'ea0482d2c9777766f06e4fbf6c28d4de145cb1fa0e2ae9b822e2601fd314cb6e',
    'CAP_INPUT');

$input = json_decode($inputRaw, true, 512, JSON_THROW_ON_ERROR);
$expectedRaw = file_get_contents($argv[3]);
q3Wajib(is_string($expectedRaw) &&
    hash('sha256', $expectedRaw) === '6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47',
    'CAP_JANGKAAN');
$expected = json_decode($expectedRaw, true, 512, JSON_THROW_ON_ERROR);
$structureExpectedRaw = file_get_contents($argv[4]);
q3Wajib(is_string($structureExpectedRaw) &&
    hash('sha256', $structureExpectedRaw) === '285a33347003387843b93aaa52f436275cd627120566020abcb25ded8a377da7',
    'CAP_STRUKTUR_JANGKAAN');
$structureExpected = json_decode($structureExpectedRaw, true, 512, JSON_THROW_ON_ERROR);
const Q3_SOURCE = 'cc2cf0b422757a5e7c33218ce30cffa8f99c6786';
const Q3_C = -13334246;
q3Wajib(($input['project_id'] ?? null) === 'PC-BRANCH-PHP-MALAY' &&
    ($input['source_commit'] ?? null) === Q3_SOURCE &&
    ($input['calculation_jdn'] ?? null) === Q3_C &&
    ($input['status'] ?? null) === 'Q2_INPUT_ONLY_NOT_ACCEPTANCE',

    'IDENTITI_INPUT');
q3Wajib(($expected['project_id'] ?? null) === 'PC-BRANCH-PHP-MALAY' &&
    ($expected['source_commit'] ?? null) === Q3_SOURCE &&
    ($expected['calculation_jdn'] ?? null) === Q3_C &&
    ($expected['status'] ?? null) === 'Q1_EXPECTED_FROZEN_NOT_STAGE56_ACCEPTANCE',
    'IDENTITI_JANGKAAN');
q3Wajib(($structureExpected['status'] ?? null) === 'Q2_STRUCTURE_PYTHON_ONLY' &&
    ($structureExpected['source_commit'] ?? null) === Q3_SOURCE &&
    ($structureExpected['internal_seam_count'] ?? null) === 19 &&
    ($structureExpected['internal_seam_target_count'] ?? null) === 38 &&
    ($structureExpected['internal_seam_component_count'] ?? null) === 190,
    'IDENTITI_STRUKTUR_JANGKAAN');

$proposed = [];
$trusted = [];
foreach ([4999, 5000, 5001] as $i => $number) {
    $proposed[$number] = $input['proposed_years'][$i];
    $trusted[$number] = $input['trusted_years'][$i];
    q3Wajib(is_array($proposed[$number]) && is_array($trusted[$number]) &&
        $proposed[$number] === $trusted[$number] &&
        ($proposed[$number]['number'] ?? null) === $number,
        'TAHUN_INPUT_' . $number);
}
$gates = $input['gate_positions'];
$year = $proposed[5000];
$anchor = [
    'calculation_jdn' => Q3_C,
    'source_commit' => Q3_SOURCE,
    'year' => $proposed[5000],
];
$trustedAnchor = static function (int $c) use ($trusted): array {
    return ['calculation_jdn' => $c, 'source_commit' => Q3_SOURCE, 'year' => $trusted[5000]];
};
$trustedYear = static function (int $c, int $number) use ($trusted): array {
    return ['calculation_jdn' => $c, 'source_commit' => Q3_SOURCE, 'year' => $trusted[$number] ?? []];
};
$gate = static function (int $index) use ($gates): int {
    if (!array_key_exists($index, $gates) || !is_int($gates[$index])) {
        throw new RuntimeException('Q3_INDEKS_PINTU_TIADA');
    }
    return $gates[$index];
};

require_once $root . '/src/BigInt.php';
require_once $root . '/src/SourceLanguageCatalog.php';
require_once $root . '/src/BootstrapInfrastructure.php';
require_once $root . '/src/Legacy/LegacyRemainder.php';
require_once $root . '/src/Legacy/LegacyDayTag.php';
require_once $root . '/src/Legacy/LegacyDistance.php';
require_once $root . '/src/Legacy/LegacyStoneMutation.php';
require_once $root . '/src/Legacy/LegacyHiddenBackward.php';
require_once $root . '/src/Legacy/LegacyVisiblePrior.php';
require_once $root . '/src/Legacy/LegacyVisibleGrind.php';
require_once $root . '/src/Legacy/LegacyPermutationUnrank0.php';
require_once $root . '/src/Legacy/LegacyBowlPermutation.php';
require_once $root . '/src/Legacy/LegacyBowlFactory.php';
require_once $root . '/src/Legacy/LegacyFixedPositionPours.php';
require_once $root . '/src/Legacy/LegacyInPlaceBowlStir.php';
require_once $root . '/src/Patches/SavePatch01.php';
require_once $root . '/src/Patches/FoundationScarPatch02.php';
require_once $root . '/src/Patches/DistanceCountPatch03.php';
require_once $root . '/src/Patches/StonePatch04.php';
require_once $root . '/src/Patches/HiddenNearnessPatch05.php';
require_once $root . '/src/Patches/PriorAccessPatch06.php';
require_once $root . '/src/Patches/GrindTablePatch07.php';
require_once $root . '/src/Patches/PermutationPatch08.php';
require_once $root . '/src/Patches/PoursAliasPatch09.php';
require_once $root . '/src/Patches/BowlShadowPatch10.php';
require_once $root . '/src/Legacy/LegacyOverwrittenOrder11.php';
require_once $root . '/src/Legacy/LegacyNumericSuccessor12.php';
require_once $root . '/src/Patches/OrderLatchPatch11.php';
require_once $root . '/src/Patches/NextBowlOrderPatch12.php';
require_once $root . '/src/Legacy/LegacyNoRejection13.php';
require_once $root . '/src/Patches/RejectionSamplingPatch13.php';
require_once $root . '/src/Legacy/LegacyBigEndianDigits14.php';
require_once $root . '/src/Patches/BigEndianDigitsPatch14.php';
require_once $root . '/src/Legacy/LegacyMissingThirdDigit15.php';
require_once $root . '/src/Patches/ThirdDigitPatch15.php';
require_once $root . '/src/Legacy/LegacyMissingFourthDigit16.php';
require_once $root . '/src/Patches/FourthDigitPatch16.php';
require_once $root . '/src/Legacy/LegacyMissingFifthDigit17.php';
require_once $root . '/src/Legacy/LegacyYearJumpGuess18.php';
require_once $root . '/src/Patches/FifthDigitPatch17.php';
require_once $root . '/src/Patches/SequentialYearWalkPatch18.php';
require_once $root . '/src/Patches/GateIndexContinuityPatch19.php';
require_once $root . '/src/Patches/GateDayCoherencePatch20.php';
require_once $root . '/src/Patches/AnchorIdentityPatch21.php';
require_once $root . '/src/Patches/CanonicalAdjacentPatch22.php';
require_once $root . '/src/BootstrapKernel.php';
require_once $root . '/src/Patches/DateTuplePatch23.php';
foreach ([
    'YearStructureSlices56',
    'MonthWeavingFrontier56',
    'MonthWeavingAdjoint56',
    'MonthWeavingRanker56',
    'UnboundedUniformChoice56',
    'ContextualYear5000Anchor56',
    'CanonicalJdnBoundary56',
    'YearStructureProvider56',
] as $class) {
    require_once $root . '/src/Patches/' . $class . '.php';
}
foreach (get_included_files() as $file) {
    q3Wajib(!str_contains($file, '/tests/oracle/'), 'ORACLE_TIDAK_DIMUAT');
}

$kernel = new BootstrapKernel();
$provider = new YearStructureProvider56($kernel, Q3_SOURCE);
$providerInvalid = 0;
$gateInvalid = 0;

q3Jangka(
    InvalidArgumentException::class,
    'STAGE56_COORDINATE_SOURCE_COMMIT',
    static fn() => new YearStructureProvider56($kernel, str_repeat('a', 40)),
    'SUMBER_PEMBINA'
);
++$providerInvalid;

q3Jangka(
    InvalidArgumentException::class,
    'STAGE56_ANCHOR_CANDIDATE_CONTEXT',
    static fn() => $provider->buildVerified(Q3_C + 1, $anchor, $trustedAnchor, $year, $trustedYear, $gate),
    'KONTEKS_ANCHOR'
);
++$providerInvalid;

$badAnchor = $anchor;
$badAnchor['year']['openGateDay'] += 1;
q3Jangka(
    RuntimeException::class,
    'STAGE56_ANCHOR_IDENTITY_MISMATCH_openGateDay',
    static fn() => $provider->buildVerified(Q3_C, $badAnchor, $trustedAnchor, $year, $trustedYear, $gate),
    'IDENTITI_ANCHOR'
);
++$providerInvalid;

$wrongSource = str_repeat('a', 40);
$badSourceAnchor = [
    'calculation_jdn' => Q3_C,
    'source_commit' => $wrongSource,
    'year' => $trusted[5000],
];
$trustedWrongSource = static function (int $c) use ($trusted, $wrongSource): array {
    return ['calculation_jdn' => $c, 'source_commit' => $wrongSource, 'year' => $trusted[5000]];
};
q3Jangka(
    RuntimeException::class,
    'STAGE56_PROVIDER_SOURCE_CONTEXT',
    static fn() => $provider->buildVerified(
        Q3_C, $badSourceAnchor, $trustedWrongSource, $year, $trustedYear, $gate
    ),
    'KONTEKS_SUMBER'
);
++$providerInvalid;

$trustedYearCalls = 0;
$badTrustedYear = static function (int $c, int $number) use ($trusted, &$trustedYearCalls): array {
    ++$trustedYearCalls;
    $bad = $trusted[$number];
    $bad['closeGateDay'] += 1;
    return ['calculation_jdn' => $c, 'source_commit' => Q3_SOURCE, 'year' => $bad];
};
q3Jangka(
    RuntimeException::class,
    'STAGE56_YEAR_WITNESS_MISMATCH_closeGateDay',
    static fn() => $provider->buildVerified(
        Q3_C, $anchor, $trustedAnchor, $year, $badTrustedYear, $gate
    ),
    'MEDAN_TAHUN_DIPERCAYAI'
);
q3Wajib($trustedYearCalls === 1, 'PANGGILAN_TAHUN_DIPERCAYAI');
++$providerInvalid;

$gateCalls = 0;
$gateType = static function (int $i) use ($gates, $year, &$gateCalls) {
    ++$gateCalls;
    return $i === $year['openGateIndex'] ? 'bukan_integer' : $gates[$i];
};
q3Jangka(
    InvalidArgumentException::class,
    'STAGE56_GATE_TYPE',
    static fn() => $provider->buildVerified(Q3_C, $anchor, $trustedAnchor, $year, $trustedYear, $gateType),
    'JENIS_PINTU'
);
q3Wajib($gateCalls === 1, 'PANGGILAN_JENIS_PINTU');
++$providerInvalid;
++$gateInvalid;

$gateCalls = 0;
$gateDistance = static function (int $i) use ($gates, $year, &$gateCalls) {
    ++$gateCalls;
    return $i === $year['openGateIndex'] + 1 ? $gates[$i] + 1000 : $gates[$i];
};
q3Jangka(
    InvalidArgumentException::class,
    'STAGE56_GATE_DISTANCE',
    static fn() => $provider->buildVerified(Q3_C, $anchor, $trustedAnchor, $year, $trustedYear, $gateDistance),
    'JARAK_PINTU'
);
q3Wajib($gateCalls === 2, 'PANGGILAN_JARAK_PINTU');
++$providerInvalid;
++$gateInvalid;

$gateCalls = 0;
$gateEndpoints = static function (int $i) use ($gates, $year, &$gateCalls) {
    ++$gateCalls;
    return $i === $year['closeGateIndex'] ? $gates[$i] + 1 : $gates[$i];
};
q3Jangka(
    RuntimeException::class,
    'STAGE56_GATE_ENDPOINTS',
    static fn() => $provider->buildVerified(Q3_C, $anchor, $trustedAnchor, $year, $trustedYear, $gateEndpoints),
    'HUJUNG_PINTU'
);
q3Wajib($gateCalls === $year['closeGateIndex'] - $year['openGateIndex'] + 1, 'PANGGILAN_HUJUNG_PINTU');
++$providerInvalid;
++$gateInvalid;

$patch = new DateTuplePatch23();
$proposedNext = static function (array $from) use ($proposed): array {
    $n = $from['number'];
    q3Wajib(isset($proposed[$n + 1]) && $proposed[$n] === $from, 'PROPOSED_NEXT_CONTEXT');
    return $proposed[$n + 1];
};
$proposedPrevious = static function (array $from) use ($proposed): array {
    $n = $from['number'];
    q3Wajib(isset($proposed[$n - 1]) && $proposed[$n] === $from, 'PROPOSED_PREVIOUS_CONTEXT');
    return $proposed[$n - 1];
};

$canonicalNextGood = static function (array $from) use ($trusted): array {
    $n = $from['number'];
    q3Wajib(isset($trusted[$n + 1]) && $trusted[$n] === $from, 'CANONICAL_NEXT_GOOD_CONTEXT');
    return $trusted[$n + 1];
};
$canonicalNextBad = static function (array $from) use ($trusted): array {
    $n = $from['number'];
    q3Wajib(isset($trusted[$n + 1]) && $trusted[$n] === $from, 'CANONICAL_NEXT_CONTEXT');
    $bad = $trusted[$n + 1];
    ++$bad['number'];
    return $bad;
};
$canonicalPrevious = static function (array $from) use ($trusted): array {
    $n = $from['number'];
    q3Wajib(isset($trusted[$n - 1]) && $trusted[$n] === $from, 'CANONICAL_PREVIOUS_CONTEXT');
    return $trusted[$n - 1];
};
q3Wajib($proposedNext !== $canonicalNextBad, 'CALLBACK_PATCH22_TIDAK_BEBAS');
$trustedYear5000ForKernel = static fn(): array => $trusted[5000];
$providerCalls = 0;
$providerNever = static function (array $targetYear) use (&$providerCalls): array {
    ++$providerCalls;
    throw new RuntimeException('Q3_PEMBINA_TIDAK_PATUT_DIPANGGIL');
};
q3Jangka(
    RuntimeException::class,
    'PATCH22_CANONICAL_MISMATCH_forward_number',
    static fn() => $patch->calendarDate(
        $kernel,
        Q3_C,
        $year['closeGateDay'] + 1,
        $year,
        $proposedNext,
        $proposedPrevious,
        $gate,
        $trustedYear5000ForKernel,
        $canonicalNextBad,
        $canonicalPrevious,
        $providerNever,
        1
    ),
    'PANGGILAN_PATCH22_BEBAS'
);
q3Wajib($providerCalls === 0, 'PEMBINA_DIPANGGIL_SEBELUM_PENGESAHAN_PATCH22');

q3Jangka(
    OutOfRangeException::class,
    'STAGE56_COORDINATE_PHP_UNDERFLOW',
    static fn() => CanonicalJdnBoundary56::toPhpJdn(PHP_INT_MIN, Q3_SOURCE),
    'SUSUT_NOMBOR_BULAT'
);
q3Jangka(
    OutOfRangeException::class,
    'STAGE56_COORDINATE_SOURCE_OVERFLOW',
    static fn() => CanonicalJdnBoundary56::toSourceJdn(PHP_INT_MAX, Q3_SOURCE),
    'LIMPAHAN_NOMBOR_BULAT'
);

// Oracle kecil bebas: jana semua perkataan multiset, kemudian tapis
// mengikut tertib ketat kemunculan pertama DAN terakhir.
function q3TenunanSah(array $counts): array
{
    $words = [];
    $enumerate = static function (array $remaining, array $word) use (&$enumerate, &$words, $counts): void {
        if (array_sum($remaining) === 0) {
            $first = [];
            $last = [];
            foreach ($word as $position => $id) {
                if (!isset($first[$id])) $first[$id] = $position;
                $last[$id] = $position;
            }
            for ($id = 2; $id <= count($counts); ++$id) {
                if ($first[$id - 1] >= $first[$id] || $last[$id - 1] >= $last[$id]) return;
            }
            $words[] = $word;
            return;
        }
        foreach ($remaining as $i => $n) {
            if ($n === 0) continue;
            $next = $remaining;
            --$next[$i];
            $enumerate($next, [...$word, $i + 1]);
        }
    };
    $enumerate($counts, []);
    return $words;
}

$ranker = new MonthWeavingRanker56();
$rankCases = [
    [[1, 1], 1, 'STAGE56_RANKER_RANK_RANGE'],
    [[2, 2], 2, 'STAGE56_RANKER_RANK_RANGE'],
    [[3, 3], 6, 'STAGE56_RANKER_RANK_RANGE'],
    [[4, 4], 20, 'STAGE56_INTERLEAVING_RANK_RANGE'],
    [[2, 2, 2], 5, 'STAGE56_RANKER_RANK_RANGE'],
];
$rankBounds = 0;
$rankPermutations = 0;
$rankEndpointChecks = 0;
foreach ($rankCases as $caseNo => [$counts, $expectedCount, $rangeError]) {
    $words = q3TenunanSah($counts);
    q3Wajib(count($words) === $expectedCount, 'ORACLE_BILANGAN_' . $caseNo);
    $total = $ranker->count($counts);
    q3Wajib($total->equals(BigInt::fromInt($expectedCount)), 'BILANGAN_RANK_' . $caseNo);
    foreach ($words as $i => $word) {
        $rank = BigInt::fromInt($i + 1);
        q3Wajib($ranker->unrank($counts, $rank) === $word, 'UNRANK_' . $caseNo . '_' . $i);
        q3Wajib($ranker->rank($counts, $word)->equals($rank), 'RANK_' . $caseNo . '_' . $i);
        ++$rankPermutations;
    }
    foreach ([1, $expectedCount] as $endpoint) {
        $rank = BigInt::fromInt($endpoint);
        q3Wajib($ranker->unrank($counts, $rank) === $words[$endpoint - 1], 'UNRANK_HUJUNG_' . $caseNo);
        q3Wajib($ranker->rank($counts, $words[$endpoint - 1])->equals($rank), 'RANK_HUJUNG_' . $caseNo);
        ++$rankEndpointChecks;
    }
    foreach ([0, $expectedCount + 1] as $invalid) {
        q3Jangka(
            InvalidArgumentException::class,
            $rangeError,
            static fn() => $ranker->unrank($counts, BigInt::fromInt($invalid)),
            'RANK_DI_LUAR_JULAT_' . $caseNo . '_' . $invalid
        );
        ++$rankBounds;
    }
}

$before = serialize([$input, $proposed, $trusted, $gates, $anchor]);
$cache = [];
$cacheKey = hash('sha256', json_encode([Q3_C, Q3_SOURCE, $year], JSON_THROW_ON_ERROR | JSON_UNESCAPED_SLASHES));
$buildAttempts = 0;
$provide = static function (?callable $profile = null) use (
    &$cache, $cacheKey, &$buildAttempts, $provider, $anchor, $trustedAnchor, $year, $trustedYear, $gate
): array {
    if (array_key_exists($cacheKey, $cache)) {
        return $cache[$cacheKey];
    }
    ++$buildAttempts;
    $result = $provider->buildVerified(Q3_C, $anchor, $trustedAnchor, $year, $trustedYear, $gate, $profile);
    $cache[$cacheKey] = $result;
    return $result;
};
$faultInjected = false;
$injectAfterStage = static function (string $kind, string $stage, array $meta) use (&$faultInjected): void {
    if (!$faultInjected && $kind === 'end' && $stage === 'cutlet_partition_unrank') {
        $faultInjected = true;
        q3Wajib(($meta['status'] ?? null) === 'ok', 'STATUS_SEBELUM_SUNTIKAN');
        throw new RuntimeException('Q3_INJECTED_POST_STAGE_FAILURE');
    }
};
q3Jangka(
    RuntimeException::class,
    'Q3_INJECTED_POST_STAGE_FAILURE',
    static fn() => $provide($injectAfterStage),
    'GAGAL_SELEPAS_PERINGKAT'
);
q3Wajib($faultInjected && $cache === [] && $buildAttempts === 1, 'CACHE_TIDAK_DIRACUNI');
$structure = $provide();
q3Wajib($buildAttempts === 2 && is_array($structure) &&
    isset($structure['cutlets'], $structure['monthWeaving'], $structure['monthCount']) &&
    count($structure['cutlets']) >= 6 &&
    count($structure['monthWeaving']) === $year['closeGateDay'] - $year['openGateDay'],
    'PEMULIHAN_CACHE');

$cached = $provide();
q3Wajib($buildAttempts === 2 && $cached === $structure, 'CACHE_HIT');

$structureBefore = serialize($structure);
$stage55Invalid = 0;
$stage55Budgets = 0;
$stage55Recoveries = 0;
$stage55Target = null;
$stage55ExpectedTuple = null;
$stage55ExpectedGateIndex = null;
foreach ($structureExpected['internal_seams'] as $seam) {
    if (($seam['year'] ?? null) === 5000) {
        $record = $seam['records'][0] ?? null;
        if (is_array($record)) {
            $stage55Target = $record['target'] ?? null;
            $stage55ExpectedTuple = $record['tuple'] ?? null;
            $stage55ExpectedGateIndex = $seam['gate_index'] ?? null;
            break;
        }
    }
}
q3Wajib(is_int($stage55Target) && $stage55ExpectedGateIndex === -3 &&
    $stage55Target > $year['openGateDay'] && $stage55Target <= $year['closeGateDay'] &&
    is_array($stage55ExpectedTuple) && count($stage55ExpectedTuple) === 5,
    'JANGKAAN_TUPLE_STAGE55');

$runStage55 = static function (int $target, int $budget, callable $structureProvider) use (
    $patch, $kernel, $year, $proposedNext, $proposedPrevious, $gate,
    $trustedYear5000ForKernel, $canonicalNextGood, $canonicalPrevious
): array {
    return $patch->calendarDate(
        $kernel, Q3_C, $target, $year, $proposedNext, $proposedPrevious,
        $gate, $trustedYear5000ForKernel, $canonicalNextGood,
        $canonicalPrevious, $structureProvider, $budget
    );
};

$bad = $structure;
$bad['cutlets'][0]['firstDay'] += 1;
q3JangkaAwalan(
    InvalidArgumentException::class, 'PATCH23_CUTLET_PARTITION',
    static fn() => $runStage55($stage55Target, 0, static fn(array $y): array => $bad),
    'CUTLET'
);
++$stage55Invalid;

$bad = $structure;
array_pop($bad['monthWeaving']);
q3JangkaAwalan(
    InvalidArgumentException::class, 'PATCH23_STRUCTURE_SHAPE',
    static fn() => $runStage55($stage55Target, 0, static fn(array $y): array => $bad),
    'WEAVE_LENGTH'
);
++$stage55Invalid;

$bad = $structure;
$bad['monthWeaving'][0] = 0;
q3JangkaAwalan(
    InvalidArgumentException::class, 'PATCH23_MONTH_WEAVING',
    static fn() => $runStage55($stage55Target, 0, static fn(array $y): array => $bad),
    'WEAVE_ID'
);
++$stage55Invalid;

$bad = $structure;
$bad['monthNameIndices'][0] = 48;
q3JangkaAwalan(
    InvalidArgumentException::class, 'PATCH23_MONTH_METADATA',
    static fn() => $runStage55($stage55Target, 0, static fn(array $y): array => $bad),
    'MONTH_NAME'
);
++$stage55Invalid;

$bad = $structure;
$bad['monthLengths'][0] += 1;
q3JangkaAwalan(
    InvalidArgumentException::class, 'PATCH23_MONTH_COUNTS',
    static fn() => $runStage55($stage55Target, 0, static fn(array $y): array => $bad),
    'MONTH_LENGTH'
);
++$stage55Invalid;

q3JangkaAwalan(
    InvalidArgumentException::class, 'PATCH23_STRUCTURE_TYPE',
    static fn() => $runStage55($stage55Target, 0, static fn(array $y) => 'invalid'),
    'TYPE'
);
++$stage55Invalid;

$budgetProviderCalls = 0;
$budgetProvider = static function (array $targetYear) use (&$budgetProviderCalls, $structure): array {
    ++$budgetProviderCalls;
    return $structure;
};
foreach ([4999, 5001] as $number) {
    $beforeCalls = $budgetProviderCalls;
    q3Jangka(
        RuntimeException::class,
        'PATCH18_STEP_BUDGET_EXHAUSTED',
        static fn() => $runStage55($proposed[$number]['closeGateDay'], 0, $budgetProvider),
        'BUDGET_' . $number
    );
    q3Wajib($budgetProviderCalls === $beforeCalls, 'BUDGET_MEMANGGIL_PEMBINA');
    ++$stage55Budgets;
}

$providerFailureCalls = 0;
$providerFailure = static function (array $targetYear) use (&$providerFailureCalls): array {
    ++$providerFailureCalls;
    throw new RuntimeException('S55_PROVIDER_FAILURE');
};
q3Jangka(
    RuntimeException::class,
    'S55_PROVIDER_FAILURE',
    static fn() => $runStage55($stage55Target, 0, $providerFailure),
    'PROVIDER_FAULT_STAGE55'
);
q3Wajib($providerFailureCalls === 1, 'PANGGILAN_GAGAL_STAGE55');

$recoveryCalls = 0;
$recoveryProvider = static function (array $targetYear) use (&$recoveryCalls, $structure): array {
    ++$recoveryCalls;
    return $structure;
};
$recoveredTuple = $runStage55($stage55Target, 0, $recoveryProvider);
q3Wajib($recoveryCalls === 1 && $recoveredTuple === $stage55ExpectedTuple,
    'PEMULIHAN_SASARAN_SAMA');
++$stage55Recoveries;

q3Wajib(serialize([$input, $proposed, $trusted, $gates, $anchor]) === $before,
    'INPUT_BERUBAH');
q3Wajib(serialize($structure) === $structureBefore, 'STRUKTUR_BERUBAH');

$report = [
    'status' => 'Q3_FAIL_CLOSED_PASS',
    'source_commit' => Q3_SOURCE,
    'calculation_jdn' => Q3_C,
    'stage55_invalid' => $stage55Invalid,
    'stage55_budgets' => $stage55Budgets,
    'stage55_recoveries' => $stage55Recoveries,
    'stage55_positive_targets' => 0,
    'stage55_expected_target' => $stage55Target,
    'stage55_expected_gate_index' => $stage55ExpectedGateIndex,
    'stage55_expected_tuple' => $stage55ExpectedTuple,
    'provider_invalid_cases' => $providerInvalid,
    'gate_invalid_cases' => $gateInvalid,
    'patch22_mismatch' => 1,
    'patch22_provider_calls_after_mismatch' => $providerCalls,
    'coordinate_underflow' => 1,
    'coordinate_overflow' => 1,
    'rank_cases' => count($rankCases),
    'rank_permutations' => $rankPermutations,
    'rank_endpoint_checks' => $rankEndpointChecks,
    'rank_bounds' => $rankBounds,
    'cache_failure_recovery' => 1,
    'cache_build_attempts' => $buildAttempts,
    'cache_entries' => count($cache),
    'nonmutation' => true,
    'oracle_loaded' => false,
];
$json = json_encode($report, JSON_THROW_ON_ERROR | JSON_UNESCAPED_SLASHES) . "\n";
$handle = fopen($argv[5], 'xb');
q3Wajib(is_resource($handle), 'LAPORAN');
q3Wajib(fwrite($handle, $json) === strlen($json) && fclose($handle), 'TULIS_LAPORAN');

echo 'STAGE56_Q3_NEGATIVE_RECOVERY stage55_invalid=' . $stage55Invalid .
    ' stage55_budgets=' . $stage55Budgets .
    ' stage55_recoveries=' . $stage55Recoveries .
    ' provider_invalid=' . $providerInvalid .
    ' gate_invalid=' . $gateInvalid .
    ' patch22_mismatch=1 coordinate_bounds=2 rank_cases=' . count($rankCases) .
    ' rank_permutations=' . $rankPermutations .
    ' rank_endpoints=' . $rankEndpointChecks .
    ' rank_bounds=' . $rankBounds .
    ' cache_recovery=1 nonmutation=PASS status=PASS' . "\n";
