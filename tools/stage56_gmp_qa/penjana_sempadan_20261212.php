<?php
declare(strict_types=1);

use Pastafari\Stage01\BootstrapKernel;

require_once __DIR__.'/PetaPintuQa56.php';

// Selang ialah (G_k, G_{k+1}]. Tentukan daripada hari yang dijana tanpa
// mengandaikan bahawa hari ujian berada pada mana-mana sisi pintu.
function selangQa56(PetaPintuQa56 $peta, int $hari): int {
    $i = 0;
    while ($peta->hari($i) >= $hari) --$i;
    while ($peta->hari($i + 1) < $hari) ++$i;
    return $i;
}

try {
    if ($argc !== 2 || PHP_INT_SIZE !== 8 || PHP_VERSION !== '8.3.37') {
        throw new RuntimeException('INPUT_ATAU_RUNTIME_QA');
    }
    $root = realpath($argv[1]);
    if ($root === false) throw new RuntimeException('SUMBER_PHP_TIADA');
    require_once $root.'/tests/bootstrap.php';
    require_once $root.'/src/Patches/CanonicalJdnBoundary56.php';

    $peta = new PetaPintuQa56(new BootstrapKernel(), true);
    $konteks = [];
    foreach ([-1, 1] as $j) {
        $pintu = $peta->hari($j);
        foreach ([-1, 0, 1] as $ofset) {
            $c = $pintu + $ofset;
            if ($c === $peta->hari(0)) throw new RuntimeException('ULANGAN_ASAS');
            $selang = selangQa56($peta, $c);
            $sauh = $peta->sauh($c);
            $konteks[] = [
                'gate_index' => $j, 'offset' => $ofset,
                'calculation_jdn' => $c, 'interval' => $selang,
                'selection' => [
                    $peta->jiran($c, $sauh['year'], -1),
                    $sauh,
                    $peta->jiran($c, $sauh['year'], 1),
                ],
            ];
        }
    }
    echo json_encode([
        'project_id' => 'PC-BRANCH-PHP-MALAY', 'stage56_accepted' => false,
        'gate_positions' => (object)$peta->semua(), 'contexts' => $konteks,
    ], JSON_THROW_ON_ERROR), PHP_EOL;
} catch (Throwable $e) {
    fwrite(STDERR, $e->getMessage().PHP_EOL);
    exit(2);
}
