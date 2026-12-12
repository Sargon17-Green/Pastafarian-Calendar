<?php
declare(strict_types=1);
const PROJECT_ID='PC-BRANCH-PHP-MALAY';
const PHP_SOURCE_COMMIT='fcaf1674d2c4125b6794fd37312f68d11aa2a8dd';
const CANONICAL_SOURCE_COMMIT='cc2cf0b422757a5e7c33218ce30cffa8f99c6786';
const REFERENCE_SHA='46b2f316eb2b08c2dc99fd827d8e0a227061c9b97bbb708842318c08a7bf1880';
const PYTHON_SAMPLES_SHA='10cb2b082e035c7eb28915b7edddec5f4a7fbe2f332efefa875893ebc1aa9635';
const CALCULATION_JDN=-13334246;

function requireCheck(bool $ok,string $code):void{if(!$ok)throw new RuntimeException('PHP_TUPLE_EXPORT_'.$code);}
function gitText(string $root,string ...$args):string{
 $p=proc_open(array_merge(['git','-C',$root],$args),[0=>['pipe','r'],1=>['pipe','w'],2=>['pipe','w']],$pipes);
 requireCheck(is_resource($p),'GIT_START');fclose($pipes[0]);$out=stream_get_contents($pipes[1]);fclose($pipes[1]);$err=stream_get_contents($pipes[2]);fclose($pipes[2]);
 requireCheck(proc_close($p)===0&&is_string($out)&&$err==='','GIT_FAILURE');return trim($out);
}
function jsonPinned(string $path,string $sha):array{
 $raw=@file_get_contents($path);requireCheck(is_string($raw)&&hash_equals($sha,hash('sha256',$raw)),'INPUT_SHA');
 $value=json_decode($raw,true,512,JSON_THROW_ON_ERROR);requireCheck(is_array($value),'INPUT_TYPE');return $value;
}
function main(array $argv):int{
 requireCheck(count($argv)===6&&in_array($argv[4],['4999','5000','5001'],true),'USAGE');
 $phpRoot=realpath($argv[1]);$provenance=realpath($argv[2]);requireCheck(is_string($phpRoot)&&is_string($provenance),'ROOTS');
 requireCheck(gitText($phpRoot,'rev-parse','HEAD')===PHP_SOURCE_COMMIT,'PHP_HEAD');
 requireCheck(gitText($phpRoot,'status','--porcelain','--untracked-files=all')==='','PHP_DIRTY');
 $exportRaw=@file_get_contents($argv[3]);requireCheck(is_string($exportRaw),'EXPORT_UNREADABLE');
 $export=json_decode($exportRaw,true,512,JSON_THROW_ON_ERROR);
 $samples=jsonPinned($provenance.'/python-samples.json',PYTHON_SAMPLES_SHA);
 $year=(int)$argv[4];$index=$year-4999;
 requireCheck(($export['project_id']??null)===PROJECT_ID&&
  ($export['status']??null)==='PHP_REAL_YEAR_QA_PASS_NOT_STAGE56_ACCEPTANCE'&&
  ($export['stage56_accepted']??null)===false&&
  ($export['branch_sha']??null)===PHP_SOURCE_COMMIT&&
  ($export['source_commit']??null)===CANONICAL_SOURCE_COMMIT&&
  ($export['reference_sha256']??null)===REFERENCE_SHA&&
  ($export['calculation_jdn']??null)===CALCULATION_JDN&&
  ($export['year']??null)===$year&&
  ($export['month_differential']??null)==='PASS'&&
  ($export['rank_roundtrip']??null)==='PASS'&&
  ($export['cutlet_external_semantics']??null)==='PASS_SOURCE_FREE_ORACLE','EXPORT_IDENTITY');
 requireCheck(($samples['project_id']??null)===PROJECT_ID&&
  ($samples['status']??null)==='EXTERNAL_PYTHON_QA_ONLY'&&
  ($samples['source_commit']??null)===CANONICAL_SOURCE_COMMIT&&
  ($samples['calculation_jdn']??null)===CALCULATION_JDN,'SAMPLES_IDENTITY');
 $sampleYear=$samples['years'][$index]??null;
 requireCheck(is_array($sampleYear)&&($sampleYear['year']??null)===$year&&is_array($sampleYear['samples']??null),'SAMPLE_YEAR');
 $yearRecord=$export['year_record']??null;$structure=$export['structure']??null;
 requireCheck(is_array($yearRecord)&&($yearRecord['number']??null)===$year&&is_array($structure),'PHP_STRUCTURE');
 require_once $phpRoot.'/tests/bootstrap.php';
 $patch=new \Pastafari\Stage01\Patches\DateTuplePatch23();$checked=0;
 foreach($sampleYear['samples'] as $sample){
  $jdn=$sample['jdn']??null;$expected=$sample['tuple']??null;
  requireCheck(is_int($jdn)&&is_array($expected),'SAMPLE_RECORD');
  $tuple=$patch->assemble($jdn,$yearRecord,$structure);
  $actual=['year'=>(string)$tuple[0],'cutletName'=>$tuple[1],'dayInCutlet'=>$tuple[2],'monthName'=>$tuple[3],'dayInMonth'=>$tuple[4]];
  requireCheck($actual===$expected,'TUPLE_MISMATCH_'.$jdn);++$checked;
 }
 $expectedCounts=[75,97,99];requireCheck($checked===$expectedCounts[$index],'TUPLE_COUNT');
 $qaCommit=getenv('GITHUB_SHA');requireCheck(is_string($qaCommit)&&preg_match('/\A[a-f0-9]{40}\z/D',$qaCommit)===1,'QA_COMMIT');
 $result=['project_id'=>PROJECT_ID,'status'=>'PHP_SCROLL_TUPLE_DIFFERENTIAL_PASS_NOT_STAGE56_ACCEPTANCE','stage56_accepted'=>false,
  'php_source_commit'=>PHP_SOURCE_COMMIT,'qa_harness_commit'=>$qaCommit,'external_source_commit'=>CANONICAL_SOURCE_COMMIT,
  'calculation_jdn'=>CALCULATION_JDN,'year'=>$year,'source_bound_export_sha256'=>hash('sha256',$exportRaw),
  'python_samples_sha256'=>PYTHON_SAMPLES_SHA,'tuple_samples_checked'=>$checked,'tuple_samples_match'=>true];
 $encoded=json_encode($result,JSON_THROW_ON_ERROR|JSON_UNESCAPED_SLASHES)."\n";$output=$argv[5];$dir=dirname($output);
 if(!is_dir($dir)&&!mkdir($dir,0775,true)&&!is_dir($dir))throw new RuntimeException('OUTPUT_DIRECTORY');
 requireCheck(@file_put_contents($output,$encoded,LOCK_EX)===strlen($encoded),'OUTPUT_WRITE');
 $sha=hash('sha256',$encoded);requireCheck(@file_put_contents($output.'.sha256',$sha.'  '.basename($output)."\n",LOCK_EX)!==false,'OUTPUT_SIDECAR');
 echo json_encode(['year'=>$year,'status'=>$result['status'],'tuple_samples_checked'=>$checked,'sha256'=>$sha],JSON_THROW_ON_ERROR|JSON_UNESCAPED_SLASHES)."\n";
 return 0;
}
try{exit(main($argv));}catch(Throwable $e){fwrite(STDERR,'PHP_SCROLL_TUPLE_DIFFERENTIAL_REJECTED: '.$e->getMessage()."\n");exit(2);}
