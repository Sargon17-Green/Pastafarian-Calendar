# Stage44 candidate acquisition: phase-specific numerical receipt boundary.
# This is deliberately NOT an authorization map. Historical regression/finalizer
# and independent manifest binding must succeed in a later outer adapter.
# Proposed job/artifact names below are a contract for future workflow wiring.
Set-StrictMode -Version Latest
. (Join-Path $PSScriptRoot 'Stage44TrustedEvidence.ps1')
. (Join-Path $PSScriptRoot 'Stage44MetadataState.ps1')

function Get-Stage44CandidateAcquisitionProfile {
    param([Parameter(Mandatory=$true)][string]$Phase)
    switch -CaseSensitive ($Phase) {
        'NATIVE' {
            return [pscustomobject]@{
                Phase='NATIVE'; Route='IMPLEMENTATION_CANDIDATE'
                Shape='STAGE44_PENDING_SHAPE_ONLY'
                NumericalJob='Stage44 candidate native / stage44-native'
                Adjudicator='Stage44 trusted evidence adjudication (native)'
                Artifact='powershell-tagalog-stage44-native-candidate'
                ManifestArtifact='powershell-tagalog-stage44-native-trusted-evidence'
                NumericalStep='Exact-SHA Stage44 implementation candidate'
                UploadStep='Retain Stage44 native candidate evidence'
            }
        }
        'SEAL' {
            return [pscustomobject]@{
                Phase='SEAL'; Route='NATIVE_EVIDENCE_CANDIDATE'
                Shape='STAGE44_IMPLEMENTING_SHAPE_ONLY'
                NumericalJob='Stage44 candidate seal / stage44-seal'
                Adjudicator='Stage44 trusted evidence adjudication (seal)'
                Artifact='powershell-tagalog-stage44-seal-candidate'
                ManifestArtifact='powershell-tagalog-stage44-seal-trusted-evidence'
                NumericalStep='Exact-SHA Stage44 native evidence candidate'
                UploadStep='Retain Stage44 seal candidate evidence'
            }
        }
        default { throw 'STAGE44_CANDIDATE_INVALID_HISTORICAL_PHASE' }
    }
}

function Assert-Stage44CandidateRunIdentity {
    param($Run,[long]$RunId,[string]$Sha,[string]$Repository)
    if ($RunId -le 0 -or $Sha -cnotmatch '\A[0-9a-f]{40}\z') { throw 'STAGE44_CANDIDATE_INVALID_SELECTOR' }
    if ([long]$Run.id -ne $RunId -or [int]$Run.run_attempt -ne 1) { throw 'STAGE44_CANDIDATE_RUN_ID_OR_ATTEMPT' }
    if ($Run.status -cne 'completed' -or $Run.conclusion -cne 'success') { throw 'STAGE44_CANDIDATE_RUN_NOT_SUCCESS' }
    Assert-Stage44EvidenceEqual $Run.head_sha $Sha 'CANDIDATE_RUN_SHA'
    Assert-Stage44EvidenceEqual $Run.head_branch 'PowerShell+Tagalog' 'CANDIDATE_RUN_BRANCH'
    Assert-Stage44EvidenceEqual $Run.event 'push' 'CANDIDATE_RUN_EVENT'
    Assert-Stage44EvidenceEqual $Run.path '.github/workflows/canonical-names-lock.yml' 'CANDIDATE_RUN_WORKFLOW'
    Assert-Stage44EvidenceEqual $Run.repository.full_name $Repository 'CANDIDATE_REPOSITORY'
    Assert-Stage44EvidenceEqual $Run.head_repository.full_name $Repository 'CANDIDATE_HEAD_REPOSITORY'
    if ([long]$Run.repository.id -le 0 -or [long]$Run.repository.id -ne [long]$Run.head_repository.id) { throw 'STAGE44_CANDIDATE_REPOSITORY_ID' }
}

function Get-Stage44CandidateCompletedJobSet {
    param($Response,[long]$RunId,[string]$Sha,$Profile)
    $jobs = @($Response.jobs)
    if ([int]$Response.total_count -ne 19 -or $jobs.Count -ne 19) { throw 'STAGE44_CANDIDATE_JOB_COUNT' }
    $required = @($script:Stage44TrustedEvidenceRequiredJobs | Where-Object { $_ -cne 'Stage44 bounded moving-gate preflight (not activation) / stage44-preflight' })
    if ($required.Count -ne 17) { throw 'STAGE44_CANDIDATE_PREREQUISITE_TOPOLOGY' }
    $required += @($Profile.NumericalJob,$Profile.Adjudicator)
    $byName = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
    $ids = [Collections.Generic.HashSet[long]]::new()
    foreach ($job in $jobs) {
        if ($required -cnotcontains [string]$job.name -or $byName.ContainsKey([string]$job.name)) { throw 'STAGE44_CANDIDATE_JOB_NAME' }
        if ([long]$job.id -le 0 -or -not $ids.Add([long]$job.id)) { throw 'STAGE44_CANDIDATE_JOB_ID' }
        if ([long]$job.run_id -ne $RunId -or [int]$job.run_attempt -ne 1 -or $job.head_sha -cne $Sha) { throw 'STAGE44_CANDIDATE_JOB_BINDING' }
        if ($job.status -cne 'completed' -or $job.conclusion -cne 'success') { throw 'STAGE44_CANDIDATE_JOB_NOT_SUCCESS' }
        $byName.Add([string]$job.name,$job)
    }
    Assert-Stage44RequiredStep $byName['verify'] 'Verify canonical names lock'
    Assert-Stage44RequiredStep $byName[$Profile.NumericalJob] $Profile.NumericalStep
    Assert-Stage44RequiredStep $byName[$Profile.NumericalJob] 'Require candidate evidence files'
    Assert-Stage44RequiredStep $byName[$Profile.NumericalJob] $Profile.UploadStep
    Assert-Stage44RequiredStep $byName[$Profile.Adjudicator] 'Independently acquire candidate evidence'
    Assert-Stage44RequiredStep $byName[$Profile.Adjudicator] 'Retain candidate trusted manifest'
    return ,$byName
}

function Assert-Stage44CandidateNumericalTranscript {
    param([string]$Text,$Profile)
    $expected = [ordered]@{
        STAGE44_AUTHORIZED_CANDIDATE_ROUTE=$Profile.Route
        STAGE44_NUMERICAL_EXECUTION_ROUTE=$Profile.Route
        STAGE44_CANDIDATE_PHASE=$Profile.Route
        STAGE44_CANDIDATE_NUMERICAL_RESULT='BOUNDED_ORACLE_PASS'
        STAGE44_CANDIDATE_ACCEPTANCE='NOT_CLAIMED'
        STAGE44_ASSERTIONS_PASSED='5027'; STAGE44_ASSERTIONS_FAILED='0'
        STAGE44_SOURCE_CONTEXTS='72'; STAGE44_ORACLE_CONTEXTS='72'
        STAGE44_ENDPOINTS='720'; STAGE44_RECTANGLES='320'; STAGE44_STRUCTURAL_GUARDS='67'
    }
    foreach ($key in $expected.Keys) {
        Assert-Stage44EvidenceEqual (Get-Stage44UniqueLineValue -Text $Text -Key $key) $expected[$key] $key
    }
    if ($Text -cmatch '(?m)^STAGE44_(PREFLIGHT|ACTIVATION)=') { throw 'STAGE44_CANDIDATE_RESEARCH_LABEL' }
}

function Get-Stage44CandidateNumericalReceipt {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory=$true)][string]$Phase,
        [Parameter(Mandatory=$true)][string]$Repository,
        [Parameter(Mandatory=$true)][long]$RunId,
        [Parameter(Mandatory=$true)][string]$ExpectedSha,
        [Parameter(Mandatory=$true)][string]$RepositoryRoot,
        [Parameter(Mandatory=$true)][string]$Token,
        [scriptblock]$ApiGet = { param($uri,$tokenValue) Invoke-Stage44ApiGet -Uri $uri -Token $tokenValue },
        [scriptblock]$ArtifactDownload = { param($repo,$id,$tokenValue) Get-Stage44ArtifactZipBytes -Repository $repo -ArtifactId $id -Token $tokenValue }
    )
    $profile = Get-Stage44CandidateAcquisitionProfile $Phase
    if ($Repository -cne 'Sargon17-Green/Pastafarian-Calendar') { throw 'STAGE44_CANDIDATE_REPOSITORY_SCOPE' }
    if ($RunId -le 0 -or $ExpectedSha -cnotmatch '\A[0-9a-f]{40}\z') { throw 'STAGE44_CANDIDATE_INVALID_SELECTOR' }
    $base = 'https://api.github.com/repos/' + $Repository + '/actions/runs/' + $RunId
    $run = & $ApiGet $base $Token
    Assert-Stage44CandidateRunIdentity $run $RunId $ExpectedSha $Repository
    $jobs = Get-Stage44CandidateCompletedJobSet (& $ApiGet ($base + '/jobs?per_page=100') $Token) $RunId $ExpectedSha $profile
    $response = & $ApiGet ($base + '/artifacts?per_page=100') $Token
    $artifacts = @($response.artifacts)
    if ([int]$response.total_count -ne $artifacts.Count -or $artifacts.Count -gt 100) { throw 'STAGE44_CANDIDATE_ARTIFACT_PAGINATION' }
    $ids = [Collections.Generic.HashSet[long]]::new()
    $names = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($item in $artifacts) {
        if ([long]$item.id -le 0 -or -not $ids.Add([long]$item.id) -or -not $names.Add([string]$item.name)) { throw 'STAGE44_CANDIDATE_DUPLICATE_ARTIFACT' }
        if ([long]$item.workflow_run.repository_id -ne [long]$run.repository.id) { throw 'STAGE44_CANDIDATE_ARTIFACT_REPOSITORY' }
        Assert-Stage44ArtifactBinding $item $RunId $ExpectedSha 'PowerShell+Tagalog'
    }
    $artifact = Get-Stage44UniqueArtifact $artifacts $profile.Artifact $RunId $ExpectedSha 'PowerShell+Tagalog'
    $manifestArtifact = Get-Stage44UniqueArtifact $artifacts $profile.ManifestArtifact $RunId $ExpectedSha 'PowerShell+Tagalog'
    $payload = Get-Stage44ArtifactPayload $artifact $Repository $Token $ArtifactDownload
    Assert-Stage44ExactEntrySet $payload.Entries @('stage44-candidate-metadata.txt','stage44-candidate-transcript.txt','DEVELOPMENT_STAGE.md')
    $keys = @('PROJECT_ID','STAGE44_PHASE','STAGE44_ROUTE','STAGE44_CHECKED_OUT_SHA','STAGE44_RUN_ID','STAGE44_RUN_ATTEMPT','STAGE44_RUNTIME','STAGE44_METADATA_BLOB','STAGE44_CANDIDATE_ACCEPTANCE')
    $metadata = ConvertFrom-Stage44EvidenceMetadataBytes $payload.Entries['stage44-candidate-metadata.txt'] $keys
    if ($metadata.Count -ne $keys.Count) { throw 'STAGE44_CANDIDATE_METADATA_KEY_COUNT' }
    Assert-Stage44EvidenceEqual $metadata['PROJECT_ID'] 'PC-BRANCH-POWERSHELL-TAGALOG' 'CANDIDATE_PROJECT'
    Assert-Stage44EvidenceEqual $metadata['STAGE44_PHASE'] $Phase 'CANDIDATE_PHASE'
    Assert-Stage44EvidenceEqual $metadata['STAGE44_ROUTE'] $profile.Route 'CANDIDATE_ROUTE'
    Assert-Stage44EvidenceEqual $metadata['STAGE44_CHECKED_OUT_SHA'] $ExpectedSha 'CANDIDATE_SHA'
    Assert-Stage44EvidenceEqual $metadata['STAGE44_RUN_ID'] ([string]$RunId) 'CANDIDATE_RUN'
    Assert-Stage44EvidenceEqual $metadata['STAGE44_RUN_ATTEMPT'] '1' 'CANDIDATE_ATTEMPT'
    Assert-Stage44EvidenceEqual $metadata['STAGE44_CANDIDATE_ACCEPTANCE'] 'NOT_CLAIMED' 'CANDIDATE_ACCEPTANCE'
    if ($metadata['STAGE44_RUNTIME'] -cnotmatch '\A5\.1\.[0-9]+\.[0-9]+\z') { throw 'STAGE44_CANDIDATE_RUNTIME' }

    [byte[]]$dev = $payload.Entries['DEVELOPMENT_STAGE.md']
    [byte[]]$header = [Text.Encoding]::ASCII.GetBytes(('blob ' + $dev.Length + [char]0))
    $sha1 = [Security.Cryptography.SHA1]::Create()
    try { $blob = [BitConverter]::ToString($sha1.ComputeHash([byte[]]($header + $dev))).Replace('-','').ToLowerInvariant() }
    finally { $sha1.Dispose() }
    $gitBlob = ((& git -C $RepositoryRoot rev-parse ($ExpectedSha + ':DEVELOPMENT_STAGE.md')) -join '').Trim()
    if ($LASTEXITCODE -ne 0 -or $gitBlob -cnotmatch '\A[0-9a-f]{40}\z') { throw 'STAGE44_CANDIDATE_GIT_BLOB_LOOKUP' }
    Assert-Stage44EvidenceEqual $blob $gitBlob 'CANDIDATE_GIT_BLOB'
    Assert-Stage44EvidenceEqual $metadata['STAGE44_METADATA_BLOB'] $gitBlob 'CANDIDATE_DECLARED_BLOB'
    $state = Get-Stage44MetadataState $dev $RepositoryRoot
    if (-not $state.Success -or $state.Profile -cne $profile.Shape) { throw 'STAGE44_CANDIDATE_HISTORICAL_SHAPE' }
    Assert-Stage44CandidateNumericalTranscript (Get-Stage44TextFromBytes $payload.Entries['stage44-candidate-transcript.txt']) $profile

    # No evidence dictionary is returned before the outer regression/finalizer
    # and manifest acquisition boundary has been implemented and independently tested.
    return [pscustomobject]@{
        Status='NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED'; Phase=$Phase; Route=$profile.Route
        RunId=$RunId; Sha=$ExpectedSha; Attempt=1
        JobId=[long]$jobs[$profile.NumericalJob].id
        AdjudicatorId=[long]$jobs[$profile.Adjudicator].id
        ArtifactId=[long]$artifact.id; ArtifactDigest=$payload.Digest
        ManifestArtifactId=[long]$manifestArtifact.id
        MetadataBlob=$blob; Runtime=$metadata['STAGE44_RUNTIME']
    }
}

# Explicit synthetic QA entry point; not invoked on import or by frozen preflight.
function Test-Stage44CandidateAcquisitionBoundary {
    $passed = 0
    $native = Get-Stage44CandidateAcquisitionProfile 'NATIVE'
    $seal = Get-Stage44CandidateAcquisitionProfile 'SEAL'
    if ($native.Route -cne 'IMPLEMENTATION_CANDIDATE' -or $seal.Route -cne 'NATIVE_EVIDENCE_CANDIDATE' -or $native.Artifact -ceq $seal.Artifact) { throw 'QA profile mismatch' }
    $passed++
    $lines = @('STAGE44_AUTHORIZED_CANDIDATE_ROUTE=IMPLEMENTATION_CANDIDATE','STAGE44_NUMERICAL_EXECUTION_ROUTE=IMPLEMENTATION_CANDIDATE','STAGE44_CANDIDATE_PHASE=IMPLEMENTATION_CANDIDATE','STAGE44_CANDIDATE_NUMERICAL_RESULT=BOUNDED_ORACLE_PASS','STAGE44_CANDIDATE_ACCEPTANCE=NOT_CLAIMED','STAGE44_ASSERTIONS_PASSED=5027','STAGE44_ASSERTIONS_FAILED=0','STAGE44_SOURCE_CONTEXTS=72','STAGE44_ORACLE_CONTEXTS=72','STAGE44_ENDPOINTS=720','STAGE44_RECTANGLES=320','STAGE44_STRUCTURAL_GUARDS=67')
    $text = $lines -join "`n"
    Assert-Stage44CandidateNumericalTranscript $text $native
    $passed++
    $sealText = $text.Replace('IMPLEMENTATION_CANDIDATE','NATIVE_EVIDENCE_CANDIDATE')
    Assert-Stage44CandidateNumericalTranscript $sealText $seal
    $passed++
    $negative = @(
        $text.Replace('5027','5026'),
        $text.Replace('STAGE44_ASSERTIONS_FAILED=0','STAGE44_ASSERTIONS_FAILED=1'),
        ($text + "`nSTAGE44_ASSERTIONS_PASSED=5027"),
        ($text + "`nSTAGE44_PREFLIGHT=BOUNDED_ORACLE_PASS"),
        $text.Replace('NOT_CLAIMED','ACCEPTED'),
        $text.Replace('IMPLEMENTATION_CANDIDATE','NATIVE_EVIDENCE_CANDIDATE'),
        $text.Replace('STAGE44_ENDPOINTS=720','MISSING_ENDPOINTS=720')
    )
    foreach ($bad in $negative) {
        $rejected=$false
        try { Assert-Stage44CandidateNumericalTranscript $bad $native } catch { $rejected=$true }
        if (-not $rejected) { throw 'QA adversarial transcript accepted' }
        $passed++
    }
    foreach ($badPhase in @('PREFLIGHT','SEALED_REGRESSION','native','')) {
        $rejected=$false
        try { Get-Stage44CandidateAcquisitionProfile $badPhase | Out-Null } catch { $rejected=$true }
        if (-not $rejected) { throw 'QA invalid historical phase accepted' }
        $passed++
    }
    Write-Host ('STAGE44_CANDIDATE_BOUNDARY_CASES_PASSED=' + $passed)
    Write-Host 'STAGE44_CANDIDATE_BOUNDARY_CASES_FAILED=0'
    Write-Host 'STAGE44_CANDIDATE_BOUNDARY_RESULT=PASS_SYNTHETIC_TRANSCRIPT_AND_PROFILE_ONLY'
}
