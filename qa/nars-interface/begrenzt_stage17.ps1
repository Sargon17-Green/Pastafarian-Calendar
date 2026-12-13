# Isolierte Windows-VM: PATCH08-Kandidat, keine formale Stufenabnahme.
[CmdletBinding()]
param([string]$Runtime='verified_runtime',[string]$Evidence='stage17_patch08_evidence')
$Count=160
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$p=$null
if($Count -ne 160){throw 'STAGE17_160_REQUIRED'}
New-Item -ItemType Directory -Force $Evidence | Out-Null
$Evidence=(Resolve-Path -LiteralPath $Evidence).Path
$expectedExe='192b7bd3c06a64ef57bfe1ea7f04e5d5d511ae9cd07323cfd211710891e2069d'
$source='a4c7aef88aadcff82198ff610752f6c90c789a6b'
$indices=@((1..18 | ForEach-Object { $_ * 5 }) + @(91..160))
if($indices.Count -ne 88 -or $indices[-1] -ne 160){throw 'STAGE17_TAIL_CHUNK_BOUNDARIES_INVALID'}
$acceptToken='APL_GERMAN_STAGE17_PATCH08_V1|SOURCE=a4c7aef88aadcff82198ff610752f6c90c789a6b|FILES=29|FX=160|PREVIOUS=PASS|ORDERS=720|EXTRA=18|DIGITS=4428'
$r=[ordered]@{
 schema='APL_GERMAN_STAGE17_NATIVE_CHUNKED_V1'
 status='STARTED'
 count=$Count
 stage17='NOT_ACCEPTED'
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
 $prefix=Join-Path $env:RUNNER_TEMP 'apl_german_stage17_patch08_candidate'
 $candidate=$prefix+'.ws.nars'
 $receipt=Join-Path $Evidence 'progress_candidate.json'
 $marker=Join-Path $env:RUNNER_TEMP 'apl_german_stage17_patch08.txt'
 foreach($art in @('qacode','qaantwort')){
   if(Test-Path -LiteralPath ($marker.Substring(0,$marker.Length-4)+'_'+$art+'.txt')){throw 'BEOBACHTERPFAD'}
 }
 $zurueck=$marker.Substring(0,$marker.Length-4)+'_abschluss.txt'
 if((Test-Path -LiteralPath $marker) -or (Test-Path -LiteralPath $zurueck)){throw 'FINAL_MARKER_PREEXISTS'}
 & python qa/nars-interface/import_stage17.py --repo-root . --source $ws --candidate $candidate --receipt $receipt --marker $marker
 if($LASTEXITCODE -ne 0){throw 'PROGRESS_GENERATOR_FAILED'}
 $meta=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
 if($meta.schema -cne 'APL_GERMAN_STAGE17_CHUNKED_CANDIDATE_V1' -or $meta.status -cne 'GENERATED_NOT_NATIVE_VALIDATED' -or $meta.native_executed -ne $false -or $meta.stage17 -cne 'NOT_ACCEPTED' -or $meta.function_count -ne 160 -or $meta.unique_function_count -ne 160 -or $meta.source_file_count -ne 29 -or $meta.chunk_size -ne 5 -or $meta.tail_start -ne 90 -or $meta.tail_chunk_size -ne 1 -or $meta.chunk_count -ne 88 -or $meta.source_commit -cne $source -or $meta.test_entrypoint -cne 'RunStage17Tests' -or $meta.final_expression -cne 'SAME_EC_AFTER_TEST'){throw 'STAGE17_CANDIDATE_METADATA_CONTRACT_FAILED'}
 if($meta.marker_token -cne $acceptToken){throw 'STAGE17_ACCEPTANCE_TOKEN_MISMATCH'}
 if($meta.marker_path -cne $marker -or $meta.chunk_records.Count -ne 88 -or $meta.function_names.Count -ne 160 -or @($meta.function_names | Sort-Object -Unique).Count -ne 160){throw 'STAGE17_CANDIDATE_MANIFEST_INVALID'}
 foreach($i in 0..($indices.Count-1)){
   $point=$meta.chunk_records[$i]
   $after=$indices[$i]
   $expectedPath=Join-Path $env:RUNNER_TEMP (('apl_german_stage17_patch08_after_{0:D2}.txt') -f $after)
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
 foreach($n in @('suite','alt','versatz','ordnungen')){
   $probePath=Join-Path $env:RUNNER_TEMP ('apl_german_stage17_patch08_'+$n+'.txt')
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
 if($want.Length -ne 139){throw 'MARKER_EXACT_BYTES'}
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
 foreach($art in @('qacode','qaantwort')){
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
 $probeExpected=@{suite='1';alt='111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111';versatz='222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222220';ordnungen='123456123465123546123564123645123654124356124365124536124563124635124653125346125364125436125463125634125643126345126354126435126453126534126543132456132465132546132564132645132654134256134265134526134562134625134652135246135264135426135462135624135642136245136254136425136452136524136542142356142365142536142563142635142653143256143265143526143562143625143652145236145263145326145362145623145632146235146253146325146352146523146532152346152364152436152463152634152643153246153264153426153462153624153642154236154263154326154362154623154632156234156243156324156342156423156432162345162354162435162453162534162543163245163254163425163452163524163542164235164253164325164352164523164532165234165243165324165342165423165432213456213465213546213564213645213654214356214365214536214563214635214653215346215364215436215463215634215643216345216354216435216453216534216543231456231465231546231564231645231654234156234165234516234561234615234651235146235164235416235461235614235641236145236154236415236451236514236541241356241365241536241563241635241653243156243165243516243561243615243651245136245163245316245361245613245631246135246153246315246351246513246531251346251364251436251463251634251643253146253164253416253461253614253641254136254163254316254361254613254631256134256143256314256341256413256431261345261354261435261453261534261543263145263154263415263451263514263541264135264153264315264351264513264531265134265143265314265341265413265431312456312465312546312564312645312654314256314265314526314562314625314652315246315264315426315462315624315642316245316254316425316452316524316542321456321465321546321564321645321654324156324165324516324561324615324651325146325164325416325461325614325641326145326154326415326451326514326541341256341265341526341562341625341652342156342165342516342561342615342651345126345162345216345261345612345621346125346152346215346251346512346521351246351264351426351462351624351642352146352164352416352461352614352641354126354162354216354261354612354621356124356142356214356241356412356421361245361254361425361452361524361542362145362154362415362451362514362541364125364152364215364251364512364521365124365142365214365241365412365421412356412365412536412563412635412653413256413265413526413562413625413652415236415263415326415362415623415632416235416253416325416352416523416532421356421365421536421563421635421653423156423165423516423561423615423651425136425163425316425361425613425631426135426153426315426351426513426531431256431265431526431562431625431652432156432165432516432561432615432651435126435162435216435261435612435621436125436152436215436251436512436521451236451263451326451362451623451632452136452163452316452361452613452631453126453162453216453261453612453621456123456132456213456231456312456321461235461253461325461352461523461532462135462153462315462351462513462531463125463152463215463251463512463521465123465132465213465231465312465321512346512364512436512463512634512643513246513264513426513462513624513642514236514263514326514362514623514632516234516243516324516342516423516432521346521364521436521463521634521643523146523164523416523461523614523641524136524163524316524361524613524631526134526143526314526341526413526431531246531264531426531462531624531642532146532164532416532461532614532641534126534162534216534261534612534621536124536142536214536241536412536421541236541263541326541362541623541632542136542163542316542361542613542631543126543162543216543261543612543621546123546132546213546231546312546321561234561243561324561342561423561432562134562143562314562341562413562431563124563142563214563241563412563421564123564132564213564231564312564321612345612354612435612453612534612543613245613254613425613452613524613542614235614253614325614352614523614532615234615243615324615342615423615432621345621354621435621453621534621543623145623154623415623451623514623541624135624153624315624351624513624531625134625143625314625341625413625431631245631254631425631452631524631542632145632154632415632451632514632541634125634152634215634251634512634521635124635142635214635241635412635421641235641253641325641352641523641532642135642153642315642351642513642531643125643152643215643251643512643521645123645132645213645231645312645321651234651243651324651342651423651432652134652143652314652341652413652431653124653142653214653241653412653421654123654132654213654231654312654321654321654312654321123456654321123456213654214356214365563241563412563421654312654321123456654312654321123456'}
 foreach($n in @('suite','alt','versatz','ordnungen')){
   $path=[string]$meta.probe_paths.PSObject.Properties[$n].Value
   $exists=Test-Path -LiteralPath $path -PathType Leaf
   $exact=$false
   if($exists){
     [byte[]]$b=[IO.File]::ReadAllBytes($path)
     Copy-Item -LiteralPath $path -Destination (Join-Path $Evidence ($n+'.txt')) -Force
     $exact=($b.Length -eq $probeExpected[$n].Length) -and ([Text.Encoding]::ASCII.GetString($b) -ceq $probeExpected[$n])
   }
   $r['probes'][$n]=@{exists=$exists;exact=$exact}
   if(-not $exact){$probeOk=$false}
 }
 $success=($r['qa_ergebnis'] -and $r['lx_zurueck'] -and $probeOk -and $r['marker_seen_before_deadline'] -and $matchFinal -and ($last -eq 160) -and (-not $inconsistent) -and (@($rows | Where-Object { $_.exact -ne $true }).Count -eq 0))
 $r['native_fx']=if($success){'CONFIRMED'}else{'NOT_CONFIRMED'}
 $r['stage17']='NOT_ACCEPTED'
 $r['status']=if($success){'NATIVE_PATCH08_GREEN'}else{'NATIVE_PATCH08_NOT_ACCEPTED'}
}catch{
 $r['status']='FAIL_CLOSED'
 $r['errors']+= $_.Exception.Message
 throw
}finally{
 if($null -ne $p){
   try{$p.Refresh();if(-not $p.HasExited){& taskkill.exe /PID $p.Id /T /F 2>&1 | Out-Null;Wait-Process -Id $p.Id -Timeout 8 -ErrorAction Stop}}catch{$r['errors']+= 'PROZESSBEREINIGUNG: '+$_.Exception.Message}
 }
 $r | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath (Join-Path $Evidence 'native_fx_progress.json') -Encoding utf8
 Write-Output ('STAGE17_CHUNKED_STATUS='+$r['status'])
 Write-Output ('STAGE17_FX_LAST_CONTIGUOUS_AFTER='+$r['last_contiguous_after'])
 Write-Output ('STAGE17_FX_NONCONTIGUOUS_EXACT='+$r['noncontiguous_exact'])
 Write-Output ('STAGE17_FINAL_MARKER_EXACT='+$r['final_marker'].exact)
 Write-Output ('STAGE17='+$r['stage17'])
}
