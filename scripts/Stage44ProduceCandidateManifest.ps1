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

. (Join-Path $PSScriptRoot '..\src\Stage44CompletedCandidateEvidence.ps1')
. (Join-Path $PSScriptRoot '..\src\StageMetadataState.ps1')

$metadataPath = Join-Path $repositoryRoot 'DEVELOPMENT_STAGE.md'
if (-not [IO.File]::Exists($metadataPath)) { throw 'STAGE44_ENTRY_METADATA_MISSING' }
[byte[]]$metadataBytes = [IO.File]::ReadAllBytes($metadataPath)
$route = Get-Stage44ExecutionRoute -Bytes $metadataBytes -RepositoryRoot $repositoryRoot
$phase = Convert-Stage44ExecutionRouteToCandidatePhase -Route $route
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
