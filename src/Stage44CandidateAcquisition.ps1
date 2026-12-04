# Stage44 candidate acquisition: phase-specific numerical receipt boundary.
# This is deliberately NOT an authorization map. Historical regression/finalizer
# and independent manifest binding must succeed in a later outer adapter.
# Job/artifact names below are the exact reusable-workflow contract.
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
                NumericalJob='Stage44 candidate workflow call / Stage44 candidate native'
                Adjudicator='Stage44 candidate workflow call / Stage44 trusted evidence adjudication (native)'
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
                NumericalJob='Stage44 candidate workflow call / Stage44 candidate seal'
                Adjudicator='Stage44 candidate workflow call / Stage44 trusted evidence adjudication (seal)'
                Artifact='powershell-tagalog-stage44-seal-candidate'
                ManifestArtifact='powershell-tagalog-stage44-seal-trusted-evidence'
                NumericalStep='Exact-SHA Stage44 native evidence candidate'
                UploadStep='Retain Stage44 seal candidate evidence'
            }
        }
        default { throw 'STAGE44_CANDIDATE_INVALID_HISTORICAL_PHASE' }
    }
}

function Convert-Stage44ExecutionRouteToCandidatePhase {
    param([Parameter(Mandatory=$true)][AllowEmptyString()][string]$Route)
    switch -CaseSensitive ($Route) {
        'IMPLEMENTATION_CANDIDATE' { return 'NATIVE' }
        'NATIVE_EVIDENCE_CANDIDATE' { return 'SEAL' }
        default { throw 'STAGE44_CANDIDATE_ENTRY_ROUTE_UNSUPPORTED' }
    }
}

function Assert-Stage44CandidateRunIdentity {
    param($Run,[long]$RunId,[string]$Sha,[string]$Repository,[switch]$CurrentRun)
    if ($RunId -le 0 -or $Sha -cnotmatch '\A[0-9a-f]{40}\z') { throw 'STAGE44_CANDIDATE_INVALID_SELECTOR' }
    if ([long]$Run.id -ne $RunId -or [int]$Run.run_attempt -ne 1) { throw 'STAGE44_CANDIDATE_RUN_ID_OR_ATTEMPT' }
    if ($CurrentRun) {
        if ($Run.status -cne 'in_progress' -or $null -ne $Run.conclusion) { throw 'STAGE44_CANDIDATE_RUN_NOT_IN_PROGRESS' }
    } else {
        if ($Run.status -cne 'completed' -or $Run.conclusion -cne 'success') { throw 'STAGE44_CANDIDATE_RUN_NOT_SUCCESS' }
    }
    Assert-Stage44EvidenceEqual $Run.head_sha $Sha 'CANDIDATE_RUN_SHA'
    Assert-Stage44EvidenceEqual $Run.head_branch 'PowerShell+Tagalog' 'CANDIDATE_RUN_BRANCH'
    Assert-Stage44EvidenceEqual $Run.event 'push' 'CANDIDATE_RUN_EVENT'
    Assert-Stage44EvidenceEqual $Run.path '.github/workflows/canonical-names-lock.yml' 'CANDIDATE_RUN_WORKFLOW'
    Assert-Stage44EvidenceEqual $Run.repository.full_name $Repository 'CANDIDATE_REPOSITORY'
    Assert-Stage44EvidenceEqual $Run.head_repository.full_name $Repository 'CANDIDATE_HEAD_REPOSITORY'
    if ([long]$Run.repository.id -le 0 -or [long]$Run.repository.id -ne [long]$Run.head_repository.id) { throw 'STAGE44_CANDIDATE_REPOSITORY_ID' }
}

function Get-Stage44CandidateCompletedJobSet {
    param($Response,[long]$RunId,[string]$Sha,$Profile,[switch]$CurrentRun)
    $jobs = @($Response.jobs)
    $preflightName = 'Stage44 bounded moving-gate preflight (not activation)'
    $frozenPreflightName = 'Stage44 bounded moving-gate preflight (not activation) / stage44-preflight'
    $preflightAdjudicationName = 'Stage44 trusted evidence adjudication (preflight)'
    $candidateCallName = 'Stage44 candidate workflow call'
    $preflightJobs = @($jobs | Where-Object { $_.name -ceq $preflightName })
    $preflightAdjudicationJobs = @($jobs | Where-Object { $_.name -ceq $preflightAdjudicationName })
    $candidateCallJobs = @($jobs | Where-Object { $_.name -ceq $candidateCallName })
    $required = @($script:Stage44TrustedEvidenceRequiredJobs | Where-Object { $_ -cne $frozenPreflightName })
    if ($required.Count -ne 17 -or $preflightJobs.Count -gt 1 -or
        $preflightAdjudicationJobs.Count -gt 1 -or $candidateCallJobs.Count -gt 1) {
        throw 'STAGE44_CANDIDATE_PREREQUISITE_TOPOLOGY'
    }
    $required += @($Profile.NumericalJob,$Profile.Adjudicator)
    $allowed = @($required)
    if ($preflightJobs.Count -eq 1) { $allowed += $preflightName }
    if ($preflightAdjudicationJobs.Count -eq 1) { $allowed += $preflightAdjudicationName }
    if ($candidateCallJobs.Count -eq 1) { $allowed += $candidateCallName }
    if ([int]$Response.total_count -ne $jobs.Count -or $jobs.Count -ne $allowed.Count) {
        throw 'STAGE44_CANDIDATE_JOB_COUNT'
    }
    $byName = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
    $ids = [Collections.Generic.HashSet[long]]::new()
    foreach ($job in $jobs) {
        if ($allowed -cnotcontains [string]$job.name -or $byName.ContainsKey([string]$job.name)) {
            throw 'STAGE44_CANDIDATE_JOB_NAME'
        }
        if ([long]$job.id -le 0 -or -not $ids.Add([long]$job.id)) { throw 'STAGE44_CANDIDATE_JOB_ID' }
        # GitHub's list-jobs response binds jobs to run_id; head_sha and run_attempt belong to the parent run object.
        if ($Sha -cnotmatch '\A[0-9a-f]{40}\z' -or [long]$job.run_id -ne $RunId) {
            throw 'STAGE44_CANDIDATE_JOB_BINDING'
        }
        if ([string]$job.name -ceq $preflightName -or [string]$job.name -ceq $preflightAdjudicationName) {
            if ($job.status -cne 'completed' -or $job.conclusion -cne 'skipped') {
                throw 'STAGE44_CANDIDATE_PREFLIGHT_JOB_NOT_SKIPPED'
            }
        } elseif ([string]$job.name -ceq $candidateCallName) {
            if ($CurrentRun) {
                if ($job.status -cne 'in_progress' -or $null -ne $job.conclusion) {
                    throw 'STAGE44_CANDIDATE_WORKFLOW_CALL_NOT_CURRENT'
                }
            } elseif ($job.status -cne 'completed' -or $job.conclusion -cne 'success') {
                throw 'STAGE44_CANDIDATE_WORKFLOW_CALL_NOT_SUCCESS'
            }
        } elseif ($CurrentRun -and [string]$job.name -ceq $Profile.Adjudicator) {
            if ($job.status -cne 'in_progress' -or $null -ne $job.conclusion) {
                throw 'STAGE44_CANDIDATE_ADJUDICATOR_NOT_CURRENT'
            }
        } elseif ($job.status -cne 'completed' -or $job.conclusion -cne 'success') {
            throw 'STAGE44_CANDIDATE_JOB_NOT_SUCCESS'
        }
        $byName.Add([string]$job.name,$job)
    }
    Assert-Stage44RequiredStep $byName['verify'] 'Verify canonical names lock'
    Assert-Stage44RequiredStep $byName[$Profile.NumericalJob] $Profile.NumericalStep
    Assert-Stage44RequiredStep $byName[$Profile.NumericalJob] 'Require candidate evidence files'
    Assert-Stage44RequiredStep $byName[$Profile.NumericalJob] $Profile.UploadStep
    if ($CurrentRun) {
        $acquire = @($byName[$Profile.Adjudicator].steps | Where-Object { $_.name -ceq 'Independently acquire candidate evidence' })
        $retain = @($byName[$Profile.Adjudicator].steps | Where-Object { $_.name -ceq 'Retain candidate trusted manifest' })
        if ($acquire.Count -ne 1 -or $acquire[0].status -cne 'in_progress' -or $null -ne $acquire[0].conclusion) {
            throw 'STAGE44_CANDIDATE_ACQUISITION_STEP_NOT_CURRENT'
        }
        if ($retain.Count -gt 1) {
            throw 'STAGE44_CANDIDATE_MANIFEST_STEP_DUPLICATE'
        }
        # An in-flight jobs snapshot may omit a future step that has not started.
        # GitHub may report a future step as pending (not queued); both states
        # are non-started. The acquisition step above must still be current.
        # The manifest artifact is independently required to be absent below.
        $notStartedStatuses = @('queued','pending')
        if ($retain.Count -eq 1 -and ($notStartedStatuses -cnotcontains [string]$retain[0].status -or $null -ne $retain[0].conclusion)) {
            throw 'STAGE44_CANDIDATE_MANIFEST_STEP_ALREADY_STARTED'
        }
    } else {
        Assert-Stage44RequiredStep $byName[$Profile.Adjudicator] 'Independently acquire candidate evidence'
        Assert-Stage44RequiredStep $byName[$Profile.Adjudicator] 'Retain candidate trusted manifest'
    }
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


# Candidate-only ZIP boundary. Do not change the frozen research reader.
# Canonical archive paths are slash-separated ASCII file names; directory
# records, aliases, and non-file entries are never needed for this protocol.
function Read-Stage44CandidateZipEntries {
    param([Parameter(Mandatory=$true)][AllowEmptyCollection()][byte[]]$Bytes)
    Add-Type -AssemblyName System.IO.Compression
    if ($Bytes.Length -eq 0 -or $Bytes.Length -gt 10485760) { throw 'STAGE44_CANDIDATE_ZIP_COMPRESSED_SIZE' }
    $memory = [IO.MemoryStream]::new($Bytes,$false)
    $archive = $null
    $entries = [Collections.Generic.Dictionary[string,byte[]]]::new([StringComparer]::Ordinal)
    $aliases = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    [long]$total = 0
    try {
        $archive = [IO.Compression.ZipArchive]::new($memory,[IO.Compression.ZipArchiveMode]::Read,$true)
        if ($archive.Entries.Count -lt 1 -or $archive.Entries.Count -gt 64) { throw 'STAGE44_CANDIDATE_ZIP_ENTRY_COUNT' }
        foreach ($entry in $archive.Entries) {
            $name = $entry.FullName
            if ($name -cnotmatch '\A[A-Za-z0-9_-][A-Za-z0-9_.-]*(/[A-Za-z0-9_-][A-Za-z0-9_.-]*)*\z' -or $name -match '\.(/|$)') {
                throw 'STAGE44_CANDIDATE_ZIP_NONCANONICAL_PATH'
            }
            if (-not $aliases.Add($name)) { throw 'STAGE44_CANDIDATE_ZIP_DUPLICATE_OR_ALIAS' }
            foreach ($other in $entries.Keys) {
                if ($name.StartsWith($other + '/', [StringComparison]::OrdinalIgnoreCase) -or $other.StartsWith($name + '/', [StringComparison]::OrdinalIgnoreCase)) {
                    throw 'STAGE44_CANDIDATE_ZIP_FILE_PREFIX_COLLISION'
                }
            }
            [long]$length = $entry.Length
            if ($length -lt 0 -or $length -gt 5242880 -or ($total + $length) -gt 10485760) { throw 'STAGE44_CANDIDATE_ZIP_UNCOMPRESSED_SIZE' }
            $stream = $entry.Open()
            $buffer = [IO.MemoryStream]::new()
            try {
                $chunk = New-Object byte[] 65536
                while (($read = $stream.Read($chunk,0,$chunk.Length)) -gt 0) {
                    if (($buffer.Length + $read) -gt $length -or ($total + $buffer.Length + $read) -gt 10485760) { throw 'STAGE44_CANDIDATE_ZIP_ACTUAL_SIZE' }
                    $buffer.Write($chunk,0,$read)
                }
                if ($buffer.Length -ne $length) { throw 'STAGE44_CANDIDATE_ZIP_ACTUAL_SIZE' }
                $entries.Add($name,$buffer.ToArray())
                $total += $length
            } finally {
                $buffer.Dispose()
                $stream.Dispose()
            }
        }
    } finally {
        if ($null -ne $archive) { $archive.Dispose() }
        $memory.Dispose()
    }
    return ,$entries
}

function Get-Stage44CandidateArtifactPayload {
    param($Artifact,[string]$Repository,[string]$Token,[scriptblock]$ArtifactDownload)
    if ([string]$Artifact.digest -cnotmatch '\Asha256:[0-9a-f]{64}\z' -or [long]$Artifact.size_in_bytes -le 0 -or [long]$Artifact.size_in_bytes -gt 10485760) {
        throw 'STAGE44_CANDIDATE_ARTIFACT_DESCRIPTOR'
    }
    $bytes = & $ArtifactDownload $Repository ([long]$Artifact.id) $Token
    if ($bytes -isnot [byte[]] -or $bytes.Length -ne [long]$Artifact.size_in_bytes) { throw 'STAGE44_CANDIDATE_ARTIFACT_BYTE_COUNT' }
    $hash = [Security.Cryptography.SHA256]::Create()
    try { $digest = [BitConverter]::ToString($hash.ComputeHash($bytes)).Replace('-','').ToLowerInvariant() }
    finally { $hash.Dispose() }
    Assert-Stage44EvidenceEqual $digest ([string]$Artifact.digest).Substring(7) 'CANDIDATE_ARTIFACT_ZIP_SHA256'
    $entries = Read-Stage44CandidateZipEntries $bytes
    return [pscustomobject]@{ Artifact=$Artifact; Digest=$digest; Entries=$entries }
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
        [scriptblock]$ArtifactDownload = { param($repo,$id,$tokenValue) Get-Stage44ArtifactZipBytes -Repository $repo -ArtifactId $id -Token $tokenValue },
        [switch]$CurrentRun
    )
    $profile = Get-Stage44CandidateAcquisitionProfile $Phase
    if ($Repository -cne 'Sargon17-Green/Pastafarian-Calendar') { throw 'STAGE44_CANDIDATE_REPOSITORY_SCOPE' }
    if ($RunId -le 0 -or $ExpectedSha -cnotmatch '\A[0-9a-f]{40}\z') { throw 'STAGE44_CANDIDATE_INVALID_SELECTOR' }
    $base = 'https://api.github.com/repos/' + $Repository + '/actions/runs/' + $RunId
    $run = & $ApiGet $base $Token
    Assert-Stage44CandidateRunIdentity $run $RunId $ExpectedSha $Repository -CurrentRun:$CurrentRun
    $jobs = Get-Stage44CandidateCompletedJobSet (& $ApiGet ($base + '/jobs?per_page=100') $Token) $RunId $ExpectedSha $profile -CurrentRun:$CurrentRun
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
    if ($CurrentRun) {
        $manifestCandidates = @($artifacts | Where-Object { $_.name -ceq $profile.ManifestArtifact })
        if ($manifestCandidates.Count -ne 0) { throw 'STAGE44_CANDIDATE_MANIFEST_ALREADY_EXISTS' }
        $manifestArtifactId = 0
    } else {
        $manifestArtifact = Get-Stage44UniqueArtifact $artifacts $profile.ManifestArtifact $RunId $ExpectedSha 'PowerShell+Tagalog'
        $manifestArtifactId = [long]$manifestArtifact.id
    }
    $payload = Get-Stage44CandidateArtifactPayload $artifact $Repository $Token $ArtifactDownload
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

    # This remains a numerical receipt only. The outer adapter independently
    # verifies lifecycle/finalizer evidence before creating a 33-key manifest.
    return [pscustomobject]@{
        Status='NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED'; Phase=$Phase; Route=$profile.Route
        RunId=$RunId; Sha=$ExpectedSha; Attempt=1
        JobId=[long]$jobs[$profile.NumericalJob].id
        AdjudicatorId=[long]$jobs[$profile.Adjudicator].id
        ArtifactId=[long]$artifact.id; ArtifactDigest=$payload.Digest
        ManifestArtifactId=$manifestArtifactId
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