<?php
declare(strict_types=1);
const PROJECT_ID='PC-BRANCH-PHP-MALAY';
const PHP_SOURCE_COMMIT='fcaf1674d2c4125b6794fd37312f68d11aa2a8dd';
const CANONICAL_SOURCE_COMMIT='cc2cf0b422757a5e7c33218ce30cffa8f99c6786';
const REFERENCE_SHA='46b2f316eb2b08c2dc99fd827d8e0a227061c9b97bbb708842318c08a7bf1880';
const PYTHON_SAMPLES_SHA='10cb2b082e035c7eb28915b7edddec5f4a7fbe2f332efefa875893ebc1aa9635';
const CALCULATION_JDN=-13334246;
const CANONICAL_CATALOG_PATH='implementations/python/pastafari_calendar/core.py';
const CANONICAL_CATALOG_BLOB='e99f6a6b2413bed2f972ef24360a466df59e34cd';
const MALAY_CATALOG_BLOB='e01ddb69525e866bad46b943189c3f5050750a03';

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
// Baca katalog kanonik daripada sumber yang dipinkan; jangan terjemah atau normalisasikan nama.
function canonicalNames(string $source,string $constant,int $count):array{
 $pattern='/^'.preg_quote($constant,'/').' = \(\n(.*?)^\)/ms';
 requireCheck(preg_match($pattern,$source,$match)===1,'CANONICAL_CATALOG_BLOCK_'.$constant);
 $body=preg_replace('/,\s*$/u','',$match[1]);
 requireCheck(is_string($body),'CANONICAL_CATALOG_BODY');
 $names=json_decode('['.$body.']',true,512,JSON_THROW_ON_ERROR);
 requireCheck(is_array($names)&&array_is_list($names)&&count($names)===$count,'CANONICAL_CATALOG_COUNT');
 foreach($names as $name)requireCheck(is_string($name)&&$name!=='','CANONICAL_CATALOG_NAME');
 requireCheck(count(array_unique($names,SORT_STRING))===$count,'CANONICAL_CATALOG_UNIQUE');
 return $names;
}
function main(array $argv):int{
 requireCheck(count($argv)===6&&in_array($argv[4],['4999','5000','5001'],true),'USAGE');
 $phpRoot=realpath($argv[1]);$provenance=realpath($argv[2]);requireCheck(is_string($phpRoot)&&is_string($provenance),'ROOTS');
 requireCheck(gitText($phpRoot,'rev-parse','HEAD')===PHP_SOURCE_COMMIT,'PHP_HEAD');
 requireCheck(gitText($phpRoot,'status','--porcelain','--untracked-files=all')==='','PHP_DIRTY');
 $canonicalRoot=realpath(dirname($phpRoot).'/canonical-source');
 requireCheck(is_string($canonicalRoot),'CANONICAL_ROOT');
 requireCheck(gitText($canonicalRoot,'rev-parse','HEAD')===CANONICAL_SOURCE_COMMIT,'CANONICAL_HEAD');
 requireCheck(gitText($canonicalRoot,'status','--porcelain','--untracked-files=all')==='','CANONICAL_DIRTY');
 requireCheck(gitText($canonicalRoot,'rev-parse','HEAD:'.CANONICAL_CATALOG_PATH)===CANONICAL_CATALOG_BLOB,'CANONICAL_CATALOG_BLOB');
 requireCheck(gitText($canonicalRoot,'hash-object',CANONICAL_CATALOG_PATH)===CANONICAL_CATALOG_BLOB,'CANONICAL_CATALOG_BYTES');
 requireCheck(gitText($phpRoot,'rev-parse','HEAD:src/SourceLanguageCatalog.php')===MALAY_CATALOG_BLOB,'MALAY_CATALOG_BLOB');
 requireCheck(gitText($phpRoot,'hash-object','src/SourceLanguageCatalog.php')===MALAY_CATALOG_BLOB,'MALAY_CATALOG_BYTES');
 $catalogSource=@file_get_contents($canonicalRoot.'/'.CANONICAL_CATALOG_PATH);
 requireCheck(is_string($catalogSource),'CANONICAL_CATALOG_READ');
 $canonicalCutlets=canonicalNames($catalogSource,'CUTLET_NAMES',17);
 $canonicalMonths=canonicalNames($catalogSource,'MONTH_NAMES',47);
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
 $patch=new \Pastafari\Stage01\Patches\DateTuplePatch23();$checked=0;$literalNameMismatch=0;
 requireCheck(\Pastafari\Stage01\SourceLanguageCatalog::LANGUAGE==='ms','MALAY_LANGUAGE');
 $malayCutlets=\Pastafari\Stage01\SourceLanguageCatalog::cutlets();
 $malayMonths=\Pastafari\Stage01\SourceLanguageCatalog::months();
 requireCheck(array_keys($malayCutlets)===range(1,17)&&array_keys($malayMonths)===range(1,47)&&
  count(array_unique($malayCutlets,SORT_STRING))===17&&count(array_unique($malayMonths,SORT_STRING))===47,'MALAY_CATALOG_IDS');
 foreach($sampleYear['samples'] as $sample){
  $jdn=$sample['jdn']??null;$expected=$sample['tuple']??null;
  requireCheck(is_int($jdn)&&is_array($expected),'SAMPLE_RECORD');
  $tuple=$patch->assemble($jdn,$yearRecord,$structure);
  requireCheck(count($expected)===5&&is_string($expected['year']??null)&&is_string($expected['cutletName']??null)&&
   is_int($expected['dayInCutlet']??null)&&is_string($expected['monthName']??null)&&is_int($expected['dayInMonth']??null),'SAMPLE_TUPLE_SHAPE');
  $expectedCutlet=array_search($expected['cutletName'],$canonicalCutlets,true);
  $expectedMonth=array_search($expected['monthName'],$canonicalMonths,true);
  $actualCutlet=array_search($tuple[1],$malayCutlets,true);
  $actualMonth=array_search($tuple[3],$malayMonths,true);
  requireCheck($expectedCutlet!==false&&$expectedMonth!==false&&$actualCutlet!==false&&$actualMonth!==false,'TUPLE_UNKNOWN_NAME_'.$jdn);
  $actual=[(string)$tuple[0],$actualCutlet,$tuple[2],$actualMonth,$tuple[4]];
  $expectedIds=[$expected['year'],$expectedCutlet+1,$expected['dayInCutlet'],$expectedMonth+1,$expected['dayInMonth']];
  requireCheck($actual===$expectedIds,'TUPLE_IDENTITY_MISMATCH_'.$jdn);
  requireCheck($tuple[1]===$malayCutlets[$expectedCutlet+1]&&$tuple[3]===$malayMonths[$expectedMonth+1],'TUPLE_MALAY_LITERAL_'.$jdn);
  if($tuple[1]!==$expected['cutletName']||$tuple[3]!==$expected['monthName'])++$literalNameMismatch;
  ++$checked;
 }
 $expectedCounts=[75,97,99];requireCheck($checked===$expectedCounts[$index],'TUPLE_COUNT');
 $qaCommit=getenv('GITHUB_SHA');requireCheck(is_string($qaCommit)&&preg_match('/\A[a-f0-9]{40}\z/D',$qaCommit)===1,'QA_COMMIT');
 $result=['project_id'=>PROJECT_ID,'status'=>'PHP_SCROLL_TUPLE_DIFFERENTIAL_PASS_NOT_STAGE56_ACCEPTANCE','stage56_accepted'=>false,
  'php_source_commit'=>PHP_SOURCE_COMMIT,'qa_harness_commit'=>$qaCommit,'external_source_commit'=>CANONICAL_SOURCE_COMMIT,
  'calculation_jdn'=>CALCULATION_JDN,'year'=>$year,'source_bound_export_sha256'=>hash('sha256',$exportRaw),
  'python_samples_sha256'=>PYTHON_SAMPLES_SHA,'canonical_catalog_blob'=>CANONICAL_CATALOG_BLOB,'malay_catalog_blob'=>MALAY_CATALOG_BLOB,
  'tuple_comparison'=>'EXACT_NUMERIC_FIELDS_AND_CANONICAL_NAME_IDS_EXACT_MALAY_LITERALS',
  'literal_cross_language_name_mismatch_samples'=>$literalNameMismatch,'tuple_samples_checked'=>$checked,'tuple_samples_match'=>true];
 $encoded=json_encode($result,JSON_THROW_ON_ERROR|JSON_UNESCAPED_SLASHES)."\n";$output=$argv[5];$dir=dirname($output);
 if(!is_dir($dir)&&!mkdir($dir,0775,true)&&!is_dir($dir))throw new RuntimeException('OUTPUT_DIRECTORY');
 requireCheck(@file_put_contents($output,$encoded,LOCK_EX)===strlen($encoded),'OUTPUT_WRITE');
 $sha=hash('sha256',$encoded);requireCheck(@file_put_contents($output.'.sha256',$sha.'  '.basename($output)."\n",LOCK_EX)!==false,'OUTPUT_SIDECAR');
 echo json_encode(['year'=>$year,'status'=>$result['status'],'tuple_samples_checked'=>$checked,'sha256'=>$sha],JSON_THROW_ON_ERROR|JSON_UNESCAPED_SLASHES)."\n";
 return 0;
}
try{exit(main($argv));}catch(Throwable $e){fwrite(STDERR,'PHP_SCROLL_TUPLE_DIFFERENTIAL_REJECTED: '.$e->getMessage()."\n");exit(2);}
