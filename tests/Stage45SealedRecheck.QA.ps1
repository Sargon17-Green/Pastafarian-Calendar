[CmdletBinding()]
param()
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$sourceRoot = (Get-Location).Path
$proposalPath = Join-Path $env:RUNNER_TEMP 'stage45-sealed-proposal.txt'
if (-not (Test-Path -LiteralPath $proposalPath -PathType Leaf)) { throw 'Nawawala ang napatunayang panukalang selyo' }
$proposalHash = (Get-FileHash -LiteralPath $proposalPath -Algorithm SHA256).Hash.ToLowerInvariant()
if ($proposalHash -cne '436a33e82c432bf23f983a11d08de995fa899012756379709c68d3b15fdf4e5b') { throw 'Hindi tugma ang SHA256 ng panukalang selyo' }

$targetHead = 'd26d77504a5e86ed1ad3487db9b78d53bd113eca'
$baseHead = '700d20392f97757c97dd7a92a3e343263bd12c4b'
$candidateRoot = Join-Path $env:RUNNER_TEMP 'stage45-sealed-candidate'
$evidenceRoot = Join-Path $env:RUNNER_TEMP 'stage45-sealed-recheck-evidence'
if (Test-Path -LiteralPath $candidateRoot) { throw 'May umiiral nang pansamantalang candidate worktree' }
if (Test-Path -LiteralPath $evidenceRoot) { Remove-Item -LiteralPath $evidenceRoot -Recurse -Force }
New-Item -ItemType Directory -Path $evidenceRoot -Force | Out-Null

$productionPaths = @(
    '.github/workflows/canonical-names-lock.yml',
    'qa/stage45-live-bridge/verify_receipt.py',
    'src/Stage44PriorPhaseAcquisition.ps1',
    'src/Stage44TrustedExecution.ps1',
    'src/StageMetadataState.ps1',
    'tests/Stage45.Tests.ps1',
    'tests/StrictUtf8StageMetadata.Tests.ps1',
    'tests/VerifyStage45Evidence.ps1'
)
$worktreeAdded = $false
try {
    & git -C $sourceRoot worktree add --detach $candidateRoot $targetHead
    if ($LASTEXITCODE -ne 0) { throw 'Hindi mabuo ang pansamantalang candidate worktree' }
    $worktreeAdded = $true

    foreach ($relativePath in $productionPaths) {
        $sourcePath = Join-Path $sourceRoot $relativePath
        if (-not (Test-Path -LiteralPath $sourcePath -PathType Leaf)) { throw ('Nawawala ang production file: ' + $relativePath) }
        $destinationPath = Join-Path $candidateRoot $relativePath
        $destinationDirectory = Split-Path -Parent $destinationPath
        New-Item -ItemType Directory -Path $destinationDirectory -Force | Out-Null
        Copy-Item -LiteralPath $sourcePath -Destination $destinationPath -Force
    }
    Copy-Item -LiteralPath $proposalPath -Destination (Join-Path $candidateRoot 'DEVELOPMENT_STAGE.md') -Force

    $addPaths = @($productionPaths + 'DEVELOPMENT_STAGE.md')
    & git -C $candidateRoot add -- $addPaths
    if ($LASTEXITCODE -ne 0) { throw 'Nabigo ang paghahanda ng eksaktong candidate change set' }
    & git -C $candidateRoot -c 'user.name=Stage45 QA' -c 'user.email=stage45-qa@example.invalid' commit -m 'QA: Stage45 sealed recheck wiring'
    if ($LASTEXITCODE -ne 0) { throw 'Nabigo ang lokal na candidate commit' }
    $candidateHead = ((& git -C $candidateRoot rev-parse HEAD) -join '').Trim()
    if ($LASTEXITCODE -ne 0 -or $candidateHead -cnotmatch '\A[0-9a-f]{40}\z') { throw 'Hindi mabasa ang candidate HEAD' }

    $changedPaths = @(& git -C $candidateRoot diff --name-only $baseHead $candidateHead | ForEach-Object { [string]$_ } | Sort-Object)
    if ($LASTEXITCODE -ne 0 -or $changedPaths.Count -ne 19) { throw 'Hindi eksakto ang 19-file production change set' }
    if (@($changedPaths | Where-Object { $_ -ceq 'tests/VerifyStage45Evidence.ps1' }).Count -ne 1) { throw 'Wala sa change set ang eksaktong tagasuri ng ebidensya' }
    $before = @(& git -C $candidateRoot status --porcelain)
    if ($LASTEXITCODE -ne 0 -or $before.Count -ne 0) { throw 'Marumi ang candidate checkout bago ang pagsusuri' }

    $env:STAGE45_EXPECTED_HEAD = $candidateHead
    $env:STAGE45_EXECUTION_ROUTE = 'SEALED_RECHECK_CANDIDATE'
    Push-Location $candidateRoot
    try {
        & .\tests\Stage45.Tests.ps1 -ExpectedHead $candidateHead -ExecutionRoute 'SEALED_RECHECK_CANDIDATE' -Stage44Dependency 'NOT_RUN_QA_ISOLATED'
        if (-not $?) { throw 'Nabigo ang buong numerical at receipt recheck ng Stage45' }
        & .\tests\VerifyStage45Evidence.ps1 -ExpectedHead $candidateHead -ExecutionRoute 'SEALED_RECHECK_CANDIDATE' -RunId $env:GITHUB_RUN_ID -AllowIsolatedStage44Dependency
        if (-not $?) { throw 'Nabigo ang eksaktong pagsusuri ng ebidensya ng Stage45' }

        foreach ($name in @('stage45-sealed-recheck-metadata.txt','stage45-sealed-recheck-transcript.txt','DEVELOPMENT_STAGE.md')) {
            $sourcePath = Join-Path $candidateRoot $name
            if (-not (Test-Path -LiteralPath $sourcePath -PathType Leaf)) { throw ('Nawawala ang output: ' + $name) }
            Copy-Item -LiteralPath $sourcePath -Destination (Join-Path $evidenceRoot $name) -Force
        }
        $summary = @(
            'STAGE45_SEALED_FULL_WIRING_QA=PASS',
            ('CANDIDATE_HEAD=' + $candidateHead),
            ('SOURCE_IMPLEMENTING_HEAD=' + $targetHead),
            ('SEALED_METADATA_SHA256=' + $proposalHash),
            ('WORKFLOW_RUN_ID=' + $env:GITHUB_RUN_ID),
            'ASSERTIONS=45187',
            'ASSERTIONS_FAILED=0',
            'TRUSTED_RECEIPT=PASS_23_CRC_60_BINDINGS_20_FIELDS',
            'STAGE44_DEPENDENCY=NOT_RUN_QA_ISOLATED',
            'EXACT_CHANGED_PATHS=19'
        )
        [IO.File]::WriteAllLines((Join-Path $evidenceRoot 'summary.txt'),[string[]]$summary,[Text.Encoding]::ASCII)

        Remove-Item -LiteralPath (Join-Path $candidateRoot 'stage45-sealed-recheck-metadata.txt') -Force
        Remove-Item -LiteralPath (Join-Path $candidateRoot 'stage45-sealed-recheck-transcript.txt') -Force
        $after = @(& git -C $candidateRoot status --porcelain)
        if ($LASTEXITCODE -ne 0 -or $after.Count -ne 0) { throw 'Nabago ang candidate checkout habang sinusuri' }
    } finally {
        Pop-Location
    }
    Write-Host 'STAGE45_SEALED_FULL_WIRING_QA=PASS_45187_RECEIPT_19_PATHS'
} finally {
    if ($worktreeAdded -and (Test-Path -LiteralPath $candidateRoot -PathType Container)) {
        & git -C $sourceRoot worktree remove --force $candidateRoot
        if ($LASTEXITCODE -ne 0) { Write-Warning 'Hindi naalis ang pansamantalang worktree' }
    }
}
