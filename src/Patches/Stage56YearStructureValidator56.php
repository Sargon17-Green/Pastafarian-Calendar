<?php
declare(strict_types=1);

namespace Pastafari\Stage01\Patches;

use InvalidArgumentException;
use Pastafari\Stage01\SourceLanguageCatalog;

/**
 * Pengesah struktur Stage56 yang digunakan hanya oleh laluan opt-in.
 * Ia tidak mengubah atau menggantikan pemasangan PATCH23 sedia ada.
 */
final class Stage56YearStructureValidator56
{
    private const YEAR_FIELDS = [
        'number', 'openGateIndex', 'closeGateIndex', 'openGateDay', 'closeGateDay',
    ];

    /** @param array<string,mixed> $year */
    public static function validateYearRecord(array $year): void
    {
        foreach (self::YEAR_FIELDS as $field) {
            if (!array_key_exists($field, $year) || !is_int($year[$field])) {
                throw new InvalidArgumentException('STAGE56_API_YEAR_FIELD_' . $field);
            }
        }
        $gaps = $year['closeGateIndex'] - $year['openGateIndex'];
        $days = $year['closeGateDay'] - $year['openGateDay'];
        if ($year['number'] < 1 || !is_int($gaps) || !is_int($days) ||
            $gaps < 6 || $gaps > 137 || $days < 252 || $days > 5778 ||
            $year['closeGateIndex'] === PHP_INT_MAX) {
            throw new InvalidArgumentException('STAGE56_API_YEAR_INTERVAL');
        }
    }

    /** @param array<string,mixed> $year @param array<int,int> $gateDays */
    public static function validateGatePositions(array $year, array $gateDays): void
    {
        self::validateYearRecord($year);
        $openIndex = $year['openGateIndex'];
        $closeIndex = $year['closeGateIndex'];
        $previous = null;
        for ($index = $openIndex; $index <= $closeIndex; ++$index) {
            if (!array_key_exists($index, $gateDays) || !is_int($gateDays[$index])) {
                throw new InvalidArgumentException('STAGE56_API_GATE_MISSING_OR_TYPE');
            }
            $day = $gateDays[$index];
            if ($previous !== null) {
                $distance = $day - $previous;
                if (!is_int($distance) || $distance < 42 || $distance > 963) {
                    throw new InvalidArgumentException('STAGE56_API_GATE_DISTANCE');
                }
            }
            $previous = $day;
        }
        if ($gateDays[$openIndex] !== $year['openGateDay'] ||
            $gateDays[$closeIndex] !== $year['closeGateDay']) {
            throw new InvalidArgumentException('STAGE56_API_GATE_ENDPOINTS');
        }
    }

    /** @param array<string,mixed> $year @param array<string,mixed> $structure @param array<int,int> $gateDays */
    public static function validateCutlets(array $year, array $structure, array $gateDays): void
    {
        self::validateYearRecord($year);
        $count = $structure['cutletCount'] ?? null;
        $partition = $structure['cutletPartition'] ?? null;
        $nameIndices = $structure['cutletNameIndices'] ?? null;
        $cutlets = $structure['cutlets'] ?? null;
        if (!is_int($count) || $count < 6 || $count > 17 ||
            !is_array($partition) || !array_is_list($partition) || count($partition) !== $count ||
            !is_array($nameIndices) || !array_is_list($nameIndices) || count($nameIndices) !== $count ||
            !is_array($cutlets) || !array_is_list($cutlets) || count($cutlets) !== $count) {
            throw new InvalidArgumentException('STAGE56_API_CUTLET_SHAPE');
        }

        $knownNames = SourceLanguageCatalog::cutlets();
        $seenNames = [];
        $partitionTotal = 0;
        foreach ($partition as $gaps) {
            if (!is_int($gaps) || $gaps < 1) {
                throw new InvalidArgumentException('STAGE56_API_CUTLET_PARTITION_TYPE');
            }
            $partitionTotal += $gaps;
        }
        if ($partitionTotal !== $year['closeGateIndex'] - $year['openGateIndex']) {
            throw new InvalidArgumentException('STAGE56_API_CUTLET_PARTITION_TOTAL');
        }
        foreach ($nameIndices as $id) {
            if (!is_int($id) || !isset($knownNames[$id]) || isset($seenNames[$id])) {
                throw new InvalidArgumentException('STAGE56_API_CUTLET_NAME_INDEX');
            }
            $seenNames[$id] = true;
        }

        $cursor = $year['openGateIndex'];
        foreach ($cutlets as $position => $row) {
            if (!is_array($row)) {
                throw new InvalidArgumentException('STAGE56_API_CUTLET_ROW');
            }
            $expectedClose = $cursor + $partition[$position];
            if (!array_key_exists($cursor, $gateDays) || !is_int($gateDays[$cursor]) ||
                !array_key_exists($expectedClose, $gateDays) || !is_int($gateDays[$expectedClose])) {
                throw new InvalidArgumentException('STAGE56_API_CUTLET_GATE_MISSING');
            }
            $firstDay = $gateDays[$cursor] + 1;
            $lastDay = $gateDays[$expectedClose];
            if (($row['openGateIndex'] ?? null) !== $cursor ||
                ($row['closeGateIndex'] ?? null) !== $expectedClose ||
                ($row['canonicalIndex'] ?? null) !== $nameIndices[$position] ||
                ($row['firstDay'] ?? null) !== $firstDay ||
                !is_int($lastDay) || ($row['lastDay'] ?? null) !== $lastDay ||
                $lastDay < $firstDay) {
                throw new InvalidArgumentException('STAGE56_API_CUTLET_GATE_OR_NAME_MISMATCH');
            }
            $cursor = $expectedClose;
        }
        if ($cursor !== $year['closeGateIndex']) {
            throw new InvalidArgumentException('STAGE56_API_CUTLET_COVERAGE');
        }
    }

    /** @param array<string,mixed> $year @param array<string,mixed> $structure */
    public static function validateMonths(array $year, array $structure): void
    {
        self::validateYearRecord($year);
        $count = $structure['monthCount'] ?? null;
        $lengths = $structure['monthLengths'] ?? null;
        $nameIndices = $structure['monthNameIndices'] ?? null;
        if (!is_int($count) || $count < 3 || $count > 47 ||
            !is_array($lengths) || !array_is_list($lengths) || count($lengths) !== $count ||
            !is_array($nameIndices) || !array_is_list($nameIndices) || count($nameIndices) !== $count) {
            throw new InvalidArgumentException('STAGE56_API_MONTH_SHAPE');
        }

        $knownNames = SourceLanguageCatalog::months();
        $seenNames = [];
        $total = 0;
        foreach ($lengths as $length) {
            if (!is_int($length) || $length < 4 || $length > 123) {
                throw new InvalidArgumentException('STAGE56_API_MONTH_LENGTH');
            }
            $total += $length;
        }
        foreach ($nameIndices as $id) {
            if (!is_int($id) || !isset($knownNames[$id]) || isset($seenNames[$id])) {
                throw new InvalidArgumentException('STAGE56_API_MONTH_NAME_INDEX');
            }
            $seenNames[$id] = true;
        }
        if ($total !== $year['closeGateDay'] - $year['openGateDay']) {
            throw new InvalidArgumentException('STAGE56_API_MONTH_TOTAL');
        }
    }

    /** @param list<int> $lengths @param list<int> $weaving */
    public static function validateMonthWeaving(array $lengths, array $weaving): void
    {
        if (!array_is_list($lengths) || count($lengths) < 3 || count($lengths) > 47 ||
            !array_is_list($weaving)) {
            throw new InvalidArgumentException('STAGE56_API_WEAVING_SHAPE');
        }
        $months = count($lengths);
        $total = 0;
        foreach ($lengths as $length) {
            if (!is_int($length) || $length < 4 || $length > 123) {
                throw new InvalidArgumentException('STAGE56_API_WEAVING_LENGTH');
            }
            $total += $length;
        }
        if (count($weaving) !== $total) {
            throw new InvalidArgumentException('STAGE56_API_WEAVING_TOTAL');
        }

        $tallies = array_fill(1, $months, 0);
        $first = array_fill(1, $months, null);
        $last = array_fill(1, $months, null);
        foreach ($weaving as $position => $monthId) {
            if (!is_int($monthId) || $monthId < 1 || $monthId > $months) {
                throw new InvalidArgumentException('STAGE56_API_WEAVING_ID');
            }
            if ($first[$monthId] === null) {
                $first[$monthId] = $position;
            }
            $last[$monthId] = $position;
            ++$tallies[$monthId];
        }
        for ($monthId = 1; $monthId <= $months; ++$monthId) {
            if ($tallies[$monthId] !== $lengths[$monthId - 1] ||
                $first[$monthId] === null || $last[$monthId] === null) {
                throw new InvalidArgumentException('STAGE56_API_WEAVING_TALLY');
            }
            if ($monthId > 1 && $first[$monthId] <= $first[$monthId - 1]) {
                throw new InvalidArgumentException('STAGE56_API_WEAVING_FIRST_ORDER');
            }
            if ($monthId > 1 && $last[$monthId] <= $last[$monthId - 1]) {
                throw new InvalidArgumentException('STAGE56_API_WEAVING_LAST_ORDER');
            }
        }
    }

    /** @param array<string,mixed> $year @param array<string,mixed> $structure @param array<int,int> $gateDays */
    public static function validate(array $year, array $structure, array $gateDays): void
    {
        self::validateYearRecord($year);
        self::validateGatePositions($year, $gateDays);
        self::validateCutlets($year, $structure, $gateDays);
        self::validateMonths($year, $structure);
        $lengths = $structure['monthLengths'] ?? null;
        $weaving = $structure['monthWeaving'] ?? null;
        if (!is_array($lengths) || !is_array($weaving)) {
            throw new InvalidArgumentException('STAGE56_API_WEAVING_TYPE');
        }
        self::validateMonthWeaving($lengths, $weaving);
    }
}
