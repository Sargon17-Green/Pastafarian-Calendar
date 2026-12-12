<?php
declare(strict_types=1);
use Pastafari\Stage01\BootstrapKernel;

require_once __DIR__.'/PetaPintuQa56.php';
try {
    if ($argc!==3 || $argv[2]!=='-13334246' || PHP_INT_SIZE!==8 || PHP_VERSION!=='8.3.37')
        throw new RuntimeException('INPUT_ATAU_RUNTIME_QA');
    $root=realpath($argv[1]);
    if ($root===false) throw new RuntimeException('SUMBER_PHP_TIADA');
    require_once $root.'/tests/bootstrap.php';
    require_once $root.'/src/Patches/CanonicalJdnBoundary56.php';
    $c=(int)$argv[2]; $p=new PetaPintuQa56(new BootstrapKernel());
    $a=$p->sauh($c); $b=$p->jiran($c,$a['year'],-1); $d=$p->jiran($c,$a['year'],1);
    $hasil=['project_id'=>'PC-BRANCH-PHP-MALAY','calculation_jdn'=>$c,
        'years'=>[$b['year'],$a['year'],$d['year']],
        'selection'=>[$b,$a,$d],'gate_positions'=>(object)$p->semua(),
        'stage56_accepted'=>false,'status'=>'PHP_GENERATION_QA_ONLY'];
    echo json_encode($hasil,JSON_THROW_ON_ERROR|JSON_PRETTY_PRINT),PHP_EOL;
} catch (Throwable $e) { fwrite(STDERR,$e->getMessage().PHP_EOL); exit(2); }
