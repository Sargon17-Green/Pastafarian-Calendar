[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidatePattern('\A[0-9a-f]{40}\z')]
    [string]$ExpectedHead,
    [Parameter(Mandatory=$true)]
    [ValidateSet('PRODUCTION_READINESS_CANDIDATE','PENDING_NATIVE_CANDIDATE','IMPLEMENTING_SEAL_CANDIDATE','SEALED_RECHECK_CANDIDATE')]
    [string]$ExecutionRoute,
    [Parameter(Mandatory=$true)]
    [ValidateSet('success','NOT_RUN_QA_ISOLATED')]
    [string]$Stage44Dependency
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$prefix45 = 'stage45-readiness'
$result45 = 'PASS_PRODUCTION_READINESS_CANDIDATE_NOT_ACCEPTED'
$activation45 = 'NOT_ACTIVATED'
if ($ExecutionRoute -ceq 'PENDING_NATIVE_CANDIDATE') {
    $prefix45 = 'stage45-pending-native'
    $result45 = 'PASS_PENDING_NATIVE_CANDIDATE_NOT_ACCEPTED'
    $activation45 = 'PENDING_NATIVE'
} elseif ($ExecutionRoute -ceq 'IMPLEMENTING_SEAL_CANDIDATE') {
    $prefix45 = 'stage45-implementing-seal'
    $result45 = 'PASS_IMPLEMENTING_SEAL_CANDIDATE_NOT_FINALIZED'
    $activation45 = 'EVIDENCE_ONLY_CONFIRMED'
} elseif ($ExecutionRoute -ceq 'SEALED_RECHECK_CANDIDATE') {
    $prefix45 = 'stage45-sealed-recheck'
    $result45 = 'PASS_SEALED_RECHECK_CANDIDATE_NOT_ACCEPTED'
    $activation45 = 'EVIDENCE_ONLY_CONFIRMED'
}
$acceptance45 = 'NOT_CLAIMED'
if ($ExecutionRoute -ceq 'IMPLEMENTING_SEAL_CANDIDATE') { $acceptance45 = 'IMPLEMENTING_SHA_ACCEPTED' }
$transcriptPath = Join-Path $root ($prefix45 + '-transcript.txt')
$metadataPath = Join-Path $root ($prefix45 + '-metadata.txt')
if ($Stage44Dependency -ceq 'NOT_RUN_QA_ISOLATED' -and $ExecutionRoute -cne 'SEALED_RECHECK_CANDIDATE') { throw 'Ang hiwalay na QA dependency marker ay para lamang sa sealed route' }
if ($env:GITHUB_RUN_ID -cnotmatch '\A[1-9][0-9]*\z') { throw 'Stage45 canonical run ID is missing or invalid' }
if ([string]::IsNullOrWhiteSpace($env:RUNNER_TEMP)) { throw 'Stage45 runner temporary directory is missing' }
if (-not (Test-Path -LiteralPath $env:RUNNER_TEMP -PathType Container)) { throw 'Stage45 runner temporary directory is unavailable' }
$tempTranscriptPath = Join-Path $env:RUNNER_TEMP ($prefix45 + '-transcript-' + $env:GITHUB_RUN_ID + '.txt')
Start-Transcript -Path $tempTranscriptPath -Force | Out-Null
try {
    if ($env:OS -cne 'Windows_NT') { throw 'Stage45 requires Windows PowerShell 5.1 on Windows' }
    if ($PSVersionTable.PSVersion.Major -ne 5 -or $PSVersionTable.PSVersion.Minor -ne 1) {
        throw 'Stage45 requires Windows PowerShell 5.1'
    }

    $headOutput = & git -C $root rev-parse HEAD 2>&1
    if ($LASTEXITCODE -ne 0) { throw 'Stage45 could not read exact checkout HEAD' }
    $head = ([string]($headOutput -join '')).Trim()
    if ($head -cne $ExpectedHead) { throw 'Stage45 exact checkout SHA mismatch' }

    $dirtyOutput = & git -C $root status --porcelain 2>&1
    if ($LASTEXITCODE -ne 0) { throw 'Stage45 could not inspect checkout cleanliness' }
    if (@($dirtyOutput).Count -ne 0) { throw 'Stage45 checkout is not clean before evidence generation' }

    $baseSha = '700d20392f97757c97dd7a92a3e343263bd12c4b'
    & git -C $root merge-base --is-ancestor $baseSha $head
    if ($LASTEXITCODE -ne 0) { throw 'Stage45 sealed Stage44 predecessor is not an ancestor of this checkout' }

    $changedOutput = & git -C $root diff --name-only ($baseSha + '..' + $head) 2>&1
    if ($LASTEXITCODE -ne 0) { throw 'Stage45 could not inspect its bounded change set' }
    $changedPaths = @($changedOutput | ForEach-Object { [string]$_ } | Sort-Object)
    $expectedPaths = @(
        '.github/workflows/canonical-names-lock.yml',
        'docs/STAGE45_DISCOVERY30_SECOND_NEIGHBOR_GATE_CONTRACT_20261204.md',
        'src/Stage44PriorPhaseAcquisition.ps1',
        'src/Stage44TrustedExecution.ps1',
        'src/StageMetadataState.ps1',
        'tests/Stage24.Tests.ps1',
        'tests/Stage25.Tests.ps1',
        'tests/Stage26.Tests.ps1',
        'tests/Stage27.Tests.ps1',
        'tests/Stage29.Tests.ps1',
        'tests/Stage37.Tests.ps1',
        'tests/Stage45.Tests.ps1',
        'tests/StrictUtf8StageMetadata.Tests.ps1',
        'tests/VerifyFinalizeStage23Idempotency.ps1'
    )
    $expectedPaths = @(($expectedPaths + @('qa/stage45-live-bridge/verify_receipt.py','tests/VerifyStage45Evidence.ps1')) | Sort-Object)
    # Isama ang dalawang napatunayang pag-aayos ng ninuno sa implementing at sealed routes.
    if ($ExecutionRoute -cin @('IMPLEMENTING_SEAL_CANDIDATE','SEALED_RECHECK_CANDIDATE')) {
        $expectedPaths = @(($expectedPaths + @('tests/Stage28.Tests.ps1','tests/Stage30.Tests.ps1')) | Sort-Object)
    }
    if ($ExecutionRoute -cin @('PENDING_NATIVE_CANDIDATE','IMPLEMENTING_SEAL_CANDIDATE','SEALED_RECHECK_CANDIDATE')) { $expectedPaths = @(($expectedPaths + 'DEVELOPMENT_STAGE.md') | Sort-Object) }
    if ($changedPaths.Count -ne $expectedPaths.Count) { throw 'Stage45 change set does not match exact preactivation allowlist' }
    for ($pathIndex=0; $pathIndex -lt $expectedPaths.Count; $pathIndex++) {
        if ($changedPaths[$pathIndex] -cne $expectedPaths[$pathIndex]) {
            throw ('Stage45 unexpected changed path: ' + $changedPaths[$pathIndex])
        }
    }

    $metadataBytes = [System.IO.File]::ReadAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'))
    $strictUtf8 = [System.Text.UTF8Encoding]::new($false,$true)
    $metadataText = $strictUtf8.GetString($metadataBytes)

    # Exact frozen readiness and independently adjudicated pending proposal.
    # This is byte-level classification, not Native acceptance or a seal.
    function Get-Stage45LifecycleProfile {
        param([byte[]]$Bytes)
        $algorithm = [Security.Cryptography.SHA256]::Create()
        try {
            $digest = [BitConverter]::ToString($algorithm.ComputeHash($Bytes)).Replace('-','').ToLowerInvariant()
        } finally { $algorithm.Dispose() }
        switch -CaseSensitive ($digest) {
            '0d2d139811849348943aa14019e5a80256dbd49a690c2ae6773b11e8457f8f05' { return 'READINESS_FROZEN' }
            'a6303ab5cda58b573889d0a6edcf0e20605caa3df317fcfb54b24c7126b08c10' { return 'PENDING_NATIVE_EXACT' }
            '5c5f1abbc1f435d6c9a9e5cbc0414fb98846e31d8e6642cc3e4cd01a66653025' { return 'IMPLEMENTING_EXACT' }
            '436a33e82c432bf23f983a11d08de995fa899012756379709c68d3b15fdf4e5b' { return 'SEALED_EXACT' }
            default { return 'REJECT_STATE' }
        }
    }
    . (Join-Path $root 'src/StageMetadataState.ps1')
    [byte[]]$liveMetadataBytes45 = $metadataBytes.Clone()
    if ((Get-Stage45MetadataRoute -Bytes $liveMetadataBytes45) -cne $ExecutionRoute) { throw 'Stage45 live route mismatch' }
    if ($ExecutionRoute -ceq 'PENDING_NATIVE_CANDIDATE') {
        if ((Get-Stage45LifecycleProfile -Bytes $liveMetadataBytes45) -cne 'PENDING_NATIVE_EXACT') { throw 'Stage45 live pending digest mismatch' }
        [byte[]]$metadataBytes = Get-Stage45AncestorMetadataBytes -Bytes $liveMetadataBytes45
        $metadataText = $strictUtf8.GetString($metadataBytes)
    } elseif ($ExecutionRoute -cin @('IMPLEMENTING_SEAL_CANDIDATE','SEALED_RECHECK_CANDIDATE')) {
        $expectedLifecycle45 = 'IMPLEMENTING_EXACT'
        $expectedAncestor45 = 'IMPLEMENTING_EXACT_ANCESTOR_ONLY'
        $ancestorFailure45 = 'STAGE45_IMPLEMENTING_ANCESTOR_MISMATCH'
        if ($ExecutionRoute -ceq 'SEALED_RECHECK_CANDIDATE') {
            $expectedLifecycle45 = 'SEALED_EXACT'
            $expectedAncestor45 = 'SEALED_EXACT_ANCESTOR_ONLY'
            $ancestorFailure45 = 'STAGE45_SEALED_ANCESTOR_MISMATCH'
        }
        if ((Get-Stage45LifecycleProfile -Bytes $liveMetadataBytes45) -cne $expectedLifecycle45) { throw 'STAGE45_IMPLEMENTING_OR_SEALED_DIGEST_MISMATCH' }
        [byte[]]$metadataBytes = Get-Stage45AncestorMetadataBytes -Bytes $liveMetadataBytes45
        $metadataText = $strictUtf8.GetString($metadataBytes)
        $state45 = Get-Stage43PredecessorCompatibilityState -Bytes $liveMetadataBytes45 -RepositoryRoot $root
        if (-not $state45.Success -or $state45.Stage45Profile -cne $expectedAncestor45 -or $state45.Profile -cne 'SEALED_SHAPE_ONLY' -or $state45.Stage44Profile -cne 'STAGE44_SEALED_SHAPE_ONLY') { throw $ancestorFailure45 }
        if ($ExecutionRoute -ceq 'SEALED_RECHECK_CANDIDATE' -and (Get-Stage44ExecutionRoute -Bytes $liveMetadataBytes45 -RepositoryRoot $root) -cne 'SEAL_RECHECK_CANDIDATE') {
            throw 'STAGE45_SEALED_STAGE44_ROUTE_MISMATCH'
        }
        # Kunin at patunayan ang resibo sa kasalukuyang checkout.
        $receipt45 = @(& python (Join-Path $root 'qa/stage45-live-bridge/verify_receipt.py'))
        if ($LASTEXITCODE -ne 0) { throw 'STAGE45_TRUSTED_RECEIPT_EXECUTION_FAILED' }
        $requiredReceipt45 = @('STAGE45_TRUSTED_RECEIPT=PASS_23_CRC_60_BINDINGS_20_FIELDS','STAGE45_TRUSTED_RECEIPT_SHA256=75dbab2b0678c754f2247670568fcc5e3bf815302844075764d7605ee5f7245a',('STAGE45_TRUSTED_RECEIPT_CHECKOUT=' + $head))
        if ($receipt45.Count -ne $requiredReceipt45.Count) { throw 'STAGE45_TRUSTED_RECEIPT_INVENTORY_MISMATCH' }
        for ($r45=0; $r45 -lt $requiredReceipt45.Count; $r45++) {
            if ($receipt45[$r45] -cne $requiredReceipt45[$r45]) { throw 'STAGE45_TRUSTED_RECEIPT_MARKER_MISMATCH' }
            Write-Host $receipt45[$r45]
        }
    }
    if ((Get-Stage45LifecycleProfile -Bytes $metadataBytes) -cne 'READINESS_FROZEN') { throw 'Stage45 frozen ancestor digest mismatch' }
    # Reconstruct the independently verified proposal; do not write it to the checkout.
    $pendingText45 = $metadataText.Replace("CURRENT_STAGE=44`n","CURRENT_STAGE=45`n").Replace("CURRENT_DISCOVERY=29`n","CURRENT_DISCOVERY=30`n")
    $pendingLines45 = @(
        'STAGE45_DISCOVERY=SECOND_NEIGHBOR_YEAR5000_GATE_INTERACTION',
        'STAGE45_PLANNING_STATUS=IMPLEMENTED_PREFLIGHT_VERIFIED',
        'STAGE45_RUNTIME_VERIFICATION=PENDING_NATIVE',
        'STAGE45_ACTIVATION=PENDING_NATIVE',
        'STAGE45_NATIVE_ACCEPTANCE=NOT_CLAIMED',
        'STAGE45_SEAL_COMMIT_NATIVE_RECHECK=NOT_RUN',
        'STAGE45_READINESS_CI_SHA=0ada48deb7aa8dc0971abdef3dc75cdafa4d994c',
        'STAGE45_READINESS_CANONICAL_RUN=47563647734',
        'STAGE45_READINESS_JOB=145814348789',
        'STAGE45_READINESS_ARTIFACT=15952235511',
        'STAGE45_READINESS_ARTIFACT_SHA256=f10b5332b05bd6d89684d982576752b7f1daa2befd3a97ab1ec0137ba8460751',
        'STAGE45_READINESS_STAGE44_JOB=145813184936',
        'STAGE45_READINESS_STAGE44_ARTIFACT=15951815758',
        'STAGE45_READINESS_STAGE44_ARTIFACT_SHA256=d597b4b9d76486a6f34a79d42b0ddc53caaf879736c73313fecac6c30417e239',
        'STAGE45_READINESS_RUNTIME=5.1.26100.33822',
        'STAGE45_READINESS_RESULT=PASS_PRODUCTION_READINESS_CANDIDATE_NOT_ACCEPTED',
        'STAGE45_READINESS_SHORT_RANK_CASES=3840',
        'STAGE45_READINESS_WIDE_RANK_CASES=3840',
        'STAGE45_READINESS_SHORT_REJECTING_CASES=472',
        'STAGE45_READINESS_WIDE_REJECTING_CASES=472',
        'STAGE45_READINESS_SOURCE_CONTEXTS=96',
        'STAGE45_READINESS_ORACLE_CONTEXTS=96',
        'STAGE45_READINESS_ENDPOINTS=960',
        'STAGE45_READINESS_RECTANGLES=480',
        'STAGE45_READINESS_STRUCTURAL_GUARDS=67',
        'STAGE45_READINESS_ASSERTIONS_PASSED=45187',
        'STAGE45_READINESS_ASSERTIONS_FAILED=0'
    )
    if ($pendingLines45.Count -ne 27) { throw 'Stage45 proposal inventory mismatch' }
    $pendingText45 += "`n" + ($pendingLines45 -join "`n") + "`n"
    if ((Get-Stage45LifecycleProfile -Bytes ($strictUtf8.GetBytes($pendingText45))) -cne 'PENDING_NATIVE_EXACT') {
        throw 'Stage45 pending proposal does not match independently verified SHA256'
    }
    $negative45 = [ordered]@{
        PrematureLast = $pendingText45.Replace("LAST_COMPLETED_STAGE=44`n","LAST_COMPLETED_STAGE=45`n")
        PrematureAcceptance = $pendingText45.Replace('STAGE45_NATIVE_ACCEPTANCE=NOT_CLAIMED','STAGE45_NATIVE_ACCEPTANCE=IMPLEMENTING_SHA_ACCEPTED')
        PrematureSeal = $pendingText45.Replace('STAGE45_SEAL_COMMIT_NATIVE_RECHECK=NOT_RUN','STAGE45_SEAL_COMMIT_NATIVE_RECHECK=PASS')
        FrozenPredecessor = $pendingText45.Replace('STAGE44_SEAL_COMMIT_NATIVE_RECHECK=PASS','STAGE44_SEAL_COMMIT_NATIVE_RECHECK=NOT_RUN')
        DuplicateKey = $pendingText45 + "CURRENT_STAGE=45`n"
        ExtraKey = $pendingText45 + "UNAUTHORIZED_FIELD=YES`n"
        MissingKey = $pendingText45.Replace("STAGE45_READINESS_ASSERTIONS_FAILED=0`n",'')
        WrongDiscovery = $pendingText45.Replace("CURRENT_DISCOVERY=30`n","CURRENT_DISCOVERY=31`n")
        ForgedArtifact = $pendingText45.Replace('STAGE45_READINESS_ARTIFACT=15952235511','STAGE45_READINESS_ARTIFACT=15952235512')
        PrematureActivation = $pendingText45.Replace('STAGE45_ACTIVATION=PENDING_NATIVE','STAGE45_ACTIVATION=EVIDENCE_ONLY_CONFIRMED')
    }
    if ($negative45.Count -ne 10) { throw 'Stage45 negative inventory mismatch' }
    foreach ($negativeName45 in $negative45.Keys) {
        if ($negative45[$negativeName45] -ceq $pendingText45) { throw ('Stage45 negative control did not mutate: ' + $negativeName45) }
        if ((Get-Stage45LifecycleProfile -Bytes ($strictUtf8.GetBytes($negative45[$negativeName45]))) -cne 'REJECT_STATE') {
            throw ('Stage45 lifecycle negative control accepted: ' + $negativeName45)
        }
    }
    # Exercise the ancestor classifier with an in-memory, byte-exact projection.
    # No live Stage45 activation, metadata rewrite, or relaxed Stage44 classifier.
    function Get-Stage45ExactAncestorProjection {
        param([byte[]]$Bytes, [string]$Suffix)
        if ((Get-Stage45LifecycleProfile -Bytes $Bytes) -cne 'PENDING_NATIVE_EXACT') {
            throw 'STAGE45_PROJECTION_REQUIRES_EXACT_PENDING'
        }
        $candidateText = $strictUtf8.GetString($Bytes)
        if (-not $candidateText.EndsWith($Suffix,[StringComparison]::Ordinal)) {
            throw 'STAGE45_PROJECTION_SUFFIX_MISMATCH'
        }
        $projectedText = $candidateText.Substring(0,$candidateText.Length-$Suffix.Length)
        $projectedText = $projectedText.Replace("CURRENT_STAGE=45`n","CURRENT_STAGE=44`n").Replace("CURRENT_DISCOVERY=30`n","CURRENT_DISCOVERY=29`n")
        [byte[]]$projected = $strictUtf8.GetBytes($projectedText)
        if ((Get-Stage45LifecycleProfile -Bytes $projected) -cne 'READINESS_FROZEN') {
            throw 'STAGE45_PROJECTION_FROZEN_DIGEST_MISMATCH'
        }
        return ,$projected
    }
    function Get-Stage45ExactSealedAncestorProjection {
        param([byte[]]$Bytes)
        if ((Get-Stage45LifecycleProfile -Bytes $Bytes) -cne 'SEALED_EXACT') {
            throw 'STAGE45_PROJECTION_REQUIRES_EXACT_SEALED'
        }
        $candidateText = $strictUtf8.GetString($Bytes)
        $marker = "`nSTAGE45_DISCOVERY=SECOND_NEIGHBOR_YEAR5000_GATE_INTERACTION`n"
        $suffixStart = $candidateText.IndexOf($marker,[StringComparison]::Ordinal)
        if ($suffixStart -lt 0 -or $candidateText.LastIndexOf($marker,[StringComparison]::Ordinal) -ne $suffixStart) {
            throw 'STAGE45_SEALED_PROJECTION_SUFFIX_MISMATCH'
        }
        $projectedText = $candidateText.Substring(0,$suffixStart)
        $projectedText = $projectedText.Replace("CURRENT_STAGE=45`n","CURRENT_STAGE=44`n").Replace("CURRENT_DISCOVERY=30`n","CURRENT_DISCOVERY=29`n").Replace("LAST_COMPLETED_STAGE=45`n","LAST_COMPLETED_STAGE=44`n")
        [byte[]]$projected = $strictUtf8.GetBytes($projectedText)
        if ((Get-Stage45LifecycleProfile -Bytes $projected) -cne 'READINESS_FROZEN') {
            throw 'STAGE45_SEALED_PROJECTION_FROZEN_DIGEST_MISMATCH'
        }
        return ,$projected
    }
    $pendingSuffix45 = "`n" + ($pendingLines45 -join "`n") + "`n"
    [byte[]]$pendingBytes45 = $strictUtf8.GetBytes($pendingText45)
    if ($ExecutionRoute -ceq 'PENDING_NATIVE_CANDIDATE' -and [Convert]::ToBase64String($pendingBytes45) -cne [Convert]::ToBase64String($liveMetadataBytes45)) { throw 'Stage45 live pending bytes differ from independent proposal' }
    [byte[]]$ancestorBytes45 = Get-Stage45ExactAncestorProjection -Bytes $pendingBytes45 -Suffix $pendingSuffix45
    if ([Convert]::ToBase64String($ancestorBytes45) -cne [Convert]::ToBase64String($metadataBytes)) {
        throw 'Stage45 projection differs from exact sealed Stage44 bytes'
    }
    if ($ExecutionRoute -ceq 'SEALED_RECHECK_CANDIDATE') {
        [byte[]]$sealedAncestor45 = Get-Stage45ExactSealedAncestorProjection -Bytes $liveMetadataBytes45
        if ([Convert]::ToBase64String($sealedAncestor45) -cne [Convert]::ToBase64String($metadataBytes)) {
            throw 'Stage45 sealed projection differs from exact sealed Stage44 bytes'
        }
        $sealedState45 = Get-Stage43PredecessorCompatibilityState -Bytes $liveMetadataBytes45 -RepositoryRoot $root
        if (-not $sealedState45.Success -or $sealedState45.Stage45Profile -cne 'SEALED_EXACT_ANCESTOR_ONLY' -or
            $sealedState45.Profile -cne 'SEALED_SHAPE_ONLY' -or $sealedState45.Stage44Profile -cne 'STAGE44_SEALED_SHAPE_ONLY') {
            throw 'Stage45 sealed ancestor bridge did not preserve sealed compatibility'
        }
    }
    . (Join-Path $root 'src/StageMetadataState.ps1')
    $direct45 = Get-Stage44MetadataState -Bytes $pendingBytes45 -RepositoryRoot $root
    if ($direct45.Success) { throw 'Raw Stage44 classifier unexpectedly accepts unprojected Stage45' }
    [byte[]]$liveProjection45 = Get-Stage45AncestorMetadataBytes -Bytes $pendingBytes45
    if ([Convert]::ToBase64String($liveProjection45) -cne [Convert]::ToBase64String($ancestorBytes45)) {
        throw 'Stage45 shared projection differs from independent QA projection'
    }
    $live45 = Get-Stage43PredecessorCompatibilityState -Bytes $pendingBytes45 -RepositoryRoot $root
    if (-not $live45.Success -or $live45.Profile -cne 'SEALED_SHAPE_ONLY' -or
        $live45.Stage44Profile -cne 'STAGE44_SEALED_SHAPE_ONLY' -or
        $live45.Stage45Profile -cne 'PENDING_NATIVE_EXACT_ANCESTOR_ONLY') {
        throw 'Stage45 live ancestor bridge did not preserve sealed compatibility'
    }
    if ((Get-Stage44ExecutionRoute -Bytes $pendingBytes45 -RepositoryRoot $root) -cne 'SEAL_RECHECK_CANDIDATE' -or
        (Get-Stage45MetadataRoute -Bytes $pendingBytes45) -cne 'PENDING_NATIVE_CANDIDATE' -or
        (Get-Stage45MetadataRoute -Bytes $metadataBytes) -cne 'PRODUCTION_READINESS_CANDIDATE') {
        throw 'Stage45 distinct route or ancestor regression route mismatch'
    }
    $ancestorState45 = Get-Stage43PredecessorCompatibilityState -Bytes $ancestorBytes45 -RepositoryRoot $root
    if (-not $ancestorState45.Success -or $ancestorState45.Profile -cne 'SEALED_SHAPE_ONLY' -or $ancestorState45.Stage44Profile -cne 'STAGE44_SEALED_SHAPE_ONLY') {
        throw 'Stage45 exact ancestor projection did not retain both sealed profiles'
    }
    if ((Get-Stage44ExecutionRoute -Bytes $ancestorBytes45 -RepositoryRoot $root) -cne 'SEAL_RECHECK_CANDIDATE') {
        throw 'Stage45 exact ancestor projection did not retain Stage44 regression route'
    }
    foreach ($negativeName45 in $negative45.Keys) {
        $projectionRejected45 = $false
        try {
            $null = Get-Stage45ExactAncestorProjection -Bytes ($strictUtf8.GetBytes($negative45[$negativeName45])) -Suffix $pendingSuffix45
        } catch {
            if ($_.Exception.Message -cne 'STAGE45_PROJECTION_REQUIRES_EXACT_PENDING') { throw }
            $projectionRejected45 = $true
        }
        if (-not $projectionRejected45) { throw ('Stage45 projection accepted mutated candidate: ' + $negativeName45) }
        [byte[]]$mutatedBytes45 = $strictUtf8.GetBytes($negative45[$negativeName45])
        if ((Get-Stage45MetadataRoute -Bytes $mutatedBytes45) -cne 'REJECT_STATE' -or
            (Get-Stage43PredecessorCompatibilityState -Bytes $mutatedBytes45 -RepositoryRoot $root).Success) {
            throw ('Stage45 live ancestor bridge accepted mutated candidate: ' + $negativeName45)
        }
    }
    # Synthetic binding QA only: derive the expected map independently from the
    # frozen ancestor text, not from the candidate classifier or live API.
    # Real historical evidence acquisition remains mandatory in the Native route.
    . (Join-Path $root 'src/Stage44TrustedExecution.ps1')
    $binding45 = [System.Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    foreach ($line45 in ($metadataText -split "\r?\n")) {
        if ($line45 -cmatch '\A(STAGE44_(?:PREFLIGHT|NATIVE|SEAL)_[A-Z0-9_]+)=(.*)\z') {
            $key45 = $Matches[1]
            $value45 = $Matches[2]
            if ($key45 -cnotin @('STAGE44_NATIVE_ACCEPTANCE','STAGE44_SEAL_COMMIT_NATIVE_RECHECK')) {
                $binding45.Add($key45,$value45)
            }
        }
    }
    if ($binding45.Count -ne 60) { throw 'Stage45 synthetic binding inventory mismatch' }
    foreach ($input45 in @('FROZEN','PENDING','SEALED')) {
        [byte[]]$bindingBytes45 = $metadataBytes
        if ($input45 -ceq 'PENDING') { $bindingBytes45 = $pendingBytes45 }
        if ($input45 -ceq 'SEALED') {
            if ($ExecutionRoute -cne 'SEALED_RECHECK_CANDIDATE') { throw 'Stage45 sealed binding positive is not on the sealed route' }
            $bindingBytes45 = $liveMetadataBytes45
        }
        if ((Assert-Stage44TrustedCandidateRoute -Bytes $bindingBytes45 -RepositoryRoot $root -ExpectedRoute SEAL_RECHECK_CANDIDATE -TrustedEvidence $binding45) -cne 'SEAL_RECHECK_CANDIDATE') {
            throw ('Stage45 synthetic binding positive failed: ' + $input45)
        }
    }
    $bindingNegativeCount45 = 0
    foreach ($case45 in @('PREFLIGHT_VALUE','NATIVE_VALUE','SEAL_VALUE','MISSING_KEY','EXTRA_KEY','WRONG_ROUTE','MUTATED_PENDING')) {
        $badBinding45 = [System.Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
        foreach ($key45 in $binding45.Keys) { $badBinding45.Add($key45,$binding45[$key45]) }
        [byte[]]$badBytes45 = $pendingBytes45
        $badRoute45 = 'SEAL_RECHECK_CANDIDATE'
        $expectedFailure45 = 'Stage44 trusted phase evidence binding failed'
        switch -CaseSensitive ($case45) {
            'PREFLIGHT_VALUE' { $badBinding45['STAGE44_PREFLIGHT_CI_SHA'] = '0000000000000000000000000000000000000000' }
            'NATIVE_VALUE' { $badBinding45['STAGE44_NATIVE_CI_SHA'] = '0000000000000000000000000000000000000000' }
            'SEAL_VALUE' { $badBinding45['STAGE44_SEAL_CI_SHA'] = '0000000000000000000000000000000000000000' }
            'MISSING_KEY' { if (-not $badBinding45.Remove('STAGE44_SEAL_CI_SHA')) { throw 'Stage45 missing-key control did not mutate' } }
            'EXTRA_KEY' { $badBinding45.Add('STAGE44_SEAL_UNAUTHORIZED_FIELD','YES') }
            'WRONG_ROUTE' { $badRoute45 = 'NATIVE_EVIDENCE_CANDIDATE'; $expectedFailure45 = 'Stage44 candidate route mismatch' }
            'MUTATED_PENDING' { $badBytes45 = $strictUtf8.GetBytes($negative45['ForgedArtifact']); $expectedFailure45 = 'Stage44 routing requires a valid sealed predecessor' }
        }
        $rejected45 = $false
        try {
            $null = Assert-Stage44TrustedCandidateRoute -Bytes $badBytes45 -RepositoryRoot $root -ExpectedRoute $badRoute45 -TrustedEvidence $badBinding45
        } catch {
            if ($_.Exception.Message -cne $expectedFailure45) { throw }
            $rejected45 = $true
        }
        if (-not $rejected45) { throw ('Stage45 synthetic binding accepted negative: ' + $case45) }
        $bindingNegativeCount45++
    }
    if ($bindingNegativeCount45 -ne 7) { throw 'Stage45 synthetic binding negative inventory mismatch' }
    Write-Host 'STAGE45_ANCESTOR_BINDING_QA=PASS_3_POSITIVE_7_NEGATIVE'
    Write-Host 'STAGE45_ANCESTOR_PROJECTION_QA=PASS_EXACT_SEALED_ROUTE_10_NEGATIVE'
    Write-Host 'STAGE45_ANCESTOR_BRIDGE_QA=PASS_EXACT_ROUTE_10_NEGATIVE'
    Write-Host 'STAGE45_LIFECYCLE_QA=PASS_2_POSITIVE_10_NEGATIVE'

    $metadataLines = @($metadataText -split "\r?\n")
    $requiredMetadata = [ordered]@{
        CURRENT_STAGE = '44'
        LAST_COMPLETED_STAGE = '44'
        STAGE44_NATIVE_ACCEPTANCE = 'IMPLEMENTING_SHA_ACCEPTED'
        STAGE44_SEAL_COMMIT_NATIVE_RECHECK = 'PASS'
        STAGE44_SEAL_CI_SHA = '5b6ac99b5746492f1ff58f155e063df8ac897c8e'
        STAGE44_SEAL_CANONICAL_RUN = '47395992105'
    }
    foreach ($key in $requiredMetadata.Keys) {
        $matchingLines = @($metadataLines | Where-Object { $_.StartsWith($key + '=', [System.StringComparison]::Ordinal) })
        if ($matchingLines.Count -ne 1 -or $matchingLines[0] -cne ($key + '=' + $requiredMetadata[$key])) {
            throw ('Stage45 predecessor metadata mismatch: ' + $key)
        }
    }

    . (Join-Path $root 'src/MonsterSkeleton.ps1')
    . (Join-Path $root 'oracle/NormativeScroll.ps1')
    . (Join-Path $root 'tests/TestHarness.ps1')

    function Check45 {
        param([bool]$Ok,[string]$Label)
        Assert-StageTrue -Condition $Ok -Name $Label
        if (-not $Ok) { throw ('Stage45 assertion failed: ' + $Label) }
    }
    function Guard45 {
        param([bool]$Ok,[string]$Label)
        $script:GuardCount45++
        Check45 $Ok $Label
    }
    function Mod45 {
        param([System.Numerics.BigInteger]$X,[System.Numerics.BigInteger]$M)
        return [System.Numerics.BigInteger]((($X % $M) + $M) % $M)
    }
    function Mixed45 {
        param($A00,$A01,$A10,$A11,[System.Numerics.BigInteger]$M)
        $value = ([System.Numerics.BigInteger]$A11.First) - ([System.Numerics.BigInteger]$A10.First) - ([System.Numerics.BigInteger]$A01.First) + ([System.Numerics.BigInteger]$A00.First)
        return (Mod45 $value $M)
    }
    function Parity45 {
        param($A00,$A01,$A10,$A11)
        $negative = 0
        foreach ($entry in @($A00,$A01,$A10,$A11)) {
            if ($entry.Step -eq -1) { $negative++ }
        }
        return ($negative % 2)
    }
    function Key45 {
        param([int]$DayIndex,[int]$GateIndex,[int]$OffsetIndex,[int]$Seal)
        return ('{0}|{1}|{2}|{3}' -f $DayIndex,$GateIndex,$OffsetIndex,$Seal)
    }

    # Independent expected arithmetic from the normative stream, never the DUT stream.
    function ExpectedRank45 {
        param($Norm,[System.Numerics.BigInteger]$M,[System.Numerics.BigInteger]$N,[bool]$Wide)
        $space = $M
        $word = [System.Numerics.BigInteger]$Norm.First
        if ($Wide) {
            $space = $M * $M
            $second = $word + [int]$Norm.Step
            if ($second -eq 0) { $second = $M }
            elseif ($second -gt $M) { $second = [System.Numerics.BigInteger]::One }
            $word = $word + $M * ($second - 1)
        }
        $remainder = [System.Numerics.BigInteger]::Remainder($space,$N)
        $limit = $space - $remainder
        $accepted = $word
        $rejected = [System.Numerics.BigInteger]::Zero
        if ($word -gt $limit) {
            if ($Norm.Step -eq 1) {
                $rejected = $space + 1 - $word
                $accepted = [System.Numerics.BigInteger]::One
            } else {
                $rejected = $word - $limit
                $accepted = $limit
            }
        }
        $rank = [System.Numerics.BigInteger]::Remainder(($accepted - 1),$N) + 1
        return [pscustomobject]@{Rank=$rank;Accepted=$accepted;Rejected=$rejected;Limit=$limit;Composite=$word;Space=$space}
    }

    $script:GuardCount45 = 0
    $modulus45 = [System.Numerics.BigInteger](Get-NormM)
    if ($modulus45 -le 5) { throw 'Stage45 normative modulus is too small for distinct family probes' }
    $space45 = $modulus45 * $modulus45
    $two45 = [System.Numerics.BigInteger]2
    $shortFamilies45 = @([System.Numerics.BigInteger]1, ([System.Numerics.BigInteger]::Divide($modulus45,$two45)+1), ($modulus45-1), $modulus45)
    $wideFamilies45 = @(($modulus45+1), ([System.Numerics.BigInteger]::Divide($space45,$two45)+1), ($space45-1), $space45)
    $shortCount45 = 0
    $wideCount45 = 0
    $shortReject45 = 0
    $wideReject45 = 0

    $foundation45 = [System.Numerics.BigInteger](Get-NormFoundationDay)
    $seed45 = Get-NormYear5000 -CalculationDay $foundation45
    $open45 = [System.Numerics.BigInteger]$seed45.OpenGateDay
    $close45 = [System.Numerics.BigInteger]$seed45.CloseGateDay
    $days45 = @(
        ($open45 - 1),$open45,($open45 + 1),
        ($close45 - 1),$close45,($close45 + 1)
    )
    Guard45 (@($days45 | ForEach-Object { $_.ToString() } | Select-Object -Unique).Count -eq 6) 'Six distinct calculation days'

    $offsets45 = @(-3,-2,2,3)
    $grid45 = @{}
    $sourceCount45 = 0
    $oracleCount45 = 0
    $endpointCount45 = 0
    $rectangleCount45 = 0

    for ($i45=0; $i45 -lt 6; $i45++) {
        $day45 = [System.Numerics.BigInteger]$days45[$i45]
        $year45 = Get-NormYear5000 -CalculationDay $day45
        $prior45 = Get-NormPreviousYear -CalculationDay $day45 -KnownYear $year45
        $next45 = Get-NormNextYear -CalculationDay $day45 -KnownYear $year45

        Guard45 ($prior45.Number -eq 4999) "Prior number $i45"
        Guard45 ($year45.Number -eq 5000) "Current number $i45"
        Guard45 ($next45.Number -eq 5001) "Next number $i45"
        Guard45 ($prior45.CloseGateDay -eq $year45.OpenGateDay) "Prior seam $i45"
        Guard45 ($year45.CloseGateDay -eq $next45.OpenGateDay) "Next seam $i45"
        Guard45 ($prior45.CloseGateDay -gt $prior45.OpenGateDay) "Prior span $i45"
        Guard45 ($year45.CloseGateDay -gt $year45.OpenGateDay) "Current span $i45"
        Guard45 ($next45.CloseGateDay -gt $next45.OpenGateDay) "Next span $i45"

        $gates45 = @(
            [System.Numerics.BigInteger]$prior45.OpenGateDay,
            [System.Numerics.BigInteger]$prior45.CloseGateDay,
            [System.Numerics.BigInteger]$year45.CloseGateDay,
            [System.Numerics.BigInteger]$next45.CloseGateDay
        )
        Guard45 ($gates45.Count -eq 4 -and $gates45[0] -lt $gates45[1] -and
            $gates45[1] -lt $gates45[2] -and $gates45[2] -lt $gates45[3]) "Ordered gates $i45"

        $targets45 = @()
        for ($gate45=0; $gate45 -lt 4; $gate45++) {
            foreach ($offset45 in $offsets45) {
                $targets45 += [System.Numerics.BigInteger]($gates45[$gate45] + $offset45)
            }
        }
        $uniqueTargets45 = @($targets45 | ForEach-Object { $_.ToString() } | Select-Object -Unique)
        $calculationDayTargets45 = @($targets45 | Where-Object { $_ -eq $day45 })
        Guard45 ($targets45.Count -eq 16 -and $uniqueTargets45.Count -eq 16 -and $calculationDayTargets45.Count -eq 0) "Distinct second-neighbor targets $i45"
        Guard45 ($year45.OpenGateDay -lt $day45 -and $day45 -le $year45.CloseGateDay) "Recomputed year membership $i45"

        Write-Host ('STAGE45_CONTEXT={0};DAY={1};GATES={2};OFFSETS={3}' -f $i45,$day45,($gates45 -join ','),($offsets45 -join ','))
        for ($gate45=0; $gate45 -lt 4; $gate45++) {
            for ($offsetIndex45=0; $offsetIndex45 -lt 4; $offsetIndex45++) {
                $target45 = [System.Numerics.BigInteger]($gates45[$gate45] + $offsets45[$offsetIndex45])
                $actualContext45 = Invoke-CalendarDateSpaghetti -CalculationDay $day45 -TargetDay $target45
                $sourceCount45++
                $oracleContext45 = Invoke-NormSauce $day45 $target45
                $oracleCount45++

                for ($seal45=1; $seal45 -le 10; $seal45++) {
                    $actual45 = Get-Discovery13AnswerStreamFromContext -Context $actualContext45 -QueriedBowlId 1 -Seal $seal45
                    $expected45 = Get-NormAnswerStream -SauceResult $oracleContext45 -QueriedBowlId 1 -Seal $seal45
                    $key45 = Key45 $i45 $gate45 $offsetIndex45 $seal45

                    Check45 ($actual45.First -eq $expected45.First) "First $key45"
                    Check45 ($actual45.Step -eq $expected45.Step) "Step $key45"
                    Check45 ($actual45.First -ge 1 -and $actual45.First -le $modulus45) "First domain $key45"
                    Check45 ($actual45.Step -eq -1 -or $actual45.Step -eq 1) "Step domain $key45"
                    Check45 ($actualContext45.legacyOrderMemoryWriteCount -eq 58) "Legacy writes $key45"
                    Check45 ($actualContext45.patch12InvocationCount -eq 1) "Patch12 count $key45"

                    foreach ($n45 in $shortFamilies45) {
                        $rank45 = Get-Patch13AcceptedRank -First $actual45.First -Step $actual45.Step -N $n45
                        $wantRank45 = ExpectedRank45 $expected45 $modulus45 $n45 $false
                        $rankLabel45 = "Short $key45 N=$n45"
                        Check45 ($rank45.Rank -eq $wantRank45.Rank) "$rankLabel45 rank"
                        Check45 ($rank45.Accepted -eq $wantRank45.Accepted) "$rankLabel45 accepted"
                        Check45 ($rank45.RejectedAnswers -eq $wantRank45.Rejected) "$rankLabel45 rejected"
                        Check45 ($rank45.Limit -eq $wantRank45.Limit) "$rankLabel45 limit"
                        if ($wantRank45.Rejected -gt 0) { $shortReject45++ }
                        $shortCount45++
                    }
                    foreach ($n45 in $wideFamilies45) {
                        $rank45 = Get-Patch14WideAcceptedRank -First $actual45.First -Step $actual45.Step -N $n45
                        $wantRank45 = ExpectedRank45 $expected45 $modulus45 $n45 $true
                        $rankLabel45 = "Wide $key45 N=$n45"
                        Check45 ($rank45.Rank -eq $wantRank45.Rank) "$rankLabel45 rank"
                        Check45 ($rank45.Accepted -eq $wantRank45.Accepted) "$rankLabel45 accepted"
                        Check45 ($rank45.RejectedCompositeWords -eq $wantRank45.Rejected) "$rankLabel45 rejected"
                        Check45 ($rank45.Limit -eq $wantRank45.Limit) "$rankLabel45 limit"
                        Check45 ($rank45.Composite -eq $wantRank45.Composite) "$rankLabel45 composite"
                        Check45 ($rank45.Space -eq $wantRank45.Space) "$rankLabel45 space"
                        if ($wantRank45.Rejected -gt 0) { $wideReject45++ }
                        $wideCount45++
                    }
                    $grid45[$key45] = [pscustomobject]@{ A=$actual45; W=$expected45 }
                    $endpointCount45++
                }
            }
        }
    }

    foreach ($left45 in @(0,1,3,4)) {
        $right45 = $left45 + 1
        for ($gate45=0; $gate45 -lt 4; $gate45++) {
            for ($edge45=0; $edge45 -lt 3; $edge45++) {
                for ($seal45=1; $seal45 -le 10; $seal45++) {
                    $p00 = $grid45[(Key45 $left45 $gate45 $edge45 $seal45)]
                    $p01 = $grid45[(Key45 $left45 $gate45 ($edge45 + 1) $seal45)]
                    $p10 = $grid45[(Key45 $right45 $gate45 $edge45 $seal45)]
                    $p11 = $grid45[(Key45 $right45 $gate45 ($edge45 + 1) $seal45)]
                    $label45 = '{0}|{1}|{2}|{3}' -f $left45,$gate45,$edge45,$seal45

                    $actualMixed45 = Mixed45 $p00.A $p01.A $p10.A $p11.A $modulus45
                    $oracleMixed45 = Mixed45 $p00.W $p01.W $p10.W $p11.W $modulus45
                    Check45 ($actualMixed45 -eq $oracleMixed45) "Mixed First $label45"
                    Check45 ((Parity45 $p00.A $p01.A $p10.A $p11.A) -eq (Parity45 $p00.W $p01.W $p10.W $p11.W)) "Mixed Step parity $label45"
                    $rectangleCount45++
                }
            }
        }
    }

    Write-Host "STAGE45_SHORT_RANK_CASES=$shortCount45"
    Write-Host "STAGE45_WIDE_RANK_CASES=$wideCount45"
    Write-Host "STAGE45_SHORT_REJECTING_CASES=$shortReject45"
    Write-Host "STAGE45_WIDE_REJECTING_CASES=$wideReject45"
    Write-Host "STAGE45_SOURCE_CONTEXTS=$sourceCount45"
    Write-Host "STAGE45_ORACLE_CONTEXTS=$oracleCount45"
    Write-Host "STAGE45_ENDPOINTS=$endpointCount45"
    Write-Host "STAGE45_RECTANGLES=$rectangleCount45"
    Write-Host "STAGE45_STRUCTURAL_GUARDS=$script:GuardCount45"
    Write-Host "STAGE45_ASSERTIONS_PASSED=$script:StageTestPassed"
    Write-Host "STAGE45_ASSERTIONS_FAILED=$script:StageTestFailed"

    if ($sourceCount45 -ne 96 -or $oracleCount45 -ne 96 -or $endpointCount45 -ne 960 -or
        $grid45.Count -ne 960 -or $rectangleCount45 -ne 480 -or $script:GuardCount45 -ne 67 -or
        $shortCount45 -ne 3840 -or $wideCount45 -ne 3840 -or
        $shortReject45 -le 0 -or $shortReject45 -ge $shortCount45 -or
        $wideReject45 -le 0 -or $wideReject45 -ge $wideCount45 -or
        $script:StageTestPassed -ne 45187 -or $script:StageTestFailed -ne 0) {
        throw 'Stage45 count gate mismatch'
    }

    $evidenceLines45 = @(
        'PROJECT_ID=PC-BRANCH-POWERSHELL-TAGALOG',
        ('STAGE45_PHASE=' + $ExecutionRoute),
        'STAGE45_LIFECYCLE_QA=PASS_2_POSITIVE_10_NEGATIVE',
        'STAGE45_ANCESTOR_PROJECTION_QA=PASS_EXACT_SEALED_ROUTE_10_NEGATIVE',
        'STAGE45_ANCESTOR_BRIDGE_QA=PASS_EXACT_ROUTE_10_NEGATIVE',
        'STAGE45_ANCESTOR_BINDING_QA=PASS_3_POSITIVE_7_NEGATIVE',
        'STAGE45_RESEARCH_BASE_SHA=dfd98e871c5aaf3fad42b24ba0ba8077790f721b',
        ('STAGE45_SHORT_RANK_CASES=' + $shortCount45),
        ('STAGE45_WIDE_RANK_CASES=' + $wideCount45),
        ('STAGE45_SHORT_REJECTING_CASES=' + $shortReject45),
        ('STAGE45_WIDE_REJECTING_CASES=' + $wideReject45),
        ('STAGE45_CHECKED_OUT_SHA=' + $head),
        ('STAGE45_BASE_SEALED_SHA=' + $baseSha),
        'STAGE45_BASE_RECHECK_RUN=47411880079',
        'STAGE45_BASE_RECHECK_JOB=145326028916',
        'STAGE45_BASE_RECHECK_ARTIFACT=15884006241',
        'STAGE45_BASE_RECHECK_ARTIFACT_SHA256=71ce1cddaeb7e54df8f69014ed6c6422d6d3ec0290caa7a4531dc47a1916985f',
        'STAGE45_BASE_RECHECK_RUN_STATUS=COMPLETED_SUCCESS',
        'STAGE45_BASE_RECHECK_RESULT=PASS_NOT_ACCEPTED',
        ('STAGE45_CURRENT_CANONICAL_RUN_ID=' + $env:GITHUB_RUN_ID),
        ('STAGE45_STAGE44_RECHECK_DEPENDENCY=' + $Stage44Dependency.ToUpperInvariant()),
        'STAGE45_BASE_RECHECK_PRIOR_EVIDENCE_COUNT=60',
        'STAGE45_BASE_RECHECK_ASSERTIONS_PASSED=5027',
        'STAGE45_BASE_RECHECK_ASSERTIONS_FAILED=0',
        'STAGE45_DISCOVERY=DISCOVERY30_SECOND_NEIGHBOR_YEAR5000_GATE_INTERACTION',
        'STAGE45_CALCULATION_DAYS=6',
        'STAGE45_GATES_PER_CONTEXT=4',
        'STAGE45_TARGET_OFFSETS=-3,-2,2,3',
        'STAGE45_TARGETS_PER_CONTEXT=16',
        'STAGE45_SEALS=10',
        ('STAGE45_RUNTIME=' + $PSVersionTable.PSVersion.ToString()),
        ('STAGE45_SOURCE_CONTEXTS=' + $sourceCount45),
        ('STAGE45_ORACLE_CONTEXTS=' + $oracleCount45),
        ('STAGE45_ENDPOINTS=' + $endpointCount45),
        ('STAGE45_RECTANGLES=' + $rectangleCount45),
        ('STAGE45_STRUCTURAL_GUARDS=' + $script:GuardCount45),
        ('STAGE45_ASSERTIONS_PASSED=' + $script:StageTestPassed),
        ('STAGE45_ASSERTIONS_FAILED=' + $script:StageTestFailed),
        ('STAGE45_ACTIVATION=' + $activation45),
        ('STAGE45_ACCEPTANCE=' + $acceptance45)
    )
    if ($ExecutionRoute -cin @('IMPLEMENTING_SEAL_CANDIDATE','SEALED_RECHECK_CANDIDATE')) { $evidenceLines45 += $requiredReceipt45 }
    [byte[]]$afterMetadata45 = [IO.File]::ReadAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'))
    if ([Convert]::ToBase64String($afterMetadata45) -cne [Convert]::ToBase64String($liveMetadataBytes45)) { throw 'Stage45 live metadata changed' }
    $afterHead45 = ((& git -C $root rev-parse HEAD) -join '').Trim()
    if ($LASTEXITCODE -ne 0 -or $afterHead45 -cne $head) { throw 'Stage45 checkout changed' }
    [System.IO.File]::WriteAllLines($metadataPath,[string[]]$evidenceLines45,[System.Text.Encoding]::ASCII)
    Write-Host ('STAGE45_RESULT=' + $result45)
}
finally {
    Stop-Transcript | Out-Null
    Copy-Item -LiteralPath $tempTranscriptPath -Destination $transcriptPath -Force
}
