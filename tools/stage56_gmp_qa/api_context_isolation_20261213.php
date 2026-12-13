<?php
declare(strict_types=1);

namespace {
    $root = dirname(__DIR__, 2);
    require_once $root . '/tests/bootstrap.php';
    require_once $root . '/src/Patches/CanonicalJdnBoundary56.php';
    require_once $root . '/src/Patches/ContextualYear5000Anchor56.php';
    require_once $root . '/src/Patches/Stage56YearStructureValidator56.php';
}

namespace Pastafari\Stage01\Patches {
    use Pastafari\Stage01\BootstrapKernel;
    use RuntimeException;

    /**
     * Pengganti pembekal khusus ujian. Kelas API sebenar dimuatkan tanpa
     * memuatkan YearStructureProvider56 pengeluaran.
     */
    final class YearStructureProvider56
    {
        private static array $structures = [];
        private static array $calls = [];
        private static ?array $failureOnce = null;
        private static array $overrides = [];

        public function __construct(
            private readonly BootstrapKernel $kernel,
            private readonly ?string $sourceCommit = null
        ) {}

        public static function configure(array $structures): void
        {
            self::$structures = $structures;
            self::$calls = [];
            self::$failureOnce = null;
            self::$overrides = [];
        }

        public static function resetCalls(): void
        {
            self::$calls = [];
        }

        public static function callsFor(int $calculationJdn): array
        {
            $calls = self::$calls[$calculationJdn] ?? [];
            ksort($calls, SORT_NUMERIC);
            return $calls;
        }

        public static function armFailureOnce(int $calculationJdn, int $year): void
        {
            self::$failureOnce = ['calculation_jdn' => $calculationJdn, 'year' => $year];
        }

        public static function overrideStructure(int $calculationJdn, int $year, array $structure): void
        {
            self::$overrides[$calculationJdn][$year] = $structure;
        }

        public static function clearOverrides(): void
        {
            self::$overrides = [];
        }

        public function buildVerified(
            int $calculationJdn,
            array $anchorCandidate,
            callable $trustedAnchor,
            array $year,
            callable $trustedYear,
            callable $gateDay,
            ?callable $profile = null
        ): array {
            $yearNumber = $year['number'] ?? null;
            if (!is_int($yearNumber)) {
                throw new RuntimeException('API_TEST_PROVIDER_YEAR');
            }
            self::$calls[$calculationJdn][$yearNumber] =
                (self::$calls[$calculationJdn][$yearNumber] ?? 0) + 1;

            $anchorEnvelope = $trustedAnchor($calculationJdn);
            if (!is_array($anchorEnvelope)) {
                throw new RuntimeException('API_TEST_PROVIDER_ANCHOR_ENVELOPE');
            }
            $anchor = (new ContextualYear5000Anchor56())->bind(
                $calculationJdn,
                $anchorCandidate,
                static fn(int $ignored): array => $anchorEnvelope
            );

            if ($this->sourceCommit === null ||
                ($anchorCandidate['source_commit'] ?? null) !== $this->sourceCommit ||
                ($anchorEnvelope['source_commit'] ?? null) !== $this->sourceCommit ||
                ($anchorEnvelope['calculation_jdn'] ?? null) !== $calculationJdn) {
                throw new RuntimeException('API_TEST_PROVIDER_SOURCE_CONTEXT');
            }

            $witness = $trustedYear($calculationJdn, $yearNumber);
            if (!is_array($witness) ||
                ($witness['calculation_jdn'] ?? null) !== $calculationJdn ||
                ($witness['source_commit'] ?? null) !== $this->sourceCommit ||
                !is_array($witness['year'] ?? null)) {
                throw new RuntimeException('API_TEST_PROVIDER_YEAR_WITNESS');
            }

            foreach (['number', 'openGateIndex', 'closeGateIndex', 'openGateDay', 'closeGateDay'] as $field) {
                if (($year[$field] ?? null) !== ($witness['year'][$field] ?? null)) {
                    throw new RuntimeException('API_TEST_PROVIDER_YEAR_MISMATCH_' . $field);
                }
                if ($yearNumber === 5000 && ($year[$field] ?? null) !== ($anchor[$field] ?? null)) {
                    throw new RuntimeException('API_TEST_PROVIDER_ANCHOR_MISMATCH_' . $field);
                }
            }
            if ($yearNumber === 4999 &&
                ($year['closeGateIndex'] !== $anchor['openGateIndex'] ||
                 $year['closeGateDay'] !== $anchor['openGateDay'])) {
                throw new RuntimeException('API_TEST_PROVIDER_PREVIOUS_ADJACENCY');
            }
            if ($yearNumber === 5001 &&
                ($year['openGateIndex'] !== $anchor['closeGateIndex'] ||
                 $year['openGateDay'] !== $anchor['closeGateDay'])) {
                throw new RuntimeException('API_TEST_PROVIDER_NEXT_ADJACENCY');
            }

            $gateDay($year['openGateIndex']);
            $gateDay($year['closeGateIndex']);

            if (self::$failureOnce !== null &&
                self::$failureOnce['calculation_jdn'] === $calculationJdn &&
                self::$failureOnce['year'] === $yearNumber) {
                self::$failureOnce = null;
                throw new RuntimeException('API_TEST_PROVIDER_FAIL_ONCE');
            }

            $structure = self::$overrides[$calculationJdn][$yearNumber]
                ?? self::$structures[$calculationJdn][$yearNumber]
                ?? null;
            if (!is_array($structure)) {
                throw new RuntimeException('API_TEST_PROVIDER_FROZEN_STRUCTURE_MISSING');
            }
            return $structure;
        }
    }
}

namespace {
    use Pastafari\Stage01\BootstrapKernel;
    use Pastafari\Stage01\SourceLanguageCatalog;
    use Pastafari\Stage01\Patches\CanonicalJdnBoundary56;
    use Pastafari\Stage01\Patches\Stage56OptInDateTupleApi56;
    use Pastafari\Stage01\Patches\Stage56YearStructureValidator56;
    use Pastafari\Stage01\Patches\YearStructureProvider56;

    $root = dirname(__DIR__, 2);
    require_once $root . '/src/Patches/Stage56OptInDateTupleApi56.php';

    function requireSameValue(mixed $expected, mixed $actual, string $label): void
    {
        if ($expected !== $actual) {
            throw new RuntimeException(
                'API_TEST_ASSERT_' . $label .
                '_EXPECTED_' . json_encode($expected, JSON_UNESCAPED_SLASHES) .
                '_ACTUAL_' . json_encode($actual, JSON_UNESCAPED_SLASHES)
            );
        }
    }

    function requireError(callable $action, string $expected, string $label): string
    {
        try {
            $action();
        } catch (Throwable $error) {
            if ($error->getMessage() !== $expected) {
                throw new RuntimeException(
                    'API_TEST_ERROR_' . $label . '_EXPECTED_' . $expected .
                    '_ACTUAL_' . $error->getMessage(),
                    0,
                    $error
                );
            }
            return $error->getMessage();
        }
        throw new RuntimeException('API_TEST_ERROR_NOT_RAISED_' . $label);
    }

    function buildFrozenStructure(array $year, array $gateDays, int $variant): array
    {
        $cutletCount = 6;
        $gapCount = $year['closeGateIndex'] - $year['openGateIndex'];
        $baseGaps = intdiv($gapCount, $cutletCount);
        $gapRemainder = $gapCount % $cutletCount;
        $partition = array_fill(0, $cutletCount, $baseGaps);
        for ($i = 0; $i < $gapRemainder; ++$i) {
            $slot = $variant === 1 ? $i : ($cutletCount - 1 - $i);
            ++$partition[$slot];
        }

        $cutletNames = range(1, $cutletCount);
        if ($variant === 2) {
            $cutletNames = array_merge(array_slice($cutletNames, 1), array_slice($cutletNames, 0, 1));
        }

        $cutlets = [];
        $cursor = $year['openGateIndex'];
        foreach ($partition as $position => $gaps) {
            $next = $cursor + $gaps;
            $cutlets[] = [
                'openGateIndex' => $cursor,
                'closeGateIndex' => $next,
                'canonicalIndex' => $cutletNames[$position],
                'firstDay' => $gateDays[$cursor] + 1,
                'lastDay' => $gateDays[$next],
            ];
            $cursor = $next;
        }

        $days = $year['closeGateDay'] - $year['openGateDay'];
        $monthCount = max(3, intdiv($days + 122, 123));
        $baseLength = intdiv($days, $monthCount);
        $lengthRemainder = $days % $monthCount;
        $monthLengths = array_fill(0, $monthCount, $baseLength);
        for ($i = 0; $i < $lengthRemainder; ++$i) {
            $slot = $variant === 1 ? $i : ($monthCount - 1 - $i);
            ++$monthLengths[$slot];
        }

        $monthNames = range(1, $monthCount);
        if ($variant === 2) {
            $monthNames = array_merge(array_slice($monthNames, 1), array_slice($monthNames, 0, 1));
        }

        $monthWeaving = [];
        foreach ($monthLengths as $position => $length) {
            for ($i = 0; $i < $length; ++$i) {
                $monthWeaving[] = $position + 1;
            }
        }

        return [
            'cutletCount' => $cutletCount,
            'cutletPartition' => $partition,
            'cutletNameIndices' => $cutletNames,
            'cutlets' => $cutlets,
            'monthCount' => $monthCount,
            'monthLengths' => $monthLengths,
            'monthNameIndices' => $monthNames,
            'monthWeaving' => $monthWeaving,
        ];
    }

    function frozenTuple(array $context, int $target, array $structures): array
    {
        $year = null;
        foreach ($context['years'] as $candidate) {
            if ($target > $candidate['openGateDay'] && $target <= $candidate['closeGateDay']) {
                $year = $candidate;
                break;
            }
        }
        if ($year === null) {
            throw new RuntimeException('API_TEST_ORACLE_TARGET_YEAR');
        }

        $calculationJdn = $context['calculation_jdn'];
        $structure = $structures[$calculationJdn][$year['number']];
        $chosenCutlet = null;
        foreach ($structure['cutlets'] as $cutlet) {
            if ($target >= $cutlet['firstDay'] && $target <= $cutlet['lastDay']) {
                $chosenCutlet = $cutlet;
                break;
            }
        }
        if ($chosenCutlet === null) {
            throw new RuntimeException('API_TEST_ORACLE_CUTLET');
        }

        $offset = $target - $year['openGateDay'] - 1;
        $monthId = $structure['monthWeaving'][$offset] ?? null;
        if (!is_int($monthId)) {
            throw new RuntimeException('API_TEST_ORACLE_MONTH');
        }
        $monthDay = 0;
        for ($i = 0; $i <= $offset; ++$i) {
            if ($structure['monthWeaving'][$i] === $monthId) {
                ++$monthDay;
            }
        }

        $cutletNames = SourceLanguageCatalog::cutlets();
        $monthNames = SourceLanguageCatalog::months();
        return [
            $year['number'],
            $cutletNames[$chosenCutlet['canonicalIndex']],
            $target - $chosenCutlet['firstDay'] + 1,
            $monthNames[$structure['monthNameIndices'][$monthId - 1]],
            $monthDay,
        ];
    }

    function chooseOverlappingTargets(array $contextA, array $contextB, array $structures): array
    {
        $targets = [];
        foreach ([4999, 5000, 5001] as $yearNumber) {
            $yearA = $contextA['years'][$yearNumber];
            $yearB = $contextB['years'][$yearNumber];
            $lower = max($yearA['openGateDay'], $yearB['openGateDay']) + 1;
            $upper = min($yearA['closeGateDay'], $yearB['closeGateDay']);
            $step = max(1, intdiv($upper - $lower, 160));
            $found = [];
            for ($candidate = $lower; $candidate <= $upper && count($found) < 3; $candidate += $step) {
                $tupleA = frozenTuple($contextA, $candidate, $structures);
                $tupleB = frozenTuple($contextB, $candidate, $structures);
                if ($tupleA !== $tupleB) {
                    $found[] = $candidate;
                }
            }
            if (count($found) < 3) {
                for ($candidate = $lower; $candidate <= $upper && count($found) < 3; ++$candidate) {
                    $tupleA = frozenTuple($contextA, $candidate, $structures);
                    $tupleB = frozenTuple($contextB, $candidate, $structures);
                    if ($tupleA !== $tupleB && !in_array($candidate, $found, true)) {
                        $found[] = $candidate;
                    }
                }
            }
            if (count($found) !== 3) {
                throw new RuntimeException('API_TEST_OVERLAP_TARGETS_' . $yearNumber);
            }
            array_push($targets, ...$found);
        }
        sort($targets, SORT_NUMERIC);
        if (count($targets) !== 9) {
            throw new RuntimeException('API_TEST_TARGET_COUNT');
        }
        return $targets;
    }

    function apiForContext(
        array $context,
        array $fixture,
        BootstrapKernel $kernel,
        ?array $trustedOverride = null
    ): Stage56OptInDateTupleApi56 {
        $calculationJdn = $context['calculation_jdn'];
        $years = $context['years'];
        $trustedYears = [];
        foreach ($years as $number => $year) {
            $trustedYears[$number] = [
                'calculation_jdn' => $calculationJdn,
                'source_commit' => $fixture['source_scroll_commit'],
                'year' => $year,
            ];
        }
        if ($trustedOverride !== null) {
            $trustedYears = $trustedOverride;
        }
        $anchor = [
            'calculation_jdn' => $calculationJdn,
            'source_commit' => $fixture['source_scroll_commit'],
            'year' => $years[5000],
        ];
        return new Stage56OptInDateTupleApi56(
            $kernel,
            $calculationJdn,
            $fixture['source_scroll_commit'],
            $anchor,
            $anchor,
            $years,
            $years,
            $trustedYears,
            $fixture['gate_positions'],
            2048
        );
    }

    function requireOneLoadPerYear(int $context, int $otherContext, string $label): array
    {
        $expected = [4999 => 1, 5000 => 1, 5001 => 1];
        $actual = YearStructureProvider56::callsFor($context);
        requireSameValue($expected, $actual, $label . '_CALLS');
        requireSameValue([], YearStructureProvider56::callsFor($otherContext), $label . '_OTHER_CONTEXT');
        return $actual;
    }

    $started = microtime(true);
    $fixturePath = $root . '/qa/fixtures/php_api_context_isolation_20261213.json';
    $fixtureRaw = file_get_contents($fixturePath);
    if (!is_string($fixtureRaw)) {
        throw new RuntimeException('API_TEST_FIXTURE_READ');
    }
    $fixture = json_decode($fixtureRaw, true, 512, JSON_THROW_ON_ERROR);

    requireSameValue('PC-BRANCH-PHP-MALAY', $fixture['project_id'], 'PROJECT_ID');
    requireSameValue(
        'TEST_ONLY_CONTEXT_ENVELOPES_SYNTHETIC_STRUCTURES_NOT_ACCEPTANCE',
        $fixture['status'],
        'FIXTURE_STATUS'
    );
    requireSameValue(CanonicalJdnBoundary56::SOURCE_COMMIT, $fixture['source_scroll_commit'], 'SOURCE_COMMIT');
    requireSameValue('fcaf1674d2c4125b6794fd37312f68d11aa2a8dd', $fixture['source_php_commit'], 'PHP_SOURCE_COMMIT');
    requireSameValue('a5a5ff7c5224b736d11e4046a516c017f9dd7805', $fixture['api_blob_sha1'], 'API_BLOB_SHA');

    $gateDays = $fixture['gate_positions'];
    ksort($gateDays, SORT_NUMERIC);
    requireSameValue(range(-12, 14), array_keys($gateDays), 'FIXED_GATE_RANGE');
    requireSameValue(27, count($gateDays), 'FIXED_GATE_COUNT');

    $contexts = $fixture['contexts'];
    $contextA = $contexts[0];
    $contextB = $contexts[1];
    $cA = $contextA['calculation_jdn'];
    $cB = $contextB['calculation_jdn'];
    requireSameValue(-13333902, $cA, 'CONTEXT_A');
    requireSameValue(-13333901, $cB, 'CONTEXT_B');

    foreach ($contexts as $context) {
        foreach ($context['saksi_gate_positions'] as $index => $day) {
            requireSameValue($day, $gateDays[$index] ?? null, 'SAKSI_GATE_' . $context['calculation_jdn'] . '_' . $index);
        }
    }

    $structures = [];
    foreach ([[$contextA, 1], [$contextB, 2]] as [$context, $variant]) {
        $calculationJdn = $context['calculation_jdn'];
        foreach ($context['years'] as $yearNumber => $year) {
            $structure = buildFrozenStructure($year, $gateDays, $variant);
            Stage56YearStructureValidator56::validate($year, $structure, $gateDays);
            $structures[$calculationJdn][$yearNumber] = $structure;
        }
    }
    YearStructureProvider56::configure($structures);

    $structureHashes = [];
    foreach ($structures as $calculationJdn => $yearStructures) {
        foreach ($yearStructures as $yearNumber => $structure) {
            $structureHashes[(string)$calculationJdn][(string)$yearNumber] =
                hash('sha256', json_encode($structure, JSON_THROW_ON_ERROR));
        }
    }

    $targets = chooseOverlappingTargets($contextA, $contextB, $structures);
    $expectedA = array_map(
        static fn(int $target): array => frozenTuple($contextA, $target, $structures),
        $targets
    );
    $expectedB = array_map(
        static fn(int $target): array => frozenTuple($contextB, $target, $structures),
        $targets
    );
    $distinct = 0;
    foreach ($expectedA as $index => $tuple) {
        if ($tuple !== $expectedB[$index]) {
            ++$distinct;
        }
    }
    requireSameValue(9, $distinct, 'NINE_DISTINCT_TARGETS');

    $kernel = new BootstrapKernel();
    $apiA = apiForContext($contextA, $fixture, $kernel);
    $apiB = apiForContext($contextB, $fixture, $kernel);

    $successfulBatches = 0;
    $batchCalls = [];

    YearStructureProvider56::resetCalls();
    $aThenB_A = $apiA->calendarDates($targets);
    requireSameValue($expectedA, $aThenB_A, 'A_THEN_B_A_OUTPUT');
    $batchCalls['A_THEN_B_A'] = requireOneLoadPerYear($cA, $cB, 'A_THEN_B_A');
    ++$successfulBatches;

    YearStructureProvider56::resetCalls();
    $aThenB_B = $apiB->calendarDates($targets);
    requireSameValue($expectedB, $aThenB_B, 'A_THEN_B_B_OUTPUT');
    $batchCalls['A_THEN_B_B'] = requireOneLoadPerYear($cB, $cA, 'A_THEN_B_B');
    ++$successfulBatches;

    YearStructureProvider56::resetCalls();
    $bThenA_B = $apiB->calendarDates($targets);
    requireSameValue($expectedB, $bThenA_B, 'B_THEN_A_B_OUTPUT');
    $batchCalls['B_THEN_A_B'] = requireOneLoadPerYear($cB, $cA, 'B_THEN_A_B');
    ++$successfulBatches;

    YearStructureProvider56::resetCalls();
    $bThenA_A = $apiA->calendarDates($targets);
    requireSameValue($expectedA, $bThenA_A, 'B_THEN_A_A_OUTPUT');
    $batchCalls['B_THEN_A_A'] = requireOneLoadPerYear($cA, $cB, 'B_THEN_A_A');
    ++$successfulBatches;

    requireSameValue($aThenB_A, $bThenA_A, 'A_ORDER_INDEPENDENCE');
    requireSameValue($aThenB_B, $bThenA_B, 'B_ORDER_INDEPENDENCE');

    $trustedB = [];
    foreach ($contextB['years'] as $number => $year) {
        $trustedB[$number] = [
            'calculation_jdn' => $cB,
            'source_commit' => $fixture['source_scroll_commit'],
            'year' => $year,
        ];
    }
    $crossWitnessError = requireError(
        static fn() => apiForContext($contextA, $fixture, $kernel, $trustedB),
        'STAGE56_API_TRUSTED_MAP_CONTEXT',
        'CROSS_CONTEXT_WITNESS'
    );

    YearStructureProvider56::resetCalls();
    YearStructureProvider56::overrideStructure($cA, 4999, $structures[$cB][4999]);
    $crossStructureError = requireError(
        static fn() => $apiA->calendarDates($targets),
        'STAGE56_API_CUTLET_GATE_OR_NAME_MISMATCH',
        'CROSS_CONTEXT_STRUCTURE'
    );
    YearStructureProvider56::clearOverrides();

    YearStructureProvider56::resetCalls();
    $crossStructureRecovery = $apiA->calendarDates($targets);
    requireSameValue($expectedA, $crossStructureRecovery, 'CROSS_STRUCTURE_RECOVERY');
    $batchCalls['CROSS_STRUCTURE_RECOVERY_A'] = requireOneLoadPerYear(
        $cA,
        $cB,
        'CROSS_STRUCTURE_RECOVERY_A'
    );
    ++$successfulBatches;

    YearStructureProvider56::resetCalls();
    YearStructureProvider56::armFailureOnce($cA, 5000);
    $partialFailureError = requireError(
        static fn() => $apiA->calendarDates($targets),
        'API_TEST_PROVIDER_FAIL_ONCE',
        'PARTIAL_GROUP_FAILURE'
    );
    $partialCalls = YearStructureProvider56::callsFor($cA);
    requireSameValue([4999 => 1, 5000 => 1], $partialCalls, 'PARTIAL_FAILURE_CALLS');

    YearStructureProvider56::resetCalls();
    $partialFailureRecovery = $apiA->calendarDates($targets);
    requireSameValue($expectedA, $partialFailureRecovery, 'PARTIAL_FAILURE_RECOVERY');
    $batchCalls['PARTIAL_FAILURE_RECOVERY_A'] = requireOneLoadPerYear(
        $cA,
        $cB,
        'PARTIAL_FAILURE_RECOVERY_A'
    );
    ++$successfulBatches;

    YearStructureProvider56::resetCalls();
    $batchLimitError = requireError(
        static fn() => $apiA->calendarDates(array_merge($targets, [$targets[0]])),
        'STAGE56_API_TARGET_BATCH',
        'TEN_TARGETS'
    );
    requireSameValue([], YearStructureProvider56::callsFor($cA), 'TEN_TARGETS_NO_PROVIDER_CALLS');

    $outOfRange = $fixture['out_of_range_context'];
    $outOfRangeError = requireError(
        static fn() => apiForContext($outOfRange, $fixture, $kernel),
        'STAGE56_API_GATE_MISSING_OR_TYPE',
        'OUT_OF_RANGE_CONTEXT'
    );

    $reflection = new ReflectionClass(Stage56OptInDateTupleApi56::class);
    $propertyNames = array_map(
        static fn($property): string => $property->getName(),
        $reflection->getProperties()
    );
    sort($propertyNames);
    $expectedProperties = [
        'kernel', 'calculationJdn', 'sourceCommit', 'anchorCandidate', 'trustedAnchor',
        'proposedYears', 'canonicalYears', 'trustedYears', 'gateDays', 'maxSteps',
    ];
    sort($expectedProperties);
    requireSameValue($expectedProperties, $propertyNames, 'API_PROPERTY_SET');

    $providerFile = realpath((new ReflectionClass(YearStructureProvider56::class))->getFileName() ?: '');
    requireSameValue(realpath(__FILE__), $providerFile, 'TEST_PROVIDER_REPLACEMENT');
    $realProviderIncluded = false;
    foreach (get_included_files() as $includedFile) {
        if (str_ends_with(str_replace('\\', '/', $includedFile), '/src/Patches/YearStructureProvider56.php')) {
            $realProviderIncluded = true;
        }
    }
    requireSameValue(false, $realProviderIncluded, 'REAL_PROVIDER_NOT_LOADED');

    $tupleCount = $successfulBatches * count($targets);
    $elapsed = microtime(true) - $started;
    $result = [
        'project_id' => $fixture['project_id'],
        'stage' => 'API_CONTEXT_ISOLATION',
        'status' => 'PASS_API_CONTEXT_ISOLATION_ONLY_NOT_STAGE56_ACCEPTANCE',
        'stage56_accepted' => false,
        'source_scroll_commit' => $fixture['source_scroll_commit'],
        'source_php_commit' => $fixture['source_php_commit'],
        'api_blob_sha1' => $fixture['api_blob_sha1'],
        'fixture_sha256' => hash_file('sha256', $fixturePath),
        'fixture_provenance' => $fixture['provenance'],
        'contexts' => [$cA, $cB],
        'targets' => $targets,
        'target_count' => count($targets),
        'batches_successful' => $successfulBatches,
        'tuple_count' => $tupleCount,
        'component_count' => $tupleCount * 5,
        'same_target_distinct' => $distinct,
        'order_checks' => ['A_THEN_B' => true, 'B_THEN_A' => true],
        'tuple_sebenar' => [
            $aThenB_A, $aThenB_B, $bThenA_B, $bThenA_A,
            $crossStructureRecovery, $partialFailureRecovery,
        ],
        'provider_calls_per_batch' => $batchCalls,
        'cross_context_witness_rejected' => $crossWitnessError,
        'cross_context_structure_rejected' => $crossStructureError,
        'cross_structure_recovery' => true,
        'partial_failure_rejected' => $partialFailureError,
        'partial_calls_before_failure' => $partialCalls,
        'partial_failure_recovery' => true,
        'batch_limit_rejected' => $batchLimitError,
        'batch_limit_no_provider_calls' => true,
        'out_of_range_context_rejected' => $outOfRangeError,
        'api_properties' => $propertyNames,
        'provider_class_replaced' => true,
        'provider_class_file' => $providerFile,
        'real_provider_loaded' => false,
        'structure_origin' => 'SYNTHETIC_VALIDATOR_ONLY',
        'structure_hashes' => $structureHashes,
        'php_version' => PHP_VERSION,
        'php_int_size' => PHP_INT_SIZE,
        'memory_limit' => ini_get('memory_limit'),
        'peak_memory_bytes' => memory_get_peak_usage(true),
        'elapsed_seconds' => round($elapsed, 6),
    ];
    echo json_encode($result, JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR) . PHP_EOL;
}
