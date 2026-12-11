<?php
declare(strict_types=1);

// QA terasing: jalankan sebagai proses PHP tersendiri sahaja.
// Pembekal struktur sintetik menggantikan pengiraan tenunan mahal.
// API, Kernel, PATCH21/22/23, pengikat konteks dan pengesah sebenar dikekalkan.
// Ini bukan ujian ketepatan tenunan atau penerimaan Stage56.

namespace {
    require_once __DIR__ . '/bootstrap.php';
    require_once __DIR__ . '/../src/Patches/CanonicalJdnBoundary56.php';
    require_once __DIR__ . '/../src/Patches/ContextualYear5000Anchor56.php';
    require_once __DIR__ . '/../src/Patches/Stage56YearStructureValidator56.php';

    // PHP boleh mengikat deklarasi kelas sebelum pernyataan pertama.
    // Semak asal kelas, bukan semata-mata kewujudannya.
    if ((new \ReflectionClass(\Pastafari\Stage01\Patches\YearStructureProvider56::class))->getFileName() !== __FILE__) {
        throw new \RuntimeException('QA_PROVIDER_ORIGIN_MISMATCH');
    }

    function qaArityCheck(bool $ok, string $label): void
    {
        if (!$ok) {
            throw new \RuntimeException('QA_ARITY_' . $label);
        }
    }

    function qaArityReject(callable $call, string $message): void
    {
        try {
            $call();
        } catch (\RuntimeException $error) {
            qaArityCheck($error->getMessage() === $message, 'WRONG_REJECTION_' . $message);
            return;
        }
        throw new \RuntimeException('QA_ARITY_MISSING_REJECTION_' . $message);
    }
}

namespace Pastafari\Stage01\Patches {
    use Pastafari\Stage01\BootstrapKernel;

    // Pengganti QA sahaja. Jangan muatkan fail pembekal pengeluaran dalam proses ini.
    final class YearStructureProvider56
    {
        public static array $calls = [];

        public function __construct(BootstrapKernel $kernel, string $sourceCommit)
        {
            \qaArityCheck($sourceCommit === CanonicalJdnBoundary56::SOURCE_COMMIT, 'SOURCE');
        }

        public function buildVerified(
            int $c, array $anchorCandidate, callable $trustedAnchor, array $year,
            callable $trustedYear, callable $gateDay
        ): array {
            \qaArityCheck((new \ReflectionFunction($trustedAnchor))->getNumberOfRequiredParameters() === 1, 'ENVELOPE_ARITY');
            \qaArityCheck((new \ReflectionFunction($trustedYear))->getNumberOfRequiredParameters() === 2, 'YEAR_ARITY');
            \qaArityCheck((new \ReflectionFunction($gateDay))->getNumberOfRequiredParameters() === 1, 'GATE_ARITY');
            $bound = (new ContextualYear5000Anchor56())->bind($c, $anchorCandidate, $trustedAnchor);
            \qaArityCheck($bound === $anchorCandidate['year'], 'ANCHOR_BIND');
            \qaArityReject(static fn() => $trustedAnchor($c + 1), 'STAGE56_API_TRUSTED_ANCHOR_CONTEXT');
            \qaArityReject(static fn() => $trustedYear($c + 1, $year['number']), 'STAGE56_API_TRUSTED_YEAR_MISSING');
            $witness = $trustedYear($c, $year['number']);
            \qaArityCheck($witness['year'] === $year && $witness['calculation_jdn'] === $c, 'YEAR_WITNESS');

            self::$calls[] = $year['number'];
            $partition = $cutlets = $cutletNames = [];
            for ($i = $year['openGateIndex']; $i < $year['closeGateIndex']; ++$i) {
                $id = count($cutlets) + 1;
                $partition[] = 1;
                $cutletNames[] = $id;
                $cutlets[] = ['canonicalIndex'=>$id,'openGateIndex'=>$i,'closeGateIndex'=>$i+1,
                    'firstDay'=>$gateDay($i)+1,'lastDay'=>$gateDay($i+1)];
            }
            $days = $year['closeGateDay'] - $year['openGateDay'];
            $m = max(3, intdiv($days + 122, 123));
            $lengths = $weaving = [];
            for ($i = 1; $i <= $m; ++$i) {
                $length = intdiv($days, $m) + ($i <= $days % $m ? 1 : 0);
                $lengths[] = $length;
                array_push($weaving, ...array_fill(0, $length, $i));
            }
            return ['cutletCount'=>count($cutlets),'cutletPartition'=>$partition,
                'cutletNameIndices'=>$cutletNames,'cutlets'=>$cutlets,
                'monthCount'=>$m,'monthLengths'=>$lengths,'monthWeaving'=>$weaving,
                'monthNameIndices'=>range(1, $m)];
        }
    }
}

namespace {
    use Pastafari\Stage01\BootstrapKernel;
    use Pastafari\Stage01\Patches\Stage56OptInDateTupleApi56;
    use Pastafari\Stage01\Patches\YearStructureProvider56;

    require_once __DIR__ . '/../src/Patches/Stage56OptInDateTupleApi56.php';
    $fixturePath = __DIR__ . '/fixtures/stage56_opt_in_api_20261211.json';
    $fixture = json_decode((string)file_get_contents($fixturePath), true, 512, JSON_THROW_ON_ERROR);
    qaArityCheck($fixture['project_id'] === 'PC-BRANCH-PHP-MALAY', 'FIXTURE_ID');
    qaArityCheck($fixture['status'] === 'Q2_INPUT_ONLY_NOT_ACCEPTANCE', 'FIXTURE_STATUS');
    $c = $fixture['calculation_jdn'];
    $source = $fixture['source_commit'];
    $proposed = array_column($fixture['proposed_years'], null, 'number');
    $canonical = array_column($fixture['trusted_years'], null, 'number');
    $trusted = [];
    foreach ($canonical as $number => $year) {
        $trusted[$number] = ['calculation_jdn'=>$c,'source_commit'=>$source,'year'=>$year];
    }
    $candidateAnchor = ['calculation_jdn'=>$c,'source_commit'=>$source,'year'=>$proposed[5000]];
    $api = new Stage56OptInDateTupleApi56(new BootstrapKernel(), $c, $source, $candidateAnchor,
        $trusted[5000], $proposed, $canonical, $trusted, $fixture['gate_positions']);
    $tuples = $api->calendarDates($fixture['targets']);
    qaArityCheck(count($tuples) === 9, 'NINE_TARGETS');
    qaArityCheck(array_column($tuples, 0) === [4999,4999,4999,5000,5000,5000,5001,5001,5001], 'YEARS_AND_SEAMS');
    foreach ($tuples as $tuple) {
        qaArityCheck(count($tuple) === 5 && is_int($tuple[0]) && is_string($tuple[1]) &&
            is_int($tuple[2]) && is_string($tuple[3]) && is_int($tuple[4]), 'TUPLE_SHAPE');
    }
    qaArityCheck(YearStructureProvider56::$calls === [4999,5000,5001], 'BATCH_CACHE');
    qaArityCheck($api->calendarDate($fixture['targets'][0]) === $tuples[0], 'REPEAT');
    qaArityCheck(YearStructureProvider56::$calls === [4999,5000,5001,4999], 'NEW_BATCH_CACHE');
    echo "LULUS QA ariti panggilan balik sahaja; 9 sasaran sintetik dan ulangan; Stage56_NOT_ACCEPTED\n";
}
