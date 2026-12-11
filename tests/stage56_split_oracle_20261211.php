<?php
declare(strict_types=1);

// Bekukan hasil bebas; tiada API calon dimuatkan. JSON hanya melalui stdout.
use Pastafari\Stage01\Oracle\NormativeOracle;

if (PHP_VERSION !== '8.3.37' || PHP_INT_SIZE !== 8 || PHP_ZTS !== 0 ||
    !extension_loaded('gmp') || ini_get('memory_limit') !== '512M' ||
    getenv('STAGE55_PURE_PHP_MULTIPLICATION') === '1') {
    throw new RuntimeException('QA_SPLIT_ORACLE_ENV');
}
require_once dirname(__DIR__) . '/src/BigInt.php';
require_once dirname(__DIR__) . '/src/SourceLanguageCatalog.php';
require_once __DIR__ . '/oracle/NormativeMath.php';
require_once __DIR__ . '/oracle/NormativeSauce.php';
require_once __DIR__ . '/oracle/OrderedFamilies.php';
require_once __DIR__ . '/oracle/NormativeOracle.php';

$fixturePath = __DIR__ . '/fixtures/stage56_opt_in_api_20261211.json';
$fixtureSha = hash_file('sha256', $fixturePath);
if ($fixtureSha !== '7718db363ec9c916bb84b993db53f95a1e0c5bd9f99ab187f9897d6d11e25038') {
    throw new RuntimeException('QA_SPLIT_FIXTURE_SHA');
}
$f = json_decode((string)file_get_contents($fixturePath), true, 512, JSON_THROW_ON_ERROR);
if ($f['project_id'] !== 'PC-BRANCH-PHP-MALAY' ||
    $f['status'] !== 'Q2_INPUT_ONLY_NOT_ACCEPTANCE' ||
    $f['source_commit'] !== 'cc2cf0b422757a5e7c33218ce30cffa8f99c6786' ||
    $f['calculation_jdn'] !== -13334246 || count($f['targets']) !== 9 ||
    in_array($f['calculation_jdn'], $f['targets'], true)) {
    throw new RuntimeException('QA_SPLIT_FIXTURE_CONTEXT');
}
// Penukaran tepat daripada kontrak koordinat sumber; bukan panggilan calon.
$shift = -1721425;
$c = $f['calculation_jdn'];
$oracle = new NormativeOracle();
$expected = [];
foreach ($f['targets'] as $target) {
    $expected[] = $oracle->calendarDate($c + $shift, $target + $shift);
}
$snapshot = $oracle->calendarDate($c + $shift, $c + $shift);
echo json_encode([
    'schema'=>'stage56-split-1',
    'fixture_sha256'=>$fixtureSha,
    'source_commit'=>$f['source_commit'],
    'calculation_jdn'=>$c,
    'targets'=>$f['targets'],
    'a01'=>$expected,
    'snapshot_target'=>$c,
    'a07'=>$snapshot,
], JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE), PHP_EOL;
