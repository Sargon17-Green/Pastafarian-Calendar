# QA-only three-function Native unrank probe; Stage1 remains NOT_ACCEPTED.
param([string]$Runtime='verified_runtime',[string]$Evidence='saved_sum_ab_unrank_evidence',[string]$ArtifactRoot='previous_native_evidence')
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$source='8712a5242e8626f7878a2415d4a2d907d3961486'
$qa='07cfbd33ebbfe11b6337da6a29b17acc3905823f'
$exeSha='192b7bd3c06a64ef57bfe1ea7f04e5d5d511ae9cd07323cfd211710891e2069d'
$baseSha='2eba3f2eb9f826b992ffaf4054db9a09da38f4ae2687168173be4a16fd08b11b'
$valuesSha='9f4d160586b893b5efaa3221b0d85c202a36723b457824c9fb6f608b88002b57'
$markerToken='APL_GERMAN_SAVED_SUM_AB_UNRANK_DIAGNOSTIC_V1|SOURCE=8712a5242e8626f7878a2415d4a2d907d3961486|INPUT_RUN=46506120904|A=ONE_DISCLOSE|B=TWO_DISCLOSE|STAGE01=NOT_ACCEPTED'
$r=[ordered]@{schema='APL_GERMAN_SAVED_SUM_AB_UNRANK_NATIVE_V1';status='STARTED';stage01='NOT_ACCEPTED';source_commit=$source;qa_commit=$qa;input_artifact_run_id=46506120904;input_artifact_id=15420742148;input_artifact_zip_sha256='d899451d6072ff1bace635f7b73d1747eb613f8598225f0e7e1ee0af554e0aae';input_values_sha256=$valuesSha;runtime_verified=$false;native_executed=$false;process_stopped=$false;marker_exact=$false;errors=@()}
New-Item -ItemType Directory -Force $Evidence | Out-Null
$Evidence=(Resolve-Path -LiteralPath $Evidence).Path
try {
 if(-not $env:RUNNER_TEMP){throw 'RUNNER_TEMP_MISSING'}
 $rt=(Resolve-Path -LiteralPath $Runtime).Path
 $exe=Join-Path $rt 'NARS2000.exe'
 if(@(Get-ChildItem -LiteralPath $rt -File).Count -ne 4){throw 'NARS_RUNTIME_FILE_COUNT_INVALID'}
 if((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant() -cne $exeSha){throw 'NARS_EXE_SHA_MISMATCH'}
 $r['runtime_verified']=$true
 $official=Join-Path $env:RUNNER_TEMP 'nars_2by2_saved_sum_ab_unrank.ws.nars'
 Invoke-WebRequest -Uri 'https://www.nars2000.org/download/workspaces/2by2.ws.nars' -OutFile $official -MaximumRedirection 3 -TimeoutSec 90
 if((Get-FileHash -LiteralPath $official -Algorithm SHA256).Hash.ToLowerInvariant() -cne $baseSha){throw 'BASE_WORKSPACE_SHA_MISMATCH'}
 $prefix=Join-Path $env:RUNNER_TEMP 'apl_german_saved_sum_ab_unrank'
 $candidate=$prefix+'.ws.nars'
 $values=Join-Path $env:RUNNER_TEMP 'apl_german_saved_sum_ab_unrank_values.txt'
 $marker=Join-Path $env:RUNNER_TEMP 'apl_german_saved_sum_ab_unrank_marker.txt'
 $receipt=Join-Path $Evidence 'saved_sum_ab_unrank_candidate.json'
 foreach($f in @($candidate,$values,$marker)){if(Test-Path -LiteralPath $f){throw 'PREEXISTING_PROBE_FILE'}}
 & python qa/nars-interface/stage01_saved_sum_ab_unrank_probe.py --repo-root . --source $official --artifact-root $ArtifactRoot --candidate $candidate --receipt $receipt --values $values --marker $marker
 if($LASTEXITCODE -ne 0){throw 'CANDIDATE_GENERATION_FAILED'}
 $m=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
 if($m.stage01 -cne 'NOT_ACCEPTED' -or $m.native_executed -ne $false -or $m.source_commit -cne $source -or $m.qa_commit -cne $qa -or $m.input_artifact_run_id -ne 46506120904 -or $m.function_count -ne 3 -or ($m.function_names -join ',') -cne 'RegularMod,Factorial,PermutationUnrank1' -or $m.production_source_modified -ne $false){throw 'CANDIDATE_CONTRACT_INVALID'}
 if((Get-FileHash -LiteralPath $candidate -Algorithm SHA256).Hash.ToLowerInvariant() -cne $m.candidate_sha256){throw 'CANDIDATE_SHA_MISMATCH'}
 $r['candidate_sha256']=$m.candidate_sha256
 $prior=Join-Path $ArtifactRoot 'stage01_chunked_evidence'
 foreach($f in @('suite_saved_sum_ab_values.txt','native_fx_progress.json','progress_candidate.json')){Copy-Item (Join-Path $prior $f) (Join-Path $Evidence ('previous_'+$f)) -Force}
 Copy-Item (Join-Path $ArtifactRoot 'stage01_chunked_evidence.sha256') (Join-Path $Evidence 'previous_stage01_chunked_evidence.sha256') -Force
 $p=Start-Process -FilePath $exe -ArgumentList ('"'+$prefix+'"') -WorkingDirectory $rt -PassThru
 $r['native_executed']=$true
 $deadline=[DateTime]::UtcNow.AddSeconds(180)
 while([DateTime]::UtcNow -lt $deadline){
  if((Test-Path -LiteralPath $marker -PathType Leaf) -and (Get-Item -LiteralPath $marker).Length -ge $markerToken.Length){break}
  Start-Sleep -Milliseconds 250
  $p.Refresh()
  if($p.HasExited){break}
 }
 $p.Refresh()
 if(-not $p.HasExited){& taskkill.exe /PID $p.Id /T /F 2>&1 | Out-Null;try{Wait-Process -Id $p.Id -Timeout 8 -ErrorAction Stop}catch{};$p.Refresh()}
 if(-not $p.HasExited){throw 'NARS_PROCESS_NOT_TERMINATED'}
 $r['process_stopped']=$true
 if(Test-Path -LiteralPath $marker -PathType Leaf){
  $actual=[IO.File]::ReadAllBytes($marker);$expected=[Text.Encoding]::ASCII.GetBytes($markerToken)
  $r['marker_exact']=(($actual.Length -eq $expected.Length) -and ([Convert]::ToBase64String($actual) -ceq [Convert]::ToBase64String($expected)))
  Copy-Item $marker (Join-Path $Evidence 'native_final_marker.txt') -Force
 }
 if(-not(Test-Path -LiteralPath $values -PathType Leaf)){throw 'NATIVE_VALUES_FILE_MISSING'}
 Copy-Item $values (Join-Path $Evidence 'native_saved_sum_ab_unrank_values.txt') -Force
 $r['raw_values_sha256']=(Get-FileHash $values -Algorithm SHA256).Hash.ToLowerInvariant()
 $map=@{}
 foreach($line in [IO.File]::ReadAllLines($values)){
  $i=$line.IndexOf('=')
  if($i -gt 0){$k=$line.Substring(0,$i);if($map.ContainsKey($k)){throw ('DUPLICATE_FIELD='+$k)};$map[$k]=$line.Substring($i+1).Trim()}
 }
 foreach($k in @('SOURCE_COMMIT','INPUT_ARTIFACT_RUN_ID','INPUT_ARTIFACT_ZIP_SHA256','INPUT_VALUES_SHA256','WRITE_HELPER_FX','LOG_HELPER_FX','STAGE01_FIX_HELPER','STAGE01_FIX_HELPER_COMPILE_EC','STAGE01_FIX_HELPER_COMPILE_ET','STAGE01_FIX_HELPER_COMPILE_PAYLOAD','OUTER_EC','OUTER_ET','OUTER_PAYLOAD','OUTER_EM','MAIN_COMPILE_EC','MAIN_COMPILE_ET','MAIN_COMPILE_PAYLOAD','MAIN_CALL_EC','MAIN_CALL_ET','MAIN_CALL_PAYLOAD','A_RANK_SHAPE','A_RANK_CONTENT_SHAPE','A_RANK_VALUE','B_RANK_SHAPE','B_RANK_VALUE','A_UNRANK_EC','A_UNRANK_ET','A_UNRANK_PAYLOAD','B_UNRANK_EC','B_UNRANK_ET','B_UNRANK_PAYLOAD','B_ORDER_SHAPE','B_ORDER')){$r[$k.ToLowerInvariant()]=$map[$k]}
 $r['input_header_exact']=($r['source_commit'] -ceq $source -and $r['input_artifact_run_id'] -ceq '46506120904' -and $r['input_artifact_zip_sha256'] -ceq $m.input_artifact_zip_sha256 -and $r['input_values_sha256'] -ceq $valuesSha)
 $r['helper_compile_exact']=($r['write_helper_fx'] -ceq 'QAS01Write' -and $r['log_helper_fx'] -ceq 'QAS01LogEC')
 $r['stage01_fix_helper_compile_exact']=($r['stage01_fix_helper'] -ceq 'Stage01Fix' -and $r['stage01_fix_helper_compile_ec'] -in @('1','2') -and $r['stage01_fix_helper_compile_et'] -ceq '0 0' -and $r['stage01_fix_helper_compile_payload'] -ceq 'Stage01Fix')
 $r['outer_ec_exact']=($r['outer_ec'] -in @('1','2') -and $r['outer_et'] -ceq '0 0')
 $fc=$true
 foreach($x in @(@{p='REGULAR_MOD_COMPILE';n='RegularMod'},@{p='FACTORIAL_COMPILE';n='Factorial'},@{p='PERMUTATION_UNRANK1_COMPILE';n='PermutationUnrank1'})){
  if($map[$x.p+'_EC'] -notin @('1','2') -or $map[$x.p+'_ET'] -cne '0 0' -or $map[$x.p+'_PAYLOAD'] -cne $x.n){$fc=$false}
 }
 $r['function_compile_exact']=$fc
 $r['main_compile_exact']=($r['main_compile_ec'] -in @('1','2') -and $r['main_compile_et'] -ceq '0 0' -and $r['main_compile_payload'] -ceq 'QAS01UnrankProbeMain')
 $r['main_call_exact']=($r['main_call_ec'] -in @('1','2') -and $r['main_call_et'] -ceq '0 0' -and $r['main_call_payload'] -ceq '1')
 $rawOrder=[string]$r['b_order']; if(-not [string]::IsNullOrWhiteSpace($rawOrder)){$r['b_order']=@(($rawOrder -split '\s+') | ForEach-Object {[int]$_})}else{$r['b_order']=@() }
 $aShape=($r['a_rank_shape'] -ceq '' -and $r['a_rank_content_shape'] -ceq '6' -and $r['a_rank_value'] -ceq '167 692 716 197 345 93')
 $bShape=($r['b_rank_shape'] -ceq '' -and $r['b_rank_value'] -ceq '491')
 $aError=($r['a_unrank_ec'] -ceq '0' -and $r['a_unrank_payload'] -ceq 'NOT_RETURNED')
 $bSuccess=($r['b_unrank_ec'] -in @('1','2') -and $r['b_unrank_et'] -ceq '0 0' -and $r['b_order_shape'] -ceq '6' -and ($r['b_order'] -join ',') -ceq '5,1,3,6,2,4')
 $complete=$r['runtime_verified'] -and $r['native_executed'] -and $r['process_stopped'] -and $r['marker_exact'] -and $r['input_header_exact'] -and $r['helper_compile_exact'] -and $r['stage01_fix_helper_compile_exact'] -and $r['outer_ec_exact'] -and $fc -and $r['main_compile_exact'] -and $r['main_call_exact'] -and $aShape -and $bShape -and $aError -and $bSuccess
 if($complete){$r['status']='A_B_UNRANK_DIAGNOSTIC_COMPLETE_NOT_STAGE01'}else{$r['status']='A_B_UNRANK_DIAGNOSTIC_PARTIAL_NOT_STAGE01'}
}
catch{$r['status']='FAIL_CLOSED_DIAGNOSTIC_ONLY';$r['errors']+=@($_.Exception.Message);throw}
finally{
 $r | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath (Join-Path $Evidence 'native_saved_sum_ab_unrank.json') -Encoding utf8
 Write-Output ('SAVED_SUM_AB_UNRANK_STATUS='+$r['status'])
 Write-Output ('A_UNRANK_EC='+$r['a_unrank_ec']+'|B_UNRANK_EC='+$r['b_unrank_ec'])
 Write-Output ('B_ORDER='+($r['b_order'] -join ' '))
 Write-Output 'STAGE01=NOT_ACCEPTED'
}
