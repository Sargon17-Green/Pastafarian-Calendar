[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('IMPLEMENTATION_CANDIDATE','NATIVE_EVIDENCE_CANDIDATE','SEAL_RECHECK_CANDIDATE')]
    [string]$ExecutionRoute
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$repository = [string]$env:GITHUB_REPOSITORY
$event = [string]$env:GITHUB_EVENT_NAME
$reference = [string]$env:GITHUB_REF
$expectedSha = [string]$env:GITHUB_SHA
$workspace = [string]$env:GITHUB_WORKSPACE
$runnerTemp = [string]$env:RUNNER_TEMP
$token = [string]$env:GITHUB_TOKEN
$runIdText = [string]$env:GITHUB_RUN_ID
$attemptText = [string]$env:GITHUB_RUN_ATTEMPT

if ($repository -cne 'Sargon17-Green/Pastafarian-Calendar') { throw 'STAGE44_CANDIDATE_RUN_REPOSITORY' }
if ($event -cne 'push' -or $reference -cne 'refs/heads/PowerShell+Tagalog') { throw 'STAGE44_CANDIDATE_RUN_EVENT' }
if ($expectedSha -cnotmatch '\A[0-9a-f]{40}\z') { throw 'STAGE44_CANDIDATE_RUN_SHA' }
if ($attemptText -cne '1') { throw 'STAGE44_CANDIDATE_RUN_ATTEMPT' }
if ($PSVersionTable.PSVersion.Major -ne 5 -or $PSVersionTable.PSVersion.Minor -ne 1) { throw 'STAGE44_CANDIDATE_RUN_REQUIRES_WINDOWS_POWERSHELL_51' }
if ([string]::IsNullOrWhiteSpace($workspace) -or -not [IO.Directory]::Exists($workspace)) { throw 'STAGE44_CANDIDATE_RUN_WORKSPACE' }
if ([string]::IsNullOrWhiteSpace($runnerTemp) -or -not [IO.Directory]::Exists($runnerTemp)) { throw 'STAGE44_CANDIDATE_RUNNER_TEMP' }
if ([string]::IsNullOrWhiteSpace($token)) { throw 'STAGE44_CANDIDATE_RUN_TOKEN' }

[long]$runId = 0
if ($runIdText -cnotmatch '\A[1-9][0-9]{0,18}\z' -or -not [long]::TryParse($runIdText,[ref]$runId) -or $runId -le 0) {
    throw 'STAGE44_CANDIDATE_RUN_ID'
}
$root = [IO.Path]::GetFullPath($workspace)
$transcriptName = switch -CaseSensitive ($ExecutionRoute) {
    'IMPLEMENTATION_CANDIDATE' { 'stage44-candidate-transcript.txt' }
    'NATIVE_EVIDENCE_CANDIDATE' { 'stage44-candidate-transcript.txt' }
    'SEAL_RECHECK_CANDIDATE' { 'stage44-sealed-regression-transcript.txt' }
}
$transcriptPath = Join-Path $root $transcriptName
$transcriptTempPath = Join-Path $runnerTemp ('stage44-candidate-' + $runId + '.txt')
$transcriptStarted = $false

try {
    Start-Transcript -Path $transcriptTempPath -Force | Out-Null
    $transcriptStarted = $true
    Write-Host ('STAGE44_CANDIDATE_ROUTE_INPUT=' + $ExecutionRoute)
    Write-Host ('STAGE44_CANDIDATE_RUN_ID=' + $runId)
    Write-Host ('STAGE44_CANDIDATE_RUN_ATTEMPT=' + $attemptText)
    Write-Host ('STAGE44_CANDIDATE_RUNTIME=' + $PSVersionTable.PSVersion.ToString())

    $head = ((& git -C $root rev-parse HEAD 2>&1) -join '').Trim()
    if ($LASTEXITCODE -ne 0 -or $head -cne $expectedSha) { throw 'STAGE44_CANDIDATE_RUN_CHECKOUT_SHA' }
    $metadataPath = Join-Path $root 'DEVELOPMENT_STAGE.md'
    if (-not [IO.File]::Exists($metadataPath)) { throw 'STAGE44_CANDIDATE_RUN_METADATA_MISSING' }
    [byte[]]$metadataBytes = [IO.File]::ReadAllBytes($metadataPath)
    [byte[]]$originalMetadataBytes = [byte[]]$metadataBytes.Clone()
    & git -C $root diff --quiet HEAD -- DEVELOPMENT_STAGE.md
    if ($LASTEXITCODE -ne 0) { throw 'STAGE44_CANDIDATE_RUN_METADATA_DIRTY' }
    & git -C $root diff --cached --quiet HEAD -- DEVELOPMENT_STAGE.md
    if ($LASTEXITCODE -ne 0) { throw 'STAGE44_CANDIDATE_RUN_METADATA_STAGED' }

    . (Join-Path $root 'src/Stage44PriorPhaseAcquisition.ps1')
    $classifiedRoute = Get-Stage44ExecutionRoute -Bytes $metadataBytes -RepositoryRoot $root
    if ($classifiedRoute -cne $ExecutionRoute) { throw 'STAGE44_CANDIDATE_RUN_ROUTE_MISMATCH' }

    $prior = Get-Stage44PriorPhaseEvidence -Bytes $metadataBytes -Repository $repository -RepositoryRoot $root -ExpectedHead $expectedSha -Token $token
    $expected = switch -CaseSensitive ($ExecutionRoute) {
        'IMPLEMENTATION_CANDIDATE' {
            [pscustomobject]@{Status='NATIVE_PRIOR_EVIDENCE_READY';Profile='STAGE44_PENDING_SHAPE_ONLY';CandidatePhase='NATIVE';PhaseCount=1;EvidenceCount=20;Phases='PREFLIGHT'}
        }
        'NATIVE_EVIDENCE_CANDIDATE' {
            [pscustomobject]@{Status='SEAL_PRIOR_EVIDENCE_READY';Profile='STAGE44_IMPLEMENTING_SHAPE_ONLY';CandidatePhase='SEAL';PhaseCount=2;EvidenceCount=40;Phases='PREFLIGHT,NATIVE'}
        }
        'SEAL_RECHECK_CANDIDATE' {
            [pscustomobject]@{Status='SEALED_REGRESSION_ONLY';Profile='STAGE44_SEALED_SHAPE_ONLY';CandidatePhase='SEALED_REGRESSION';PhaseCount=3;EvidenceCount=60;Phases='PREFLIGHT,NATIVE,SEAL'}
        }
    }
    $phaseNames = @($prior.PhaseEvidence | ForEach-Object { [string]$_.Phase })
    if ($prior.Status -cne $expected.Status -or $prior.Profile -cne $expected.Profile -or
        $prior.CandidatePhase -cne $expected.CandidatePhase -or $prior.PhaseCount -ne $expected.PhaseCount -or
        $prior.EvidenceCount -ne $expected.EvidenceCount -or ($phaseNames -join ',') -cne $expected.Phases) {
        throw 'STAGE44_CANDIDATE_RUN_PRIOR_PHASE_CONTRACT'
    }
    if ($prior.TrustedEvidence -isnot [System.Collections.Generic.Dictionary[string,string]] -or
        $prior.TrustedEvidence.Count -ne $expected.EvidenceCount) {
        throw 'STAGE44_CANDIDATE_RUN_TRUSTED_MAP'
    }

    Write-Host ('STAGE44_PRIOR_PHASE_PROFILE=' + $prior.Profile)
    Write-Host ('STAGE44_PRIOR_PHASES=' + ($phaseNames -join ','))
    Write-Host ('STAGE44_PRIOR_PHASE_COUNT=' + $prior.PhaseCount)
    Write-Host ('STAGE44_PRIOR_EVIDENCE_COUNT=' + $prior.EvidenceCount)
    foreach ($item in $prior.PhaseEvidence) {
        Write-Host ('STAGE44_PRIOR_' + $item.Phase + '_RUN_ID=' + $item.Run.id)
        Write-Host ('STAGE44_PRIOR_' + $item.Phase + '_SHA=' + $item.Run.head_sha)
    }

    $metadataBlob = ((& git -C $root rev-parse ($expectedSha + ':DEVELOPMENT_STAGE.md') 2>&1) -join '').Trim()
    if ($LASTEXITCODE -ne 0 -or $metadataBlob -cnotmatch '\A[0-9a-f]{40}\z') { throw 'STAGE44_CANDIDATE_RUN_METADATA_BLOB' }

    & (Join-Path $root 'tests/Stage44.Tests.ps1') -ExecutionRoute $ExecutionRoute -ExpectedHead $expectedSha -TrustedEvidence $prior.TrustedEvidence -ReturnToCaller
    if (-not $?) { throw 'STAGE44_CANDIDATE_RUN_NUMERICAL_TEST_FAILED' }

    $afterHead = ((& git -C $root rev-parse HEAD 2>&1) -join '').Trim()
    if ($LASTEXITCODE -ne 0 -or $afterHead -cne $head) { throw 'STAGE44_CANDIDATE_RUN_HEAD_CHANGED' }
    [byte[]]$afterMetadata = [IO.File]::ReadAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'))
    if ([Convert]::ToBase64String($afterMetadata) -cne [Convert]::ToBase64String($originalMetadataBytes)) {
        throw 'STAGE44_CANDIDATE_RUN_METADATA_CHANGED'
    }
    & git -C $root diff --quiet HEAD -- DEVELOPMENT_STAGE.md
    if ($LASTEXITCODE -ne 0) { throw 'STAGE44_CANDIDATE_RUN_METADATA_DIRTY_AFTER_TEST' }
    & git -C $root diff --cached --quiet HEAD -- DEVELOPMENT_STAGE.md
    if ($LASTEXITCODE -ne 0) { throw 'STAGE44_CANDIDATE_RUN_METADATA_STAGED_AFTER_TEST' }

    if ($ExecutionRoute -ceq 'SEAL_RECHECK_CANDIDATE') {
        $values = [ordered]@{
            PROJECT_ID='PC-BRANCH-POWERSHELL-TAGALOG'
            STAGE44_SEALED_REGRESSION_ROUTE=$ExecutionRoute
            STAGE44_CHECKED_OUT_SHA=$expectedSha
            STAGE44_RUN_ID=[string]$runId
            STAGE44_RUN_ATTEMPT='1'
            STAGE44_RUNTIME=$PSVersionTable.PSVersion.ToString()
            STAGE44_METADATA_BLOB=$metadataBlob
            STAGE44_PRIOR_PHASE_COUNT='3'
            STAGE44_PRIOR_EVIDENCE_COUNT='60'
            STAGE44_SEALED_REGRESSION_ACCEPTANCE='NOT_CLAIMED'
        }
        $metadataOutput = Join-Path $root 'stage44-sealed-regression-metadata.txt'
    } else {
        $phase = Convert-Stage44ExecutionRouteToCandidatePhase -Route $ExecutionRoute
        $values = [ordered]@{
            PROJECT_ID='PC-BRANCH-POWERSHELL-TAGALOG'
            STAGE44_PHASE=$phase
            STAGE44_ROUTE=$ExecutionRoute
            STAGE44_CHECKED_OUT_SHA=$expectedSha
            STAGE44_RUN_ID=[string]$runId
            STAGE44_RUN_ATTEMPT='1'
            STAGE44_RUNTIME=$PSVersionTable.PSVersion.ToString()
            STAGE44_METADATA_BLOB=$metadataBlob
            STAGE44_CANDIDATE_ACCEPTANCE='NOT_CLAIMED'
        }
        $metadataOutput = Join-Path $root 'stage44-candidate-metadata.txt'
    }
    $metadataLines = @()
    foreach ($key in $values.Keys) { $metadataLines += ([string]$key + '=' + [string]$values[$key]) }
    $candidateMetadataBytes = [Text.UTF8Encoding]::new($false).GetBytes(($metadataLines -join [char]10) + [char]10)
    [IO.File]::WriteAllBytes($metadataOutput,$candidateMetadataBytes)

    if ($ExecutionRoute -ceq 'SEAL_RECHECK_CANDIDATE') {
        Write-Host 'STAGE44_SEALED_REGRESSION_STATUS=PASS_NOT_ACCEPTED'
    } else {
        Write-Host 'STAGE44_CANDIDATE_RECEIPT_STATUS=NUMERICAL_ONLY_NOT_ACCEPTED'
    }
} finally {
    if ($transcriptStarted) {
        Stop-Transcript | Out-Null
        Copy-Item -LiteralPath $transcriptTempPath -Destination $transcriptPath -Force
    }
}
