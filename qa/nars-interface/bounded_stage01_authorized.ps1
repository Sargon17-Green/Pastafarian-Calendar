# Disposable GitHub Windows VM. Stage1 acceptance only with original suite and independent byte gate.
[CmdletBinding()]
param([string]$Runtime='verified_runtime',[string]$Evidence='stage01_chunked_evidence')
# Diagnostic only: PostStir12 calls the permutation alias twelve times.
function Read-Stage01PermutationTrace {
 param([AllowNull()][string]$Raw,[string]$Header,[string[]]$Tokens)
 $result=[ordered]@{prefix_exact=$false;events=@();next_expected=$null;complete_calls=0;status='UNVERIFIED'}
 if($Tokens.Count -ne 98 -or @($Tokens | Where-Object { $_ -cnotmatch '^U[0-9]{3}[SE]$' }).Count -ne 0){throw 'PERMUTATION_TRACE_TOKEN_CONTRACT_FAILED'}
 if($null -eq $Raw -or -not $Raw.StartsWith($Header,[StringComparison]::Ordinal)){return $result}
 $body=$Raw.Substring($Header.Length)
 $expectedCount=12*$Tokens.Count
 if($body.Length % 5 -ne 0 -or $body.Length -gt 5*$expectedCount){return $result}
 $n=[int]($body.Length/5)
 $events=@()
 for($i=0;$i -lt $n;$i++){
   $event=$body.Substring(5*$i,5)
   if($event -cne $Tokens[$i % $Tokens.Count]){return $result}
   $events+= $event
 }
 $result.prefix_exact=$true
 $result.events=$events
 $result.complete_calls=[int][Math]::Floor($n/$Tokens.Count)
 if($n -lt $expectedCount){$result.next_expected=$Tokens[$n % $Tokens.Count]}
 $result.status=if($n -eq $expectedCount){'COMPLETED'}elseif($n -gt 0){'INCOMPLETE'}else{'NOT_STARTED'}
 return $result
}
$Count=95
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
if($Count -ne 95){throw 'STAGE01_95_REQUIRED'}
New-Item -ItemType Directory -Force $Evidence | Out-Null
$Evidence=(Resolve-Path -LiteralPath $Evidence).Path
$expectedExe='192b7bd3c06a64ef57bfe1ea7f04e5d5d511ae9cd07323cfd211710891e2069d'
$source='b93ba0b9e4e15ba8fa7903b8bff827763b39507c'
$indices=@((1..18 | ForEach-Object { $_ * 5 }) + @(91,92,93,94,95))
if($indices.Count -ne 23 -or $indices[-1] -ne 95){throw 'STAGE01_TAIL_CHUNK_BOUNDARIES_INVALID'}
$acceptToken='APL_GERMAN_STAGE01_NATIVE_PASS_V1|SOURCE=b93ba0b9e4e15ba8fa7903b8bff827763b39507c|FILES=5|FX=95|TEST=STAGE01_PASS'
$r=[ordered]@{
 schema='APL_GERMAN_STAGE01_NATIVE_CHUNKED_V1'
 status='STARTED'
 count=$Count
 stage01='NOT_ACCEPTED'
 source_commit=$source
 runtime_verified=$false
 candidate_sha256=$null
 interpreter_executed=$false
 final_marker=@{exists=$false;exact=$false}
 checkpoints=@()
 last_contiguous_after=-1
 noncontiguous_exact=$false
 errors=@()
}
try {
 if(-not $env:RUNNER_TEMP){throw 'RUNNER_TEMP_MISSING'}
 $root=(Resolve-Path -LiteralPath $Runtime).Path
 $exe=Join-Path $root 'NARS2000.exe'
 if(@(Get-ChildItem -LiteralPath $root -File).Count -ne 4){throw 'RUNTIME_FILE_COUNT_NOT_FOUR'}
 if((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant() -cne $expectedExe){throw 'NARS_EXE_SHA_MISMATCH'}
 if((Get-Item -LiteralPath $exe).VersionInfo.FileVersion -cne '0.5.14.11'){throw 'NARS_VERSION_MISMATCH'}
 $r['runtime_verified']=$true
 $ws=Join-Path $env:RUNNER_TEMP 'official_2by2_chunked_stage01.ws.nars'
 Invoke-WebRequest -Uri 'https://www.nars2000.org/download/workspaces/2by2.ws.nars' -OutFile $ws -MaximumRedirection 3 -TimeoutSec 90
 if((Get-Item -LiteralPath $ws).Length -lt 50 -or (Get-Item -LiteralPath $ws).Length -gt 25000000){throw 'REFERENCE_WORKSPACE_SIZE_OUT_OF_BOUNDS'}
 $r['workspace_source_sha256']=(Get-FileHash -LiteralPath $ws -Algorithm SHA256).Hash.ToLowerInvariant()
 $prefix=Join-Path $env:RUNNER_TEMP 'apl_german_stage01_chunked_candidate'
 $candidate=$prefix+'.ws.nars'
 $receipt=Join-Path $Evidence 'progress_candidate.json'
 $marker=Join-Path $env:RUNNER_TEMP 'apl_german_stage01_chunked.txt'
 if(Test-Path -LiteralPath $marker){throw 'FINAL_MARKER_PREEXISTS'}
 & python qa/nars-interface/stage01_authorized_import.py --repo-root . --source $ws --candidate $candidate --receipt $receipt --marker $marker
 if($LASTEXITCODE -ne 0){throw 'PROGRESS_GENERATOR_FAILED'}
 $meta=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
 if($meta.schema -cne 'APL_GERMAN_STAGE01_CHUNKED_CANDIDATE_V1' -or $meta.status -cne 'GENERATED_NOT_NATIVE_VALIDATED' -or $meta.native_executed -ne $false -or $meta.stage01 -cne 'NOT_ACCEPTED' -or $meta.function_count -ne 95 -or $meta.unique_function_count -ne 95 -or $meta.source_file_count -ne 5 -or $meta.chunk_size -ne 5 -or $meta.tail_start -ne 90 -or $meta.tail_chunk_size -ne 1 -or $meta.chunk_count -ne 23 -or $meta.source_commit -cne $source -or $meta.test_entrypoint -cne 'RunStage01Tests' -or $meta.final_expression -cne 'SAME_EC_AFTER_TEST'){throw 'STAGE01_CANDIDATE_METADATA_CONTRACT_FAILED'}
 if($meta.marker_token -cne $acceptToken){throw 'STAGE01_ACCEPTANCE_TOKEN_MISMATCH'}
 if($meta.marker_path -cne $marker -or $meta.chunk_records.Count -ne 23 -or $meta.function_names.Count -ne 95 -or @($meta.function_names | Sort-Object -Unique).Count -ne 95){throw 'STAGE01_CANDIDATE_MANIFEST_INVALID'}
 foreach($i in 0..($indices.Count-1)){
   $point=$meta.chunk_records[$i]
   $after=$indices[$i]
   $expectedPath=Join-Path $env:RUNNER_TEMP (('apl_german_stage01_chunked_after_{0:D2}.txt') -f $after)
   $previous=if($i -eq 0){0}else{[int]$indices[$i-1]}
   if($point.fx_in_chunk -ne ($after-$previous)){throw 'CHECKPOINT_FUNCTIONS_PER_CHUNK_MISMATCH'}
   if($point.after -ne $after -or $point.marker_path -cne $expectedPath){throw 'CHECKPOINT_PATH_OR_INDEX_MISMATCH'}
   if(Test-Path -LiteralPath $expectedPath){throw 'CHECKPOINT_PREEXISTS'}
   if($point.name -cne $meta.function_names[$after-1]){throw 'CHECKPOINT_NAME_MISMATCH'}
   [byte[]]$expectedToken=[Text.Encoding]::ASCII.GetBytes([string]$point.token)
   $tokenSha=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($expectedToken)).ToLowerInvariant()
   if($point.expected_bytes -ne $expectedToken.Length -or $point.token_sha256 -cne $tokenSha){throw 'CHECKPOINT_TOKEN_HASH_MISMATCH'}
   $expectedName=if($after -eq 0){'START'}else{[string]$meta.function_names[$after-1]}
   if($point.name -cne $expectedName){throw 'CHECKPOINT_FUNCTION_NAME_MISMATCH'}
 }
 $csha=(Get-FileHash -LiteralPath $candidate -Algorithm SHA256).Hash.ToLowerInvariant()
 if($csha -cne $meta.candidate_sha256){throw 'CANDIDATE_HASH_MISMATCH'}
 $r['candidate_sha256']=$csha
 $r['checkpoint_manifest_sha256']=(Get-FileHash -LiteralPath $receipt -Algorithm SHA256).Hash.ToLowerInvariant()
 $r['outer_lx_chars']=[int]$meta.outer_lx_chars
 foreach($key in @('start','return','ec','et','payload','done','trace_helper_fx','trace_main_fx','trace_run_fx','trace','trace_shape_values','trace_value_helper_fx','trace_value_helper_compile_ec','trace_value_helper_compile_et','trace_value_helper_compile_payload','trace_ec','trace_et','trace_payload','trace_def_count','trace_compile_ec','trace_compile_et','trace_compile_payload','sauce_trace','sauce_trace_ec','sauce_trace_et','sauce_trace_payload','sauce_trace_def_count','sauce_trace_compile_ec','sauce_trace_compile_et','sauce_trace_compile_payload','sauce_trace_main_fx','poststir_trace','poststir_trace_helper_fx','poststir_trace_helper_compile_ec','poststir_trace_helper_compile_et','poststir_trace_helper_compile_payload','poststir_trace_main_fx','poststir_trace_def_count','poststir_trace_compile_ec','poststir_trace_compile_et','poststir_trace_compile_payload','permutation_trace','permutation_values','permutation_trace_helper_fx','permutation_trace_helper_compile_ec','permutation_trace_helper_compile_et','permutation_trace_helper_compile_payload','permutation_value_helper_fx','permutation_value_helper_compile_ec','permutation_value_helper_compile_et','permutation_value_helper_compile_payload','permutation_trace_main_fx','permutation_trace_def_count','permutation_trace_compile_ec','permutation_trace_compile_et','permutation_trace_compile_payload','diagnostic_setup_helpers','diagnostic_setup_permutation','diagnostic_setup_poststir','diagnostic_setup_sauce','saved_sum_ab_helper_fx','saved_sum_ab_values','saved_sum_ab_fx','saved_sum_ab_compile_ec','saved_sum_ab_compile_et','saved_sum_ab_compile_payload','saved_sum_ab_diag_ec','saved_sum_ab_ec','saved_sum_ab_et','saved_sum_ab_payload','subtest_probe_header','subtest_ownership_start','subtest_ownership_ec','subtest_ownership_et','subtest_ownership_payload','ownership_trace','ownership_trace_main_fx','ownership_trace_def_count','ownership_trace_compile_ec','ownership_trace_compile_et','diagnostic_setup_ownership')) {
   $expectedPath=Join-Path $env:RUNNER_TEMP ('apl_german_stage01_chunked_suite_'+$key+'.txt')
   if($meta.suite_paths.$key -cne $expectedPath -or (Test-Path -LiteralPath $expectedPath)){throw 'SUITE_RECEIPT_PATH_INVALID_OR_PREEXISTS'}
 }
 $r['qa_commit']=$env:GITHUB_SHA
 $p=Start-Process -FilePath $exe -ArgumentList ('"'+$prefix+'"') -WorkingDirectory $root -PassThru
 $r['interpreter_executed']=$true
 $r['process_id']=$p.Id
 $deadline=[DateTime]::UtcNow.AddSeconds(600)
 $want=[Text.Encoding]::ASCII.GetBytes($acceptToken)
 if($want.Length -ne 113){throw 'STAGE01_ACCEPTANCE_TOKEN_LENGTH_MISMATCH'}
 while([DateTime]::UtcNow -lt $deadline){
   if(Test-Path -LiteralPath $meta.suite_paths.done -PathType Leaf){
     if((Get-Item -LiteralPath $meta.suite_paths.done).Length -ge 1){break}
   }
   Start-Sleep -Milliseconds 250
   $p.Refresh()
   if($p.HasExited){break}
 }
 $p.Refresh()
 $wasRunning=-not $p.HasExited
 $r['process_was_running_at_cutoff']=$wasRunning
 $r['deadline_elapsed']=([DateTime]::UtcNow -ge $deadline)
 $r['native_fx']='NOT_CONFIRMED'
 if($wasRunning){
   & taskkill.exe /PID $p.Id /T /F 2>&1 | Out-Null
   try{Wait-Process -Id $p.Id -Timeout 8 -ErrorAction Stop}catch{}
   $p.Refresh()
 }
 if(-not $p.HasExited){throw 'NARS_PROCESS_NOT_TERMINATED'}
 # File handles from ⎕NCREATE can remain exclusive until NARS exits.
 # Read and hash all native evidence ONLY after process termination.
 $target=Join-Path $Evidence 'checkpoint_files'
 New-Item -ItemType Directory -Force $target | Out-Null
 $gap=$false
 $last=-1
 $inconsistent=$false
 $rows=@()
 for($i=0;$i -lt $indices.Count;$i++){
   $point=$meta.chunk_records[$i]
   $path=[string]$point.marker_path
   $exists=Test-Path -LiteralPath $path -PathType Leaf
   [byte[]]$bytes=@()
   if($exists){
     $bytes=[IO.File]::ReadAllBytes($path)
     Copy-Item -LiteralPath $path -Destination (Join-Path $target ('after_{0:D2}.txt' -f [int]$point.after)) -Force
   }
   [byte[]]$expected=[Text.Encoding]::ASCII.GetBytes([string]$point.token)
   $match=$exists -and $bytes.Length -eq $expected.Length -and ([Convert]::ToBase64String($bytes) -ceq [Convert]::ToBase64String($expected))
   if(-not $match){$gap=$true}
   if($match -and $gap){$inconsistent=$true}
   if($match -and -not $gap){$last=[int]$point.after}
   $sha=if($exists){(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()}else{$null}
   $rows+=@{after=[int]$point.after;name=[string]$point.name;exists=[bool]$exists;exact=[bool]$match;bytes=$bytes.Length;sha256=$sha}
 }
 $r['checkpoints']=$rows
 $r['last_contiguous_after']=$last
 $r['noncontiguous_exact']=$inconsistent
 $existsFinal=Test-Path -LiteralPath $marker -PathType Leaf
 [byte[]]$actualFinal=@()
 if($existsFinal){
   $actualFinal=[IO.File]::ReadAllBytes($marker)
   Copy-Item -LiteralPath $marker -Destination (Join-Path $Evidence 'final_native_marker.txt') -Force
 }
 $matchFinal=$existsFinal -and $actualFinal.Length -eq $want.Length -and ([Convert]::ToBase64String($actualFinal) -ceq [Convert]::ToBase64String($want))
 $finalSha=if($existsFinal){(Get-FileHash -LiteralPath $marker -Algorithm SHA256).Hash.ToLowerInvariant()}else{$null}
 $r['final_marker']=@{exists=[bool]$existsFinal;exact=[bool]$matchFinal;bytes=$actualFinal.Length;expected_bytes=$want.Length;sha256=$finalSha}
 $suite=@{}
 foreach($key in @('start','return','ec','et','payload','done','trace_helper_fx','trace_main_fx','trace_run_fx','trace','trace_shape_values','trace_value_helper_fx','trace_value_helper_compile_ec','trace_value_helper_compile_et','trace_value_helper_compile_payload','trace_ec','trace_et','trace_payload','trace_def_count','trace_compile_ec','trace_compile_et','trace_compile_payload','sauce_trace','sauce_trace_ec','sauce_trace_et','sauce_trace_payload','sauce_trace_def_count','sauce_trace_compile_ec','sauce_trace_compile_et','sauce_trace_compile_payload','sauce_trace_main_fx','poststir_trace','poststir_trace_helper_fx','poststir_trace_helper_compile_ec','poststir_trace_helper_compile_et','poststir_trace_helper_compile_payload','poststir_trace_main_fx','poststir_trace_def_count','poststir_trace_compile_ec','poststir_trace_compile_et','poststir_trace_compile_payload','permutation_trace','permutation_values','permutation_trace_helper_fx','permutation_trace_helper_compile_ec','permutation_trace_helper_compile_et','permutation_trace_helper_compile_payload','permutation_value_helper_fx','permutation_value_helper_compile_ec','permutation_value_helper_compile_et','permutation_value_helper_compile_payload','permutation_trace_main_fx','permutation_trace_def_count','permutation_trace_compile_ec','permutation_trace_compile_et','permutation_trace_compile_payload','diagnostic_setup_helpers','diagnostic_setup_permutation','diagnostic_setup_poststir','diagnostic_setup_sauce','saved_sum_ab_helper_fx','saved_sum_ab_values','saved_sum_ab_fx','saved_sum_ab_compile_ec','saved_sum_ab_compile_et','saved_sum_ab_compile_payload','saved_sum_ab_diag_ec','saved_sum_ab_ec','saved_sum_ab_et','saved_sum_ab_payload','subtest_probe_header','subtest_ownership_start','subtest_ownership_ec','subtest_ownership_et','subtest_ownership_payload')){
   $path=[string]$meta.suite_paths.$key
   if(Test-Path -LiteralPath $path -PathType Leaf){
     Copy-Item -LiteralPath $path -Destination (Join-Path $Evidence ('suite_'+$key+'.txt')) -Force
     $suite[$key]=[IO.File]::ReadAllText($path)
   }else{$suite[$key]=$null}
 }
 $r['suite_start_exact']=($suite.start -ceq ('APL_GERMAN_STAGE01_START|SOURCE='+$source))
 $r['suite_return_exact']=($suite.return -ceq ('APL_GERMAN_STAGE01_RETURN|SOURCE='+$source))
 $r['suite_receipts_attempted_exact']=($suite.done -ceq ('APL_GERMAN_STAGE01_RECEIPTS_ATTEMPTED|SOURCE='+$source))
 $r['suite_ec']=$suite.ec
 $r['suite_error_type']=$suite.et
 $r['suite_payload']=$suite.payload
 # Diagnostics never participate in acceptance. Validate the raw trace as
 # an exact prefix of its source-anchored ordered token manifest.
 $r['trace_definition_count']=$suite.trace_def_count
 $r['trace_compile_ec']=$suite.trace_compile_ec
 $r['trace_compile_et']=$suite.trace_compile_et
 $r['trace_compile_payload']=$suite.trace_compile_payload
 $r['trace_compile_exact']=($suite.trace_helper_fx -ceq 'QAS01T' -and $suite.trace_main_fx -ceq 'QAS01TraceMain' -and $suite.trace_run_fx -ceq 'QAS01TraceRun' -and $suite.trace_def_count -ceq [string]$meta.trace_definition_lines -and $suite.trace_compile_ec -cin @('1','2'))
 $r['trace_value_helper_fx']=$suite.trace_value_helper_fx
 $r['trace_value_helper_compile_ec']=$suite.trace_value_helper_compile_ec
 $r['trace_value_helper_compile_et']=$suite.trace_value_helper_compile_et
 $r['trace_value_helper_compile_payload']=$suite.trace_value_helper_compile_payload
 $r['trace_value_helper_compile_exact']=($suite.trace_value_helper_fx -ceq 'QAS01TracePV' -and $suite.trace_value_helper_compile_ec -cin @('1','2') -and $suite.trace_value_helper_compile_et -ceq '0 0' -and $suite.trace_value_helper_compile_payload -ceq 'QAS01TracePV')
 $r['trace_ec']=$suite.trace_ec
 $r['trace_et']=$suite.trace_et
 $r['trace_payload']=$suite.trace_payload
 $r['trace_prefix_exact']=$false
 $r['trace_events']=@()
 $r['trace_next_expected']=$null
 $traceHeader=('APL_GERMAN_STAGE01_TRACE_V7|SOURCE='+$source+'|PATCH=TRACE_ONLY_LINE315_316_VECTOR_ALIAS|PRIOR_NATIVE=47441938506|PROBE=NOT_REPEATED|SUBTEST=323_ONE_PER_RUN_EC_ET_RAW_PAYLOAD_CAPTURE_STOP|OWNERSHIP_TRACE=SEPARATE_TIE_STATEMENT_START_END|LOCKED=LINE234+237+280|SPAN=278-288+312-316+323-325|')
 $patch=$meta.trace_monkey_patch
 if($patch.scope -cne 'OWNER_AUTHORIZED_LOCKED_SOURCE_ONLY' -or $patch.original_acceptance_unchanged -ne $true -or $patch.patches.Count -ne 3){throw 'TRACE_MONKEY_PATCH_CONTRACT_FAILED'}
$line315Header=('APL_GERMAN_STAGE01_LINE315_PRIOR_EVIDENCE_V1|SOURCE='+$source+'|RUN=47441938506|PROBE=NOT_REPEATED|LINE=315|')
$line315Anchor="  AssertEqual (⊂6) (⊂⍴⊃s1[1]) (⊂'Der Sauce-Lauf endet mit genau sechs Schüsseln')"
$line315AliasPatch="  AssertEqual (⊂,6) (⊂⍴⊃s1[1]) (⊂'Der Sauce-Lauf endet mit genau sechs Schüsseln')"
$line316Header=('APL_GERMAN_STAGE01_LINE316_PRIOR_EVIDENCE_V1|SOURCE='+$source+'|RUN=47441938506|PROBE=NOT_REPEATED|LINE=316|')
$line316Anchor="  AssertEqual (⊂6) (⊂⍴⊃s1[2]) (⊂'Der Sauce-Lauf bewahrt genau die Ordnung von Tropfen 46')"
$line316AliasPatch="  AssertEqual (⊂,6) (⊂⍴⊃s1[2]) (⊂'Der Sauce-Lauf bewahrt genau die Ordnung von Tropfen 46')"
if($meta.trace_line315_probe_header -cne $line315Header -or $meta.trace_line315_probe_source_line -ne 315 -or $meta.trace_line315_probe_source_anchor -cne $line315Anchor -or $meta.trace_line315_probe_diagnostic_only -ne $true -or $meta.trace_line315_probe_lines.Count -ne 14 -or $meta.trace_line315_alias_patch_diagnostic_only -ne $true -or $meta.trace_line315_alias_patch_source_unchanged -ne $true -or $meta.trace_line315_alias_patch_source_anchor -cne $line315Anchor -or $meta.trace_line315_alias_patch_line -cne $line315AliasPatch -or $meta.trace_line316_probe_header -cne $line316Header -or $meta.trace_line316_probe_source_line -ne 316 -or $meta.trace_line316_probe_source_anchor -cne $line316Anchor -or $meta.trace_line316_probe_lines.Count -ne 14 -or $meta.trace_line316_probe_diagnostic_only -ne $true -or $meta.trace_line316_probe_source_unchanged -ne $true -or $meta.trace_line316_alias_patch_diagnostic_only -ne $true -or $meta.trace_line316_alias_patch_source_unchanged -ne $true -or $meta.trace_line316_alias_patch_source_anchor -cne $line316Anchor -or $meta.trace_line316_alias_patch_line -cne $line316AliasPatch -or $meta.trace_value_helper_definition_lines -ne 2){throw 'TRACE_LINE315_316_PROBE_METADATA_CONTRACT_FAILED'}
$subtestProbeHeader=('APL_GERMAN_STAGE01_SUBTEST_PROBE_V5|SOURCE='+$source+'|SCOPE=DIAGNOSTIC_ONLY|LINE=323|CAPTURE=EC_ET_EC3_SHAPE_UCS_VECTOR|OWNERSHIP_TRACE=SEPARATE_TIE_STATEMENT_START_END|STOP=AFTER_SINGLE_CAPTURE|')
$expectedSubtests=@(
  @{line=323;name='RunStage01OwnershipTests';slug='ownership';execution_name='QAS01OwnershipTraceMain'}
)
if($meta.subtest_probe_header -cne $subtestProbeHeader -or $meta.subtest_probe_payload_encoding -cne 'EC3_UCS_SHAPE_SENTINEL_V1' -or $meta.subtest_probe_count -ne 1 -or $meta.subtest_probe_diagnostic_only -ne $true -or $meta.subtest_probe_one_per_run -ne $true -or $meta.subtest_probe_stop_after_capture -ne $true -or $meta.subtest_probe_original_source_unchanged -ne $true -or $meta.subtest_probe_lines.Count -ne 1 -or $meta.subtest_probe_header_path -cne $meta.suite_paths.subtest_probe_header){throw 'SUBTEST_PROBE_METADATA_CONTRACT_FAILED'}
$ownershipTraceHeader=('APL_GERMAN_STAGE01_OWNERSHIP_TRACE_V1|SOURCE='+$source+'|FUNCTION=RunStage01OwnershipTests|ALIAS=QAS01OwnershipTraceMain|MODE=STATEMENT_START_END|')
if($meta.ownership_trace_header -cne $ownershipTraceHeader -or $meta.ownership_trace_alias -cne 'QAS01OwnershipTraceMain' -or $meta.ownership_trace_path -cne $meta.suite_paths.ownership_trace -or $meta.ownership_trace_diagnostic_only -ne $true -or $meta.ownership_trace_source_unchanged -ne $true -or $meta.ownership_trace_statement_count -lt 1 -or $meta.ownership_trace_tokens.Count -ne (2*$meta.ownership_trace_statement_count) -or $meta.ownership_trace_source_map.Count -ne $meta.ownership_trace_statement_count){throw 'OWNERSHIP_TRACE_METADATA_CONTRACT_FAILED'}
if($meta.ownership_trace_assembly_chunks -lt 1 -or $meta.ownership_trace_part_sizes.Count -ne $meta.ownership_trace_assembly_chunks -or (($meta.ownership_trace_part_sizes | Measure-Object -Sum).Sum -ne $meta.ownership_trace_definition_lines) -or @($meta.ownership_trace_part_sizes | Where-Object { $_ -lt 1 -or $_ -gt $meta.ownership_trace_assembly_part_size }).Count -ne 0){throw 'OWNERSHIP_TRACE_ASSEMBLY_METADATA_INVALID'}
for($i=0;$i -lt $meta.ownership_trace_statement_count;$i++){
  $entry=$meta.ownership_trace_source_map[$i]
  $expectedStart=('O{0:D3}S' -f ($i+1));$expectedEnd=('O{0:D3}E' -f ($i+1))
  if($entry.ordinal -ne ($i+1) -or $entry.start_token -cne $expectedStart -or $entry.end_token -cne $expectedEnd -or $meta.ownership_trace_tokens[2*$i] -cne $expectedStart -or $meta.ownership_trace_tokens[(2*$i)+1] -cne $expectedEnd -or $entry.source_line -lt 22 -or $entry.source_line -gt 95){throw 'OWNERSHIP_TRACE_SOURCE_MAP_INVALID'}
}
$spec=$expectedSubtests[0];$probe=$meta.subtest_probe_lines[0];$prefix='subtest_'+$spec.slug+'_'
$start=('APL_GERMAN_STAGE01_SUBTEST_V3|SOURCE='+$source+'|LINE='+$spec.line+'|NAME='+$spec.name+'|PHASE=START')
$traceEnd=('{0:D4}E' -f [int]$spec.line)
$startKey=$prefix+'start';$ecKey=$prefix+'ec';$etKey=$prefix+'et';$payloadKey=$prefix+'payload'
if($probe.line -ne $spec.line -or $probe.name -cne $spec.name -or $probe.slug -cne $spec.slug -or $probe.execution_name -cne $spec.execution_name -or $probe.ownership_trace_path -cne $meta.suite_paths.ownership_trace -or $probe.start_token -cne $start -or $probe.trace_end_token -cne $traceEnd -or $probe.start_path -cne $meta.suite_paths.$startKey -or $probe.ec_path -cne $meta.suite_paths.$ecKey -or $probe.et_path -cne $meta.suite_paths.$etKey -or $probe.payload_path -cne $meta.suite_paths.$payloadKey){throw 'SUBTEST_PROBE_SOURCE_ANCHOR_FAILED_323'}
 $anchors=@(
   @{line=234;before="  AssertEqual (⊂7) (⊂⍴hidden) (⊂'Die normative Referenz erzeugt genau sieben verborgene Tropfen')";old='(⊂7)';new='(⊂,7)'},
   @{line=237;before="  AssertEqual (⊂46) (⊂⍴visible) (⊂'Die normative Referenz erzeugt genau 46 sichtbare Tropfen')";old='(⊂46)';new='(⊂,46)'},
   @{line=280;before="  w1←WeavingUnrank (⊂1 1 1) 1";old='(⊂1 1 1) 1';new='((⊂1 1 1),(⊂1))'}
 )
 for($i=0;$i -lt 3;$i++){
   $a=$anchors[$i]
   $v=$patch.patches[$i]
   if($v.line -ne $a.line -or $v.before -cne $a.before -or $v.after -cne $a.before.Replace($a.old,$a.new)){throw 'TRACE_MONKEY_PATCH_ANCHOR_FAILED'}
 }
 $r['trace_monkey_patch']=$patch
 if($meta.trace_header -cne $traceHeader -or $meta.trace_diagnostic_only -ne $true -or $meta.trace_tokens.Count -ne 150){throw 'TRACE_METADATA_CONTRACT_FAILED'}
if($meta.trace_line315_probe_reused_from_run -ne 47441938506 -or $meta.trace_line315_probe_reexecuted -ne $false -or $meta.trace_line316_probe_reused_from_run -ne 47441938506 -or $meta.trace_line316_probe_reexecuted -ne $false){throw 'PRIOR_LINE315_316_PROBES_NOT_REUSED'}
 if($null -ne $suite.trace -and $suite.trace.StartsWith($traceHeader,[StringComparison]::Ordinal)){
   $body=$suite.trace.Substring($traceHeader.Length)
   if($body.Length % 5 -eq 0 -and $body.Length -le 5*$meta.trace_tokens.Count){
     $n=[int]($body.Length/5)
     $valid=$true
     $events=@()
     for($i=0;$i -lt $n;$i++){
       $event=$body.Substring(5*$i,5)
       $events+= $event
       if($event -cne $meta.trace_tokens[$i]){$valid=$false}
     }
     $r['trace_prefix_exact']=$valid
     $r['trace_events']=$events
     if($valid -and $n -lt $meta.trace_tokens.Count){$r['trace_next_expected']=$meta.trace_tokens[$n]}
   }
 }
 $shapeText=[string]$suite.trace_shape_values
 $r['trace_shape_values_text']=$shapeText
 $r['trace_shape_values_header_exact']=($shapeText.StartsWith($line315Header,[StringComparison]::Ordinal))
 $line315Labels=@('S1_SHAPE=','S1_FIRST_ITEM_SHAPE=','S1_FIRST_ITEM_CONTENT_SHAPE=','S1_FIRST_ITEM_CONTENT_SHAPE_RANK=','S1_FIRST_ITEM_CONTENT_DR=','S1_FIRST_ITEM_CONTENT=','SCALAR_SHAPE_MATCH=','VECTOR_SHAPE_MATCH=','SCALAR_ASSERT_STATUS=','SCALAR_ASSERT_TYPE=','VECTOR_ASSERT_STATUS=','VECTOR_ASSERT_TYPE=')
 $missingLine315=@($line315Labels | Where-Object { -not $shapeText.Contains($_) })
 $r['trace_line315_probe_records_exact']=($missingLine315.Count -eq 0)
 $r['trace_line315_probe_exact']=($r['trace_value_helper_compile_exact'] -and $r['trace_shape_values_header_exact'] -and $r['trace_line315_probe_records_exact'])
 $r['trace_line316_values_header_exact']=($shapeText.Contains($line316Header))
 $line316Labels=@('S2_ITEM_SHAPE=','S2_CONTENT_SHAPE=','S2_CONTENT_SHAPE_RANK=','S2_CONTENT_DR=','S2_CONTENT=','S2_SCALAR_SHAPE_MATCH=','S2_VECTOR_SHAPE_MATCH=','S2_SCALAR_ASSERT_STATUS=','S2_SCALAR_ASSERT_TYPE=','S2_VECTOR_ASSERT_STATUS=','S2_VECTOR_ASSERT_TYPE=')
 $missingLine316=@($line316Labels | Where-Object { -not $shapeText.Contains($_) })
 $r['trace_line316_probe_records_exact']=($missingLine316.Count -eq 0)
 $r['trace_line316_probe_exact']=($r['trace_value_helper_compile_exact'] -and $r['trace_line316_values_header_exact'] -and $r['trace_line316_probe_records_exact'])
 $r['trace_shape_probe_exact']=($r['trace_line315_probe_exact'] -and $r['trace_line316_probe_exact'])
 $r['trace_line315_probe_reused_from_run']=$meta.trace_line315_probe_reused_from_run
 $r['trace_line315_probe_reexecuted']=$meta.trace_line315_probe_reexecuted
 $r['trace_line316_probe_reused_from_run']=$meta.trace_line316_probe_reused_from_run
 $r['trace_line316_probe_reexecuted']=$meta.trace_line316_probe_reexecuted
 $r['subtest_probe_header_exact']=($suite.subtest_probe_header -ceq $subtestProbeHeader)
 $r['subtest_probes']=@()
 $spec=$expectedSubtests[0];$prefix='subtest_'+$spec.slug+'_'
 $startText=$suite[$prefix+'start'];$ecText=$suite[$prefix+'ec'];$etText=$suite[$prefix+'et'];$payloadText=$suite[$prefix+'payload']
 $expectedStart=('APL_GERMAN_STAGE01_SUBTEST_V3|SOURCE='+$source+'|LINE='+$spec.line+'|NAME='+$spec.name+'|PHASE=START')
 $startExact=($startText -ceq $expectedStart)
 $ecExists=($null -ne $ecText);$etExists=($null -ne $etText);$payloadExists=($null -ne $payloadText)
 $ecStatus=if($ecExists){$ecText.Trim()}else{$null}
 $errorType=if($etExists){$etText.Trim()}else{$null}
 $ecValid=($ecStatus -cin @('0','1','2','3'))
 $etValid=($null -ne $errorType -and $errorType.Length -gt 0)
 $payloadNumbers=@()
 if($payloadExists){
   $payloadNumbers=@([regex]::Matches([string]$payloadText,'(?<!\d)\d+(?!\d)') | ForEach-Object { [int64]$_.Value })
 }
 $payloadShape=@()
 $payloadCodepoints=@()
 $payloadCaptureExact=$false
 $payloadValue=$null
 if($payloadNumbers.Count -ge 4 -and $payloadNumbers[0] -eq 8000001 -and $payloadNumbers[3] -eq 8000002){
   $payloadRows=[int]$payloadNumbers[1]
   $payloadCols=[int]$payloadNumbers[2]
   if($payloadRows -gt 0 -and $payloadCols -gt 0 -and $payloadNumbers.Count -eq (4 + ($payloadRows*$payloadCols))){
     $payloadShape=@($payloadRows,$payloadCols)
     $payloadCodepoints=@($payloadNumbers[4..($payloadNumbers.Count-1)])
     $payloadCaptureExact=$true
     $payloadValue=$payloadText
   }
 }
 $probeComplete=($startExact -and $ecValid -and $etValid -and $payloadCaptureExact)
 $r['subtest_payload_capture_exact']=$payloadCaptureExact
 $r['subtest_payload_encoding']='EC3_UCS_SHAPE_SENTINEL_V1'
 $r['subtest_payload_shape']=$payloadShape
 $r['subtest_payload_codepoint_count']=$payloadCodepoints.Count
 $r['subtest_probes']=@(@{
   line=323;name='RunStage01OwnershipTests';slug='ownership'
   reached=[bool]$startExact;start_exact=[bool]$startExact
   ec_exists=[bool]$ecExists;et_exists=[bool]$etExists;payload_exists=[bool]$payloadExists
   payload_capture_exact=[bool]$payloadCaptureExact
   payload_encoding='EC3_UCS_SHAPE_SENTINEL_V1'
   payload_shape=@($payloadShape)
   payload_codepoint_count=$payloadCodepoints.Count
   payload_codepoints=@($payloadCodepoints)
   ec_status=$ecStatus;error_type=$errorType;payload=$payloadValue
   complete=[bool]$probeComplete
 })
 $r['subtest_capture_exact']=($r['trace_next_expected'] -ceq '0324S')
 $r['subtest_error_captured']=($probeComplete -and $ecStatus -ceq '0')
 $r['subtest_probe_completed_count']=if($probeComplete){1}else{0}
 $r['subtest_probe_diagnostic_complete']=($r['subtest_probe_header_exact'] -and $r['trace_prefix_exact'] -and $r['subtest_capture_exact'] -and $probeComplete)
 $r['ownership_trace_main_fx']=$suite.ownership_trace_main_fx
 $r['ownership_trace_definition_count']=$suite.ownership_trace_def_count
 $r['ownership_trace_compile_ec']=$suite.ownership_trace_compile_ec
 $r['ownership_trace_compile_et']=$suite.ownership_trace_compile_et
 $r['ownership_trace_compile_exact']=($suite.ownership_trace_main_fx -ceq 'QAS01OwnershipTraceMain' -and $suite.ownership_trace_def_count -ceq [string]$meta.ownership_trace_definition_lines -and $suite.ownership_trace_compile_ec -cin @('1','2') -and $suite.ownership_trace_compile_et -ceq '0 0')
 $r['ownership_trace_header_exact']=$false
 $r['ownership_trace_prefix_exact']=$false
 $r['ownership_trace_events']=@()
 $r['ownership_trace_next_expected']=$null
 $r['ownership_trace_status']='UNVERIFIED'
 $r['ownership_trace_failure_token']=$null
 $r['ownership_trace_failure_source_line']=$null
 $r['ownership_trace_failure_statement']=$null
 $r['ownership_trace_completed_statements']=0
 $r['ownership_trace_diagnostic_complete']=$false
 $ownershipText=[string]$suite.ownership_trace
 if($ownershipText.StartsWith($ownershipTraceHeader,[StringComparison]::Ordinal)){
   $r['ownership_trace_header_exact']=$true
   $ownershipBody=$ownershipText.Substring($ownershipTraceHeader.Length)
   if($ownershipBody.Length % 5 -eq 0 -and $ownershipBody.Length -le 5*$meta.ownership_trace_tokens.Count){
     $n=[int]($ownershipBody.Length/5)
     $valid=$true
     $events=@()
     for($i=0;$i -lt $n;$i++){
       $event=$ownershipBody.Substring(5*$i,5)
       $events+= $event
       if($event -cne $meta.ownership_trace_tokens[$i]){$valid=$false}
     }
     $r['ownership_trace_prefix_exact']=$valid
     $r['ownership_trace_events']=$events
     $r['ownership_trace_completed_statements']=[int]([math]::Floor($events.Count/2))
     if($valid -and $n -lt $meta.ownership_trace_tokens.Count){$r['ownership_trace_next_expected']=$meta.ownership_trace_tokens[$n]}
     if($valid -and $events.Count -eq $meta.ownership_trace_tokens.Count){$r['ownership_trace_status']='COMPLETED'}
     elseif($valid -and $events.Count -gt 0 -and $events[-1] -match '^O[0-9]{3}S('APL_GERMAN_SAUCE_TRACE_V3|SOURCE='+$source+'|PATCH=TRACE_ONLY+POSTSTIR_ALIAS+SHAPE_CAPTURE|FUNCTION=Sauce|')
 $sauceSub=$meta.sauce_trace_substitution
 if($meta.sauce_trace_header -cne $sauceTraceHeader -or $meta.sauce_trace_tokens.Count -ne 18 -or $meta.sauce_trace_diagnostic_only -ne $true -or $meta.sauce_trace_value_capture -ne $true -or $sauceSub.before -cne '  final←PostStir12 after' -or $sauceSub.after -cne '  final←QAS01PostStir12Main after' -or $sauceSub.scope -cne 'TRANSIENT_QA_ALIAS_ONLY'){throw 'SAUCE_TRACE_METADATA_CONTRACT_FAILED'}
 $r['sauce_trace_definition_count']=$suite.sauce_trace_def_count
 $r['sauce_trace_compile_ec']=$suite.sauce_trace_compile_ec
 $r['sauce_trace_compile_et']=$suite.sauce_trace_compile_et
 $r['sauce_trace_compile_payload']=$suite.sauce_trace_compile_payload
 $r['sauce_trace_compile_exact']=($suite.sauce_trace_main_fx -ceq 'QAS01SauceMain' -and $suite.sauce_trace_def_count -ceq [string]$meta.sauce_trace_definition_lines -and $suite.sauce_trace_compile_ec -cin @('1','2'))
 $r['sauce_trace_ec']=$suite.sauce_trace_ec
 $r['sauce_trace_et']=$suite.sauce_trace_et
 $r['sauce_trace_payload']=$suite.sauce_trace_payload
 $r['sauce_trace_prefix_exact']=$false
 $r['sauce_trace_events']=@()
 $r['sauce_trace_next_expected']=$null
 if($null -ne $suite.sauce_trace -and $suite.sauce_trace.StartsWith($sauceTraceHeader,[StringComparison]::Ordinal)){
   $body=$suite.sauce_trace.Substring($sauceTraceHeader.Length)
   if($body.Length % 5 -eq 0 -and $body.Length -le 5*$meta.sauce_trace_tokens.Count){
     $n=[int]($body.Length/5)
     $valid=$true
     $events=@()
     for($i=0;$i -lt $n;$i++){
       $event=$body.Substring(5*$i,5)
       $events+= $event
       if($event -cne $meta.sauce_trace_tokens[$i]){$valid=$false}
     }
     $r['sauce_trace_prefix_exact']=$valid
     $r['sauce_trace_events']=$events
     if($valid -and $n -lt $meta.sauce_trace_tokens.Count){$r['sauce_trace_next_expected']=$meta.sauce_trace_tokens[$n]}
   }
 }
 $sauceEcValue=([string]$suite.sauce_trace_ec).Trim()
 $r['sauce_trace_status']=if($sauceEcValue -cin @('1','2')){'RETURNED_SUCCESS'}elseif($sauceEcValue -ceq '0'){'RETURNED_ERROR'}else{'NOT_RUN_OR_NO_EC'}
 $poststirTraceHeader=('APL_GERMAN_POSTSTIR_TRACE_V3|SOURCE='+$source+'|PATCH=TRACE_ONLY+PERMUTATION_ALIAS+SHAPE_CAPTURE|FUNCTION=PostStir12|')
 $poststirSub=$meta.poststir_trace_substitution
 if($meta.poststir_trace_header -cne $poststirTraceHeader -or $meta.poststir_trace_tokens.Count -ne 892 -or $meta.poststir_trace_diagnostic_only -ne $true -or $meta.poststir_trace_value_capture -ne $true -or $poststirSub.before -cne '      order←PermutationUnrank1 rank' -or $poststirSub.after -cne '      order←QAS01PermutationUnrank1Main rank' -or $poststirSub.scope -cne 'TRANSIENT_QA_ALIAS_ONLY'){throw 'POSTSTIR_TRACE_METADATA_CONTRACT_FAILED'}
 $r['poststir_trace_helper_compile_ec']=$suite.poststir_trace_helper_compile_ec
  $savedSumABHeader=('APL_GERMAN_POSTSTIR_SAVED_SUM_AB_V2|SOURCE='+$source+'|PATCH=DIAGNOSTIC_ONLY|A=ONE_DISCLOSE|B=TWO_DISCLOSE|STIR=1|')
  if($meta.saved_sum_ab_header -cne $savedSumABHeader -or $meta.saved_sum_ab_a_extraction -cne 'bowlsA←⊃args[1]' -or $meta.saved_sum_ab_b_extraction -cne 'bowlsB←⊃⊃args[1]' -or $meta.saved_sum_ab_input_values.Count -ne 6 -or $meta.saved_sum_ab_diagnostic_only -ne $true -or $meta.saved_sum_ab_execution_scope -cne 'QAS01SavedSumABMain_OWN_VALUE_TIE'){throw 'SAVED_SUM_AB_METADATA_CONTRACT_FAILED'}
  $r['saved_sum_ab_helper_fx']=$suite.saved_sum_ab_helper_fx
  $r['saved_sum_ab_helper_compile_exact']=($suite.saved_sum_ab_helper_fx -cin @('1','2','QAS01SavedSumABPV'))
  $r['saved_sum_ab_values_text']=$suite.saved_sum_ab_values
  $r['saved_sum_ab_values_header_exact']=($null -ne $suite.saved_sum_ab_values -and $suite.saved_sum_ab_values.StartsWith([string]$meta.saved_sum_ab_values_header,[StringComparison]::Ordinal))
  $r['saved_sum_ab_compile_ec']=$suite.saved_sum_ab_compile_ec
  $r['saved_sum_ab_compile_et']=$suite.saved_sum_ab_compile_et
  $r['saved_sum_ab_compile_payload']=$suite.saved_sum_ab_compile_payload
  $r['saved_sum_ab_compile_exact']=($r['saved_sum_ab_helper_compile_exact'] -and $suite.saved_sum_ab_fx -ceq 'QAS01SavedSumABMain' -and $suite.saved_sum_ab_compile_ec -cin @('1','2') -and $suite.saved_sum_ab_compile_et -ceq '0 0' -and $suite.saved_sum_ab_compile_payload -ceq 'QAS01SavedSumABMain')
  $r['saved_sum_ab_diag_ec']=$suite.saved_sum_ab_diag_ec
  $r['saved_sum_ab_ec']=$suite.saved_sum_ab_ec
  $r['saved_sum_ab_et']=$suite.saved_sum_ab_et
  $r['saved_sum_ab_payload']=$suite.saved_sum_ab_payload
  $r['saved_sum_ab_status']=if(-not $r['saved_sum_ab_compile_exact']){'COMPILE_NOT_CONFIRMED'}elseif($suite.saved_sum_ab_ec -cin @('1','2')){'RETURNED_SUCCESS'}elseif($suite.saved_sum_ab_ec -ceq '0'){'RETURNED_ERROR'}else{'NOT_RUN_OR_NO_EC'}
 $noHelperTraceFiles=($null -eq $suite.sauce_trace -and $null -eq $suite.poststir_trace -and $null -eq $suite.permutation_trace)
 $r['subtest_helpers_skipped']=($noHelperTraceFiles -and $r['saved_sum_ab_status'] -ceq 'NOT_RUN_OR_NO_EC')
 $r['poststir_trace_helper_compile_et']=$suite.poststir_trace_helper_compile_et
 $r['poststir_trace_helper_compile_payload']=$suite.poststir_trace_helper_compile_payload
 $r['poststir_trace_helper_compile_exact']=($suite.poststir_trace_helper_fx -ceq 'QAS01PT' -and $suite.poststir_trace_helper_compile_ec -cin @('1','2'))
 $r['poststir_trace_definition_count']=$suite.poststir_trace_def_count
 $r['poststir_trace_compile_ec']=$suite.poststir_trace_compile_ec
 $r['poststir_trace_compile_et']=$suite.poststir_trace_compile_et
 $r['poststir_trace_compile_payload']=$suite.poststir_trace_compile_payload
 $r['poststir_trace_compile_exact']=($suite.poststir_trace_main_fx -ceq 'QAS01PostStir12Main' -and $suite.poststir_trace_def_count -ceq [string]$meta.poststir_trace_definition_lines -and $suite.poststir_trace_compile_ec -cin @('1','2'))
 $r['poststir_trace_prefix_exact']=$false
 $r['poststir_trace_events']=@()
 $r['poststir_trace_next_expected']=$null
 if($null -ne $suite.poststir_trace -and $suite.poststir_trace.StartsWith($poststirTraceHeader,[StringComparison]::Ordinal)){
   $body=$suite.poststir_trace.Substring($poststirTraceHeader.Length)
   if($body.Length % 5 -eq 0 -and $body.Length -le 5*$meta.poststir_trace_tokens.Count){
     $n=[int]($body.Length/5)
     $valid=$true
     $events=@()
     for($i=0;$i -lt $n;$i++){
       $event=$body.Substring(5*$i,5)
       $events+= $event
       if($event -cne $meta.poststir_trace_tokens[$i]){$valid=$false}
     }
     $r['poststir_trace_prefix_exact']=$valid
     $r['poststir_trace_events']=$events
     if($valid -and $n -lt $meta.poststir_trace_tokens.Count){$r['poststir_trace_next_expected']=$meta.poststir_trace_tokens[$n]}
   }
 }
 $r['poststir_trace_status']=if(-not $r['poststir_trace_prefix_exact']){'UNVERIFIED'}elseif($r['poststir_trace_events'].Count -eq $meta.poststir_trace_tokens.Count){'COMPLETED'}elseif($r['poststir_trace_events'].Count -gt 0){'INCOMPLETE'}else{'NOT_STARTED'}
 $permutationTraceHeader=('APL_GERMAN_PERMUTATION_TRACE_V1|SOURCE='+$source+'|PATCH=TRACE_ONLY|FUNCTION=PermutationUnrank1|')
 $permutationValueHeader=('APL_GERMAN_PERMUTATION_VALUES_V1|SOURCE='+$source+'|FUNCTION=PermutationUnrank1|')
 if($meta.permutation_trace_header -cne $permutationTraceHeader -or $meta.permutation_trace_tokens.Count -ne 98 -or $meta.permutation_trace_diagnostic_only -ne $true -or $meta.permutation_trace_value_capture -ne $true -or $meta.permutation_value_header -cne $permutationValueHeader -or $meta.permutation_value_diagnostic_only -ne $true){throw 'PERMUTATION_TRACE_METADATA_CONTRACT_FAILED'}
 $r['permutation_trace_helper_compile_ec']=$suite.permutation_trace_helper_compile_ec
 $r['permutation_trace_helper_compile_et']=$suite.permutation_trace_helper_compile_et
 $r['permutation_trace_helper_compile_payload']=$suite.permutation_trace_helper_compile_payload
 $r['permutation_trace_helper_compile_exact']=($suite.permutation_trace_helper_fx -ceq 'QAS01UT' -and $suite.permutation_trace_helper_compile_ec -cin @('1','2'))
 $r['permutation_value_helper_compile_ec']=$suite.permutation_value_helper_compile_ec
 $r['permutation_value_helper_compile_et']=$suite.permutation_value_helper_compile_et
 $r['permutation_value_helper_compile_payload']=$suite.permutation_value_helper_compile_payload
 $r['permutation_value_helper_compile_exact']=($suite.permutation_value_helper_fx -ceq 'QAS01PV' -and $suite.permutation_value_helper_compile_ec -cin @('1','2'))
 $r['permutation_trace_definition_count']=$suite.permutation_trace_def_count
 $r['permutation_trace_compile_ec']=$suite.permutation_trace_compile_ec
 $r['permutation_trace_compile_et']=$suite.permutation_trace_compile_et
 $r['permutation_trace_compile_payload']=$suite.permutation_trace_compile_payload
 $r['permutation_trace_compile_exact']=($suite.permutation_trace_main_fx -ceq 'QAS01PermutationUnrank1Main' -and $suite.permutation_trace_def_count -ceq [string]$meta.permutation_trace_definition_lines -and $suite.permutation_trace_compile_ec -cin @('1','2'))
 $permutationRead=Read-Stage01PermutationTrace -Raw $suite.permutation_trace -Header $permutationTraceHeader -Tokens $meta.permutation_trace_tokens
 $r['permutation_trace_prefix_exact']=$permutationRead.prefix_exact
 $r['permutation_trace_events']=$permutationRead.events
 $r['permutation_trace_next_expected']=$permutationRead.next_expected
 $r['permutation_trace_complete_calls']=$permutationRead.complete_calls
 $r['permutation_trace_status']=$permutationRead.status
 $r['permutation_value_receipt']=$suite.permutation_values
 $ecValue=([string]$suite.ec).Trim()
 $r['suite_status']=if($ecValue -cin @('1','2')){'RETURNED_SUCCESS'}elseif($ecValue -ceq '0'){'RETURNED_ERROR'}elseif($r['suite_receipts_attempted_exact'] -or $null -ne $suite.payload -or $null -ne $suite.et){'RECEIPT_CAPTURE_FAILURE'}elseif($r['deadline_elapsed']){'TIMEOUT_NO_EC'}else{'NO_EC_RECEIPT'}
 $fxOK=(($last -eq 95) -and (-not $inconsistent) -and (@($rows | Where-Object { $_.exact -ne $true }).Count -eq 0))
 $success=($matchFinal -and $fxOK -and $r['suite_start_exact'] -and $r['suite_return_exact'] -and $r['suite_receipts_attempted_exact'] -and $r['suite_status'] -ceq 'RETURNED_SUCCESS' -and $want.Length -eq 113)
 $r['native_fx']=if($fxOK){'CONFIRMED'}else{'NOT_CONFIRMED'}
 $r['stage01']=if($success){'ACCEPTED'}else{'NOT_ACCEPTED'}
 $r['status']=if($success){'NATIVE_STAGE01_CHUNKED_ACCEPTED'}else{'NATIVE_STAGE01_CHUNKED_NOT_ACCEPTED'}
}catch{
 $r['status']='FAIL_CLOSED'
 $r['errors']+= $_.Exception.Message
 throw
}finally{
 $r | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath (Join-Path $Evidence 'native_fx_progress.json') -Encoding utf8
 Write-Output ('STAGE01_CHUNKED_STATUS='+$r['status'])
 Write-Output ('STAGE01_FX_LAST_CONTIGUOUS_AFTER='+$r['last_contiguous_after'])
 Write-Output ('STAGE01_FX_NONCONTIGUOUS_EXACT='+$r['noncontiguous_exact'])
 Write-Output ('STAGE01_FINAL_MARKER_EXACT='+$r['final_marker'].exact)
 Write-Output ('STAGE01_SAUCE_TRACE_PREFIX_EXACT='+$r['sauce_trace_prefix_exact'])
 Write-Output ('STAGE01_SAUCE_TRACE_NEXT='+$r['sauce_trace_next_expected'])
 Write-Output ('STAGE01_POSTSTIR_TRACE_PREFIX_EXACT='+$r['poststir_trace_prefix_exact'])
 Write-Output ('STAGE01_POSTSTIR_TRACE_NEXT='+$r['poststir_trace_next_expected'])
 Write-Output ('STAGE01_PERMUTATION_TRACE_PREFIX_EXACT='+$r['permutation_trace_prefix_exact'])
 Write-Output ('STAGE01_PERMUTATION_TRACE_NEXT='+$r['permutation_trace_next_expected'])
 Write-Output ('STAGE01_LINE315_PROBE_REUSED_FROM_RUN='+$r['trace_line315_probe_reused_from_run'])
 Write-Output ('STAGE01_LINE316_PROBE_REUSED_FROM_RUN='+$r['trace_line316_probe_reused_from_run'])
 Write-Output ('STAGE01_LINE315_316_PROBES_REEXECUTED=False')
 Write-Output ('STAGE01_LINE316_ALIAS_PATCH_EXACT='+$meta.trace_line316_alias_patch_diagnostic_only)
 Write-Output ('STAGE01_LINE315_PROBE_HEADER_EXACT='+$r['trace_shape_values_header_exact'])
 Write-Output ('STAGE01_SUBTEST_PROBE_HEADER_EXACT='+$r['subtest_probe_header_exact'])
 Write-Output ('STAGE01_SUBTEST_PAYLOAD_CAPTURE_EXACT='+$r['subtest_payload_capture_exact'])
 Write-Output ('STAGE01_SUBTEST_PAYLOAD_ENCODING='+$r['subtest_payload_encoding'])
 Write-Output ('STAGE01_SUBTEST_PAYLOAD_SHAPE='+($r['subtest_payload_shape'] -join 'x'))
 Write-Output ('STAGE01_SUBTEST_PAYLOAD_CODEPOINTS='+$r['subtest_payload_codepoint_count'])
 foreach($probe in $r['subtest_probes']){Write-Output ('STAGE01_SUBTEST_PROBE='+$probe.name+'|EC='+$probe.ec_status+'|ET='+$probe.error_type+'|PAYLOAD_CODEPOINTS='+$probe.payload_codepoint_count+'|COMPLETE='+$probe.complete)}
 Write-Output ('STAGE01_SUBTEST_CAPTURE_EXACT='+$r['subtest_capture_exact'])
 Write-Output ('STAGE01_SUBTEST_ERROR_CAPTURED='+$r['subtest_error_captured'])
 Write-Output ('STAGE01_SUBTEST_PROBE_DIAGNOSTIC_COMPLETE='+$r['subtest_probe_diagnostic_complete'])
 Write-Output ('STAGE01_SUBTEST_HELPERS_SKIPPED='+$r['subtest_helpers_skipped'])
 Write-Output ('STAGE01='+$r['stage01'])
}
){
       $r['ownership_trace_status']='STOPPED_IN_STATEMENT'
       $r['ownership_trace_failure_token']=$events[-1]
       $failure=@($meta.ownership_trace_source_map | Where-Object { $_.start_token -ceq $events[-1] } | Select-Object -First 1)
       if($failure.Count -eq 1){
         $r['ownership_trace_failure_source_line']=[int]$failure[0].source_line
         $r['ownership_trace_failure_statement']=[string]$failure[0].statement
       }
     }
     elseif($valid){$r['ownership_trace_status']='INCOMPLETE'}
   }
 }
 $r['ownership_trace_diagnostic_complete']=($r['ownership_trace_compile_exact'] -and $r['ownership_trace_header_exact'] -and $r['ownership_trace_prefix_exact'] -and $r['ownership_trace_status'] -ceq 'STOPPED_IN_STATEMENT' -and $r['ownership_trace_failure_source_line'] -gt 0 -and $r['subtest_error_captured'] -and $r['subtest_payload_capture_exact'] -and $r['subtest_capture_exact'])
 $sauceTraceHeader=('APL_GERMAN_SAUCE_TRACE_V3|SOURCE='+$source+'|PATCH=TRACE_ONLY+POSTSTIR_ALIAS+SHAPE_CAPTURE|FUNCTION=Sauce|')
 $sauceSub=$meta.sauce_trace_substitution
 if($meta.sauce_trace_header -cne $sauceTraceHeader -or $meta.sauce_trace_tokens.Count -ne 18 -or $meta.sauce_trace_diagnostic_only -ne $true -or $meta.sauce_trace_value_capture -ne $true -or $sauceSub.before -cne '  final←PostStir12 after' -or $sauceSub.after -cne '  final←QAS01PostStir12Main after' -or $sauceSub.scope -cne 'TRANSIENT_QA_ALIAS_ONLY'){throw 'SAUCE_TRACE_METADATA_CONTRACT_FAILED'}
 $r['sauce_trace_definition_count']=$suite.sauce_trace_def_count
 $r['sauce_trace_compile_ec']=$suite.sauce_trace_compile_ec
 $r['sauce_trace_compile_et']=$suite.sauce_trace_compile_et
 $r['sauce_trace_compile_payload']=$suite.sauce_trace_compile_payload
 $r['sauce_trace_compile_exact']=($suite.sauce_trace_main_fx -ceq 'QAS01SauceMain' -and $suite.sauce_trace_def_count -ceq [string]$meta.sauce_trace_definition_lines -and $suite.sauce_trace_compile_ec -cin @('1','2'))
 $r['sauce_trace_ec']=$suite.sauce_trace_ec
 $r['sauce_trace_et']=$suite.sauce_trace_et
 $r['sauce_trace_payload']=$suite.sauce_trace_payload
 $r['sauce_trace_prefix_exact']=$false
 $r['sauce_trace_events']=@()
 $r['sauce_trace_next_expected']=$null
 if($null -ne $suite.sauce_trace -and $suite.sauce_trace.StartsWith($sauceTraceHeader,[StringComparison]::Ordinal)){
   $body=$suite.sauce_trace.Substring($sauceTraceHeader.Length)
   if($body.Length % 5 -eq 0 -and $body.Length -le 5*$meta.sauce_trace_tokens.Count){
     $n=[int]($body.Length/5)
     $valid=$true
     $events=@()
     for($i=0;$i -lt $n;$i++){
       $event=$body.Substring(5*$i,5)
       $events+= $event
       if($event -cne $meta.sauce_trace_tokens[$i]){$valid=$false}
     }
     $r['sauce_trace_prefix_exact']=$valid
     $r['sauce_trace_events']=$events
     if($valid -and $n -lt $meta.sauce_trace_tokens.Count){$r['sauce_trace_next_expected']=$meta.sauce_trace_tokens[$n]}
   }
 }
 $sauceEcValue=([string]$suite.sauce_trace_ec).Trim()
 $r['sauce_trace_status']=if($sauceEcValue -cin @('1','2')){'RETURNED_SUCCESS'}elseif($sauceEcValue -ceq '0'){'RETURNED_ERROR'}else{'NOT_RUN_OR_NO_EC'}
 $poststirTraceHeader=('APL_GERMAN_POSTSTIR_TRACE_V3|SOURCE='+$source+'|PATCH=TRACE_ONLY+PERMUTATION_ALIAS+SHAPE_CAPTURE|FUNCTION=PostStir12|')
 $poststirSub=$meta.poststir_trace_substitution
 if($meta.poststir_trace_header -cne $poststirTraceHeader -or $meta.poststir_trace_tokens.Count -ne 892 -or $meta.poststir_trace_diagnostic_only -ne $true -or $meta.poststir_trace_value_capture -ne $true -or $poststirSub.before -cne '      order←PermutationUnrank1 rank' -or $poststirSub.after -cne '      order←QAS01PermutationUnrank1Main rank' -or $poststirSub.scope -cne 'TRANSIENT_QA_ALIAS_ONLY'){throw 'POSTSTIR_TRACE_METADATA_CONTRACT_FAILED'}
 $r['poststir_trace_helper_compile_ec']=$suite.poststir_trace_helper_compile_ec
  $savedSumABHeader=('APL_GERMAN_POSTSTIR_SAVED_SUM_AB_V2|SOURCE='+$source+'|PATCH=DIAGNOSTIC_ONLY|A=ONE_DISCLOSE|B=TWO_DISCLOSE|STIR=1|')
  if($meta.saved_sum_ab_header -cne $savedSumABHeader -or $meta.saved_sum_ab_a_extraction -cne 'bowlsA←⊃args[1]' -or $meta.saved_sum_ab_b_extraction -cne 'bowlsB←⊃⊃args[1]' -or $meta.saved_sum_ab_input_values.Count -ne 6 -or $meta.saved_sum_ab_diagnostic_only -ne $true -or $meta.saved_sum_ab_execution_scope -cne 'QAS01SavedSumABMain_OWN_VALUE_TIE'){throw 'SAVED_SUM_AB_METADATA_CONTRACT_FAILED'}
  $r['saved_sum_ab_helper_fx']=$suite.saved_sum_ab_helper_fx
  $r['saved_sum_ab_helper_compile_exact']=($suite.saved_sum_ab_helper_fx -cin @('1','2','QAS01SavedSumABPV'))
  $r['saved_sum_ab_values_text']=$suite.saved_sum_ab_values
  $r['saved_sum_ab_values_header_exact']=($null -ne $suite.saved_sum_ab_values -and $suite.saved_sum_ab_values.StartsWith([string]$meta.saved_sum_ab_values_header,[StringComparison]::Ordinal))
  $r['saved_sum_ab_compile_ec']=$suite.saved_sum_ab_compile_ec
  $r['saved_sum_ab_compile_et']=$suite.saved_sum_ab_compile_et
  $r['saved_sum_ab_compile_payload']=$suite.saved_sum_ab_compile_payload
  $r['saved_sum_ab_compile_exact']=($r['saved_sum_ab_helper_compile_exact'] -and $suite.saved_sum_ab_fx -ceq 'QAS01SavedSumABMain' -and $suite.saved_sum_ab_compile_ec -cin @('1','2') -and $suite.saved_sum_ab_compile_et -ceq '0 0' -and $suite.saved_sum_ab_compile_payload -ceq 'QAS01SavedSumABMain')
  $r['saved_sum_ab_diag_ec']=$suite.saved_sum_ab_diag_ec
  $r['saved_sum_ab_ec']=$suite.saved_sum_ab_ec
  $r['saved_sum_ab_et']=$suite.saved_sum_ab_et
  $r['saved_sum_ab_payload']=$suite.saved_sum_ab_payload
  $r['saved_sum_ab_status']=if(-not $r['saved_sum_ab_compile_exact']){'COMPILE_NOT_CONFIRMED'}elseif($suite.saved_sum_ab_ec -cin @('1','2')){'RETURNED_SUCCESS'}elseif($suite.saved_sum_ab_ec -ceq '0'){'RETURNED_ERROR'}else{'NOT_RUN_OR_NO_EC'}
 $noHelperTraceFiles=($null -eq $suite.sauce_trace -and $null -eq $suite.poststir_trace -and $null -eq $suite.permutation_trace)
 $r['subtest_helpers_skipped']=($noHelperTraceFiles -and $r['saved_sum_ab_status'] -ceq 'NOT_RUN_OR_NO_EC')
 $r['poststir_trace_helper_compile_et']=$suite.poststir_trace_helper_compile_et
 $r['poststir_trace_helper_compile_payload']=$suite.poststir_trace_helper_compile_payload
 $r['poststir_trace_helper_compile_exact']=($suite.poststir_trace_helper_fx -ceq 'QAS01PT' -and $suite.poststir_trace_helper_compile_ec -cin @('1','2'))
 $r['poststir_trace_definition_count']=$suite.poststir_trace_def_count
 $r['poststir_trace_compile_ec']=$suite.poststir_trace_compile_ec
 $r['poststir_trace_compile_et']=$suite.poststir_trace_compile_et
 $r['poststir_trace_compile_payload']=$suite.poststir_trace_compile_payload
 $r['poststir_trace_compile_exact']=($suite.poststir_trace_main_fx -ceq 'QAS01PostStir12Main' -and $suite.poststir_trace_def_count -ceq [string]$meta.poststir_trace_definition_lines -and $suite.poststir_trace_compile_ec -cin @('1','2'))
 $r['poststir_trace_prefix_exact']=$false
 $r['poststir_trace_events']=@()
 $r['poststir_trace_next_expected']=$null
 if($null -ne $suite.poststir_trace -and $suite.poststir_trace.StartsWith($poststirTraceHeader,[StringComparison]::Ordinal)){
   $body=$suite.poststir_trace.Substring($poststirTraceHeader.Length)
   if($body.Length % 5 -eq 0 -and $body.Length -le 5*$meta.poststir_trace_tokens.Count){
     $n=[int]($body.Length/5)
     $valid=$true
     $events=@()
     for($i=0;$i -lt $n;$i++){
       $event=$body.Substring(5*$i,5)
       $events+= $event
       if($event -cne $meta.poststir_trace_tokens[$i]){$valid=$false}
     }
     $r['poststir_trace_prefix_exact']=$valid
     $r['poststir_trace_events']=$events
     if($valid -and $n -lt $meta.poststir_trace_tokens.Count){$r['poststir_trace_next_expected']=$meta.poststir_trace_tokens[$n]}
   }
 }
 $r['poststir_trace_status']=if(-not $r['poststir_trace_prefix_exact']){'UNVERIFIED'}elseif($r['poststir_trace_events'].Count -eq $meta.poststir_trace_tokens.Count){'COMPLETED'}elseif($r['poststir_trace_events'].Count -gt 0){'INCOMPLETE'}else{'NOT_STARTED'}
 $permutationTraceHeader=('APL_GERMAN_PERMUTATION_TRACE_V1|SOURCE='+$source+'|PATCH=TRACE_ONLY|FUNCTION=PermutationUnrank1|')
 $permutationValueHeader=('APL_GERMAN_PERMUTATION_VALUES_V1|SOURCE='+$source+'|FUNCTION=PermutationUnrank1|')
 if($meta.permutation_trace_header -cne $permutationTraceHeader -or $meta.permutation_trace_tokens.Count -ne 98 -or $meta.permutation_trace_diagnostic_only -ne $true -or $meta.permutation_trace_value_capture -ne $true -or $meta.permutation_value_header -cne $permutationValueHeader -or $meta.permutation_value_diagnostic_only -ne $true){throw 'PERMUTATION_TRACE_METADATA_CONTRACT_FAILED'}
 $r['permutation_trace_helper_compile_ec']=$suite.permutation_trace_helper_compile_ec
 $r['permutation_trace_helper_compile_et']=$suite.permutation_trace_helper_compile_et
 $r['permutation_trace_helper_compile_payload']=$suite.permutation_trace_helper_compile_payload
 $r['permutation_trace_helper_compile_exact']=($suite.permutation_trace_helper_fx -ceq 'QAS01UT' -and $suite.permutation_trace_helper_compile_ec -cin @('1','2'))
 $r['permutation_value_helper_compile_ec']=$suite.permutation_value_helper_compile_ec
 $r['permutation_value_helper_compile_et']=$suite.permutation_value_helper_compile_et
 $r['permutation_value_helper_compile_payload']=$suite.permutation_value_helper_compile_payload
 $r['permutation_value_helper_compile_exact']=($suite.permutation_value_helper_fx -ceq 'QAS01PV' -and $suite.permutation_value_helper_compile_ec -cin @('1','2'))
 $r['permutation_trace_definition_count']=$suite.permutation_trace_def_count
 $r['permutation_trace_compile_ec']=$suite.permutation_trace_compile_ec
 $r['permutation_trace_compile_et']=$suite.permutation_trace_compile_et
 $r['permutation_trace_compile_payload']=$suite.permutation_trace_compile_payload
 $r['permutation_trace_compile_exact']=($suite.permutation_trace_main_fx -ceq 'QAS01PermutationUnrank1Main' -and $suite.permutation_trace_def_count -ceq [string]$meta.permutation_trace_definition_lines -and $suite.permutation_trace_compile_ec -cin @('1','2'))
 $permutationRead=Read-Stage01PermutationTrace -Raw $suite.permutation_trace -Header $permutationTraceHeader -Tokens $meta.permutation_trace_tokens
 $r['permutation_trace_prefix_exact']=$permutationRead.prefix_exact
 $r['permutation_trace_events']=$permutationRead.events
 $r['permutation_trace_next_expected']=$permutationRead.next_expected
 $r['permutation_trace_complete_calls']=$permutationRead.complete_calls
 $r['permutation_trace_status']=$permutationRead.status
 $r['permutation_value_receipt']=$suite.permutation_values
 $ecValue=([string]$suite.ec).Trim()
 $r['suite_status']=if($ecValue -cin @('1','2')){'RETURNED_SUCCESS'}elseif($ecValue -ceq '0'){'RETURNED_ERROR'}elseif($r['suite_receipts_attempted_exact'] -or $null -ne $suite.payload -or $null -ne $suite.et){'RECEIPT_CAPTURE_FAILURE'}elseif($r['deadline_elapsed']){'TIMEOUT_NO_EC'}else{'NO_EC_RECEIPT'}
 $fxOK=(($last -eq 95) -and (-not $inconsistent) -and (@($rows | Where-Object { $_.exact -ne $true }).Count -eq 0))
 $success=($matchFinal -and $fxOK -and $r['suite_start_exact'] -and $r['suite_return_exact'] -and $r['suite_receipts_attempted_exact'] -and $r['suite_status'] -ceq 'RETURNED_SUCCESS' -and $want.Length -eq 113)
 $r['native_fx']=if($fxOK){'CONFIRMED'}else{'NOT_CONFIRMED'}
 $r['stage01']=if($success){'ACCEPTED'}else{'NOT_ACCEPTED'}
 $r['status']=if($success){'NATIVE_STAGE01_CHUNKED_ACCEPTED'}else{'NATIVE_STAGE01_CHUNKED_NOT_ACCEPTED'}
}catch{
 $r['status']='FAIL_CLOSED'
 $r['errors']+= $_.Exception.Message
 throw
}finally{
 $r | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath (Join-Path $Evidence 'native_fx_progress.json') -Encoding utf8
 Write-Output ('STAGE01_CHUNKED_STATUS='+$r['status'])
 Write-Output ('STAGE01_FX_LAST_CONTIGUOUS_AFTER='+$r['last_contiguous_after'])
 Write-Output ('STAGE01_FX_NONCONTIGUOUS_EXACT='+$r['noncontiguous_exact'])
 Write-Output ('STAGE01_FINAL_MARKER_EXACT='+$r['final_marker'].exact)
 Write-Output ('STAGE01_SAUCE_TRACE_PREFIX_EXACT='+$r['sauce_trace_prefix_exact'])
 Write-Output ('STAGE01_SAUCE_TRACE_NEXT='+$r['sauce_trace_next_expected'])
 Write-Output ('STAGE01_POSTSTIR_TRACE_PREFIX_EXACT='+$r['poststir_trace_prefix_exact'])
 Write-Output ('STAGE01_POSTSTIR_TRACE_NEXT='+$r['poststir_trace_next_expected'])
 Write-Output ('STAGE01_PERMUTATION_TRACE_PREFIX_EXACT='+$r['permutation_trace_prefix_exact'])
 Write-Output ('STAGE01_PERMUTATION_TRACE_NEXT='+$r['permutation_trace_next_expected'])
 Write-Output ('STAGE01_LINE315_PROBE_REUSED_FROM_RUN='+$r['trace_line315_probe_reused_from_run'])
 Write-Output ('STAGE01_LINE316_PROBE_REUSED_FROM_RUN='+$r['trace_line316_probe_reused_from_run'])
 Write-Output ('STAGE01_LINE315_316_PROBES_REEXECUTED=False')
 Write-Output ('STAGE01_LINE316_ALIAS_PATCH_EXACT='+$meta.trace_line316_alias_patch_diagnostic_only)
 Write-Output ('STAGE01_LINE315_PROBE_HEADER_EXACT='+$r['trace_shape_values_header_exact'])
 Write-Output ('STAGE01_SUBTEST_PROBE_HEADER_EXACT='+$r['subtest_probe_header_exact'])
 Write-Output ('STAGE01_SUBTEST_PAYLOAD_CAPTURE_EXACT='+$r['subtest_payload_capture_exact'])
 Write-Output ('STAGE01_SUBTEST_PAYLOAD_ENCODING='+$r['subtest_payload_encoding'])
 Write-Output ('STAGE01_SUBTEST_PAYLOAD_SHAPE='+($r['subtest_payload_shape'] -join 'x'))
 Write-Output ('STAGE01_SUBTEST_PAYLOAD_CODEPOINTS='+$r['subtest_payload_codepoint_count'])
 foreach($probe in $r['subtest_probes']){Write-Output ('STAGE01_SUBTEST_PROBE='+$probe.name+'|EC='+$probe.ec_status+'|ET='+$probe.error_type+'|PAYLOAD_CODEPOINTS='+$probe.payload_codepoint_count+'|COMPLETE='+$probe.complete)}
 Write-Output ('OWNERSHIP_TRACE_COMPILE_EXACT='+$r['ownership_trace_compile_exact'])
 Write-Output ('OWNERSHIP_TRACE_HEADER_EXACT='+$r['ownership_trace_header_exact'])
 Write-Output ('OWNERSHIP_TRACE_PREFIX_EXACT='+$r['ownership_trace_prefix_exact'])
 Write-Output ('OWNERSHIP_TRACE_STATUS='+$r['ownership_trace_status'])
 Write-Output ('OWNERSHIP_TRACE_FAILURE_SOURCE_LINE='+$r['ownership_trace_failure_source_line'])
 Write-Output ('OWNERSHIP_TRACE_FAILURE_TOKEN='+$r['ownership_trace_failure_token'])
 Write-Output ('OWNERSHIP_TRACE_FAILURE_STATEMENT='+$r['ownership_trace_failure_statement'])
 Write-Output ('STAGE01_SUBTEST_CAPTURE_EXACT='+$r['subtest_capture_exact'])
 Write-Output ('STAGE01_SUBTEST_ERROR_CAPTURED='+$r['subtest_error_captured'])
 Write-Output ('STAGE01_SUBTEST_PROBE_DIAGNOSTIC_COMPLETE='+$r['subtest_probe_diagnostic_complete'])
 Write-Output ('STAGE01_SUBTEST_HELPERS_SKIPPED='+$r['subtest_helpers_skipped'])
 Write-Output ('STAGE01='+$r['stage01'])
}
