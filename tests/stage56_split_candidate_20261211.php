<?php
declare(strict_types=1);

use Pastafari\Stage01\BootstrapKernel;
use Pastafari\Stage01\Patches\CanonicalJdnBoundary56;
use Pastafari\Stage01\Patches\ContextualYear5000Anchor56;
use Pastafari\Stage01\Patches\MonthWeavingAdjoint56;
use Pastafari\Stage01\Patches\MonthWeavingFrontier56;
use Pastafari\Stage01\Patches\MonthWeavingInterleaving56;
use Pastafari\Stage01\Patches\MonthWeavingRanker56;
use Pastafari\Stage01\Patches\Stage56OptInDateTupleApi56;
use Pastafari\Stage01\Patches\Stage56YearStructureValidator56;
use Pastafari\Stage01\Patches\UnboundedUniformChoice56;
use Pastafari\Stage01\Patches\YearStructureProvider56;
use Pastafari\Stage01\Patches\YearStructureSlices56;

// Proses calon sahaja: tiada kod Oracle atau keputusan jangkaan.
if (PHP_VERSION !== '8.3.37' || PHP_INT_SIZE !== 8 || PHP_ZTS !== 0 ||
    extension_loaded('gmp') || ini_get('memory_limit') !== '512M' ||
    $argc !== 2 || file_exists($argv[1])) {
    throw new RuntimeException('QA_SPLIT_CANDIDATE_ENV');
}
require_once __DIR__ . '/stage56_split_candidate_bootstrap.php';

$stage56Files = [
    '/src/Patches/CanonicalJdnBoundary56.php',
    '/src/Patches/ContextualYear5000Anchor56.php',
    '/src/Patches/YearStructureSlices56.php',
    '/src/Patches/MonthWeavingFrontier56.php',
    '/src/Patches/MonthWeavingAdjoint56.php',
    '/src/Patches/MonthWeavingInterleaving56.php',
    '/src/Patches/MonthWeavingRanker56.php',
    '/src/Patches/UnboundedUniformChoice56.php',
    '/src/Patches/YearStructureProvider56.php',
    '/src/Patches/Stage56YearStructureValidator56.php',
    '/src/Patches/Stage56OptInDateTupleApi56.php',
];
foreach ($stage56Files as $relativePath) {
    require_once dirname(__DIR__) . $relativePath;
}

function stage56ApiAssert(bool $condition, string $label): void
{
    if (!$condition) {
        throw new RuntimeException('STAGE56_API_ASSERT_' . $label);
    }
}

function stage56ApiExpectThrowable(callable $operation, string $label): Throwable
{
    try {
        $operation();
    } catch (Throwable $error) {
        return $error;
    }
    throw new RuntimeException('STAGE56_API_EXPECTED_THROW_' . $label);
}

function stage56ApiYearMap(array $rows): array
{
    $map = [];
    foreach ($rows as $row) {
        $map[$row['number']] = $row;
    }
    ksort($map, SORT_NUMERIC);
    return $map;
}

function stage56ApiEnvelopeMap(array $yearMap, int $calculationJdn, string $sourceCommit): array
{
    $map = [];
    foreach ($yearMap as $number => $year) {
        $map[$number] = [
            'calculation_jdn' => $calculationJdn,
            'source_commit' => $sourceCommit,
            'year' => $year,
        ];
    }
    return $map;
}

$fixturePath = __DIR__ . '/fixtures/stage56_opt_in_api_20261211.json';
$fixtureSha = hash_file('sha256', $fixturePath);
stage56ApiAssert($fixtureSha === '7718db363ec9c916bb84b993db53f95a1e0c5bd9f99ab187f9897d6d11e25038', 'FIXTURE_SHA');
$fixture = json_decode((string) file_get_contents($fixturePath), true, 512, JSON_THROW_ON_ERROR);
stage56ApiAssert(($fixture['project_id'] ?? null) === 'PC-BRANCH-PHP-MALAY', 'FIXTURE_PROJECT');
stage56ApiAssert(($fixture['status'] ?? null) === 'Q2_INPUT_ONLY_NOT_ACCEPTANCE', 'FIXTURE_NOT_ACCEPTANCE');

$calculationJdn = $fixture['calculation_jdn'];
$sourceCommit = $fixture['source_commit'];
$gateDays = $fixture['gate_positions'];
$proposedYears = stage56ApiYearMap($fixture['proposed_years']);
$canonicalYears = stage56ApiYearMap($fixture['trusted_years']);
$trustedYears = stage56ApiEnvelopeMap($canonicalYears, $calculationJdn, $sourceCommit);
$anchorCandidate = [
    'calculation_jdn' => $calculationJdn,
    'source_commit' => $sourceCommit,
    'year' => $proposedYears[5000],
];
$trustedAnchor = [
    'calculation_jdn' => $calculationJdn,
    'source_commit' => $sourceCommit,
    'year' => $canonicalYears[5000],
];
$targets = $fixture['targets'];
$kernel = new BootstrapKernel();
$api = new Stage56OptInDateTupleApi56(
    $kernel,
    $calculationJdn,
    $sourceCommit,
    $anchorCandidate,
    $trustedAnchor,
    $proposedYears,
    $canonicalYears,
    $trustedYears,
    $gateDays
);

// A01: perbandingan 45 komponen dilakukan oleh pembanding proses ketiga.
echo "MULA A01\n";
$actual = $api->calendarDates($targets);
stage56ApiAssert(count($actual) === 9 && array_sum(array_map('count', $actual)) === 45, 'A01_COMPONENT_COUNT');

echo "SELESAI_SETEMPAT A01\n";
echo "MULA A02\n";

// A02: sumber, hari pengiraan, anchor dan saksi year yang salah mesti ditolak.
stage56ApiExpectThrowable(
    static fn() => new Stage56OptInDateTupleApi56(
        $kernel, $calculationJdn, str_repeat('0', 40), $anchorCandidate, $trustedAnchor,
        $proposedYears, $canonicalYears, $trustedYears, $gateDays
    ),
    'A02_SOURCE'
);
stage56ApiExpectThrowable(
    static fn() => new Stage56OptInDateTupleApi56(
        $kernel, $calculationJdn + 1, $sourceCommit, $anchorCandidate, $trustedAnchor,
        $proposedYears, $canonicalYears, $trustedYears, $gateDays
    ),
    'A02_CALCULATION_DAY'
);
$badAnchor = $trustedAnchor;
++$badAnchor['year']['closeGateDay'];
stage56ApiExpectThrowable(
    static fn() => new Stage56OptInDateTupleApi56(
        $kernel, $calculationJdn, $sourceCommit, $anchorCandidate, $badAnchor,
        $proposedYears, $canonicalYears, $trustedYears, $gateDays
    ),
    'A02_ANCHOR_FIELD'
);
$badTrustedYears = $trustedYears;
++$badTrustedYears[5001]['year']['closeGateDay'];
stage56ApiExpectThrowable(
    static fn() => new Stage56OptInDateTupleApi56(
        $kernel, $calculationJdn, $sourceCommit, $anchorCandidate, $trustedAnchor,
        $proposedYears, $canonicalYears, $badTrustedYears, $gateDays
    ),
    'A02_YEAR_WITNESS'
);
$callableWitness = $trustedYears;
$callableWitness[5000]['untrusted_callback'] = static fn(): null => null;
stage56ApiExpectThrowable(
    static fn() => new Stage56OptInDateTupleApi56(
        $kernel, $calculationJdn, $sourceCommit, $anchorCandidate, $trustedAnchor,
        $proposedYears, $canonicalYears, $callableWitness, $gateDays
    ),
    'A02_CALLABLE_NOT_DATA'
);

echo "SELESAI_SETEMPAT A02\n";
echo "MULA A03\n";

// A03: peta gate mesti lengkap, bertip integer, berjarak sah dan berendpoint tepat.
$missingGate = $gateDays;
unset($missingGate[0]);
stage56ApiExpectThrowable(
    static fn() => new Stage56OptInDateTupleApi56(
        $kernel, $calculationJdn, $sourceCommit, $anchorCandidate, $trustedAnchor,
        $proposedYears, $canonicalYears, $trustedYears, $missingGate
    ),
    'A03_MISSING_GATE'
);
$wrongGateType = $gateDays;
$wrongGateType[0] = 'bukan-integer';
stage56ApiExpectThrowable(
    static fn() => new Stage56OptInDateTupleApi56(
        $kernel, $calculationJdn, $sourceCommit, $anchorCandidate, $trustedAnchor,
        $proposedYears, $canonicalYears, $trustedYears, $wrongGateType
    ),
    'A03_GATE_TYPE'
);
$shortGate = $gateDays;
$shortGate[0] = $shortGate[-1] + 41;
stage56ApiExpectThrowable(
    static fn() => new Stage56OptInDateTupleApi56(
        $kernel, $calculationJdn, $sourceCommit, $anchorCandidate, $trustedAnchor,
        $proposedYears, $canonicalYears, $trustedYears, $shortGate
    ),
    'A03_GATE_DISTANCE_41'
);
$longGate = $gateDays;
$longGate[0] = $longGate[-1] + 964;
stage56ApiExpectThrowable(
    static fn() => new Stage56OptInDateTupleApi56(
        $kernel, $calculationJdn, $sourceCommit, $anchorCandidate, $trustedAnchor,
        $proposedYears, $canonicalYears, $trustedYears, $longGate
    ),
    'A03_GATE_DISTANCE_964'
);
$badEndpoint = $gateDays;
++$badEndpoint[-4];
stage56ApiExpectThrowable(
    static fn() => new Stage56OptInDateTupleApi56(
        $kernel, $calculationJdn, $sourceCommit, $anchorCandidate, $trustedAnchor,
        $proposedYears, $canonicalYears, $trustedYears, $badEndpoint
    ),
    'A03_GATE_ENDPOINT'
);

echo "SELESAI_SETEMPAT A03\n";
echo "MULA A04\n";

// A04: tertib kemunculan pertama dan terakhir diuji secara berasingan.
$validWeaving = [1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3];
Stage56YearStructureValidator56::validateMonthWeaving([4, 4, 4], $validWeaving);
$badFirstOrder = [2, 1, 1, 1, 1, 2, 2, 2, 3, 3, 3, 3];
stage56ApiExpectThrowable(
    static fn() => Stage56YearStructureValidator56::validateMonthWeaving([4, 4, 4], $badFirstOrder),
    'A04_FIRST_ORDER'
);
$badLastOrder = [1, 1, 1, 2, 2, 2, 2, 1, 3, 3, 3, 3];
stage56ApiExpectThrowable(
    static fn() => Stage56YearStructureValidator56::validateMonthWeaving([4, 4, 4], $badLastOrder),
    'A04_LAST_ORDER'
);

echo "SELESAI_SETEMPAT A04\n";
echo "MULA A05\n";

// A05: partisi, nama, indeks gate dan sempadan cutlet disahkan bersama.
$syntheticGateDays = [];
for ($index = 0; $index <= 6; ++$index) {
    $syntheticGateDays[$index] = 1000 + 42 * $index;
}
$syntheticYear = [
    'number' => 5000,
    'openGateIndex' => 0,
    'closeGateIndex' => 6,
    'openGateDay' => 1000,
    'closeGateDay' => 1252,
];
$syntheticCutlets = [];
for ($index = 0; $index < 6; ++$index) {
    $syntheticCutlets[] = [
        'canonicalIndex' => $index + 1,
        'openGateIndex' => $index,
        'closeGateIndex' => $index + 1,
        'firstDay' => $syntheticGateDays[$index] + 1,
        'lastDay' => $syntheticGateDays[$index + 1],
    ];
}
$syntheticStructure = [
    'cutletCount' => 6,
    'cutletPartition' => [1, 1, 1, 1, 1, 1],
    'cutletNameIndices' => [1, 2, 3, 4, 5, 6],
    'cutlets' => $syntheticCutlets,
];
Stage56YearStructureValidator56::validateCutlets($syntheticYear, $syntheticStructure, $syntheticGateDays);
$badPartition = $syntheticStructure;
$badPartition['cutletPartition'][0] = 2;
stage56ApiExpectThrowable(
    static fn() => Stage56YearStructureValidator56::validateCutlets($syntheticYear, $badPartition, $syntheticGateDays),
    'A05_PARTITION'
);
$badCutletNames = $syntheticStructure;
$badCutletNames['cutletNameIndices'][1] = 1;
stage56ApiExpectThrowable(
    static fn() => Stage56YearStructureValidator56::validateCutlets($syntheticYear, $badCutletNames, $syntheticGateDays),
    'A05_NAME'
);
$badCutletIndex = $syntheticStructure;
$badCutletIndex['cutlets'][2]['openGateIndex'] = 1;
stage56ApiExpectThrowable(
    static fn() => Stage56YearStructureValidator56::validateCutlets($syntheticYear, $badCutletIndex, $syntheticGateDays),
    'A05_GATE_INDEX'
);
$badCutletDay = $syntheticStructure;
++$badCutletDay['cutlets'][2]['lastDay'];
stage56ApiExpectThrowable(
    static fn() => Stage56YearStructureValidator56::validateCutlets($syntheticYear, $badCutletDay, $syntheticGateDays),
    'A05_GATE_DAY'
);

echo "SELESAI_SETEMPAT A05\n";
echo "MULA A06\n";

// A06: kegagalan baca gate tidak meracuni percubaan semula pada provider sama.
$provider = new YearStructureProvider56($kernel, $sourceCommit);
$failOnce = true;
$failOnceGate = static function (int $index) use (&$failOnce, $gateDays): int {
    if ($index === -4 && $failOnce) {
        $failOnce = false;
        throw new RuntimeException('A06_INJECTED_PROVIDER_FAILURE');
    }
    if (!array_key_exists($index, $gateDays)) {
        throw new RuntimeException('A06_GATE_MISSING');
    }
    return $gateDays[$index];
};
$trustedAnchorProvider = static function (int $c) use ($trustedAnchor): array {
    return $trustedAnchor;
};
$trustedYearProvider = static function (int $c, int $number) use ($trustedYears): array {
    return $trustedYears[$number] ?? throw new RuntimeException('A06_TRUSTED_YEAR_MISSING');
};
$injected = stage56ApiExpectThrowable(
    static fn() => $provider->buildVerified(
        $calculationJdn, $anchorCandidate, $trustedAnchorProvider,
        $proposedYears[5000], $trustedYearProvider, $failOnceGate
    ),
    'A06_FIRST_PROVIDER_FAILURE'
);
stage56ApiAssert($injected instanceof RuntimeException &&
    $injected->getMessage() === 'A06_INJECTED_PROVIDER_FAILURE' && !$failOnce,
    'A06_EXACT_INJECTED_FAILURE');
$retriedStructure = $provider->buildVerified(
    $calculationJdn, $anchorCandidate, $trustedAnchorProvider,
    $proposedYears[5000], $trustedYearProvider, $failOnceGate
);
$repeatedStructure = $provider->buildVerified(
    $calculationJdn, $anchorCandidate, $trustedAnchorProvider,
    $proposedYears[5000], $trustedYearProvider, $failOnceGate
);
stage56ApiAssert($retriedStructure === $repeatedStructure, 'A06_RETRY_STABLE');
Stage56YearStructureValidator56::validate($proposedYears[5000], $retriedStructure, $gateDays);

echo "SELESAI_SETEMPAT A06\n";
echo "MULA A07\n";

// A07: instance menyimpan snapshot nilai; mutasi input asal selepas binaan tidak mengubah hasil.
$mutableGateDays = $gateDays;
$mutableAnchorCandidate = $anchorCandidate;
$mutableTrustedYears = $trustedYears;
$snapshotApi = new Stage56OptInDateTupleApi56(
    $kernel, $calculationJdn, $sourceCommit, $mutableAnchorCandidate, $trustedAnchor,
    $proposedYears, $canonicalYears, $mutableTrustedYears, $mutableGateDays
);
$mutableGateDays[0] = $calculationJdn - 1;
$mutableAnchorCandidate['source_commit'] = str_repeat('0', 40);
++$mutableTrustedYears[5000]['year']['closeGateDay'];
// Perbandingan snapshot lima komponen dilakukan oleh pembanding bebas.
$snapshotActual = $snapshotApi->calendarDate($calculationJdn);
stage56ApiAssert(count($snapshotActual) === 5, 'A07_COMPONENT_COUNT');
$apiProperties = array_map(
    static fn(ReflectionProperty $property): string => $property->getName(),
    (new ReflectionClass(Stage56OptInDateTupleApi56::class))->getProperties()
);
$expectedApiProperties = [
    'kernel', 'calculationJdn', 'sourceCommit', 'anchorCandidate', 'trustedAnchor',
    'proposedYears', 'canonicalYears', 'trustedYears', 'gateDays', 'maxSteps',
];
sort($apiProperties);
sort($expectedApiProperties);
stage56ApiAssert(
    $apiProperties === $expectedApiProperties,
    'A07_NO_PERSISTENT_CALLBACK_OR_CACHE'
);

echo "SELESAI_SETEMPAT A07\n";
echo "MULA A08\n";

// A08: kedua-dua seam diklasifikasikan sebagai hari tutup tahun terdahulu.
$expectedYears = [4999, 4999, 4999, 5000, 5000, 5000, 5001, 5001, 5001];
foreach ($actual as $position => $tuple) {
    stage56ApiAssert($tuple[0] === $expectedYears[$position], 'A08_TARGET_YEAR_' . $position);
}
$seam4999to5000 = $canonicalYears[4999]['closeGateDay'];
$seam5000to5001 = $canonicalYears[5000]['closeGateDay'];
$seamIndexA = array_search($seam4999to5000, $targets, true);
$seamIndexB = array_search($seam5000to5001, $targets, true);
stage56ApiAssert($seamIndexA !== false && $actual[$seamIndexA][0] === 4999, 'A08_SEAM_4999_5000');
stage56ApiAssert($seamIndexB !== false && $actual[$seamIndexB][0] === 5000, 'A08_SEAM_5000_5001');
stage56ApiAssert(
    $canonicalYears[5000]['openGateDay'] === $seam4999to5000 &&
    $canonicalYears[5001]['openGateDay'] === $seam5000to5001,
    'A08_OPEN_EQUALS_PREVIOUS_CLOSE'
);

echo "SELESAI_SETEMPAT A08\n";
echo "MULA A09\n";

// A09: limpahan koordinat dan had langkah tidak sah ditolak.
stage56ApiExpectThrowable(
    static fn() => $api->calendarDate(PHP_INT_MIN),
    'A09_PHP_INT_MIN'
);
stage56ApiExpectThrowable(
    static fn() => new Stage56OptInDateTupleApi56(
        $kernel, $calculationJdn, $sourceCommit, $anchorCandidate, $trustedAnchor,
        $proposedYears, $canonicalYears, $trustedYears, $gateDays, 0
    ),
    'A09_MAX_STEPS_ZERO'
);
stage56ApiExpectThrowable(
    static fn() => new Stage56OptInDateTupleApi56(
        $kernel, $calculationJdn, $sourceCommit, $anchorCandidate, $trustedAnchor,
        $proposedYears, $canonicalYears, $trustedYears, $gateDays, 2049
    ),
    'A09_MAX_STEPS_OVER_LIMIT'
);

echo "SELESAI_SETEMPAT A09\n";
echo "MULA A10\n";

// A10: predecessor sparse 12-kes dikekalkan dan disertakan dalam suite.
$sparseRegression = __DIR__ . '/bigint_karatsuba_sparse_regression.php';
stage56ApiAssert(is_file($sparseRegression), 'A10_SPARSE_PREDECESSOR_EXISTS');
stage56ApiAssert(
    str_contains((string) file_get_contents($sparseRegression), 'kes=12'),
    'A10_SPARSE_PREDECESSOR_12_CASE_MARKER'
);
require_once $sparseRegression;

echo "SELESAI_SETEMPAT A10\n";
$payload = [
    'schema'=>'stage56-split-1',
    'fixture_sha256'=>$fixtureSha,
    'source_commit'=>$sourceCommit,
    'calculation_jdn'=>$calculationJdn,
    'targets'=>$targets,
    'a01'=>$actual,
    'snapshot_target'=>$calculationJdn,
    'a07'=>$snapshotActual,
];
$json = json_encode($payload, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE) . PHP_EOL;
if (file_put_contents($argv[1], $json, LOCK_EX) !== strlen($json)) {
    throw new RuntimeException('QA_SPLIT_ACTUAL_WRITE');
}
echo "LULUS CALON SETEMPAT A01-A10; A01/A07 belum dibandingkan; Stage56_NOT_ACCEPTED\n";
