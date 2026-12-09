[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidatePattern('\A[0-9a-f]{40}\z')]
    [string]$ExpectedHead,
    [Parameter(Mandatory=$true)]
    [ValidateSet('PRODUCTION_READINESS_CANDIDATE','PENDING_NATIVE_CANDIDATE','IMPLEMENTING_SEAL_CANDIDATE','SEALED_RECHECK_CANDIDATE')]
    [string]$ExecutionRoute,
    [Parameter(Mandatory=$true)]
    [ValidatePattern('\A[1-9][0-9]*\z')]
    [string]$RunId,
    [switch]$AllowIsolatedStage44Dependency
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
. (Join-Path $root 'src/StageMetadataState.ps1')
[byte[]]$bytes45 = [IO.File]::ReadAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'))
if ((Get-Stage45MetadataRoute -Bytes $bytes45) -cne $ExecutionRoute) { throw 'Hindi tugma ang ruta ng metadata ng Stage45' }

$prefix45 = 'stage45-readiness'
$result45 = 'PASS_PRODUCTION_READINESS_CANDIDATE_NOT_ACCEPTED'
$activation45 = 'NOT_ACTIVATED'
$acceptance45 = 'NOT_CLAIMED'
switch -CaseSensitive ($ExecutionRoute) {
    'PENDING_NATIVE_CANDIDATE' {
        $prefix45 = 'stage45-pending-native'
        $result45 = 'PASS_PENDING_NATIVE_CANDIDATE_NOT_ACCEPTED'
        $activation45 = 'PENDING_NATIVE'
    }
    'IMPLEMENTING_SEAL_CANDIDATE' {
        $prefix45 = 'stage45-implementing-seal'
        $result45 = 'PASS_IMPLEMENTING_SEAL_CANDIDATE_NOT_FINALIZED'
        $activation45 = 'EVIDENCE_ONLY_CONFIRMED'
        $acceptance45 = 'IMPLEMENTING_SHA_ACCEPTED'
    }
    'SEALED_RECHECK_CANDIDATE' {
        $prefix45 = 'stage45-sealed-recheck'
        $result45 = 'PASS_SEALED_RECHECK_CANDIDATE_NOT_ACCEPTED'
        $activation45 = 'EVIDENCE_ONLY_CONFIRMED'
    }
}
$metadataPath45 = Join-Path $root ($prefix45 + '-metadata.txt')
$transcriptPath45 = Join-Path $root ($prefix45 + '-transcript.txt')
if (-not (Test-Path -LiteralPath $metadataPath45 -PathType Leaf)) { throw 'Nawawala ang metadata ng ebidensya ng Stage45' }
if (-not (Test-Path -LiteralPath $transcriptPath45 -PathType Leaf)) { throw 'Nawawala ang transcript ng ebidensya ng Stage45' }
$metadataLines45 = @(Get-Content -LiteralPath $metadataPath45 -Encoding ASCII)
$transcriptLines45 = @(Get-Content -LiteralPath $transcriptPath45)
$expectedStage44Dependency45 = 'SUCCESS'
if ($AllowIsolatedStage44Dependency) { $expectedStage44Dependency45 = 'NOT_RUN_QA_ISOLATED' }

$requiredTranscript45 = @(
    ('STAGE45_RESULT=' + $result45),
    'STAGE45_LIFECYCLE_QA=PASS_2_POSITIVE_10_NEGATIVE',
    'STAGE45_ANCESTOR_PROJECTION_QA=PASS_EXACT_SEALED_ROUTE_10_NEGATIVE',
    'STAGE45_ANCESTOR_BRIDGE_QA=PASS_EXACT_ROUTE_10_NEGATIVE',
    'STAGE45_ANCESTOR_BINDING_QA=PASS_3_POSITIVE_7_NEGATIVE'
)
foreach ($marker45 in $requiredTranscript45) {
    if (@($transcriptLines45 | Where-Object { $_ -ceq $marker45 }).Count -ne 1) {
        throw ('Nawawala o nadoble ang marka ng transcript: ' + $marker45)
    }
}

$required45 = @(
    'PROJECT_ID=PC-BRANCH-POWERSHELL-TAGALOG',
    ('STAGE45_PHASE=' + $ExecutionRoute),
    'STAGE45_LIFECYCLE_QA=PASS_2_POSITIVE_10_NEGATIVE',
    'STAGE45_ANCESTOR_PROJECTION_QA=PASS_EXACT_SEALED_ROUTE_10_NEGATIVE',
    'STAGE45_ANCESTOR_BRIDGE_QA=PASS_EXACT_ROUTE_10_NEGATIVE',
    'STAGE45_ANCESTOR_BINDING_QA=PASS_3_POSITIVE_7_NEGATIVE',
    ('STAGE45_CHECKED_OUT_SHA=' + $ExpectedHead),
    'STAGE45_BASE_SEALED_SHA=700d20392f97757c97dd7a92a3e343263bd12c4b',
    'STAGE45_BASE_RECHECK_RUN=47411880079',
    'STAGE45_BASE_RECHECK_JOB=145326028916',
    'STAGE45_BASE_RECHECK_ARTIFACT=15884006241',
    'STAGE45_BASE_RECHECK_RESULT=PASS_NOT_ACCEPTED',
    'STAGE45_BASE_RECHECK_PRIOR_EVIDENCE_COUNT=60',
    ('STAGE45_CURRENT_CANONICAL_RUN_ID=' + $RunId),
    ('STAGE45_STAGE44_RECHECK_DEPENDENCY=' + $expectedStage44Dependency45),
    'STAGE45_RESEARCH_BASE_SHA=dfd98e871c5aaf3fad42b24ba0ba8077790f721b',
    'STAGE45_SHORT_RANK_CASES=3840',
    'STAGE45_WIDE_RANK_CASES=3840',
    'STAGE45_SOURCE_CONTEXTS=96',
    'STAGE45_ORACLE_CONTEXTS=96',
    'STAGE45_ENDPOINTS=960',
    'STAGE45_RECTANGLES=480',
    'STAGE45_STRUCTURAL_GUARDS=67',
    'STAGE45_ASSERTIONS_PASSED=45187',
    'STAGE45_ASSERTIONS_FAILED=0',
    ('STAGE45_ACTIVATION=' + $activation45),
    ('STAGE45_ACCEPTANCE=' + $acceptance45)
)
if ($ExecutionRoute -cin @('IMPLEMENTING_SEAL_CANDIDATE','SEALED_RECHECK_CANDIDATE')) {
    $receipt45 = @(
        'STAGE45_TRUSTED_RECEIPT=PASS_23_CRC_60_BINDINGS_20_FIELDS',
        'STAGE45_TRUSTED_RECEIPT_SHA256=75dbab2b0678c754f2247670568fcc5e3bf815302844075764d7605ee5f7245a',
        ('STAGE45_TRUSTED_RECEIPT_CHECKOUT=' + $ExpectedHead)
    )
    $required45 += $receipt45
    $requiredTranscript45 += $receipt45
    foreach ($marker45 in $receipt45) {
        if (@($transcriptLines45 | Where-Object { $_ -ceq $marker45 }).Count -ne 1) {
            throw 'Hindi tugma ang mga marka ng pinagkakatiwalaang resibo'
        }
    }
}
if ($ExecutionRoute -ceq 'SEALED_RECHECK_CANDIDATE') {
    $metadataText45 = [Text.UTF8Encoding]::new($false,$true).GetString($bytes45)
    if (@($metadataText45 -split "\r?\n" | Where-Object { $_ -ceq 'STAGE45_SEAL_COMMIT_NATIVE_RECHECK=PASS' }).Count -ne 1) {
        throw 'Hindi napatunayan ang nakapirming resulta ng seal recheck'
    }
}
foreach ($prefix in @('STAGE45_SHORT_REJECTING_CASES=','STAGE45_WIDE_REJECTING_CASES=')) {
    $matches45 = @($metadataLines45 | Where-Object { $_.StartsWith($prefix,[System.StringComparison]::Ordinal) })
    if ($matches45.Count -ne 1) { throw ('Nawawala ang rejection coverage: ' + $prefix) }
    $count45 = 0
    if (-not [int]::TryParse($matches45[0].Substring($prefix.Length),[ref]$count45) -or $count45 -le 0 -or $count45 -ge 3840) {
        throw ('Hindi wasto ang rejection coverage: ' + $prefix)
    }
}
foreach ($expected45 in $required45) {
    if (@($metadataLines45 | Where-Object { $_ -ceq $expected45 }).Count -ne 1) {
        throw ('Hindi tugma ang metadata ng ebidensya: ' + $expected45)
    }
}
Write-Host ('STAGE45_EVIDENCE_VALIDATION=PASS_' + $ExecutionRoute)
