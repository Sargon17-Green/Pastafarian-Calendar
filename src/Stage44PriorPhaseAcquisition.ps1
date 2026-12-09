Set-StrictMode -Version Latest
. (Join-Path $PSScriptRoot 'Stage44CompletedCandidateEvidence.ps1')
. (Join-Path $PSScriptRoot 'StageMetadataState.ps1')

function Get-Stage44PriorPhaseSelector {
    param(
        [Parameter(Mandatory=$true)][System.Collections.IDictionary]$Values,
        [Parameter(Mandatory=$true)][ValidateSet('PREFLIGHT','NATIVE','SEAL')][string]$Phase
    )
    switch -CaseSensitive ($Phase) {
        'PREFLIGHT' {
            $runText = [string]$Values['STAGE44_PREFLIGHT_DEDICATED_RUN']
            $sha = [string]$Values['STAGE44_PREFLIGHT_CI_SHA']
        }
        'NATIVE' {
            $runText = [string]$Values['STAGE44_NATIVE_DEDICATED_RUN']
            $sha = [string]$Values['STAGE44_NATIVE_CI_SHA']
        }
        'SEAL' {
            $runText = [string]$Values['STAGE44_SEAL_DEDICATED_RUN']
            $sha = [string]$Values['STAGE44_SEAL_CI_SHA']
        }
        default { throw 'STAGE44_PRIOR_PHASE_SELECTOR_UNSUPPORTED' }
    }
    $runId = [long]0
    if ($runText -cnotmatch '^[1-9][0-9]{0,18}$' -or -not [long]::TryParse($runText,[ref]$runId) -or $runId -le 0) {
        throw ('STAGE44_PRIOR_PHASE_SELECTOR_RUN_INVALID:' + $Phase)
    }
    if ($sha -cnotmatch '^[0-9a-f]{40}$') {
        throw ('STAGE44_PRIOR_PHASE_SELECTOR_SHA_INVALID:' + $Phase)
    }
    return [pscustomobject]@{ Phase = $Phase; RunId = $runId; Sha = $sha }
}

function Get-Stage44PriorPhaseEvidence {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory=$true)][byte[]]$Bytes,
        [Parameter(Mandatory=$true)][string]$Repository,
        [Parameter(Mandatory=$true)][string]$RepositoryRoot,
        [Parameter(Mandatory=$true)][string]$ExpectedHead,
        [Parameter(Mandatory=$true)][string]$Token,
        [scriptblock]$ApiGet = $null,
        [scriptblock]$ArtifactDownload = $null
    )
    if ($Repository -cne 'Sargon17-Green/Pastafarian-Calendar') { throw 'STAGE44_PRIOR_PHASE_REPOSITORY_UNSUPPORTED' }
    if ([string]::IsNullOrWhiteSpace($Token)) { throw 'STAGE44_PRIOR_PHASE_TOKEN_MISSING' }
    if ([string]$ExpectedHead -cnotmatch '^[0-9a-f]{40}$') { throw 'STAGE44_PRIOR_PHASE_EXPECTED_HEAD_INVALID' }
    if ($null -eq $Bytes -or $Bytes.Length -eq 0 -or $Bytes.Length -gt 5242880) { throw 'STAGE44_PRIOR_PHASE_METADATA_BYTES_INVALID' }
    if (-not (Test-Path -LiteralPath $RepositoryRoot -PathType Container)) { throw 'STAGE44_PRIOR_PHASE_REPOSITORY_ROOT_MISSING' }
    if ($null -eq $ApiGet) { $ApiGet = { param($uri,$tokenValue) Invoke-Stage44ApiGet -Uri $uri -Token $tokenValue } }
    if ($null -eq $ArtifactDownload) { $ArtifactDownload = { param($repoValue,$artifactId,$tokenValue) Get-Stage44ArtifactZipBytes -Repository $repoValue -ArtifactId $artifactId -Token $tokenValue } }

    $headOutput = & git -C $RepositoryRoot rev-parse HEAD 2>&1
    if ($LASTEXITCODE -ne 0) { throw 'STAGE44_PRIOR_PHASE_HEAD_READ_FAILED' }
    $head = ([string]($headOutput -join '')).Trim()
    if ($head -cne $ExpectedHead) { throw 'STAGE44_PRIOR_PHASE_HEAD_MISMATCH' }

    $metadataPath = Join-Path $RepositoryRoot 'DEVELOPMENT_STAGE.md'
    if (-not (Test-Path -LiteralPath $metadataPath -PathType Leaf)) { throw 'STAGE44_PRIOR_PHASE_METADATA_FILE_MISSING' }
    [byte[]]$workingBytes = [IO.File]::ReadAllBytes($metadataPath)
    if ([Convert]::ToBase64String($workingBytes) -cne [Convert]::ToBase64String($Bytes)) {
        throw 'STAGE44_PRIOR_PHASE_WORKTREE_METADATA_MISMATCH'
    }
    $blobSpec = $ExpectedHead + ':DEVELOPMENT_STAGE.md'
    $blobOutput = & git -C $RepositoryRoot rev-parse $blobSpec 2>&1
    if ($LASTEXITCODE -ne 0) { throw 'STAGE44_PRIOR_PHASE_METADATA_BLOB_READ_FAILED' }
    $expectedBlob = ([string]($blobOutput -join '')).Trim()
    [byte[]]$committedBytes = Get-Stage44HistoricalMetadataBytes -RepositoryRoot $RepositoryRoot -ExpectedSha $ExpectedHead -ExpectedBlob $expectedBlob
    if ([Convert]::ToBase64String($committedBytes) -cne [Convert]::ToBase64String($Bytes)) {
        throw 'STAGE44_PRIOR_PHASE_COMMITTED_METADATA_MISMATCH'
    }

    $route = Get-Stage44ExecutionRoute -Bytes $Bytes -RepositoryRoot $RepositoryRoot
    if ($route -cnotin @('IMPLEMENTATION_CANDIDATE','NATIVE_EVIDENCE_CANDIDATE','SEAL_RECHECK_CANDIDATE')) {
        throw ('STAGE44_PRIOR_PHASE_ROUTE_NOT_CANDIDATE:' + [string]$route)
    }
    [byte[]]$stage44StateBytes = $Bytes
    if ($route -ceq 'SEAL_RECHECK_CANDIDATE' -and (Get-Stage45MetadataRoute -Bytes $Bytes) -cin @('PENDING_NATIVE_CANDIDATE','IMPLEMENTING_SEAL_CANDIDATE','SEALED_RECHECK_CANDIDATE')) {
        [byte[]]$stage44StateBytes = Get-Stage45AncestorMetadataBytes -Bytes $Bytes
    }
    $state = Get-Stage44MetadataState -Bytes $stage44StateBytes -RepositoryRoot $RepositoryRoot
    if ($null -eq $state -or $state.Success -ne $true) { throw 'STAGE44_PRIOR_PHASE_METADATA_STATE_INVALID' }

    switch -CaseSensitive ($route) {
        'IMPLEMENTATION_CANDIDATE' {
            $expectedProfile = 'STAGE44_PENDING_SHAPE_ONLY'
            $requiredPhases = @('PREFLIGHT')
            $candidatePhase = 'NATIVE'
            $resultStatus = 'NATIVE_PRIOR_EVIDENCE_READY'
        }
        'NATIVE_EVIDENCE_CANDIDATE' {
            $expectedProfile = 'STAGE44_IMPLEMENTING_SHAPE_ONLY'
            $requiredPhases = @('PREFLIGHT','NATIVE')
            $candidatePhase = 'SEAL'
            $resultStatus = 'SEAL_PRIOR_EVIDENCE_READY'
        }
        'SEAL_RECHECK_CANDIDATE' {
            $expectedProfile = 'STAGE44_SEALED_SHAPE_ONLY'
            $requiredPhases = @('PREFLIGHT','NATIVE','SEAL')
            $candidatePhase = 'SEALED_REGRESSION'
            $resultStatus = 'SEALED_REGRESSION_ONLY'
        }
    }
    if ([string]$state.Profile -cne $expectedProfile) { throw 'STAGE44_PRIOR_PHASE_PROFILE_ROUTE_MISMATCH' }

    $selectors = New-Object 'System.Collections.Generic.List[object]'
    $seenRunIds = [Collections.Generic.HashSet[long]]::new()
    $seenShas = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($phase in $requiredPhases) {
        $selector = Get-Stage44PriorPhaseSelector -Values $state.Values -Phase $phase
        if (-not $seenRunIds.Add([long]$selector.RunId)) { throw 'STAGE44_PRIOR_PHASE_DUPLICATE_RUN_ID' }
        if (-not $seenShas.Add([string]$selector.Sha)) { throw 'STAGE44_PRIOR_PHASE_DUPLICATE_SHA' }
        $selectors.Add($selector)
    }

    $phaseEvidence = New-Object 'System.Collections.Generic.List[object]'
    foreach ($selector in $selectors) {
        if ($selector.Phase -ceq 'PREFLIGHT') {
            $trusted = Get-Stage44TrustedEvidence -Repository $Repository -RunId $selector.RunId -ExpectedSha $selector.Sha -ExpectedBranch 'PowerShell+Tagalog' -Token $Token -RepositoryRoot $RepositoryRoot -ApiGet $ApiGet -ArtifactDownload $ArtifactDownload
            if ($null -eq $trusted -or $null -eq $trusted.Evidence -or $trusted.Evidence.Count -ne 20) {
                throw 'STAGE44_PRIOR_PHASE_PREFLIGHT_EVIDENCE_INVALID'
            }
            $item = New-Stage44PreflightPhaseEvidence -TrustedResult $trusted -RepositoryRoot $RepositoryRoot
        } else {
            $item = Get-Stage44CompletedCandidateEvidence -Phase $selector.Phase -Repository $Repository -RunId $selector.RunId -ExpectedSha $selector.Sha -RepositoryRoot $RepositoryRoot -Token $Token -ApiGet $ApiGet -ArtifactDownload $ArtifactDownload
            if ($null -eq $item -or $item.Status -cne 'COMPLETED_CANDIDATE_EVIDENCE_ONLY' -or $item.Phase -cne $selector.Phase) {
                throw ('STAGE44_PRIOR_PHASE_CANDIDATE_EVIDENCE_INVALID:' + $selector.Phase)
            }
        }
        if ($null -eq $item.Run -or [long]$item.Run.id -ne [long]$selector.RunId -or [string]$item.Run.head_sha -cne [string]$selector.Sha -or $item.Evidence.Count -ne 20) {
            throw ('STAGE44_PRIOR_PHASE_ACQUIRED_IDENTITY_MISMATCH:' + $selector.Phase)
        }
        $phaseEvidence.Add($item)
    }

    $joined = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($phaseEvidence.ToArray()) -State $state -RepositoryRoot $RepositoryRoot -ExpectedHead $ExpectedHead
    $expectedEvidenceCount = 20 * $requiredPhases.Count
    if ($joined -isnot [System.Collections.IDictionary] -or $joined.Count -ne $expectedEvidenceCount) {
        throw 'STAGE44_PRIOR_PHASE_JOINED_MAP_COUNT'
    }
    return [pscustomobject]@{
        Status = $resultStatus
        Route = [string]$route
        Profile = [string]$state.Profile
        CandidatePhase = $candidatePhase
        PhaseCount = $requiredPhases.Count
        EvidenceCount = $expectedEvidenceCount
        CurrentHead = $ExpectedHead
        CandidateExecutionPerformed = $false
        ManifestProduced = $false
        PhaseEvidence = @($phaseEvidence.ToArray())
        Selectors = @($selectors.ToArray())
        TrustedEvidence = $joined
    }
}
