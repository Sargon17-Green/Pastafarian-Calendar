[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('NATIVE','SEAL')]
    [string]$Phase
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$repository = [string]$env:GITHUB_REPOSITORY
$runIdText = [string]$env:GITHUB_RUN_ID
$expectedSha = [string]$env:GITHUB_SHA
$repositoryRoot = [string]$env:GITHUB_WORKSPACE
$token = [string]$env:GITHUB_TOKEN

if ($repository -cne 'Sargon17-Green/Pastafarian-Calendar') { throw 'STAGE44_ENTRY_REPOSITORY' }
if ($expectedSha -cnotmatch '\A[0-9a-f]{40}\z') { throw 'STAGE44_ENTRY_SHA' }
if ([string]::IsNullOrWhiteSpace($repositoryRoot) -or -not [IO.Directory]::Exists($repositoryRoot)) { throw 'STAGE44_ENTRY_WORKSPACE' }
if ([string]::IsNullOrWhiteSpace($token)) { throw 'STAGE44_ENTRY_TOKEN' }

[long]$runId = 0
if (-not [long]::TryParse($runIdText,[ref]$runId) -or $runId -le 0) { throw 'STAGE44_ENTRY_RUN_ID' }

. (Join-Path $PSScriptRoot '..\src\Stage44CompletedCandidateEvidence.ps1')

$profile = Get-Stage44CandidateAcquisitionProfile $Phase
$outputPath = Join-Path $repositoryRoot 'stage44-candidate-trusted-evidence.txt'
$result = Invoke-Stage44CompletedCandidateManifest -Phase $Phase -Repository $repository -RunId $runId -ExpectedSha $expectedSha -RepositoryRoot $repositoryRoot -Token $token -OutputPath $outputPath

if ($result.Status -cne 'CURRENT_RUN_MANIFEST_WRITTEN' -or $result.ManifestCount -ne 33) {
    throw 'STAGE44_ENTRY_MANIFEST_NOT_WRITTEN'
}

Write-Host 'STAGE44_CURRENT_RUN_MANIFEST_STATUS=WRITTEN_NOT_ACCEPTED'
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_PHASE=' + $Phase)
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_RUN_ID=' + $runId)
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_SHA=' + $expectedSha)
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_COUNT=' + $result.ManifestCount)
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_ARTIFACT_NAME=' + $profile.ManifestArtifact)
Write-Host ('STAGE44_CURRENT_RUN_MANIFEST_PATH=' + $result.OutputPath)
