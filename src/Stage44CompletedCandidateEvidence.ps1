# Candidate completed-run adapter, isolated from frozen research and verify.
# No current-run acceptance. All inputs from the historical run are selectors, not authority.
Set-StrictMode -Version Latest
. (Join-Path $PSScriptRoot 'Stage44CandidateAcquisition.ps1')

function Get-Stage44HistoricalMetadataBytes {
    param([string]$RepositoryRoot,[string]$ExpectedSha,[string]$ExpectedBlob)
    if ($ExpectedSha -cnotmatch '\A[0-9a-f]{40}\z' -or $ExpectedBlob -cnotmatch '\A[0-9a-f]{40}\z' -or -not [IO.Directory]::Exists($RepositoryRoot) -or $RepositoryRoot.Contains('"')) { throw 'STAGE44_CANDIDATE_GIT_SELECTOR' }
    $actual = ((& git -C $RepositoryRoot rev-parse ($ExpectedSha + ':DEVELOPMENT_STAGE.md')) -join '').Trim()
    if ($LASTEXITCODE -ne 0 -or $actual -cne $ExpectedBlob) { throw 'STAGE44_CANDIDATE_GIT_BLOB_BINDING' }
    $psi = [Diagnostics.ProcessStartInfo]::new()
    $psi.FileName = 'git'
    $psi.Arguments = '-C "' + $RepositoryRoot + '" cat-file blob ' + $ExpectedBlob
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.CreateNoWindow = $true
    $p = [Diagnostics.Process]::new()
    $p.StartInfo = $psi
    $m = [IO.MemoryStream]::new()
    try {
        if (-not $p.Start()) { throw 'STAGE44_CANDIDATE_GIT_START' }
        $out = $p.StandardOutput.BaseStream.CopyToAsync($m)
        $err = $p.StandardError.ReadToEndAsync()
        if (-not $p.WaitForExit(30000)) { $p.Kill(); throw 'STAGE44_CANDIDATE_GIT_TIMEOUT' }
        if (-not $out.Wait(5000) -or -not $err.Wait(5000) -or $p.ExitCode -ne 0 -or $m.Length -gt 5242880) { throw 'STAGE44_CANDIDATE_GIT_READ' }
        [byte[]]$data = $m.ToArray()
        [byte[]]$header = [Text.Encoding]::ASCII.GetBytes(('blob ' + $data.Length + [char]0))
        $h = [Security.Cryptography.SHA1]::Create()
        try { $digest = [BitConverter]::ToString($h.ComputeHash([byte[]]($header + $data))).Replace('-','').ToLowerInvariant() } finally { $h.Dispose() }
        Assert-Stage44EvidenceEqual $digest $ExpectedBlob 'CANDIDATE_HISTORICAL_GIT_BYTES'
        return ,$data
    } finally { $m.Dispose(); $p.Dispose() }
}

function New-Stage44CompletedCandidateMap {
    param($Receipt,$FinalizerArtifact,[string]$FinalizerSha256)
    $profile = Get-Stage44CandidateAcquisitionProfile $Receipt.Phase
    if ($Receipt.Status -cne 'NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED' -or $Receipt.Route -cne $profile.Route -or $Receipt.Attempt -ne 1 -or $Receipt.RunId -le 0 -or $Receipt.JobId -le 0 -or $Receipt.ArtifactId -le 0 -or $FinalizerArtifact.id -le 0 -or $Receipt.ArtifactId -eq $FinalizerArtifact.id -or $Receipt.Sha -cnotmatch '\A[0-9a-f]{40}\z' -or $Receipt.ArtifactDigest -cnotmatch '\A[0-9a-f]{64}\z' -or $FinalizerSha256 -cnotmatch '\A[0-9a-f]{64}\z' -or $Receipt.Runtime -cnotmatch '\A5\.1\.[0-9]+\.[0-9]+\z') { throw 'STAGE44_CANDIDATE_MAP_INPUT' }
    $suffix = [ordered]@{
        ASSERTIONS_PASSED='5027'; ASSERTIONS_FAILED='0'; ENDPOINTS='720'; RECTANGLES='320'
        STRUCTURAL_GUARDS='67'; SOURCE_CONTEXTS='72'; ORACLE_CONTEXTS='72'
        CANONICAL_JOBS='18_OF_18_SUCCESS'; STAGE43_ASSERTIONS='2215'
        FINALIZER_IDEMPOTENCY='PASS'; CANONICAL_VERIFY='SUCCESS'
        CI_SHA=$Receipt.Sha; DEDICATED_RUN=[string]$Receipt.RunId; DEDICATED_JOB=[string]$Receipt.JobId
        CANONICAL_RUN=[string]$Receipt.RunId; DEDICATED_ARTIFACT=[string]$Receipt.ArtifactId
        DEDICATED_ARTIFACT_SHA256=$Receipt.ArtifactDigest; FINALIZER_ARTIFACT=[string]$FinalizerArtifact.id
        FINALIZER_SHA256=$FinalizerSha256; RUNTIME=$Receipt.Runtime
    }
    $map = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    foreach ($k in $suffix.Keys) { $map.Add(('STAGE44_' + $Receipt.Phase + '_' + $k),[string]$suffix[$k]) }
    if ($map.Count -ne 20) { throw 'STAGE44_CANDIDATE_MAP_COUNT' }
    return ,$map
}

function Assert-Stage44CompletedCandidateManifest {
    param([byte[]]$Bytes,[System.Collections.IDictionary]$Expected)
    $actual = ConvertFrom-Stage44EvidenceMetadataBytes $Bytes @($Expected.Keys)
    Assert-Stage44ManifestMatches $actual $Expected
}

function Get-Stage44CompletedCandidateEvidence {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory=$true)][string]$Phase,
        [Parameter(Mandatory=$true)][string]$Repository,
        [Parameter(Mandatory=$true)][long]$RunId,
        [Parameter(Mandatory=$true)][string]$ExpectedSha,
        [Parameter(Mandatory=$true)][string]$RepositoryRoot,
        [Parameter(Mandatory=$true)][string]$Token,
        [scriptblock]$ApiGet = { param($uri,$tokenValue) Invoke-Stage44ApiGet -Uri $uri -Token $tokenValue },
        [scriptblock]$ArtifactDownload = { param($repo,$id,$tokenValue) Get-Stage44ArtifactZipBytes -Repository $repo -ArtifactId $id -Token $tokenValue },
        [switch]$CurrentRun
    )
    $profile = Get-Stage44CandidateAcquisitionProfile $Phase
    $receipt = Get-Stage44CandidateNumericalReceipt -Phase $Phase -Repository $Repository -RunId $RunId -ExpectedSha $ExpectedSha -RepositoryRoot $RepositoryRoot -Token $Token -ApiGet $ApiGet -ArtifactDownload $ArtifactDownload -CurrentRun:$CurrentRun
    $base = 'https://api.github.com/repos/' + $Repository + '/actions/runs/' + $RunId
    $run = & $ApiGet $base $Token
    Assert-Stage44CandidateRunIdentity $run $RunId $ExpectedSha $Repository -CurrentRun:$CurrentRun
    $jobs = Get-Stage44CandidateCompletedJobSet (& $ApiGet ($base + '/jobs?per_page=100') $Token) $RunId $ExpectedSha $profile -CurrentRun:$CurrentRun
    if ([long]$jobs[$profile.NumericalJob].id -ne $receipt.JobId -or [long]$jobs[$profile.Adjudicator].id -ne $receipt.AdjudicatorId) { throw 'STAGE44_CANDIDATE_JOB_CHANGED' }
    $stage43Job = $jobs['Stage43 preflight: independent oracle at neighboring year gates']
    foreach ($step in @('Run 42-case fail-closed Stage43 metadata-state classifier regression','Retain Stage43 classifier regression evidence','Stage44 strict metadata classifier synthetic regression (not activation)','Retain Stage44 synthetic classifier evidence','Stage44 isolated candidate acquisition QA (not activation)','Retain Stage44 isolated candidate acquisition QA','Stage44 isolated completed candidate helper QA (not activation)','Retain Stage44 isolated completed candidate helper QA','Verify exact-SHA Windows PowerShell 5.1 Stage43 lifecycle profile and bounded oracle','Require Stage43 lifecycle evidence files','Retain Stage43 lifecycle regression evidence')) { Assert-Stage44RequiredStep $stage43Job $step }
    $finalizerJob = $jobs['Native Windows PowerShell 5.1 Stage29+Stage30 and regressions']
    foreach ($step in @('Verify sealed Stage 23 finalizer idempotency twice','Retain Stage 23 finalizer idempotency evidence')) { Assert-Stage44RequiredStep $finalizerJob $step }
    $response = & $ApiGet ($base + '/artifacts?per_page=100') $Token
    $artifacts = @($response.artifacts)
    if ([int]$response.total_count -ne $artifacts.Count -or $artifacts.Count -gt 100) { throw 'STAGE44_CANDIDATE_ARTIFACT_PAGINATION' }
    $ids = [Collections.Generic.HashSet[long]]::new()
    $names = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($item in $artifacts) {
        if ([long]$item.id -le 0 -or -not $ids.Add([long]$item.id) -or -not $names.Add([string]$item.name) -or [long]$item.workflow_run.repository_id -ne [long]$run.repository.id) { throw 'STAGE44_CANDIDATE_ARTIFACT_IDENTITY' }
        Assert-Stage44ArtifactBinding $item $RunId $ExpectedSha 'PowerShell+Tagalog' ([long]$run.repository.id)
    }
    $expectedEvidenceArtifactNames = @(
        $profile.Artifact,
        'powershell-tagalog-stage43-lifecycle-regression',
        'powershell-tagalog-stage44-classifier-regression',
        'powershell-tagalog-stage43-metadata-state-regression',
        'native-powershell-tagalog-stage23-finalizer-idempotency'
    )
    if (-not $CurrentRun) { $expectedEvidenceArtifactNames += $profile.ManifestArtifact }
    Assert-Stage44EvidenceArtifactInventory -Artifacts $artifacts -ExpectedEvidenceNames $expectedEvidenceArtifactNames -ExpectedRunId $RunId -ExpectedSha $ExpectedSha -ExpectedBranch 'PowerShell+Tagalog' -ExpectedRepositoryId ([long]$run.repository.id) -TotalCount ([int]$response.total_count)
    $numerical = Get-Stage44UniqueArtifact $artifacts $profile.Artifact $RunId $ExpectedSha 'PowerShell+Tagalog'
    $manifestCandidates = @($artifacts | Where-Object { $_.name -ceq $profile.ManifestArtifact })
    if ($CurrentRun) {
        if ($manifestCandidates.Count -ne 0 -or $receipt.ManifestArtifactId -ne 0) { throw 'STAGE44_CANDIDATE_MANIFEST_ALREADY_EXISTS' }
        $manifestArtifact = $null
    } else {
        $manifestArtifact = Get-Stage44UniqueArtifact $artifacts $profile.ManifestArtifact $RunId $ExpectedSha 'PowerShell+Tagalog'
        if ([long]$manifestArtifact.id -ne $receipt.ManifestArtifactId) { throw 'STAGE44_CANDIDATE_ARTIFACT_CHANGED' }
    }
    if ([long]$numerical.id -ne $receipt.ArtifactId -or $numerical.digest -cne ('sha256:' + $receipt.ArtifactDigest)) { throw 'STAGE44_CANDIDATE_ARTIFACT_CHANGED' }
    $stage43Artifact = Get-Stage44UniqueArtifact $artifacts 'powershell-tagalog-stage43-lifecycle-regression' $RunId $ExpectedSha 'PowerShell+Tagalog'
    $classifierArtifact = Get-Stage44UniqueArtifact $artifacts 'powershell-tagalog-stage44-classifier-regression' $RunId $ExpectedSha 'PowerShell+Tagalog'
    $metadataStateArtifact = Get-Stage44UniqueArtifact $artifacts 'powershell-tagalog-stage43-metadata-state-regression' $RunId $ExpectedSha 'PowerShell+Tagalog'
    $finalizerArtifact = Get-Stage44UniqueArtifact $artifacts 'native-powershell-tagalog-stage23-finalizer-idempotency' $RunId $ExpectedSha 'PowerShell+Tagalog'
    $stage43Payload = Get-Stage44CandidateArtifactPayload $stage43Artifact $Repository $Token $ArtifactDownload
    $classifierPayload = Get-Stage44CandidateArtifactPayload $classifierArtifact $Repository $Token $ArtifactDownload
    $metadataStatePayload = Get-Stage44CandidateArtifactPayload $metadataStateArtifact $Repository $Token $ArtifactDownload
    $finalizerPayload = Get-Stage44CandidateArtifactPayload $finalizerArtifact $Repository $Token $ArtifactDownload
    Assert-Stage44ExactEntrySet $stage43Payload.Entries @('stage43-lifecycle-metadata.txt','stage43-lifecycle-transcript.txt','DEVELOPMENT_STAGE.md')
    Assert-Stage44ExactEntrySet $classifierPayload.Entries @('stage44-classifier-transcript.txt')
    Assert-Stage44ExactEntrySet $metadataStatePayload.Entries @('stage-metadata-state-metadata.txt','stage-metadata-state-transcript.txt','DEVELOPMENT_STAGE.md')
    [byte[]]$historical = Get-Stage44HistoricalMetadataBytes $RepositoryRoot $ExpectedSha $receipt.MetadataBlob
    $historicalBase64 = [Convert]::ToBase64String($historical)
    Assert-Stage44EvidenceEqual ([Convert]::ToBase64String($stage43Payload.Entries['DEVELOPMENT_STAGE.md'])) $historicalBase64 'CANDIDATE_STAGE43_GIT_BYTES'
    Assert-Stage44EvidenceEqual ([Convert]::ToBase64String($metadataStatePayload.Entries['DEVELOPMENT_STAGE.md'])) $historicalBase64 'CANDIDATE_METADATA_STATE_GIT_BYTES'
    $hash = [Security.Cryptography.SHA256]::Create()
    try { $historicalSha256 = [BitConverter]::ToString($hash.ComputeHash($historical)).Replace('-','') } finally { $hash.Dispose() }
    $ExpectedBranch = 'PowerShell+Tagalog'
    $stage43Text = Get-Stage44TextFromBytes $stage43Payload.Entries['stage43-lifecycle-transcript.txt']
    $classifierText = Get-Stage44TextFromBytes $classifierPayload.Entries['stage44-classifier-transcript.txt']
    $metadataStateText = Get-Stage44TextFromBytes $metadataStatePayload.Entries['stage-metadata-state-transcript.txt']
    $stage43MetadataKeys = @('PROJECT_ID','STAGE43_CHECKED_OUT_SHA','STAGE43_RUNTIME','STAGE43_PLANNED_ASSERTIONS','STAGE43_METADATA_PROFILE','STAGE43_RUNTIME_VERIFICATION','STAGE43_ACTIVATION','STAGE43_NATIVE_ACCEPTANCE','STAGE43_STAGE_SEAL','STAGE43_SEALED_STATE_REGRESSION','STAGE43_SCOPE','STAGE43_PLANNED_ENDPOINTS','STAGE43_PLANNED_TARGET_PAIRS','STAGE43_PLANNED_SEAL_PAIRS','STAGE43_PLANNED_STRUCTURAL_GUARDS')
    $stage43Metadata = ConvertFrom-Stage44EvidenceMetadataBytes -Bytes $stage43Payload.Entries['stage43-lifecycle-metadata.txt'] -RequiredKeys $stage43MetadataKeys
    if ($stage43Metadata.Count -ne 15) { throw 'STAGE44_CANDIDATE_STAGE43_METADATA_COUNT' }
    foreach ($pair in @('STAGE43_SCOPE=2_CONTEXTS_4_GATES_3_OFFSETS_10_SEALS','STAGE43_PLANNED_ENDPOINTS=240','STAGE43_PLANNED_TARGET_PAIRS=160','STAGE43_PLANNED_SEAL_PAIRS=216','STAGE43_PLANNED_STRUCTURAL_GUARDS=23')) {
        $parts = $pair.Split('=',2)
        Assert-Stage44EvidenceEqual $stage43Metadata[$parts[0]] $parts[1] $parts[0]
    }
    Assert-Stage44EvidenceEqual $stage43Metadata['PROJECT_ID'] 'PC-BRANCH-POWERSHELL-TAGALOG' 'STAGE43_PROJECT_ID'
    Assert-Stage44EvidenceEqual $stage43Metadata['STAGE43_CHECKED_OUT_SHA'] $ExpectedSha 'STAGE43_METADATA_SHA'
    Assert-Stage44EvidenceEqual $stage43Metadata['STAGE43_PLANNED_ASSERTIONS'] '2215' 'STAGE43_PLANNED_ASSERTIONS'
    Assert-Stage44EvidenceEqual $stage43Metadata['STAGE43_METADATA_PROFILE'] 'SEALED_SHAPE_ONLY' 'STAGE43_PROFILE'
    Assert-Stage44EvidenceEqual $stage43Metadata['STAGE43_RUNTIME_VERIFICATION'] 'EVIDENCE_ONLY_CONFIRMED' 'STAGE43_RUNTIME_VERIFICATION'
    Assert-Stage44EvidenceEqual $stage43Metadata['STAGE43_ACTIVATION'] 'EVIDENCE_ONLY_CONFIRMED' 'STAGE43_ACTIVATION'
    Assert-Stage44EvidenceEqual $stage43Metadata['STAGE43_NATIVE_ACCEPTANCE'] 'IMPLEMENTING_SHA_ACCEPTED' 'STAGE43_NATIVE_ACCEPTANCE'
    Assert-Stage44EvidenceEqual $stage43Metadata['STAGE43_STAGE_SEAL'] 'CLAIM_RECORDED_NOT_REVALIDATED' 'STAGE43_STAGE_SEAL'
    Assert-Stage44EvidenceEqual $stage43Metadata['STAGE43_SEALED_STATE_REGRESSION'] 'PASS' 'STAGE43_SEALED_STATE_REGRESSION'
    Assert-Stage44EvidenceEqual $stage43Metadata['STAGE43_RUNTIME'] $receipt.Runtime 'STAGE43_STAGE44_RUNTIME'

    $stage43Expected = [ordered]@{
        STAGE43_ENDPOINTS = '240'
        STAGE43_TARGET_PAIRS = '160'
        STAGE43_SEAL_PAIRS = '216'
        STAGE43_STRUCTURAL_GUARDS = '23'
        STAGE43_ASSERTIONS_PASSED = '2215'
        STAGE43_ASSERTIONS_FAILED = '0'
        STAGE43_SEALED_STATE_REGRESSION = 'PASS'
        STAGE43_STAGE_SEAL = 'CLAIM_RECORDED_NOT_REVALIDATED'
    }
    foreach ($key in $stage43Expected.Keys) {
        Assert-Stage44EvidenceEqual (Get-Stage44UniqueLineValue -Text $stage43Text -Key $key) $stage43Expected[$key] $key
    }

    $classifierExpected = [ordered]@{
        STAGE44_BOUNDARY_ASSERTIONS_PASSED = '8'
        STAGE44_BOUNDARY_ASSERTIONS_FAILED = '0'
        STAGE44_CLASSIFIER_ASSERTIONS_PASSED = '240'
        STAGE44_CLASSIFIER_ASSERTIONS_FAILED = '0'
        STAGE44_CLASSIFIER_RESULT = 'PASS_SHAPE_ONLY'
    }
    foreach ($key in $classifierExpected.Keys) {
        Assert-Stage44EvidenceEqual (Get-Stage44UniqueLineValue -Text $classifierText -Key $key) $classifierExpected[$key] $key
    }
    $trustedCases = [int](Get-Stage44UniqueLineValue -Text $classifierText -Key 'STAGE44_TRUSTED_EVIDENCE_CASES_PASSED')
    Assert-Stage44EvidenceEqual (Get-Stage44UniqueLineValue -Text $classifierText -Key 'STAGE44_TRUSTED_EVIDENCE_CASES_FAILED') '0' 'STAGE44_TRUSTED_EVIDENCE_CASES_FAILED'
    Assert-Stage44EvidenceEqual (Get-Stage44UniqueLineValue -Text $classifierText -Key 'STAGE44_TRUSTED_EVIDENCE_RESULT') 'PASS_SYNTHETIC_GATES' 'STAGE44_TRUSTED_EVIDENCE_RESULT'
    if ($trustedCases -lt 20) { throw 'STAGE44_EVIDENCE_SYNTHETIC_CASE_COUNT' }

    $metadataStateMetadataKeys = @('PROJECT_ID','STAGE_METADATA_STATE_HEAD_SHA','STAGE_METADATA_STATE_RUNTIME','STAGE_METADATA_STATE_EXPECTED_CASES','STAGE_METADATA_STATE_REGRESSION')
    $metadataStateMetadata = ConvertFrom-Stage44EvidenceMetadataBytes -Bytes $metadataStatePayload.Entries['stage-metadata-state-metadata.txt'] -RequiredKeys $metadataStateMetadataKeys
    if ($metadataStateMetadata.Count -ne 5) { throw 'STAGE44_CANDIDATE_METADATA_STATE_COUNT' }
    Assert-Stage44EvidenceEqual $metadataStateMetadata['PROJECT_ID'] 'PC-BRANCH-POWERSHELL-TAGALOG' 'METADATA_STATE_PROJECT_ID'
    Assert-Stage44EvidenceEqual $metadataStateMetadata['STAGE_METADATA_STATE_HEAD_SHA'] $ExpectedSha 'METADATA_STATE_SHA'
    Assert-Stage44EvidenceEqual $metadataStateMetadata['STAGE_METADATA_STATE_RUNTIME'] $receipt.Runtime 'METADATA_STATE_RUNTIME'
    Assert-Stage44EvidenceEqual $metadataStateMetadata['STAGE_METADATA_STATE_EXPECTED_CASES'] '42' 'METADATA_STATE_EXPECTED_CASES'
    Assert-Stage44EvidenceEqual $metadataStateMetadata['STAGE_METADATA_STATE_REGRESSION'] 'PASS' 'METADATA_STATE_REGRESSION'
    Assert-Stage44EvidenceEqual (Get-Stage44UniqueLineValue -Text $metadataStateText -Key 'STAGE_METADATA_STATE_CASES_PASSED') '42' 'METADATA_STATE_CASES_PASSED'
    Assert-Stage44EvidenceEqual (Get-Stage44UniqueLineValue -Text $metadataStateText -Key 'STAGE_METADATA_STATE_RESULT') 'PASS' 'METADATA_STATE_RESULT'
    Assert-Stage44EvidenceEqual (Get-Stage44UniqueLineValue -Text $metadataStateText -Key 'STAGE43_ACCEPTANCE') 'NOT_CLAIMED_BY_SHAPE_TESTS' 'STAGE43_ACCEPTANCE_NOT_CLAIMED'


    $finalizerEntries = $finalizerPayload.Entries
    $summaryPaths = @($finalizerEntries.Keys | Where-Object { $_ -match '^Stage23-Finalize-Idempotency-[^/]+/summary\.txt$' })
    if ($summaryPaths.Count -ne 1) { throw 'STAGE44_EVIDENCE_FINALIZER_SUMMARY_COUNT' }
    $prefix = $summaryPaths[0].Substring(0, $summaryPaths[0].LastIndexOf('/') + 1)
    $finalizerNames = @(
        ($prefix + 'run1-stage-diff.txt'),
        ($prefix + 'run1-stderr.txt'),
        ($prefix + 'run1-stdout.txt'),
        ($prefix + 'run2-stage-diff.txt'),
        ($prefix + 'run2-stderr.txt'),
        ($prefix + 'run2-stdout.txt'),
        ($prefix + 'summary.txt')
    )
    Assert-Stage44ExactEntrySet -Entries $finalizerEntries -ExpectedNames $finalizerNames
    $finalizerSummaryKeys = @('TEST','TIME_UTC','LOG_DIR','ROOT','PS_VERSION','BRANCH','HEAD','KNOWN_PATCH11_HEAD','SHA256_BEFORE','RUN_1_EXIT_CODE','RUN_1_ALREADY_FINALIZED','RUN_1_STDERR_LENGTH','RUN_1_SHA256_AFTER','RUN_2_EXIT_CODE','RUN_2_ALREADY_FINALIZED','RUN_2_STDERR_LENGTH','RUN_2_SHA256_AFTER','RESULT')
    $finalizerSummary = ConvertFrom-Stage44EvidenceMetadataBytes -Bytes $finalizerEntries[$summaryPaths[0]] -RequiredKeys $finalizerSummaryKeys
    if ($finalizerSummary.Count -ne 18) { throw 'STAGE44_CANDIDATE_FINALIZER_KEY_COUNT' }
    # Producer also emits three diagnostic fields; require their presence, but never use them as identity authority.
    foreach ($diagnostic in @('TIME_UTC','LOG_DIR','ROOT')) {
        if ([string]::IsNullOrWhiteSpace([string]$finalizerSummary[$diagnostic])) { throw ('STAGE44_CANDIDATE_FINALIZER_DIAGNOSTIC:' + $diagnostic) }
    }
    Assert-Stage44EvidenceEqual $finalizerSummary['SHA256_BEFORE'] $historicalSha256 'CANDIDATE_FINALIZER_HISTORICAL_BYTES'
    Assert-Stage44EvidenceEqual $finalizerSummary['TEST'] 'STAGE23_FINALIZE_IDEMPOTENCY' 'FINALIZER_TEST'
    Assert-Stage44EvidenceEqual $finalizerSummary['BRANCH'] $ExpectedBranch 'FINALIZER_BRANCH'
    Assert-Stage44EvidenceEqual $finalizerSummary['HEAD'] $ExpectedSha 'FINALIZER_SHA'
    Assert-Stage44EvidenceEqual $finalizerSummary['KNOWN_PATCH11_HEAD'] '7e895d374962dbc57a68035eef02f76a365af440' 'FINALIZER_KNOWN_PATCH11_HEAD'
    Assert-Stage44EvidenceEqual $finalizerSummary['RUN_1_EXIT_CODE'] '0' 'FINALIZER_RUN1_EXIT'
    Assert-Stage44EvidenceEqual $finalizerSummary['RUN_2_EXIT_CODE'] '0' 'FINALIZER_RUN2_EXIT'
    Assert-Stage44EvidenceEqual $finalizerSummary['RUN_1_ALREADY_FINALIZED'] 'True' 'FINALIZER_RUN1_IDEMPOTENT'
    Assert-Stage44EvidenceEqual $finalizerSummary['RUN_2_ALREADY_FINALIZED'] 'True' 'FINALIZER_RUN2_IDEMPOTENT'
    Assert-Stage44EvidenceEqual $finalizerSummary['RUN_1_STDERR_LENGTH'] '0' 'FINALIZER_RUN1_STDERR'
    Assert-Stage44EvidenceEqual $finalizerSummary['RUN_2_STDERR_LENGTH'] '0' 'FINALIZER_RUN2_STDERR'
    Assert-Stage44EvidenceEqual $finalizerSummary['RUN_1_SHA256_AFTER'] $finalizerSummary['SHA256_BEFORE'] 'FINALIZER_RUN1_SHA'
    Assert-Stage44EvidenceEqual $finalizerSummary['RUN_2_SHA256_AFTER'] $finalizerSummary['SHA256_BEFORE'] 'FINALIZER_RUN2_SHA'
    Assert-Stage44EvidenceEqual $finalizerSummary['RESULT'] 'PASS' 'FINALIZER_RESULT'
    if ([string]$finalizerSummary['PS_VERSION'] -cnotmatch '^5\.1\.[0-9]+\.[0-9]+$') { throw 'STAGE44_EVIDENCE_FINALIZER_RUNTIME' }
    foreach ($name in @('run1-stderr.txt','run2-stderr.txt')) {
        if ($finalizerEntries[$prefix + $name].Length -ne 0) { throw ('STAGE44_EVIDENCE_FINALIZER_STDERR_FILE:' + $name) }
    }
    foreach ($name in @('run1-stage-diff.txt','run2-stage-diff.txt')) {
        if ((Get-Stage44TextFromBytes -Bytes $finalizerEntries[$prefix + $name]).Trim().Length -ne 0) {
            throw ('STAGE44_EVIDENCE_FINALIZER_STAGE_DIFF:' + $name)
        }
    }


    $evidence = New-Stage44CompletedCandidateMap $receipt $finalizerArtifact $historicalSha256.ToLowerInvariant()
    $manifest = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    $header = [ordered]@{
        PROJECT_ID='PC-BRANCH-POWERSHELL-TAGALOG'; STAGE44_TRUSTED_EVIDENCE_VERSION='1'
        STAGE44_PHASE=$Phase; STAGE44_RUN_ID=[string]$RunId; STAGE44_HEAD_SHA=$ExpectedSha; STAGE44_BRANCH=$ExpectedBranch
        STAGE44_RUN_ATTEMPT='1'; STAGE44_ADJUDICATOR_JOB_ID=[string]$receipt.AdjudicatorId; STAGE44_METADATA_BLOB=$receipt.MetadataBlob
        STAGE44_EVIDENCE_STAGE43_ARTIFACT_SHA256=$stage43Payload.Digest
        STAGE44_EVIDENCE_CLASSIFIER_ARTIFACT_SHA256=$classifierPayload.Digest
        STAGE44_EVIDENCE_METADATA_STATE_ARTIFACT_SHA256=$metadataStatePayload.Digest
        STAGE44_EVIDENCE_FINALIZER_ARTIFACT_ZIP_SHA256=$finalizerPayload.Digest
    }
    foreach ($k in $header.Keys) { $manifest.Add([string]$k,[string]$header[$k]) }
    foreach ($k in $evidence.Keys) { $manifest.Add($k,$evidence[$k]) }
    if ($manifest.Count -ne 33) { throw 'STAGE44_CANDIDATE_MANIFEST_KEY_COUNT' }
    if ($CurrentRun) {
        if ($manifestCandidates.Count -ne 0) { throw 'STAGE44_CANDIDATE_MANIFEST_ALREADY_EXISTS' }
    } else {
        $manifestPayload = Get-Stage44CandidateArtifactPayload $manifestArtifact $Repository $Token $ArtifactDownload
        Assert-Stage44ExactEntrySet $manifestPayload.Entries @('stage44-candidate-trusted-evidence.txt')
        Assert-Stage44CompletedCandidateManifest $manifestPayload.Entries['stage44-candidate-trusted-evidence.txt'] $manifest
    }
    $artifactIds = @([long]$numerical.id,[long]$stage43Artifact.id,[long]$classifierArtifact.id,[long]$metadataStateArtifact.id,[long]$finalizerArtifact.id)
    if ($null -ne $manifestArtifact) { $artifactIds += [long]$manifestArtifact.id }
    return [pscustomobject]@{Status=$(if ($CurrentRun) { 'CURRENT_RUN_MANIFEST_READY' } else { 'COMPLETED_CANDIDATE_EVIDENCE_ONLY' }); Phase=$Phase; Evidence=$evidence; ManifestValues=$manifest; Run=$run; HistoricalBytes=$historical; Receipt=$receipt; ArtifactIds=$artifactIds}
}

# Normalize the immutable preflight result into the same evidence envelope as candidate phases.
function New-Stage44PreflightPhaseEvidence {
    param([Parameter(Mandatory=$true)][object]$TrustedResult,[Parameter(Mandatory=$true)][string]$RepositoryRoot)
    if ($null -eq $TrustedResult.Run -or $null -eq $TrustedResult.Evidence -or $TrustedResult.Evidence.Count -ne 20) {
        throw 'STAGE44_CANDIDATE_PREFLIGHT_RECEIPT'
    }
    $run = $TrustedResult.Run
    if ([int]$run.run_attempt -ne 1 -or $run.status -cne 'completed' -or $run.conclusion -cne 'success') { throw 'STAGE44_CANDIDATE_PREFLIGHT_RUN_STATE' }
    Assert-Stage44EvidenceEqual $run.head_branch 'PowerShell+Tagalog' 'PREFLIGHT_RUN_BRANCH'
    $sha = [string]$run.head_sha
    $bytes = Get-Stage44HistoricalMetadataBytes $RepositoryRoot $sha $script:Stage44TrustedEvidenceFrozenBlob
    foreach ($key in $TrustedResult.Evidence.Keys) {
        if (-not ([string]$key).StartsWith('STAGE44_PREFLIGHT_',[StringComparison]::Ordinal)) { throw 'STAGE44_CANDIDATE_PREFLIGHT_PREFIX' }
    }
    return [pscustomobject]@{
        Status='TRUSTED_PREFLIGHT_EVIDENCE_ONLY'
        Phase='PREFLIGHT'
        Evidence=$TrustedResult.Evidence
        Run=$run
        HistoricalBytes=$bytes
    }
}

# Runs inside the candidate adjudicator job while its acquisition step is current.
# It writes only the trusted manifest file; it never edits DEVELOPMENT_STAGE.md.
function Invoke-Stage44CompletedCandidateManifest {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory=$true)][ValidateSet('NATIVE','SEAL')][string]$Phase,
        [Parameter(Mandatory=$true)][string]$Repository,
        [Parameter(Mandatory=$true)][long]$RunId,
        [Parameter(Mandatory=$true)][string]$ExpectedSha,
        [Parameter(Mandatory=$true)][string]$RepositoryRoot,
        [Parameter(Mandatory=$true)][string]$Token,
        [Parameter(Mandatory=$true)][string]$OutputPath,
        [scriptblock]$ApiGet = { param($uri,$tokenValue) Invoke-Stage44ApiGet -Uri $uri -Token $tokenValue },
        [scriptblock]$ArtifactDownload = { param($repo,$id,$tokenValue) Get-Stage44ArtifactZipBytes -Repository $repo -ArtifactId $id -Token $tokenValue }
    )
    if ($Repository -cne 'Sargon17-Green/Pastafarian-Calendar' -or $ExpectedSha -cnotmatch '\A[0-9a-f]{40}\z' -or $RunId -le 0) { throw 'STAGE44_CANDIDATE_ENTRY_SELECTOR' }
    if (-not [IO.Directory]::Exists($RepositoryRoot) -or [string]::IsNullOrWhiteSpace($OutputPath)) { throw 'STAGE44_CANDIDATE_ENTRY_PATH' }
    $rootFull = [IO.Path]::GetFullPath($RepositoryRoot).TrimEnd([IO.Path]::DirectorySeparatorChar,[IO.Path]::AltDirectorySeparatorChar)
    $outputFull = [IO.Path]::GetFullPath($OutputPath)
    $parent = [IO.Path]::GetDirectoryName($outputFull)
    if (-not $parent.Equals($rootFull,[StringComparison]::OrdinalIgnoreCase) -or [IO.Path]::GetFileName($outputFull) -cne 'stage44-candidate-trusted-evidence.txt') {
        throw 'STAGE44_CANDIDATE_ENTRY_OUTPUT_PATH'
    }
    if ([IO.Directory]::Exists($outputFull) -or [IO.File]::Exists($outputFull)) { throw 'STAGE44_CANDIDATE_ENTRY_OUTPUT_EXISTS' }
    $result = Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $Repository -RunId $RunId -ExpectedSha $ExpectedSha -RepositoryRoot $RepositoryRoot -Token $Token -ApiGet $ApiGet -ArtifactDownload $ArtifactDownload -CurrentRun
    if ($result.Status -cne 'CURRENT_RUN_MANIFEST_READY' -or $result.ManifestValues.Count -ne 33) { throw 'STAGE44_CANDIDATE_ENTRY_MANIFEST_CONTRACT' }
    $keys = @($result.ManifestValues.Keys)
    [Array]::Sort($keys,[StringComparer]::Ordinal)
    $lines = [Collections.Generic.List[string]]::new()
    foreach ($key in $keys) { $lines.Add(([string]$key + '=' + [string]$result.ManifestValues[$key])) }
    $bytes = [Text.UTF8Encoding]::new($false).GetBytes(($lines -join [char]10) + [char]10)
    $stream = [IO.File]::Open($outputFull,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try { $stream.Write($bytes,0,$bytes.Length) } finally { $stream.Dispose() }
    $readback = [IO.File]::ReadAllBytes($outputFull)
    Assert-Stage44CompletedCandidateManifest $readback $result.ManifestValues
    return [pscustomobject]@{
        Status='CURRENT_RUN_MANIFEST_WRITTEN'
        Phase=$Phase
        RunId=$RunId
        Sha=$ExpectedSha
        ManifestCount=$result.ManifestValues.Count
        OutputPath=$outputFull
        ManifestValues=$result.ManifestValues
        Evidence=$result.Evidence
        Receipt=$result.Receipt
        Run=$result.Run
    }
}

# Cross-phase join accepts only independently acquired completed evidence.
# Every historical metadata byte and finalizer digest is rebound to Git.
function Join-Stage44CompletedPhaseEvidence {
    param([object[]]$PhaseEvidence,[object]$State,[string]$RepositoryRoot,[string]$ExpectedHead)
    if ($ExpectedHead -cnotmatch '\A[0-9a-f]{40}\z' -or -not $State.Success -or -not [IO.Directory]::Exists($RepositoryRoot)) {
        throw 'STAGE44_CANDIDATE_JOIN_STATE'
    }
    $actualHead = ((& git -C $RepositoryRoot rev-parse HEAD) -join '').Trim()
    if ($LASTEXITCODE -ne 0 -or $actualHead -cne $ExpectedHead) { throw 'STAGE44_CANDIDATE_JOIN_CHECKOUT_HEAD' }
    $phases = switch -CaseSensitive ($State.Profile) {
        'STAGE44_PENDING_SHAPE_ONLY' { @('PREFLIGHT') }
        'STAGE44_IMPLEMENTING_SHAPE_ONLY' { @('PREFLIGHT','NATIVE') }
        'STAGE44_SEALED_SHAPE_ONLY' { @('PREFLIGHT','NATIVE','SEAL') }
        default { throw 'STAGE44_CANDIDATE_JOIN_PROFILE' }
    }
    $phases = @($phases)
    if ($PhaseEvidence.Count -ne $phases.Count) { throw 'STAGE44_CANDIDATE_JOIN_COUNT' }
    $suffixes = @(
        'ASSERTIONS_PASSED','ASSERTIONS_FAILED','ENDPOINTS','RECTANGLES','STRUCTURAL_GUARDS',
        'SOURCE_CONTEXTS','ORACLE_CONTEXTS','CANONICAL_JOBS','STAGE43_ASSERTIONS',
        'FINALIZER_IDEMPOTENCY','CANONICAL_VERIFY','CI_SHA','DEDICATED_RUN','DEDICATED_JOB',
        'CANONICAL_RUN','DEDICATED_ARTIFACT','DEDICATED_ARTIFACT_SHA256','FINALIZER_ARTIFACT',
        'FINALIZER_SHA256','RUNTIME'
    )
    $combined = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    $shas = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $runs = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $jobs = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $artifacts = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $previous = $null
    for ($i=0; $i -lt $phases.Count; $i++) {
        $phase = $phases[$i]
        $item = $PhaseEvidence[$i]
        $map = $item.Evidence
        $prefix = 'STAGE44_' + $phase + '_'
        if ($map.Count -ne 20) { throw 'STAGE44_CANDIDATE_JOIN_MAP_COUNT' }
        $expectedKeys = @($suffixes | ForEach-Object { $prefix + $_ })
        foreach ($key in $expectedKeys) {
            if (@($map.Keys) -cnotcontains $key) { throw 'STAGE44_CANDIDATE_JOIN_MAP_KEYSET' }
        }
        foreach ($key in $map.Keys) {
            if ($expectedKeys -cnotcontains [string]$key) { throw 'STAGE44_CANDIDATE_JOIN_MAP_KEYSET' }
            $combined.Add([string]$key,[string]$map[$key])
        }
        if ($phase -ceq 'PREFLIGHT') {
            if ($item.Status -cne 'TRUSTED_PREFLIGHT_EVIDENCE_ONLY' -or $item.Phase -cne 'PREFLIGHT') { throw 'STAGE44_CANDIDATE_JOIN_RECEIPT' }
            $run = $item.Run
            $current = [string]$map[$prefix+'CI_SHA']
            $expectedBlob = $script:Stage44TrustedEvidenceFrozenBlob
            if ([long]$run.id -le 0 -or [long]$run.id -ne [long]$map[$prefix+'DEDICATED_RUN'] -or [string]$run.head_sha -cne $current) {
                throw 'STAGE44_CANDIDATE_JOIN_PREFLIGHT_IDENTITY'
            }
        } else {
            if ($item.Status -cne 'COMPLETED_CANDIDATE_EVIDENCE_ONLY' -or $item.Phase -cne $phase -or $null -eq $item.Receipt) {
                throw 'STAGE44_CANDIDATE_JOIN_RECEIPT'
            }
            $receipt = $item.Receipt
            $run = $item.Run
            $current = [string]$map[$prefix+'CI_SHA']
            $expectedBlob = [string]$receipt.MetadataBlob
            if ($receipt.Status -cne 'NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED' -or $receipt.Phase -cne $phase -or
                [long]$receipt.RunId -le 0 -or [long]$receipt.RunId -ne [long]$map[$prefix+'DEDICATED_RUN'] -or
                [string]$receipt.Sha -cne $current -or [long]$receipt.JobId -ne [long]$map[$prefix+'DEDICATED_JOB'] -or
                [long]$receipt.ArtifactId -ne [long]$map[$prefix+'DEDICATED_ARTIFACT'] -or
                [string]$receipt.ArtifactDigest -cne [string]$map[$prefix+'DEDICATED_ARTIFACT_SHA256'] -or
                [string]$receipt.Runtime -cne [string]$map[$prefix+'RUNTIME'] -or [int]$receipt.Attempt -ne 1) {
                throw 'STAGE44_CANDIDATE_JOIN_RECEIPT_BINDING'
            }
        }
        if ([long]$run.id -ne [long]$map[$prefix+'CANONICAL_RUN'] -or [string]$run.head_sha -cne $current -or
            $run.head_branch -cne 'PowerShell+Tagalog' -or [int]$run.run_attempt -ne 1 -or
            $run.status -cne 'completed' -or $run.conclusion -cne 'success') {
            throw 'STAGE44_CANDIDATE_JOIN_RUN_IDENTITY'
        }
        if ($current -cnotmatch '\A[0-9a-f]{40}\z' -or $current -ceq $ExpectedHead -or -not $shas.Add($current)) {
            throw 'STAGE44_CANDIDATE_JOIN_SHA'
        }
        if ($map[$prefix+'DEDICATED_RUN'] -cne $map[$prefix+'CANONICAL_RUN'] -or
            -not $runs.Add([string]$map[$prefix+'CANONICAL_RUN']) -or
            -not $jobs.Add([string]$map[$prefix+'DEDICATED_JOB']) -or
            -not $artifacts.Add([string]$map[$prefix+'DEDICATED_ARTIFACT']) -or
            -not $artifacts.Add([string]$map[$prefix+'FINALIZER_ARTIFACT'])) {
            throw 'STAGE44_CANDIDATE_JOIN_IDENTITY'
        }
        [byte[]]$raw = Get-Stage44HistoricalMetadataBytes $RepositoryRoot $current $expectedBlob
        if ($item.HistoricalBytes -isnot [byte[]] -or
            [Convert]::ToBase64String($item.HistoricalBytes) -cne [Convert]::ToBase64String($raw)) {
            throw 'STAGE44_CANDIDATE_JOIN_HISTORICAL_RAW_BYTES'
        }
        $hash = [Security.Cryptography.SHA256]::Create()
        try { $rawSha256 = [BitConverter]::ToString($hash.ComputeHash($raw)).Replace('-','').ToLowerInvariant() }
        finally { $hash.Dispose() }
        # Frozen preflight predates the eol=lf pin. Bind its exact checkout bytes.
        if ($phase -ceq 'PREFLIGHT' -and [long]$run.id -eq 46934352504 -and
            $current -ceq '03d3da09fd6e67a62551f240f7ded18e4facb733' -and
            $expectedBlob -ceq '91f8dd0237903bc4db9131ba506bc398c92c3258') {
            Assert-Stage44EvidenceEqual $rawSha256 '0ce6bb5c95f29fa79a2e2c42f555280b6783e65ec477e7b607fa03a1df0bd6ae' 'CANDIDATE_JOIN_FROZEN_PREFLIGHT_RAW_SHA256'
            $stream = [IO.MemoryStream]::new()
            try {
                foreach ($byte in $raw) {
                    if ($byte -eq 13) { throw 'STAGE44_CANDIDATE_JOIN_FROZEN_PREFLIGHT_UNEXPECTED_CR' }
                    if ($byte -eq 10) { $stream.WriteByte(13) }
                    $stream.WriteByte($byte)
                }
                if ($raw.Length -ne 33941 -or $stream.Length -ne 34743) { throw 'STAGE44_CANDIDATE_JOIN_FROZEN_PREFLIGHT_LENGTH' }
                $checkoutHash = [Security.Cryptography.SHA256]::Create()
                try { $checkoutSha = [BitConverter]::ToString($checkoutHash.ComputeHash($stream.ToArray())).Replace('-','').ToLowerInvariant() }
                finally { $checkoutHash.Dispose() }
                Assert-Stage44EvidenceEqual $checkoutSha 'ef31c98a432ebf68275014fdbac26ee3927e5c5a5b1e0829a20779ea968d18ac' 'CANDIDATE_JOIN_FROZEN_PREFLIGHT_CHECKOUT_SHA256'
                Assert-Stage44EvidenceEqual $map[$prefix+'FINALIZER_SHA256'] $checkoutSha 'CANDIDATE_JOIN_FINALIZER_RAW_GIT_SHA256'
            } finally { $stream.Dispose() }
        } else {
        Assert-Stage44EvidenceEqual $map[$prefix+'FINALIZER_SHA256'] $rawSha256 'CANDIDATE_JOIN_FINALIZER_RAW_GIT_SHA256'
        }
        & git -C $RepositoryRoot merge-base --is-ancestor $current $ExpectedHead
        if ($LASTEXITCODE -ne 0) { throw 'STAGE44_CANDIDATE_JOIN_NONANCESTOR' }
        if ($null -ne $previous) {
            & git -C $RepositoryRoot merge-base --is-ancestor $previous $current
            if ($LASTEXITCODE -ne 0) { throw 'STAGE44_CANDIDATE_JOIN_PHASE_ORDER' }
        }
        if ($phase -cne 'PREFLIGHT') {
            $historicalState = Get-Stage44MetadataState -Bytes $raw -RepositoryRoot $RepositoryRoot
            $prior = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
            foreach ($key in $combined.Keys) {
                if (-not $key.StartsWith($prefix,[StringComparison]::Ordinal)) { $prior.Add($key,$combined[$key]) }
            }
            if (-not (Test-Stage44PhaseEvidenceBinding $historicalState $prior)) { throw 'STAGE44_CANDIDATE_JOIN_HISTORICAL_BINDING' }
        }
        $previous = $current
    }
    if (-not (Test-Stage44PhaseEvidenceBinding $State $combined)) { throw 'STAGE44_CANDIDATE_JOIN_CURRENT_BINDING' }
    return ,$combined
}
