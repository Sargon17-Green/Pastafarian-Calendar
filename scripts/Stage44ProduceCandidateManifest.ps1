[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$repository = [string]$env:GITHUB_REPOSITORY
$runIdText = [string]$env:GITHUB_RUN_ID
$expectedSha = [string]$env:GITHUB_SHA
$repositoryRoot = [string]$env:GITHUB_WORKSPACE
$token = [string]$env:GITHUB_TOKEN

if ($repository -cne 'Sargon17-Green/Pastafarian-Calendar') { throw 'STAGE44_ENTRY_REPOSITORY' }
if ($env:GITHUB_EVENT_NAME -cne 'push' -or $env:GITHUB_REF -cne 'refs/heads/PowerShell+Tagalog') { throw 'STAGE44_ENTRY_EVENT' }
if ($expectedSha -cnotmatch '\A[0-9a-f]{40}\z') { throw 'STAGE44_ENTRY_SHA' }
if ([string]::IsNullOrWhiteSpace($repositoryRoot) -or -not [IO.Directory]::Exists($repositoryRoot)) { throw 'STAGE44_ENTRY_WORKSPACE' }
if ([string]::IsNullOrWhiteSpace($token)) { throw 'STAGE44_ENTRY_TOKEN' }

[long]$runId = 0
if (-not [long]::TryParse($runIdText,[ref]$runId) -or $runId -le 0) { throw 'STAGE44_ENTRY_RUN_ID' }

$head = ((& git -C $repositoryRoot rev-parse HEAD) -join '').Trim()
if ($LASTEXITCODE -ne 0 -or $head -cne $expectedSha) { throw 'STAGE44_ENTRY_CHECKOUT_SHA' }

. (Join-Path $PSScriptRoot '..\src\Stage44PriorPhaseAcquisition.ps1')

$metadataPath = Join-Path $repositoryRoot 'DEVELOPMENT_STAGE.md'
if (-not [IO.File]::Exists($metadataPath)) { throw 'STAGE44_ENTRY_METADATA_MISSING' }
[byte[]]$metadataBytes = [IO.File]::ReadAllBytes($metadataPath)
$route = Get-Stage44ExecutionRoute -Bytes $metadataBytes -RepositoryRoot $repositoryRoot
$prior = Get-Stage44PriorPhaseEvidence -Bytes $metadataBytes -Repository $repository -RepositoryRoot $repositoryRoot -ExpectedHead $expectedSha -Token $token
if ($prior.Route -cne $route) { throw 'STAGE44_ENTRY_PRIOR_ROUTE_MISMATCH' }
if ($prior.CandidateExecutionPerformed -or $prior.ManifestProduced) { throw 'STAGE44_ENTRY_PRIOR_ACQUISITION_NOT_READ_ONLY' }

$priorPhaseNames = @($prior.PhaseEvidence | ForEach-Object { [string]$_.Phase })
switch -CaseSensitive ($route) {
    'IMPLEMENTATION_CANDIDATE' {
        if ($prior.Status -cne 'NATIVE_PRIOR_EVIDENCE_READY' -or $prior.Profile -cne 'STAGE44_PENDING_SHAPE_ONLY' -or $prior.CandidatePhase -cne 'NATIVE' -or $prior.PhaseCount -ne 1 -or ($priorPhaseNames -join ',') -cne 'PREFLIGHT') {
            throw 'STAGE44_ENTRY_IMPLEMENTATION_PRIOR_EVIDENCE_MISMATCH'
        }
    }
    'NATIVE_EVIDENCE_CANDIDATE' {
        if ($prior.Status -cne 'SEAL_PRIOR_EVIDENCE_READY' -or $prior.Profile -cne 'STAGE44_IMPLEMENTING_SHAPE_ONLY' -or $prior.CandidatePhase -cne 'SEAL' -or $prior.PhaseCount -ne 2 -or ($priorPhaseNames -join ',') -cne 'PREFLIGHT,NATIVE') {
            throw 'STAGE44_ENTRY_NATIVE_PRIOR_EVIDENCE_MISMATCH'
        }
    }
    'SEAL_RECHECK_CANDIDATE' {
        if ($prior.Status -cne 'SEALED_REGRESSION_ONLY' -or $prior.Profile -cne 'STAGE44_SEALED_SHAPE_ONLY' -or $prior.CandidatePhase -cne 'SEALED_REGRESSION' -or $prior.PhaseCount -ne 3 -or ($priorPhaseNames -join ',') -cne 'PREFLIGHT,NATIVE,SEAL') {
            throw 'STAGE44_ENTRY_SEALED_PRIOR_EVIDENCE_MISMATCH'
        }
    }
    default { throw 'STAGE44_ENTRY_UNSUPPORTED_ROUTE' }
}

$priorReportPath = Join-Path $repositoryRoot 'stage44-prior-phase-evidence.txt'
$priorReportLines = [Collections.Generic.List[string]]::new()
$priorReportLines.Add('PROJECT_ID=PC-BRANCH-POWERSHELL-TAGALOG')
$priorReportLines.Add('STAGE44_PRIOR_PHASE_STATUS=' + [string]$prior.Status)
$priorReportLines.Add('STAGE44_PRIOR_PHASE_ROUTE=' + [string]$prior.Route)
$priorReportLines.Add('STAGE44_PRIOR_PHASE_PROFILE=' + [string]$prior.Profile)
$priorReportLines.Add('STAGE44_PRIOR_PHASE_CANDIDATE_PHASE=' + [string]$prior.CandidatePhase)
$priorReportLines.Add('STAGE44_PRIOR_PHASE_COUNT=' + [string]$prior.PhaseCount)
$priorReportLines.Add('STAGE44_PRIOR_PHASE_EVIDENCE_COUNT=' + [string]$prior.EvidenceCount)
$priorReportLines.Add('STAGE44_PRIOR_PHASE_CANDIDATE_EXECUTION_PERFORMED=False')
$priorReportLines.Add('STAGE44_PRIOR_PHASE_MANIFEST_PRODUCED=False')
$priorReportLines.Add('STAGE44_PRIOR_PHASES=' + ($priorPhaseNames -join ','))
$phaseIndex = 0
foreach ($phaseEvidence in $prior.PhaseEvidence) {
    $phaseIndex++
    $priorReportLines.Add('STAGE44_PRIOR_PHASE_' + $phaseIndex + '_RUN_ID=' + [string]$phaseEvidence.Run.id)
    $priorReportLines.Add('STAGE44_PRIOR_PHASE_' + $phaseIndex + '_SHA=' + [string]$phaseEvidence.Run.head_sha)
    $priorReportLines.Add('STAGE44_PRIOR_PHASE_' + $phaseIndex + '_EVIDENCE_COUNT=' + [string]$phaseEvidence.Evidence.Count)
}
[IO.File]::WriteAllLines($priorReportPath,$priorReportLines.ToArray(),[Text.UTF8Encoding]::new($false))

Write-Host ('STAGE44_PRIOR_PHASE_STATUS=' + $prior.Status)
Write-Host ('STAGE44_PRIOR_PHASE_ROUTE=' + $prior.Route)
Write-Host ('STAGE44_PRIOR_PHASE_COUNT=' + $prior.PhaseCount)
Write-Host ('STAGE44_PRIOR_PHASE_EVIDENCE_COUNT=' + $prior.EvidenceCount)
Write-Host ('STAGE44_PRIOR_PHASES=' + ($priorPhaseNames -join ','))
Write-Host ('STAGE44_PRIOR_PHASE_REPORT_PATH=' + $priorReportPath)

if ($route -ceq 'SEAL_RECHECK_CANDIDATE') {
    Write-Host 'STAGE44_CURRENT_RUN_MANIFEST_STATUS=NOT_PRODUCED_SEALED_REGRESSION_ONLY'
    return
}

$phase = Convert-Stage44ExecutionRouteToCandidatePhase -Route $route
if ($phase -cne $prior.CandidatePhase) { throw 'STAGE44_ENTRY_CANDIDATE_PHASE_MISMATCH' }
$profile = Get-Stage44CandidateAcquisitionProfile $phase

$outputPath = Join-Path $repositoryRoot 'stage44-candidate-trusted-evidence.txt'
$result = Invoke-Stage44CompletedCandidateManifest -Phase $phase -Repository $repository -RunId $runId -ExpectedSha $expectedSha -RepositoryRoot $repositoryRoot -Token $token -OutputPath $outputPath

if ($result.Status -cne 'CURRENT_RUN_MANIFEST_WRITTEN' -or $result.ManifestCount -ne 33) {
    throw 'STAGE44_ENTRY_MANIFEST_NOT_WRITTEN'
}

Write-Host 'STAGE44_CURRENT_RUN_MANIFEST_STATUS=WRITTEN_NOT_ACCEPTED'
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_ROUTE=' + $route)
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_PHASE=' + $phase)
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_RUN_ID=' + $runId)
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_SHA=' + $expectedSha)
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_COUNT=' + $result.ManifestCount)
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_ARTIFACT_NAME=' + $profile.ManifestArtifact)
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_PATH=' + $result.OutputPath)
