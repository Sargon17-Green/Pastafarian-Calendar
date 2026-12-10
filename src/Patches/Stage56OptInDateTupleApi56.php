<?php
declare(strict_types=1);

namespace Pastafari\Stage01\Patches;

use InvalidArgumentException;
use Pastafari\Stage01\BootstrapKernel;
use RuntimeException;

/**
 * API Stage56 pilihan masuk yang terikat kepada satu hari pengiraan dan satu
 * set saksi. Asal-usul saksi tidak disahkan oleh kelas ini; pemanggil mesti
 * mengesahkan checkout dan provenance luaran secara berasingan.
 *
 * Tiada perubahan kepada BootstrapKernel atau DateTuplePatch23 lama.
 */
final class Stage56OptInDateTupleApi56
{
    private const MAX_STEPS = 2048;
    private const MAX_TARGETS_PER_BATCH = 9;
    private const YEAR_NUMBERS = [4999, 5000, 5001];
    private const GATE_INDICES = [-12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14];
    private const YEAR_FIELDS = [
        'number', 'openGateIndex', 'closeGateIndex', 'openGateDay', 'closeGateDay',
    ];

    private readonly BootstrapKernel $kernel;
    private readonly int $calculationJdn;
    private readonly string $sourceCommit;
    private readonly array $anchorCandidate;
    private readonly array $trustedAnchor;
    private readonly array $proposedYears;
    private readonly array $canonicalYears;
    private readonly array $trustedYears;
    private readonly array $gateDays;
    private readonly int $maxSteps;

    /**
     * @param array<string,mixed> $anchorCandidate
     * @param array<string,mixed> $trustedAnchor
     * @param array<int,array<string,int>> $proposedYears
     * @param array<int,array<string,int>> $canonicalYears
     * @param array<int,array<string,mixed>> $trustedYears
     * @param array<int,int> $gateDays
     */
    public function __construct(
        BootstrapKernel $kernel,
        int $calculationJdn,
        string $sourceCommit,
        array $anchorCandidate,
        array $trustedAnchor,
        array $proposedYears,
        array $canonicalYears,
        array $trustedYears,
        array $gateDays,
        int $maxSteps = 2048
    ) {
        if (!hash_equals(CanonicalJdnBoundary56::SOURCE_COMMIT, $sourceCommit)) {
            throw new InvalidArgumentException('STAGE56_API_SOURCE_COMMIT');
        }
        if ($maxSteps < 1 || $maxSteps > self::MAX_STEPS) {
            throw new InvalidArgumentException('STAGE56_API_MAX_STEPS');
        }
        CanonicalJdnBoundary56::toPhpJdn($calculationJdn, $sourceCommit);

        $candidateCopy = self::copyArray($anchorCandidate, 'anchor_candidate');
        $trustedAnchorCopy = self::copyArray($trustedAnchor, 'trusted_anchor');
        $proposedCopy = self::normalizeYearMap($proposedYears, 'proposed');
        $canonicalCopy = self::normalizeYearMap($canonicalYears, 'canonical');
        $trustedCopy = self::normalizeTrustedYearMap($trustedYears, $calculationJdn, $sourceCommit);
        $gateCopy = self::normalizeGateMap($gateDays);

        self::validateContext(
            $calculationJdn,
            $sourceCommit,
            $candidateCopy,
            $trustedAnchorCopy,
            $proposedCopy,
            $canonicalCopy,
            $trustedCopy,
            $gateCopy
        );

        $this->kernel = $kernel;
        $this->calculationJdn = $calculationJdn;
        $this->sourceCommit = $sourceCommit;
        $this->anchorCandidate = $candidateCopy;
        $this->trustedAnchor = $trustedAnchorCopy;
        $this->proposedYears = $proposedCopy;
        $this->canonicalYears = $canonicalCopy;
        $this->trustedYears = $trustedCopy;
        $this->gateDays = $gateCopy;
        $this->maxSteps = $maxSteps;
    }

    /** @return array{0:int,1:string,2:int,3:string,4:int} */
    public function calendarDate(int $targetJdn): array
    {
        return $this->calendarDates([$targetJdn])[0];
    }

    /**
     * Binaan struktur dikongsi hanya dalam satu panggilan kelompok.
     * Tiada cache, callback atau saksi mutable disimpan merentas permintaan.
     *
     * @param list<int> $targetJdns
     * @return list<array{0:int,1:string,2:int,3:string,4:int}>
     */
    public function calendarDates(array $targetJdns): array
    {
        if (!array_is_list($targetJdns) || count($targetJdns) < 1 ||
            count($targetJdns) > self::MAX_TARGETS_PER_BATCH) {
            throw new InvalidArgumentException('STAGE56_API_TARGET_BATCH');
        }
        foreach ($targetJdns as $targetJdn) {
            if (!is_int($targetJdn)) {
                throw new InvalidArgumentException('STAGE56_API_TARGET_TYPE');
            }
            CanonicalJdnBoundary56::translatedPair(
                $this->calculationJdn,
                $targetJdn,
                $this->sourceCommit
            );
        }

        $provider = new YearStructureProvider56($this->kernel, $this->sourceCommit);
        $tuplePatch = new DateTuplePatch23();
        $calculationJdn = $this->calculationJdn;
        $sourceCommit = $this->sourceCommit;
        $anchorCandidate = $this->anchorCandidate;
        $trustedAnchor = $this->trustedAnchor;
        $proposedYears = $this->proposedYears;
        $canonicalYears = $this->canonicalYears;
        $trustedYears = $this->trustedYears;
        $gateDays = $this->gateDays;

        $trustedAnchorYearProvider = static function (int $c) use (
            $calculationJdn,
            $trustedAnchor
        ): array {
            if ($c !== $calculationJdn) {
                throw new RuntimeException('STAGE56_API_TRUSTED_ANCHOR_CONTEXT');
            }
            return self::copyArray($trustedAnchor['year'], 'trusted_anchor_year');
        };
        $trustedAnchorEnvelopeProvider = static function (int $c) use (
            $calculationJdn,
            $trustedAnchor
        ): array {
            if ($c !== $calculationJdn) {
                throw new RuntimeException('STAGE56_API_TRUSTED_ANCHOR_CONTEXT');
            }
            return self::copyArray($trustedAnchor, 'trusted_anchor_envelope');
        };
        $trustedYearProvider = static function (int $c, int $yearNumber) use (
            $calculationJdn,
            $trustedYears
        ): array {
            if ($c !== $calculationJdn || !array_key_exists($yearNumber, $trustedYears)) {
                throw new RuntimeException('STAGE56_API_TRUSTED_YEAR_MISSING');
            }
            return self::copyArray($trustedYears[$yearNumber], 'trusted_year_envelope');
        };
        $gateDayProvider = static function (int $index) use ($gateDays): int {
            if (!array_key_exists($index, $gateDays)) {
                throw new InvalidArgumentException('STAGE56_API_GATE_MISSING');
            }
            return $gateDays[$index];
        };
        $proposedNext = static function (array $from) use ($proposedYears): array {
            $number = $from['number'] ?? null;
            if (!is_int($number) || !array_key_exists($number + 1, $proposedYears)) {
                throw new RuntimeException('STAGE56_API_PROPOSED_NEXT_MISSING');
            }
            return self::copyArray($proposedYears[$number + 1], 'proposed_next');
        };
        $proposedPrevious = static function (array $from) use ($proposedYears): array {
            $number = $from['number'] ?? null;
            if (!is_int($number) || !array_key_exists($number - 1, $proposedYears)) {
                throw new RuntimeException('STAGE56_API_PROPOSED_PREVIOUS_MISSING');
            }
            return self::copyArray($proposedYears[$number - 1], 'proposed_previous');
        };
        $canonicalNext = static function (array $from) use ($canonicalYears): array {
            $number = $from['number'] ?? null;
            if (!is_int($number) || !array_key_exists($number + 1, $canonicalYears)) {
                throw new RuntimeException('STAGE56_API_CANONICAL_NEXT_MISSING');
            }
            return self::copyArray($canonicalYears[$number + 1], 'canonical_next');
        };
        $canonicalPrevious = static function (array $from) use ($canonicalYears): array {
            $number = $from['number'] ?? null;
            if (!is_int($number) || !array_key_exists($number - 1, $canonicalYears)) {
                throw new RuntimeException('STAGE56_API_CANONICAL_PREVIOUS_MISSING');
            }
            return self::copyArray($canonicalYears[$number - 1], 'canonical_previous');
        };

        $contextHash = hash('sha256', serialize([
            $calculationJdn,
            $sourceCommit,
            $anchorCandidate,
            $trustedAnchor,
            $proposedYears,
            $canonicalYears,
            $trustedYears,
            $gateDays,
        ]));
        $structureCache = [];
        $yearStructureProvider = static function (array $year) use (
            $provider,
            $calculationJdn,
            $anchorCandidate,
            $trustedAnchorEnvelopeProvider,
            $trustedYearProvider,
            $gateDayProvider,
            $gateDays,
            $contextHash,
            &$structureCache
        ): array {
            $key = hash('sha256', $contextHash . serialize($year));
            if (array_key_exists($key, $structureCache)) {
                return self::copyArray($structureCache[$key], 'cached_structure');
            }
            $structure = $provider->buildVerified(
                $calculationJdn,
                $anchorCandidate,
                $trustedAnchorEnvelopeProvider,
                $year,
                $trustedYearProvider,
                $gateDayProvider
            );
            Stage56YearStructureValidator56::validate($year, $structure, $gateDays);
            $structureCache[$key] = self::copyArray($structure, 'structure_cache');
            return self::copyArray($structure, 'structure_result');
        };

        $results = [];
        foreach ($targetJdns as $targetJdn) {
            $results[] = $tuplePatch->calendarDate(
                $this->kernel,
                $this->calculationJdn,
                $targetJdn,
                $this->anchorCandidate['year'],
                $proposedNext,
                $proposedPrevious,
                $gateDayProvider,
                $trustedAnchorYearProvider,
                $canonicalNext,
                $canonicalPrevious,
                $yearStructureProvider,
                $this->maxSteps
            );
        }
        return $results;
    }

    /** @param array<string,mixed> $candidate @param array<string,mixed> $trusted */
    private static function validateContext(
        int $calculationJdn,
        string $sourceCommit,
        array $candidate,
        array $trusted,
        array $proposedYears,
        array $canonicalYears,
        array $trustedYears,
        array $gateDays
    ): void {
        $binder = new ContextualYear5000Anchor56();
        $binder->bind($calculationJdn, $candidate, static fn(int $ignored): array => $trusted);
        if (($candidate['source_commit'] ?? null) !== $sourceCommit ||
            ($trusted['source_commit'] ?? null) !== $sourceCommit) {
            throw new InvalidArgumentException('STAGE56_API_ANCHOR_SOURCE');
        }
        $keys = array_keys($proposedYears);
        $canonicalKeys = array_keys($canonicalYears);
        $trustedKeys = array_keys($trustedYears);
        sort($keys, SORT_NUMERIC);
        sort($canonicalKeys, SORT_NUMERIC);
        sort($trustedKeys, SORT_NUMERIC);
        if ($keys !== $canonicalKeys || $keys !== $trustedKeys ||
            !array_key_exists(5000, $proposedYears)) {
            throw new InvalidArgumentException('STAGE56_API_YEAR_MAP_KEYS');
        }

        foreach ($keys as $number) {
            $proposed = $proposedYears[$number];
            $canonical = $canonicalYears[$number];
            $witness = $trustedYears[$number];
            if (($witness['calculation_jdn'] ?? null) !== $calculationJdn ||
                ($witness['source_commit'] ?? null) !== $sourceCommit ||
                !is_array($witness['year'] ?? null)) {
                throw new InvalidArgumentException('STAGE56_API_YEAR_WITNESS_CONTEXT');
            }
            self::requireSameYear($canonical, $witness['year'], 'STAGE56_API_TRUSTED_YEAR_MISMATCH');
            Stage56YearStructureValidator56::validateGatePositions($proposed, $gateDays);
            Stage56YearStructureValidator56::validateGatePositions($canonical, $gateDays);
        }
        self::requireSameYear($candidate['year'], $proposedYears[5000], 'STAGE56_API_CANDIDATE_YEAR_MISMATCH');
        self::requireSameYear($trusted['year'], $canonicalYears[5000], 'STAGE56_API_TRUSTED_ANCHOR_MISMATCH');
        self::requireSameYear($trusted['year'], $trustedYears[5000]['year'], 'STAGE56_API_TRUSTED_ANCHOR_YEAR_MISMATCH');
    }

    /** @param array<string,mixed> $map @return array<int,array<string,int>> */
    private static function normalizeYearMap(array $map, string $role): array
    {
        if (count($map) !== 3) {
            throw new InvalidArgumentException('STAGE56_API_' . strtoupper($role) . '_YEAR_COUNT');
        }
        $copy = self::copyArray($map, $role . '_map');
        if ($copy === []) {
            throw new InvalidArgumentException('STAGE56_API_' . strtoupper($role) . '_MAP_EMPTY');
        }
        foreach ($copy as $number => $year) {
            if (!is_int($number) || !is_array($year) ||
                ($year['number'] ?? null) !== $number) {
                throw new InvalidArgumentException('STAGE56_API_' . strtoupper($role) . '_MAP_KEY');
            }
            Stage56YearStructureValidator56::validateYearRecord($year);
        }
        ksort($copy, SORT_NUMERIC);
        if (array_keys($copy) !== self::YEAR_NUMBERS) {
            throw new InvalidArgumentException('STAGE56_API_' . strtoupper($role) . '_YEAR_ENVELOPE');
        }
        return $copy;
    }

    /** @param array<int,array<string,mixed>> $map @return array<int,array<string,mixed>> */
    private static function normalizeTrustedYearMap(array $map, int $calculationJdn, string $sourceCommit): array
    {
        if (count($map) !== 3) {
            throw new InvalidArgumentException('STAGE56_API_TRUSTED_YEAR_COUNT');
        }
        $copy = self::copyArray($map, 'trusted_year_map');
        if ($copy === []) {
            throw new InvalidArgumentException('STAGE56_API_TRUSTED_MAP_EMPTY');
        }
        foreach ($copy as $number => $envelope) {
            if (!is_int($number) || !is_array($envelope) ||
                ($envelope['calculation_jdn'] ?? null) !== $calculationJdn ||
                ($envelope['source_commit'] ?? null) !== $sourceCommit ||
                !is_array($envelope['year'] ?? null) ||
                ($envelope['year']['number'] ?? null) !== $number) {
                throw new InvalidArgumentException('STAGE56_API_TRUSTED_MAP_CONTEXT');
            }
            Stage56YearStructureValidator56::validateYearRecord($envelope['year']);
        }
        ksort($copy, SORT_NUMERIC);
        if (array_keys($copy) !== self::YEAR_NUMBERS) {
            throw new InvalidArgumentException('STAGE56_API_TRUSTED_YEAR_ENVELOPE');
        }
        return $copy;
    }

    /** @param array<int,int> $gateDays @return array<int,int> */
    private static function normalizeGateMap(array $gateDays): array
    {
        if (count($gateDays) !== 27) {
            throw new InvalidArgumentException('STAGE56_API_GATE_COUNT');
        }
        $copy = self::copyArray($gateDays, 'gate_map');
        foreach ($copy as $index => $day) {
            if (!is_int($index) || !is_int($day)) {
                throw new InvalidArgumentException('STAGE56_API_GATE_MAP_TYPE');
            }
        }
        ksort($copy, SORT_NUMERIC);
        if (array_keys($copy) !== self::GATE_INDICES) {
            throw new InvalidArgumentException('STAGE56_API_GATE_ENVELOPE');
        }
        return $copy;
    }

    /** @param array<string,mixed> $left @param array<string,mixed> $right */
    private static function requireSameYear(array $left, array $right, string $error): void
    {
        foreach (self::YEAR_FIELDS as $field) {
            if (($left[$field] ?? null) !== ($right[$field] ?? null)) {
                throw new InvalidArgumentException($error . '_' . $field);
            }
        }
    }

    /**
     * Salinan rekursif data sahaja; callable, objek, resource dan float ditolak.
     * Ini mengelakkan instance menyimpan saksi atau closure mutable pemanggil.
     */
    private static function copyArray(array $value, string $role, int $depth = 0): array
    {
        if ($depth > 16) {
            throw new InvalidArgumentException('STAGE56_API_' . strtoupper($role) . '_DEPTH');
        }
        $copy = [];
        foreach ($value as $key => $item) {
            if (!is_int($key) && !is_string($key)) {
                throw new InvalidArgumentException('STAGE56_API_' . strtoupper($role) . '_KEY');
            }
            if (is_array($item)) {
                $copy[$key] = self::copyArray($item, $role, $depth + 1);
            } elseif (is_int($item) || is_string($item) || is_bool($item) || $item === null) {
                $copy[$key] = $item;
            } else {
                throw new InvalidArgumentException('STAGE56_API_' . strtoupper($role) . '_VALUE');
            }
        }
        return $copy;
    }
}
