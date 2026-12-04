# QA-only focused runtime-helper probe. This never accepts Stage1.
[CmdletBinding()]
param([string]$Runtime='verified_runtime',[string]$Evidence='poststir_runtime_helper_evidence')
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$source='43639fd211e81bda5fac08ddcecec5df0fbebf13'
$exeSha='192b7bd3c06a64ef57bfe1ea7f04e5d5d511ae9cd07323cfd211710891e2069d'
$baseSha='2eba3f2eb9f826b992ffaf4054db9a09da38f4ae2687168173be4a16fd08b11b'
$markerToken='APL_GERMAN_POSTSTIR_RUNTIME_HELPER_DIAGNOSTIC_V1|SOURCE=43639fd211e81bda5fac08ddcecec5df0fbebf13|REFERENCE_RUN=46506120904|HELPER=PostStirSavedTotal|CALL=PostStirSavedSum|STAGE01=NOT_ACCEPTED'
$functionNames=@('OracleInit','RegularMod','Save','BuildStones','Factorial','PermutationUnrank1','PostStirSavedSum','GateReset')
$r=[ordered]@{
 schema='APL_GERMAN_POSTSTIR_RUNTIME_HELPER_NATIVE_V1'
 status='STARTED'
 stage01='NOT_ACCEPTED'
 source_commit=$source
 qa_commit=$env:GITHUB_SHA
 runtime_verified=$false
 native_executed=$false
 process_stopped=$false
 marker_exact=$false
 function_compile_exact=$false
 oracle_init_exact=$false
 helper_runtime_call_exact=$false
 rank_order_exact=$false
 errors=@()
}
New-Item -ItemType Directory -Force $Evidence | Out-Null
$Evidence=(Resolve-Path -LiteralPath $Evidence).Path
try {
 if(-not $env:RUNNER_TEMP){throw 'RUNNER_TEMP_MISSING'}
 $rt=(Resolve-Path -LiteralPath $Runtime).Path
 $exe=Join-Path $rt 'NARS2000.exe'
 if(@(Get-ChildItem -LiteralPath $rt -File).Count -ne 4){throw 'NARS_RUNTIME_FILE_COUNT_INVALID'}
 if((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant() -cne $exeSha){throw 'NARS_EXE_SHA_MISMATCH'}
 if((Get-Item -LiteralPath $exe).VersionInfo.FileVersion -cne '0.5.14.11'){throw 'NARS_VERSION_MISMATCH'}
 $r['runtime_verified']=$true
 $official=Join-Path $env:RUNNER_TEMP 'nars_2by2_poststir_runtime_helper.ws.nars'
 Invoke-WebRequest -Uri 'https://www.nars2000.org/download/workspaces/2by2.ws.nars' -OutFile $official -MaximumRedirection 3 -TimeoutSec 90
 if((Get-FileHash -LiteralPath $official -Algorithm SHA256).Hash.ToLowerInvariant() -cne $baseSha){throw 'BASE_WORKSPACE_SHA_MISMATCH'}
 $prefix=Join-Path $env:RUNNER_TEMP 'apl_german_poststir_runtime_helper'
 $candidate=$prefix+'.ws.nars'
 $values=Join-Path $env:RUNNER_TEMP 'apl_german_poststir_runtime_helper_values.txt'
 $marker=Join-Path $env:RUNNER_TEMP 'apl_german_poststir_runtime_helper_marker.txt'
 $receipt=Join-Path $Evidence 'poststir_runtime_helper_candidate.json'
 foreach($f in @($candidate,$values,$marker)){if(Test-Path -LiteralPath $f){throw 'PREEXISTING_PROBE_FILE'}}
 & python qa/nars-interface/stage01_saved_sum_runtime_helper_probe.py --repo-root . --source $official --candidate $candidate --receipt $receipt --values $values --marker $marker
 if($LASTEXITCODE -ne 0){throw 'CANDIDATE_GENERATION_FAILED'}
 $m=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
 if($m.stage01 -cne 'NOT_ACCEPTED' -or $m.native_executed -ne $false -or $m.source_commit -cne $source -or $m.qa_commit -cne $env:GITHUB_SHA -or $m.function_count -ne 8 -or ($m.function_names -join ',') -cne ($functionNames -join ',') -or $m.runtime_helper_name -cne 'PostStirSavedTotal' -or $m.runtime_call_expression -cne "⍎'PostStirSavedTotal bowls'"){throw 'CANDIDATE_CONTRACT_INVALID'}
 if((Get-FileHash -LiteralPath $candidate -Algorithm SHA256).Hash.ToLowerInvariant() -cne $m.candidate_sha256){throw 'CANDIDATE_SHA_MISMATCH'}
 $r['candidate_sha256']=$m.candidate_sha256
 $r['source_manifest_sha256']=$m.source_manifest_sha256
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
 if(-not $p.HasExited){
  & taskkill.exe /PID $p.Id /T /F 2>&1 | Out-Null
  try{Wait-Process -Id $p.Id -Timeout 8 -ErrorAction Stop}catch{}
  $p.Refresh()
 }
 if(-not $p.HasExited){throw 'NARS_PROCESS_NOT_TERMINATED'}
 $r['process_stopped']=$true
 if(Test-Path -LiteralPath $marker -PathType Leaf){
  [byte[]]$actual=[IO.File]::ReadAllBytes($marker)
  [byte[]]$expected=[Text.Encoding]::ASCII.GetBytes($markerToken)
  $r['marker_exact']=($actual.Length -eq $expected.Length -and [Convert]::ToBase64String($actual) -ceq [Convert]::ToBase64String($expected))
  Copy-Item -LiteralPath $marker -Destination (Join-Path $Evidence 'native_attempt_marker.txt') -Force
 }
 if(-not(Test-Path -LiteralPath $values -PathType Leaf)){throw 'NATIVE_VALUES_FILE_MISSING'}
 Copy-Item -LiteralPath $values -Destination (Join-Path $Evidence 'native_runtime_helper_values.txt') -Force
 $r['raw_values_sha256']=(Get-FileHash -LiteralPath $values -Algorithm SHA256).Hash.ToLowerInvariant()
 $map=@{}
 foreach($line in [IO.File]::ReadAllLines($values)){
  $i=$line.IndexOf('=')
  if($i -gt 0){
   $k=$line.Substring(0,$i)
   $value=$line.Substring($i+1).Trim()
   if($map.ContainsKey($k)){
    if($map[$k] -cne $value){throw ('CONFLICTING_DUPLICATE_FIELD='+$k)}
    continue
   }
   $map[$k]=$value
  }
 }
 $r['native_values_fields']=@($map.Keys | Sort-Object)
 $r['write_helper_fx']=$map['WRITE_HELPER_FX']
 $r['log_helper_fx']=$map['LOG_HELPER_FX']
 $r['stage01_fix_helper']=$map['STAGE01_FIX_HELPER']
 $r['fx_count']=$map['FX_COUNT']
 $r['outer_ec']=$map['OUTER_EC']
 $r['outer_et']=$map['OUTER_ET']
 $r['runtime_main_compile_ec']=$map['RUNTIME_MAIN_COMPILE_EC']
 $r['runtime_main_compile_et']=$map['RUNTIME_MAIN_COMPILE_ET']
 $r['runtime_main_compile_payload']=$map['RUNTIME_MAIN_COMPILE_PAYLOAD']
 $r['runtime_main_call_ec']=$map['RUNTIME_MAIN_CALL_EC']
 $r['runtime_main_call_et']=$map['RUNTIME_MAIN_CALL_ET']
 $r['runtime_main_call_payload']=$map['RUNTIME_MAIN_CALL_PAYLOAD']
 $r['oracle_init_ec']=$map['ORACLE_INIT_EC']
 $r['oracle_init_et']=$map['ORACLE_INIT_ET']
 $r['oracle_init_payload']=$map['ORACLE_INIT_PAYLOAD']
 $r['helper_nc']=$map['HELPER_NC']
 $r['poststir_saved_sum_ec']=$map['POSTSTIR_SAVED_SUM_EC']
 $r['poststir_saved_sum_et']=$map['POSTSTIR_SAVED_SUM_ET']
 $r['poststir_saved_sum_payload']=$map['POSTSTIR_SAVED_SUM_PAYLOAD']
 $r['saved_shape']=$map['SAVED_SHAPE']
 $r['saved_value']=$map['SAVED_VALUE']
 $r['saved_expected_match']=$map['SAVED_EXPECTED_MATCH']
 $r['rank_ec']=$map['RANK_EC']
 $r['rank_et']=$map['RANK_ET']
 $r['rank_payload']=$map['RANK_PAYLOAD']
 $r['rank_value']=$map['RANK_VALUE']
 $r['order_ec']=$map['ORDER_EC']
 $r['order_et']=$map['ORDER_ET']
 $r['order_payload']=$map['ORDER_PAYLOAD']
 $r['order_shape']=$map['ORDER_SHAPE']
 $r['order_value']=$map['ORDER_VALUE']
 $compile=$true
 foreach($name in $functionNames){
  $prefix=$name+'_FX'
  if($map[$prefix+'_EC'] -notin @('1','2') -or $map[$prefix+'_ET'] -cne '0 0' -or $map[$prefix+'_PAYLOAD'] -cne $name){$compile=$false}
 }
 $r['function_compile_exact']=$compile -and $r['fx_count'] -ceq '8'
 $r['runtime_main_compile_exact']=($r['runtime_main_compile_ec'] -in @('1','2') -and $r['runtime_main_compile_et'] -ceq '0 0' -and $r['runtime_main_compile_payload'] -ceq 'QAS01RuntimeHelperMain')
 $r['runtime_main_call_exact']=($r['runtime_main_call_ec'] -in @('1','2') -and $r['runtime_main_call_et'] -ceq '0 0' -and $r['runtime_main_call_payload'] -ceq '1')
 $r['outer_ec_exact']=($r['outer_ec'] -in @('1','2') -and $r['outer_et'] -ceq '0 0')
 $r['oracle_init_exact']=($r['oracle_init_ec'] -in @('1','2','3') -and $r['oracle_init_et'] -ceq '0 0' -and $r['helper_nc'] -cne '0')
 $r['helper_runtime_call_exact']=($r['poststir_saved_sum_ec'] -in @('1','2') -and $r['poststir_saved_sum_et'] -ceq '0 0' -and $r['saved_shape'] -ceq '' -and $r['saved_value'] -ceq '100708267288059713314829316268484574251' -and $r['saved_expected_match'] -ceq '1')
 $r['rank_order_exact']=($r['rank_ec'] -in @('1','2') -and $r['rank_et'] -ceq '0 0' -and $r['rank_value'] -ceq '491' -and $r['order_ec'] -in @('1','2') -and $r['order_et'] -ceq '0 0' -and $r['order_shape'] -ceq '6' -and $r['order_value'] -ceq '5 1 3 6 2 4')
 $complete=$r['runtime_verified'] -and $r['native_executed'] -and $r['process_stopped'] -and $r['marker_exact'] -and $r['function_compile_exact'] -and $r['runtime_main_compile_exact'] -and $r['runtime_main_call_exact'] -and $r['outer_ec_exact'] -and $r['oracle_init_exact'] -and $r['helper_runtime_call_exact'] -and $r['rank_order_exact']
 if($complete){$r['status']='POSTSTIR_RUNTIME_HELPER_COMPLETE_NOT_STAGE01'}else{$r['status']='POSTSTIR_RUNTIME_HELPER_PARTIAL_NOT_STAGE01'}
}
catch{
 $r['status']='FAIL_CLOSED_DIAGNOSTIC_ONLY'
 $r['errors']+=@($_.Exception.Message)
 throw
}
finally{
 $r | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath (Join-Path $Evidence 'native_poststir_runtime_helper.json') -Encoding utf8
 Write-Output ('POSTSTIR_RUNTIME_HELPER_STATUS='+$r['status'])
 Write-Output ('POSTSTIR_SAVED_SUM_EC='+$r['poststir_saved_sum_ec'])
 Write-Output ('POSTSTIR_SAVED_VALUE='+$r['saved_value'])
 Write-Output ('POSTSTIR_RANK='+$r['rank_value'])
 Write-Output ('POSTSTIR_ORDER='+$r['order_value'])
 Write-Output 'STAGE01=NOT_ACCEPTED'
}