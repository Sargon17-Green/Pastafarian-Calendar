# Isolierte Windows-VM: PATCH09-Kandidat, keine formale Stufenabnahme.
[CmdletBinding()]
param([string]$Runtime='verified_runtime',[string]$Evidence='stage19_patch09_evidence')
$Count=174
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$p=$null
if($Count -ne 174){throw 'STAGE19_174_REQUIRED'}
New-Item -ItemType Directory -Force $Evidence | Out-Null
$Evidence=(Resolve-Path -LiteralPath $Evidence).Path
$expectedExe='192b7bd3c06a64ef57bfe1ea7f04e5d5d511ae9cd07323cfd211710891e2069d'
$source='72a8ae2d3bc1bb5f8944cdb441dfc3a410e2c45a'
$indices=@((1..18 | ForEach-Object { $_ * 5 }) + @(91..174))
if($indices.Count -ne 102 -or $indices[-1] -ne 174){throw 'STAGE19_TAIL_CHUNK_BOUNDARIES_INVALID'}
$acceptToken='APL_GERMAN_STAGE19_PATCH09_V1|SOURCE=72a8ae2d3bc1bb5f8944cdb441dfc3a410e2c45a|FILES=32|FX=174|PREVIOUS=PASS|ORDERS=720|DROPS=46|POURS=2160'
$r=[ordered]@{
 schema='APL_GERMAN_STAGE19_NATIVE_CHUNKED_V1'
 status='STARTED'
 count=$Count
 stage19='NOT_ACCEPTED'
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
 $prefix=Join-Path $env:RUNNER_TEMP 'apl_german_stage19_patch09_candidate'
 $candidate=$prefix+'.ws.nars'
 $receipt=Join-Path $Evidence 'progress_candidate.json'
 $marker=Join-Path $env:RUNNER_TEMP 'apl_german_stage19_patch09.txt'
 foreach($art in @('qacode','qaantwort','qaort')){
   if(Test-Path -LiteralPath ($marker.Substring(0,$marker.Length-4)+'_'+$art+'.txt')){throw 'BEOBACHTERPFAD'}
 }
 $zurueck=$marker.Substring(0,$marker.Length-4)+'_abschluss.txt'
 if((Test-Path -LiteralPath $marker) -or (Test-Path -LiteralPath $zurueck)){throw 'FINAL_MARKER_PREEXISTS'}
 & python qa/nars-interface/import_stage19.py --repo-root . --source $ws --candidate $candidate --receipt $receipt --marker $marker
 if($LASTEXITCODE -ne 0){throw 'PROGRESS_GENERATOR_FAILED'}
 $meta=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
 if($meta.schema -cne 'APL_GERMAN_STAGE19_CHUNKED_CANDIDATE_V1' -or $meta.status -cne 'GENERATED_NOT_NATIVE_VALIDATED' -or $meta.native_executed -ne $false -or $meta.stage19 -cne 'NOT_ACCEPTED' -or $meta.function_count -ne 174 -or $meta.unique_function_count -ne 174 -or $meta.source_file_count -ne 32 -or $meta.chunk_size -ne 5 -or $meta.tail_start -ne 90 -or $meta.tail_chunk_size -ne 1 -or $meta.chunk_count -ne 102 -or $meta.source_commit -cne $source -or $meta.test_entrypoint -cne 'RunStage19Tests' -or $meta.final_expression -cne 'SAME_EC_AFTER_TEST'){throw 'STAGE19_CANDIDATE_METADATA_CONTRACT_FAILED'}
 if($meta.marker_token -cne $acceptToken){throw 'STAGE19_ACCEPTANCE_TOKEN_MISMATCH'}
 if($meta.marker_path -cne $marker -or $meta.chunk_records.Count -ne 102 -or $meta.function_names.Count -ne 174 -or @($meta.function_names | Sort-Object -Unique).Count -ne 174){throw 'STAGE19_CANDIDATE_MANIFEST_INVALID'}
 foreach($i in 0..($indices.Count-1)){
   $point=$meta.chunk_records[$i]
   $after=$indices[$i]
   $expectedPath=Join-Path $env:RUNNER_TEMP (('apl_german_stage19_patch09_after_{0:D2}.txt') -f $after)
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
 foreach($n in @('suite','matrix1','matrix2','gleich','matrixreal')){
   $probePath=Join-Path $env:RUNNER_TEMP ('apl_german_stage19_patch09_'+$n+'.txt')
   if($meta.probe_paths.PSObject.Properties[$n].Value -cne $probePath -or (Test-Path -LiteralPath $probePath)){throw 'PROBEPFAD'}
 }
 $csha=(Get-FileHash -LiteralPath $candidate -Algorithm SHA256).Hash.ToLowerInvariant()
 if($csha -cne $meta.candidate_sha256){throw 'CANDIDATE_HASH_MISMATCH'}
 $r['qa_commit']=$env:GITHUB_SHA
 $r['candidate_sha256']=$csha
 Copy-Item -LiteralPath $candidate -Destination (Join-Path $Evidence 'candidate.ws.nars')
 $r['checkpoint_manifest_sha256']=(Get-FileHash -LiteralPath $receipt -Algorithm SHA256).Hash.ToLowerInvariant()
 $r['outer_lx_chars']=[int]$meta.outer_lx_chars
 $clock=[Diagnostics.Stopwatch]::StartNew()
 $p=Start-Process -FilePath $exe -ArgumentList ('"'+$prefix+'"') -WorkingDirectory $root -PassThru
 $r['interpreter_executed']=$true
 $r['process_id']=$p.Id
 $deadline=[DateTime]::UtcNow.AddSeconds(600)
 $want=[Text.Encoding]::ASCII.GetBytes([string]$meta.marker_token)
 if($want.Length -ne 138){throw 'MARKER_EXACT_BYTES'}
 $markerSeen=$false
 while([DateTime]::UtcNow -lt $deadline -and $clock.Elapsed.TotalSeconds -lt 600){
   if(Test-Path -LiteralPath $marker -PathType Leaf){
     if((Get-Item -LiteralPath $marker).Length -ge $want.Length){$markerSeen=$true}
   }
   if(Test-Path -LiteralPath $zurueck -PathType Leaf){
     if((Get-Item -LiteralPath $zurueck).Length -ge 10){
       $markerSeen=(Test-Path -LiteralPath $marker -PathType Leaf) -and ((Get-Item -LiteralPath $marker).Length -ge $want.Length)
       break
     }
   }
   Start-Sleep -Milliseconds 250
   $p.Refresh()
   if($p.HasExited){break}
 }
 $r['elapsed_seconds']=$clock.Elapsed.TotalSeconds
 $r['marker_seen_before_deadline']=$markerSeen -and $r['elapsed_seconds'] -le 600
 $r['deadline_elapsed']=(-not $r['marker_seen_before_deadline']) -and $r['elapsed_seconds'] -ge 600
 $p.Refresh()
 $wasRunning=-not $p.HasExited
 $r['process_was_running_at_cutoff']=$wasRunning
 $r['native_fx']='NOT_CONFIRMED'
 if($wasRunning){
   & taskkill.exe /PID $p.Id /T /F 2>&1 | Out-Null
   try{Wait-Process -Id $p.Id -Timeout 8 -ErrorAction Stop}catch{}
   $p.Refresh()
 }
 if(-not $p.HasExited){throw 'NARS_PROCESS_NOT_TERMINATED'}
 $r['process_terminated']=$true
 # ⎕NCREATE kann Dateien bis zum Prozessende exklusiv geöffnet halten.
 # Rohdaten erst nach dem Prozessende lesen und prüfen.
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
 $r['qa_ergebnis']=$false
 foreach($art in @('qacode','qaantwort','qaort')){
   $sp=$marker.Substring(0,$marker.Length-4)+'_'+$art+'.txt'
   if(Test-Path -LiteralPath $sp -PathType Leaf){
     Copy-Item -LiteralPath $sp -Destination (Join-Path $Evidence ($art+'.txt'))
     if($art -ceq 'qacode'){
       $rc=[Text.Encoding]::ASCII.GetString([IO.File]::ReadAllBytes($sp))
       Write-Output ('QA_ERGEBNIS='+$rc)
       $r['qa_ergebnis']=$rc -cmatch '^ *3 +0 +0 *$'
     }
   }
 }
 $r['lx_zurueck']=$false
 if(Test-Path -LiteralPath $zurueck -PathType Leaf){
   Copy-Item -LiteralPath $zurueck -Destination (Join-Path $Evidence 'abschluss.txt')
   $r['lx_zurueck']=([Convert]::ToBase64String([IO.File]::ReadAllBytes($zurueck)) -ceq [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes('LX_ZURUECK')))
 }
 $existsFinal=Test-Path -LiteralPath $marker -PathType Leaf
 [byte[]]$actualFinal=@()
 if($existsFinal){
   $actualFinal=[IO.File]::ReadAllBytes($marker)
   Copy-Item -LiteralPath $marker -Destination (Join-Path $Evidence 'final_native_marker.txt') -Force
 }
 $matchFinal=$existsFinal -and $actualFinal.Length -eq $want.Length -and ([Convert]::ToBase64String($actualFinal) -ceq [Convert]::ToBase64String($want))
 $finalSha=if($existsFinal){(Get-FileHash -LiteralPath $marker -Algorithm SHA256).Hash.ToLowerInvariant()}else{$null}
 $r['final_marker']=@{exists=[bool]$existsFinal;exact=[bool]$matchFinal;bytes=$actualFinal.Length;expected_bytes=$want.Length;sha256=$finalSha}
 $probeOk=$true
 $r['probes']=@{}
 $probeExpected=@{suite='1';matrix1='558008ab6241531565866eaf242c8db6a3e0d3df98b83b558aba3df35d6b1d1c';matrix2='716c2830fea4747e37ea4e136373e2c0aa8f09aab8e8e2dda378febdb9b54485';gleich='111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111';matrixreal='443b1a85bbbe2a76d89d5f4442b395e00e9535dfcef3bed8a0d385daba710a05'}
 foreach($n in @('suite','matrix1','matrix2','gleich','matrixreal')){
   $path=[string]$meta.probe_paths.PSObject.Properties[$n].Value
   $exists=Test-Path -LiteralPath $path -PathType Leaf
   $exact=$false
   if($exists){
     [byte[]]$b=[IO.File]::ReadAllBytes($path)
     Copy-Item -LiteralPath $path -Destination (Join-Path $Evidence ($n+'.txt')) -Force
     if($n -cin @('matrix1','matrix2','matrixreal')){
       $ziffern=[Text.Encoding]::ASCII.GetString($b).Trim() -split '\s+'
       $exact=$false
       $anzahl=if($n -ceq 'matrixreal'){874}else{6480}
       $regel=if($n -ceq 'matrixreal'){'^(0|[1-9][0-9]{0,38})x?$'}else{'^(0|[1-9][0-9]{0,7})x?$'}
       if($ziffern.Count -eq $anzahl -and @($ziffern | Where-Object {$_ -cnotmatch $regel}).Count -eq 0){
         $normiert=[Text.Encoding]::ASCII.GetBytes((($ziffern -creplace 'x$','') -join ' '))
         $exact=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($normiert)).ToLowerInvariant() -ceq $probeExpected[$n]
       }
     }else{
       $exact=($b.Length -eq $probeExpected[$n].Length) -and ([Text.Encoding]::ASCII.GetString($b) -ceq $probeExpected[$n])
     }
   }
   $r['probes'][$n]=@{exists=$exists;exact=$exact}
   if(-not $exact){$probeOk=$false}
 }
 $success=($r['qa_ergebnis'] -and $r['lx_zurueck'] -and $probeOk -and $r['marker_seen_before_deadline'] -and $matchFinal -and ($last -eq 174) -and (-not $inconsistent) -and (@($rows | Where-Object { $_.exact -ne $true }).Count -eq 0))
 $r['native_fx']=if($success){'CONFIRMED'}else{'NOT_CONFIRMED'}
 $r['stage19']='NOT_ACCEPTED'
 $r['status']=if($success){'NATIVE_PATCH09_GREEN'}else{'NATIVE_PATCH09_NOT_ACCEPTED'}
}catch{
 $r['status']='FAIL_CLOSED'
 $r['errors']+= $_.Exception.Message
 throw
}finally{
 if($null -ne $p){
   try{$p.Refresh();if(-not $p.HasExited){& taskkill.exe /PID $p.Id /T /F 2>&1 | Out-Null;Wait-Process -Id $p.Id -Timeout 8 -ErrorAction Stop}}catch{$r['errors']+= 'PROZESSBEREINIGUNG: '+$_.Exception.Message}
 }
 $r | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath (Join-Path $Evidence 'native_fx_progress.json') -Encoding utf8
 Write-Output ('STAGE19_CHUNKED_STATUS='+$r['status'])
 Write-Output ('STAGE19_FX_LAST_CONTIGUOUS_AFTER='+$r['last_contiguous_after'])
 Write-Output ('STAGE19_FX_NONCONTIGUOUS_EXACT='+$r['noncontiguous_exact'])
 Write-Output ('STAGE19_FINAL_MARKER_EXACT='+$r['final_marker'].exact)
 Write-Output ('STAGE19='+$r['stage19'])
}
