<?php
declare(strict_types=1);
// Stage56 QA only. Invoke each year separately under prlimit/timeout.
// Reconstructed evidence only: user-authorized 2026-11-30. Original historical JSON remains missing.
// Example: timeout -k 2s 185s prlimit --as=536870912 --cpu=180 --fsize=2147483648 -- php full_shape_gate.php 4999
// A CI supervisor must separately retain stdout/stderr, exit, peak RSS, SHA and temp-disk evidence.
// No oracle recomputation, no provider invocation, no production wiring.
function demand(bool $ok, string $why): void {
    if (!$ok) throw new RuntimeException($why);
}
function digest(mixed $x): string {
    return hash('sha256', json_encode($x, JSON_THROW_ON_ERROR));
}
function reject(callable $f, string $label): void {
    try { $f(); }
    catch (InvalidArgumentException $e) { return; }
    throw new RuntimeException('negative not rejected: '.$label);
}
$year = $argv[1] ?? '';
$vectors = [
    '4999'=>[123,123,122,120,123,120,120,123,121,123,123,122,122,122,123,123,123,118,120,121,122,122,123,117,121,120,123,123,118,120,119,123,119,121],
    '5000'=>[115,108,119,109,106,81,115,114,117,120,98,52,81,97,121,97,115,96,107,61,106,115,119,39,84,103,115,107,55,119,97,50,122,110,81,54,101,83,88,40,25,77,98,122,105],
    '5001'=>[123,120,121,121,119,123,123,122,118,123,120,123,123,118,120,117,123,118,120,121,121,123,123,123,123,116,122,120,120,122,122,120,123,122,123,114,123,123,122,123,122,114,118,123,123,123]
];
$vectorHashes=['4999'=>'a092a613e33081084cf685467877dc49c00f6a403826e6a9fa81159e25a7a95e','5000'=>'6d64022344c04935e6423aa6f96b285098d35b9b5ecb4b8c57a4c7149773a134','5001'=>'7a6dfeded28c46b96de176bbe836802c7f80b03aaa2a614401991add6afcc7c6'];
demand($year==='5000' && isset($vectors[$year]), 'reconstruction year only');
$L=$vectors[$year]; $depth=array_sum($L);
demand(hash('sha256',implode(',',$L))===$vectorHashes[$year], 'vector lock');
// Witnesses are copied from the independent oracle completion report at
// 62a3ebcd087438ff05a39f39eb547f8c2246ec12, not computed by the candidate.
$witnesses=[
'4999'=>[
['391552c099c101b131feaf24c5795a6a15bc8ec82015424e0d2b4274a369a0bf','5e2e077d0d70a360d8618d212f073aab01d9fee39f5d81fc915c258ebe8bf2f8'],
['cc11310c456c3690d5a74c23aa31cc25b4e74cdae146c71e54ad9dbc1d109fde','277402307d36946b2e39b10b71db0aadd85d691d2400127e56bdd7c57b19e2c6'],
['b1f062ff0202c2cfe9e4330dfea9a00bdfd8394995e64fbc29f6fe0083253486','04fd361a28644490a59f7f5b1fe368ff1bf8fcb413a58e4c4e45c838f9a23842'],
['b43fb0e96d920c303bbb7f6b652963ccda9b1d2fcf088cfd3a5d375d52c1df7a','034b3876c44765081fb0150bd59dfda512fd6623fdc989bd23d77dc054ef934b'],
['21b3283a6083ed085deb3d0da4b85b992794159f306c33ab314f2be46fc25b34','6441acde7e0d6a4ff7512b3bb1afdd46e1b3a2e0046b5a226d864fe184bc7c3a']],
'5001'=>[
['391552c099c101b131feaf24c5795a6a15bc8ec82015424e0d2b4274a369a0bf','52b12f50108dff3181037eef9ba3e0c39f9d02d375b0c8f44165142e0c5acbdb'],
['cc11310c456c3690d5a74c23aa31cc25b4e74cdae146c71e54ad9dbc1d109fde','5e6a9a886db187a2ed072a46b594aadb441b81f32168b675870e7e5b08d8e768'],
['29d19cf0ac8a533e4e0e3518449a9bedebd950e5cb3a5ff9c4c876368fb77287','96f28fa2b8f43047f7865c01af963091fece838a43b9c2c43ff9ecd814ce3679'],
['dc6e456f422342b0571362b91ddada8841988adc52c30d6a46b0d5f633bdd593','24cfacfccf56a6a10cc5171f593750581148356a5c07992858c3c9180818e772'],
['2c3dc8d8096e6e826772e9560af837fcb301d66117fe3395fc4081b0c62236be','fa53e5f88fafb78c0fcdaa7850e5ee68cd286099380f72c8a0e99bf93bce8897']]
];
$witnessSource='report:62a3ebcd087438ff05a39f39eb547f8c2246ec12';
if ($year==='5000') {
    $p=$argv[2]??'';
    demand(is_file($p),'reconstructed 5000 JSON required');
    demand(hash_file('sha256',$p)==='09215fdd901ab919214d0f503d47ce29788a75f10792bfb611e9cf15bda9cb08','5000 JSON byte lock');
    $o=json_decode(file_get_contents($p),true,512,JSON_THROW_ON_ERROR);
    demand($o['year']===5000 && $o['status']==='ORACLE_ONLY_PASS' && $o['vector_sha256']===$vectorHashes[$year] && count($o['ranks'])===5,'5000 witness schema');
    $witnesses[$year]=[];
    foreach ($o['ranks'] as $r) {
        demand($r['word_length']===$depth,'5000 witness depth');
        $witnesses[$year][]=[$r['rank_sha256'],$r['word_sha256']];
    }
    demand($o['total_sha256']===$witnesses[$year][4][0],'5000 witness total');
    $witnessSource='reconstructed-json-20261130:'.hash_file('sha256',$p);
}
$worker=file_get_contents(__DIR__.'/source_shape_gmp_worker.php');
demand(is_string($worker),'worker missing');
$blob=sha1('blob '.strlen($worker)."\0".$worker);
demand($blob==='09fbb522f1d1c7c0333e1484d26090380ee1d8c1','worker git blob lock');
if (!extension_loaded('gmp')) { fwrite(STDERR,"GMP unavailable; NOT RUN\n"); exit(77); }
// Execute only the two original class declarations, not the prefix-only CLI.
// The complete source is locked before extraction; no class line is rewritten.
$start=strpos($worker,'final class SourceShapeGmpRows');
$end=strpos($worker,"\n".'$smallSelftest = null;');
demand($start!==false && $end!==false && $end>$start,'class boundaries');
eval(substr($worker,$start,$end-$start));
$t=hrtime(true);
$ranker=new SourceShapeGmpRanker($L); $N=$ranker->count();
demand(digest(gmp_strval($N))===$witnesses[$year][4][0],'root count digest');
$ranks=[gmp_init(1),gmp_init(2),gmp_div_q(gmp_add($N,1),2),gmp_sub($N,1),$N];
$results=[]; $grouped=[];
foreach ($L as $id=>$m) for ($j=0;$j<$m;++$j) $grouped[]=$id;
foreach ($ranks as $i=>$r) {
    $u=$ranker->unrankPrefix($r,$depth); $w=$u['prefix'];
    demand(count($w)===$depth && array_is_list($w),'full depth');
    $freq=array_fill(0,count($L),0); $first=[]; $last=[];
    foreach ($w as $pos=>$id) {
        demand(is_int($id) && isset($freq[$id]),'word ID');
        ++$freq[$id]; if (!isset($first[$id])) $first[$id]=$pos; $last[$id]=$pos;
    }
    demand($freq===$L,'multiplicity');
    for ($j=1;$j<count($L);++$j) demand($first[$j-1]<$first[$j] && $last[$j-1]<$last[$j],'occurrence order');
    if ($i===0) demand($w===$grouped,'rank 1 grouped');
    $a=$ranker->rankPrefix($w);
    $rs=gmp_strval($r); $actual=gmp_strval($a['rank_start']);
    demand($actual===$rs && gmp_cmp($a['completion_count'],1)===0 && gmp_cmp($u['residual_rank'],1)===0 && gmp_cmp($u['completion_count'],1)===0,'rank/roundtrip/completion');
    demand([digest($actual),digest($w)]===$witnesses[$year][$i],'independent digest mismatch '.$i);
    $results[]=['rank'=>$actual,'word'=>$w,'rank_sha256'=>digest($actual),'word_sha256'=>digest($w),'residual'=>'1','rank_completion'=>'1','unrank_completion'=>'1'];
}
foreach ([gmp_init(-1),gmp_init(0),gmp_add($N,1)] as $r) reject(fn()=>$ranker->unrankPrefix($r,$depth),'rank '.gmp_strval($r));
foreach ([0,$depth+1] as $d) reject(fn()=>$ranker->unrankPrefix(gmp_init(1),$d),'depth '.$d);
$badOrder=$grouped; unset($badOrder[$L[0]-1]); $badOrder=array_values($badOrder); array_splice($badOrder,$L[0]-1+$L[1],0,[0]);
$badWords=[[1],[0,count($L)],[0,2],array_merge($grouped,[0]),$badOrder];
foreach ($badWords as $i=>$w) {
    demand(gmp_cmp($ranker->completionCount($w),0)===0,'invalid completion '.$i);
    reject(fn()=>$ranker->rankPrefix($w),'word '.$i);
}
echo json_encode(['status'=>'FULL_CANDIDATE_COMPARISONS_PASS','year'=>(int)$year,'worker_blob'=>$blob,'worker_sha256'=>hash('sha256',$worker),'vector_sha256'=>$vectorHashes[$year],'witness_source'=>$witnessSource,'count'=>gmp_strval($N),'ranks'=>$results,'negative_ranks'=>3,'negative_depths'=>2,'negative_words'=>count($badWords),'php'=>PHP_VERSION,'gmp'=>GMP_VERSION,'elapsed_seconds'=>(hrtime(true)-$t)/1e9,'row_stats'=>$ranker->rowStats()],JSON_THROW_ON_ERROR).PHP_EOL;
