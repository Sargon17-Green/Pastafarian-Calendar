Set-StrictMode -Version Latest
. (Join-Path $PSScriptRoot 'FrozenStage42MetadataComparator.ps1')
. (Join-Path $PSScriptRoot 'Stage44MetadataState.ps1')

$script:StageMetadataSchemaVersion = 1
$script:StageMetadataSchemaId = 'STAGE43_TRANSITION_SCHEMA_V1'
$script:StageMetadataFrozenStage42Blob = 'a3f53b67e4445bdc835179cd484fe27b3e2648f7'
$script:StageMetadataBaselineCacheRoot = $null
$script:StageMetadataBaselineCache = $null

$script:Stage43CoreKeys = @(
    'STAGE43_DISCOVERY',
    'STAGE43_PLANNING_STATUS',
    'STAGE43_PLANNED_CONTEXTS',
    'STAGE43_PLANNED_CALC_DAYS',
    'STAGE43_PLANNED_GATES_PER_CONTEXT',
    'STAGE43_PLANNED_TARGET_OFFSETS',
    'STAGE43_PLANNED_TARGET_DAYS',
    'STAGE43_PLANNED_SEALS',
    'STAGE43_PLANNED_ENDPOINTS',
    'STAGE43_PLANNED_TARGET_PAIRS',
    'STAGE43_PLANNED_SEAL_PAIRS',
    'STAGE43_PLANNED_STRUCTURAL_GUARDS',
    'STAGE43_PLANNED_ASSERTIONS',
    'STAGE43_RUNTIME_VERIFICATION',
    'STAGE43_ACTIVATION',
    'STAGE43_NATIVE_ACCEPTANCE',
    'STAGE43_SEAL_COMMIT_NATIVE_RECHECK'
)

$script:Stage43PreflightKeys = @(
    'STAGE43_PREFLIGHT_CI_RUN',
    'STAGE43_PREFLIGHT_CI_SHA',
    'STAGE43_PREFLIGHT_JOBS',
    'STAGE43_PREFLIGHT_RUNTIME',
    'STAGE43_PREFLIGHT_ASSERTIONS_PASSED',
    'STAGE43_PREFLIGHT_ASSERTIONS_FAILED',
    'STAGE43_PREFLIGHT_ARTIFACT',
    'STAGE43_PREFLIGHT_ARTIFACT_SHA256',
    'STAGE43_PREFLIGHT_FINALIZER_ARTIFACT',
    'STAGE43_PREFLIGHT_STAGE42_SEAL_RECHECK',
    'STAGE43_PREFLIGHT_STAGE41_SEAL_RECHECK',
    'STAGE43_PREFLIGHT_STAGE40_SEAL_RECHECK',
    'STAGE43_PREFLIGHT_STAGE30_ASSERTIONS',
    'STAGE43_PREFLIGHT_CANONICAL_VERIFY',
    'STAGE43_PREFLIGHT_STAGE23_FINALIZER_IDEMPOTENCY',
    'STAGE43_PREFLIGHT_STAGE23_FINALIZER_SHA256'
)

$script:Stage43NativeKeys = @(
    'STAGE43_NATIVE_IMPLEMENTATION_ACCEPTED',
    'STAGE43_NATIVE_CI_SHA',
    'STAGE43_NATIVE_CI_RUN',
    'STAGE43_NATIVE_JOBS',
    'STAGE43_NATIVE_RUNTIME',
    'STAGE43_NATIVE_JOB',
    'STAGE43_NATIVE_ASSERTIONS_PASSED',
    'STAGE43_NATIVE_ASSERTIONS_FAILED',
    'STAGE43_NATIVE_ENDPOINTS',
    'STAGE43_NATIVE_TARGET_PAIRS',
    'STAGE43_NATIVE_SEAL_PAIRS',
    'STAGE43_NATIVE_STRUCTURAL_GUARDS',
    'STAGE43_NATIVE_ARTIFACT',
    'STAGE43_NATIVE_ARTIFACT_SHA256',
    'STAGE43_NATIVE_STAGE42_SEAL_RECHECK',
    'STAGE43_NATIVE_STAGE41_SEAL_RECHECK',
    'STAGE43_NATIVE_STAGE40_SEAL_RECHECK',
    'STAGE43_NATIVE_STAGE30_ASSERTIONS',
    'STAGE43_NATIVE_STAGE23_FINALIZER_IDEMPOTENCY',
    'STAGE43_NATIVE_STAGE23_FINALIZER_SHA256',
    'STAGE43_NATIVE_STAGE23_FINALIZER_ARTIFACT',
    'STAGE43_NATIVE_VERIFY'
)

$script:Stage43SealKeys = @(
    'STAGE43_SEAL_CI_RUN',
    'STAGE43_SEAL_CI_SHA',
    'STAGE43_SEAL_CI_JOBS',
    'STAGE43_SEAL_CI_STAGE43_ASSERTIONS',
    'STAGE43_SEAL_CI_STAGE42_ASSERTIONS',
    'STAGE43_SEAL_CI_STAGE41_ASSERTIONS',
    'STAGE43_SEAL_CI_STAGE40_ASSERTIONS',
    'STAGE43_SEAL_CI_STAGE30_ASSERTIONS',
    'STAGE43_SEAL_CI_ARTIFACT',
    'STAGE43_SEAL_CI_FINALIZER_ARTIFACT',
    'STAGE43_SEAL_CI_FINALIZER_SHA256',
    'STAGE43_SEAL_CI_FINALIZER_IDEMPOTENCY',
    'STAGE43_SEAL_CI_VERIFY'
)

function New-StageMetadataStateResult {
    param(
        [Parameter(Mandatory=$true)][bool]$Success,
        [Parameter(Mandatory=$true)][string]$ReasonCode,
        [Parameter(Mandatory=$true)][string]$Profile,
        [System.Collections.IDictionary]$Values = $null,
        [string]$Detail = $null
    )
    if ($null -eq $Values) { $Values = New-StrictStageMetadataDictionary }
    return [pscustomobject]@{
        Success = $Success
        ReasonCode = $ReasonCode
        Profile = $Profile
        SchemaVersion = $script:StageMetadataSchemaVersion
        SchemaId = $script:StageMetadataSchemaId
        Values = $Values
        Detail = $Detail
        FrozenStage42Blob = $script:StageMetadataFrozenStage42Blob
    }
}

function Test-Stage43FieldSet {
    param(
        [Parameter(Mandatory=$true)][System.Collections.Generic.Dictionary[string,string]]$Values,
        [Parameter(Mandatory=$true)][string[]]$Keys,
        [hashtable]$ExactValues = @{},
        [hashtable]$Patterns = @{},
        [string]$Prefix = 'EVIDENCE'
    )
    foreach ($key in $Keys) {
        if (-not $Values.ContainsKey($key)) {
            return [pscustomobject]@{ Success=$false; ReasonCode=($Prefix + '_MISSING_FIELD'); Detail=$key }
        }
    }
    foreach ($key in $ExactValues.Keys) {
        if (-not $Values.ContainsKey($key) -or $Values[$key] -cne [string]$ExactValues[$key]) {
            return [pscustomobject]@{ Success=$false; ReasonCode=($Prefix + '_INVALID_VALUE'); Detail=$key }
        }
    }
    foreach ($key in $Patterns.Keys) {
        if (-not $Values.ContainsKey($key) -or [string]$Values[$key] -cnotmatch [string]$Patterns[$key]) {
            return [pscustomobject]@{ Success=$false; ReasonCode=($Prefix + '_INVALID_FORMAT'); Detail=$key }
        }
    }
    return [pscustomobject]@{ Success=$true; ReasonCode='OK'; Detail=$null }
}

function Get-StageMetadataState {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory=$true)]
        [AllowNull()]
        [AllowEmptyCollection()]
        [byte[]]$Bytes,
        [Parameter(Mandatory=$true)]
        [ValidateNotNullOrEmpty()]
        [string]$RepositoryRoot
    )

    $minimumKeys = @('TOTAL_STAGES','CURRENT_STAGE','CURRENT_KIND','CURRENT_DISCOVERY','LAST_COMPLETED_STAGE')
    $parsed = ConvertFrom-StrictStageMetadataBytes -Bytes $Bytes -RequiredKeys $minimumKeys
    if (-not $parsed.Success) {
        return New-StageMetadataStateResult -Success $false -ReasonCode ('PARSER_' + $parsed.ReasonCode) -Profile 'REJECT_STATE' -Detail ($parsed.Key + ':' + $parsed.LineNumber)
    }

    $values = $parsed.Values
    $stage43Keys = @($values.Keys | Where-Object { $_.StartsWith('STAGE43_', [System.StringComparison]::Ordinal) })
    $currentStage = 0
    $lastCompleted = 0
    if (-not [int]::TryParse($values['CURRENT_STAGE'], [ref]$currentStage) -or
        -not [int]::TryParse($values['LAST_COMPLETED_STAGE'], [ref]$lastCompleted)) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'INVALID_STAGE_POINTER' -Profile 'REJECT_STATE'
    }

    if ($stage43Keys.Count -eq 0) {
        if ($currentStage -lt 42) {
            return New-StageMetadataStateResult -Success $true -ReasonCode 'OK_LEGACY' -Profile 'LEGACY_UNCLASSIFIED' -Values $values
        }
        if ($currentStage -eq 42 -and
            $values['CURRENT_DISCOVERY'] -ceq '27' -and
            $lastCompleted -eq 42 -and
            $values['CURRENT_KIND'] -ceq 'DISCOVERY' -and
            $values.ContainsKey('STAGE42_RUNTIME_VERIFICATION') -and
            $values['STAGE42_RUNTIME_VERIFICATION'] -ceq 'EVIDENCE_ONLY_CONFIRMED') {
            $frozen = Test-FrozenStage42MetadataBytes -CandidateBytes $Bytes -RepositoryRoot $RepositoryRoot
            if ($frozen.Success) {
                return New-StageMetadataStateResult -Success $true -ReasonCode 'OK' -Profile 'RESEARCH_ONLY' -Values $values
            }
            return New-StageMetadataStateResult -Success $false -ReasonCode 'RESEARCH_BASELINE_MISMATCH' -Profile 'REJECT_STATE' -Detail $frozen.ReasonCode
        }
        return New-StageMetadataStateResult -Success $false -ReasonCode 'STAGE43_SCHEMA_REQUIRED' -Profile 'REJECT_STATE'
    }

    if ($currentStage -ne 43) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'STAGE43_KEYS_OUTSIDE_STAGE43' -Profile 'REJECT_STATE'
    }

    if (-not [System.IO.Directory]::Exists($RepositoryRoot)) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'BASELINE_UNAVAILABLE' -Profile 'REJECT_STATE'
    }

    $allowedStage43Keys = @($script:Stage43CoreKeys + $script:Stage43PreflightKeys + $script:Stage43NativeKeys + $script:Stage43SealKeys)
    foreach ($key in $stage43Keys) {
        if ($allowedStage43Keys -cnotcontains $key) {
            return New-StageMetadataStateResult -Success $false -ReasonCode 'UNKNOWN_STAGE43_KEY' -Profile 'REJECT_STATE' -Detail $key
        }
    }

    try {
        if ($null -eq $script:StageMetadataBaselineCache -or
            -not [string]::Equals([string]$script:StageMetadataBaselineCacheRoot, $RepositoryRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
            [byte[]]$baselineBytes = Get-FrozenStage42BlobBytes -RepositoryRoot $RepositoryRoot
            $script:StageMetadataBaselineCache = ConvertFrom-StrictStageMetadataBytes -Bytes $baselineBytes -RequiredKeys @()
            $script:StageMetadataBaselineCacheRoot = $RepositoryRoot
        }
        $baseline = $script:StageMetadataBaselineCache
    } catch {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'BASELINE_UNAVAILABLE' -Profile 'REJECT_STATE' -Detail $_.Exception.GetType().FullName
    }
    if (-not $baseline.Success -or $baseline.Values.Count -ne 728) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'BASELINE_INVALID' -Profile 'REJECT_STATE'
    }

    foreach ($key in $baseline.Values.Keys) {
        if (-not $values.ContainsKey($key)) {
            return New-StageMetadataStateResult -Success $false -ReasonCode 'BASELINE_KEY_MISSING' -Profile 'REJECT_STATE' -Detail $key
        }
        if ($key -ceq 'CURRENT_STAGE') {
            if ($values[$key] -cne '43') {
                return New-StageMetadataStateResult -Success $false -ReasonCode 'INVALID_STAGE43_POINTERS' -Profile 'REJECT_STATE' -Detail $key
            }
        } elseif ($key -ceq 'CURRENT_DISCOVERY') {
            if ($values[$key] -cne '28') {
                return New-StageMetadataStateResult -Success $false -ReasonCode 'INVALID_STAGE43_POINTERS' -Profile 'REJECT_STATE' -Detail $key
            }
        } elseif ($key -ceq 'LAST_COMPLETED_STAGE') {
            if ($values[$key] -cnotin @('42','43')) {
                return New-StageMetadataStateResult -Success $false -ReasonCode 'INVALID_STAGE43_POINTERS' -Profile 'REJECT_STATE' -Detail $key
            }
        } elseif (-not [string]::Equals([string]$values[$key], [string]$baseline.Values[$key], [System.StringComparison]::Ordinal)) {
            return New-StageMetadataStateResult -Success $false -ReasonCode 'BASELINE_VALUE_MISMATCH' -Profile 'REJECT_STATE' -Detail $key
        }
    }

    if ($values.Count -ne ($baseline.Values.Count + $stage43Keys.Count)) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'UNAUTHORIZED_EXTRA_KEY' -Profile 'REJECT_STATE'
    }

    foreach ($key in $script:Stage43CoreKeys) {
        if (-not $values.ContainsKey($key)) {
            return New-StageMetadataStateResult -Success $false -ReasonCode 'STAGE43_CORE_KEY_MISSING' -Profile 'REJECT_STATE' -Detail $key
        }
    }

    $planExact = @{
        STAGE43_DISCOVERY = 'NEIGHBOR_YEAR_GATE_RESPONSE'
        STAGE43_PLANNING_STATUS = 'IMPLEMENTED_PREFLIGHT_VERIFIED'
        STAGE43_PLANNED_CONTEXTS = '2'
        STAGE43_PLANNED_CALC_DAYS = '2'
        STAGE43_PLANNED_GATES_PER_CONTEXT = '4'
        STAGE43_PLANNED_TARGET_OFFSETS = '-1,0,1'
        STAGE43_PLANNED_TARGET_DAYS = '12'
        STAGE43_PLANNED_SEALS = '10'
        STAGE43_PLANNED_ENDPOINTS = '240'
        STAGE43_PLANNED_TARGET_PAIRS = '160'
        STAGE43_PLANNED_SEAL_PAIRS = '216'
        STAGE43_PLANNED_STRUCTURAL_GUARDS = '23'
        STAGE43_PLANNED_ASSERTIONS = '2215'
    }
    $planCheck = Test-Stage43FieldSet -Values $values -Keys $script:Stage43CoreKeys -ExactValues $planExact -Prefix 'STAGE43_PLAN'
    if (-not $planCheck.Success) {
        return New-StageMetadataStateResult -Success $false -ReasonCode $planCheck.ReasonCode -Profile 'REJECT_STATE' -Detail $planCheck.Detail
    }

    $preflightCount = @($stage43Keys | Where-Object { $script:Stage43PreflightKeys -ccontains $_ }).Count
    $nativeCount = @($stage43Keys | Where-Object { $script:Stage43NativeKeys -ccontains $_ }).Count
    $sealCount = @($stage43Keys | Where-Object { $script:Stage43SealKeys -ccontains $_ }).Count

    if ($preflightCount -eq 0) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'INCOMPLETE_PREFLIGHT_EVIDENCE' -Profile 'REJECT_STATE'
    }
    if ($preflightCount -ne $script:Stage43PreflightKeys.Count) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'PARTIAL_PREFLIGHT_EVIDENCE' -Profile 'REJECT_STATE'
    }
    if ($preflightCount -gt 0) {
        $preflightExact = @{
            STAGE43_PREFLIGHT_ASSERTIONS_PASSED = '2215'
            STAGE43_PREFLIGHT_ASSERTIONS_FAILED = '0'
            STAGE43_PREFLIGHT_STAGE30_ASSERTIONS = '96'
            STAGE43_PREFLIGHT_STAGE42_SEAL_RECHECK = 'SEALED_RECHECK_PASS'
            STAGE43_PREFLIGHT_STAGE41_SEAL_RECHECK = 'PASS'
            STAGE43_PREFLIGHT_STAGE40_SEAL_RECHECK = 'PASS'
            STAGE43_PREFLIGHT_CANONICAL_VERIFY = 'SUCCESS'
            STAGE43_PREFLIGHT_STAGE23_FINALIZER_IDEMPOTENCY = 'PASS'
        }
        $preflightPatterns = @{
            STAGE43_PREFLIGHT_CI_RUN = '^[0-9]+$'
            STAGE43_PREFLIGHT_CI_SHA = '^[0-9a-fA-F]{40}$'
            STAGE43_PREFLIGHT_JOBS = '^([1-9][0-9]*)_OF_\1_SUCCESS$'
            STAGE43_PREFLIGHT_RUNTIME = '^(WINDOWS_POWERSHELL_5\.1|5\.1\.[0-9]+(\.[0-9]+)?)$'
            STAGE43_PREFLIGHT_ARTIFACT = '^[0-9]+$'
            STAGE43_PREFLIGHT_ARTIFACT_SHA256 = '^[0-9a-fA-F]{64}$'
            STAGE43_PREFLIGHT_FINALIZER_ARTIFACT = '^[0-9]+$'
            STAGE43_PREFLIGHT_STAGE23_FINALIZER_SHA256 = '^[0-9a-fA-F]{64}$'
        }
        $preflightCheck = Test-Stage43FieldSet -Values $values -Keys $script:Stage43PreflightKeys -ExactValues $preflightExact -Patterns $preflightPatterns -Prefix 'PREFLIGHT'
        if (-not $preflightCheck.Success) {
            return New-StageMetadataStateResult -Success $false -ReasonCode $preflightCheck.ReasonCode -Profile 'REJECT_STATE' -Detail $preflightCheck.Detail
        }
    }

    if ($lastCompleted -eq 42) {
        if ($nativeCount -ne 0 -or $sealCount -ne 0) {
            return New-StageMetadataStateResult -Success $false -ReasonCode 'PREMATURE_NATIVE_OR_SEAL_EVIDENCE' -Profile 'REJECT_STATE'
        }
        $pendingExact = @{
            CURRENT_KIND = 'DISCOVERY'
            CURRENT_PATCH = '14'
            STAGE43_RUNTIME_VERIFICATION = 'PENDING_NATIVE'
            STAGE43_ACTIVATION = 'PENDING_NATIVE'
            STAGE43_NATIVE_ACCEPTANCE = 'NOT_CLAIMED'
            STAGE43_SEAL_COMMIT_NATIVE_RECHECK = 'NOT_RUN'
        }
        foreach ($key in $pendingExact.Keys) {
            if (-not $values.ContainsKey($key) -or $values[$key] -cne $pendingExact[$key]) {
                return New-StageMetadataStateResult -Success $false -ReasonCode 'PENDING_STATUS_MISMATCH' -Profile 'REJECT_STATE' -Detail $key
            }
        }
        return New-StageMetadataStateResult -Success $true -ReasonCode 'OK_SHAPE_ONLY' -Profile 'PENDING_SHAPE_ONLY' -Values $values
    }

    if ($lastCompleted -ne 43) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'INVALID_LAST_COMPLETED_STAGE' -Profile 'REJECT_STATE'
    }
    if ($nativeCount -ne $script:Stage43NativeKeys.Count) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'INCOMPLETE_NATIVE_EVIDENCE' -Profile 'REJECT_STATE'
    }

    $nativeExact = @{
        STAGE43_NATIVE_IMPLEMENTATION_ACCEPTED = 'YES'
        STAGE43_NATIVE_ASSERTIONS_PASSED = '2215'
        STAGE43_NATIVE_ASSERTIONS_FAILED = '0'
        STAGE43_NATIVE_ENDPOINTS = '240'
        STAGE43_NATIVE_TARGET_PAIRS = '160'
        STAGE43_NATIVE_SEAL_PAIRS = '216'
        STAGE43_NATIVE_STRUCTURAL_GUARDS = '23'
        STAGE43_NATIVE_STAGE42_SEAL_RECHECK = 'SEALED_RECHECK_PASS'
        STAGE43_NATIVE_STAGE41_SEAL_RECHECK = 'PASS'
        STAGE43_NATIVE_STAGE40_SEAL_RECHECK = 'PASS'
        STAGE43_NATIVE_STAGE30_ASSERTIONS = '96'
        STAGE43_NATIVE_STAGE23_FINALIZER_IDEMPOTENCY = 'PASS'
        STAGE43_NATIVE_VERIFY = 'SUCCESS'
        STAGE43_RUNTIME_VERIFICATION = 'EVIDENCE_ONLY_CONFIRMED'
        STAGE43_ACTIVATION = 'EVIDENCE_ONLY_CONFIRMED'
        STAGE43_NATIVE_ACCEPTANCE = 'IMPLEMENTING_SHA_ACCEPTED'
    }
    $nativePatterns = @{
        STAGE43_NATIVE_CI_SHA = '^[0-9a-fA-F]{40}$'
        STAGE43_NATIVE_CI_RUN = '^[0-9]+$'
        STAGE43_NATIVE_JOBS = '^([1-9][0-9]*)_OF_\1_SUCCESS$'
        STAGE43_NATIVE_RUNTIME = '^5\.1\.[0-9]+(\.[0-9]+)?$'
        STAGE43_NATIVE_JOB = '^[0-9]+$'
        STAGE43_NATIVE_ARTIFACT = '^[0-9]+$'
        STAGE43_NATIVE_ARTIFACT_SHA256 = '^[0-9a-fA-F]{64}$'
        STAGE43_NATIVE_STAGE23_FINALIZER_SHA256 = '^[0-9a-fA-F]{64}$'
        STAGE43_NATIVE_STAGE23_FINALIZER_ARTIFACT = '^[0-9]+$'
    }
    $nativeCheck = Test-Stage43FieldSet -Values $values -Keys $script:Stage43NativeKeys -ExactValues $nativeExact -Patterns $nativePatterns -Prefix 'NATIVE'
    if (-not $nativeCheck.Success) {
        return New-StageMetadataStateResult -Success $false -ReasonCode $nativeCheck.ReasonCode -Profile 'REJECT_STATE' -Detail $nativeCheck.Detail
    }
    if ($values['STAGE43_NATIVE_CI_SHA'] -ieq $values['STAGE43_PREFLIGHT_CI_SHA'] -or
        $values['STAGE43_NATIVE_CI_RUN'] -ceq $values['STAGE43_PREFLIGHT_CI_RUN']) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'NATIVE_NOT_DISTINCT_FROM_PREFLIGHT' -Profile 'REJECT_STATE'
    }

    if ($sealCount -eq 0) {
        if ($values['STAGE43_SEAL_COMMIT_NATIVE_RECHECK'] -cne 'PENDING_NEW_SHA') {
            return New-StageMetadataStateResult -Success $false -ReasonCode 'SEAL_STATUS_MISMATCH' -Profile 'REJECT_STATE'
        }
        return New-StageMetadataStateResult -Success $true -ReasonCode 'OK_SHAPE_ONLY' -Profile 'IMPLEMENTING_SHA_SHAPE_ONLY' -Values $values
    }
    if ($sealCount -ne $script:Stage43SealKeys.Count) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'PARTIAL_SEAL_EVIDENCE' -Profile 'REJECT_STATE'
    }

    $sealExact = @{
        STAGE43_SEAL_CI_STAGE43_ASSERTIONS = '2215'
        STAGE43_SEAL_CI_STAGE42_ASSERTIONS = '1657'
        STAGE43_SEAL_CI_STAGE41_ASSERTIONS = '481'
        STAGE43_SEAL_CI_STAGE40_ASSERTIONS = '425'
        STAGE43_SEAL_CI_STAGE30_ASSERTIONS = '96'
        STAGE43_SEAL_CI_FINALIZER_IDEMPOTENCY = 'PASS'
        STAGE43_SEAL_CI_VERIFY = 'SUCCESS'
    }
    $sealPatterns = @{
        STAGE43_SEAL_CI_RUN = '^[0-9]+$'
        STAGE43_SEAL_CI_SHA = '^[0-9a-fA-F]{40}$'
        STAGE43_SEAL_CI_JOBS = '^([1-9][0-9]*)_OF_\1_SUCCESS$'
        STAGE43_SEAL_CI_ARTIFACT = '^[0-9]+$'
        STAGE43_SEAL_CI_FINALIZER_ARTIFACT = '^[0-9]+$'
        STAGE43_SEAL_CI_FINALIZER_SHA256 = '^[0-9a-fA-F]{64}$'
    }
    $sealCheck = Test-Stage43FieldSet -Values $values -Keys $script:Stage43SealKeys -ExactValues $sealExact -Patterns $sealPatterns -Prefix 'SEAL'
    if (-not $sealCheck.Success) {
        return New-StageMetadataStateResult -Success $false -ReasonCode $sealCheck.ReasonCode -Profile 'REJECT_STATE' -Detail $sealCheck.Detail
    }
    if ($values['STAGE43_SEAL_COMMIT_NATIVE_RECHECK'] -cne 'PASS') {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'SEAL_STATUS_MISMATCH' -Profile 'REJECT_STATE'
    }
    if ($values['STAGE43_SEAL_CI_SHA'] -ieq $values['STAGE43_NATIVE_CI_SHA'] -or
        $values['STAGE43_SEAL_CI_SHA'] -ieq $values['STAGE43_PREFLIGHT_CI_SHA'] -or
        $values['STAGE43_SEAL_CI_RUN'] -ceq $values['STAGE43_NATIVE_CI_RUN'] -or
        $values['STAGE43_SEAL_CI_RUN'] -ceq $values['STAGE43_PREFLIGHT_CI_RUN']) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'SEAL_NOT_DISTINCT_FROM_PRIOR_SHA' -Profile 'REJECT_STATE'
    }
    return New-StageMetadataStateResult -Success $true -ReasonCode 'OK_SHAPE_ONLY' -Profile 'SEALED_SHAPE_ONLY' -Values $values
}

# Stage45 ancestor-only bridge. The raw Stage44 classifier is not relaxed.
# Complete exact-byte digests only; routing never asserts lifecycle acceptance.
function Get-Stage45MetadataRoute {
    param([Parameter(Mandatory=$true)][AllowEmptyCollection()][byte[]]$Bytes)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { $digest = [BitConverter]::ToString($sha.ComputeHash($Bytes)).Replace('-','').ToLowerInvariant() }
    finally { $sha.Dispose() }
    switch -CaseSensitive ($digest) {
        '0d2d139811849348943aa14019e5a80256dbd49a690c2ae6773b11e8457f8f05' { return 'PRODUCTION_READINESS_CANDIDATE' }
        'a6303ab5cda58b573889d0a6edcf0e20605caa3df317fcfb54b24c7126b08c10' { return 'PENDING_NATIVE_CANDIDATE' }
        '5c5f1abbc1f435d6c9a9e5cbc0414fb98846e31d8e6642cc3e4cd01a66653025' { return 'IMPLEMENTING_SEAL_CANDIDATE' }
        '436a33e82c432bf23f983a11d08de995fa899012756379709c68d3b15fdf4e5b' { return 'SEALED_RECHECK_CANDIDATE' }
        default { return 'REJECT_STATE' }
    }
}
function Get-Stage45AncestorMetadataBytes {
    param([Parameter(Mandatory=$true)][AllowEmptyCollection()][byte[]]$Bytes)
    # Sa Stage46, i-project muna ang eksaktong Stage45 bytes bago kunin ang Stage44 view.
    # Pinananatili nito ang backward compatibility ng Stage24-30 predecessor tests.
    if ((Get-Stage46MetadataRoute -Bytes $Bytes) -cin @('RESEARCH_PREFLIGHT','EVIDENCE_ONLY_CANDIDATE','SEAL_PENDING_CANDIDATE','SEALED_RECHECK_CANDIDATE')) {
        [byte[]]$stage45Bytes = Get-Stage46AncestorMetadataBytes -Bytes $Bytes
        return Get-Stage45AncestorMetadataBytes -Bytes $stage45Bytes
    }
    $route = Get-Stage45MetadataRoute -Bytes $Bytes
    if ($route -cnotin @('PENDING_NATIVE_CANDIDATE','IMPLEMENTING_SEAL_CANDIDATE','SEALED_RECHECK_CANDIDATE')) {
        throw 'STAGE45_PROJECTION_REQUIRES_EXACT_STAGE45_ROUTE'
    }
    $utf8 = [Text.UTF8Encoding]::new($false,$true)
    $text = $utf8.GetString($Bytes)
    $suffixStart = $text.IndexOf("`nSTAGE45_DISCOVERY=SECOND_NEIGHBOR_YEAR5000_GATE_INTERACTION`n",[StringComparison]::Ordinal)
    if ($suffixStart -lt 0) { throw 'STAGE45_PROJECTION_SUFFIX_MISMATCH' }
    $projected = $text.Substring(0,$suffixStart).Replace("CURRENT_STAGE=45`n","CURRENT_STAGE=44`n").Replace("CURRENT_DISCOVERY=30`n","CURRENT_DISCOVERY=29`n")
    if ($route -cin @('IMPLEMENTING_SEAL_CANDIDATE','SEALED_RECHECK_CANDIDATE')) {
        $projected = $projected.Replace("LAST_COMPLETED_STAGE=45`n","LAST_COMPLETED_STAGE=44`n")
    }
    [byte[]]$result = $utf8.GetBytes($projected)
    if ((Get-Stage45MetadataRoute -Bytes $result) -cne 'PRODUCTION_READINESS_CANDIDATE') {
        throw 'STAGE45_PROJECTION_FROZEN_DIGEST_MISMATCH'
    }
    return ,$result
}


# Stage46 exact route: ang metadata ay projection ng eksaktong selyadong Stage45.
# Tinatanggap lamang ang buong nakapirming suffix; walang pagluwag sa Stage45 classifier.
function Get-Stage46MetadataSuffixLines {
    return @(
        'STAGE46_DISCOVERY=THIRD_NEIGHBOR_YEAR5000_GATE_INTERACTION',
        'STAGE46_PLANNING_STATUS=CONTRACT_OPEN',
        'STAGE46_PLANNED_CALC_DAYS=6',
        'STAGE46_PLANNED_GATES_PER_CONTEXT=4',
        'STAGE46_PLANNED_TARGET_OFFSETS=-5,-4,4,5',
        'STAGE46_PLANNED_TARGET_DAYS=16',
        'STAGE46_PLANNED_SEALS=10',
        'STAGE46_PLANNED_ENDPOINTS=960',
        'STAGE46_PLANNED_RECTANGLES=480',
        'STAGE46_PLANNED_STRUCTURAL_GUARDS=67',
        'STAGE46_PLANNED_SOURCE_CONTEXTS=96',
        'STAGE46_PLANNED_ORACLE_CONTEXTS=96',
        'STAGE46_PLANNED_SHORT_RANK_CASES=3840',
        'STAGE46_PLANNED_WIDE_RANK_CASES=3840',
        'STAGE46_PLANNED_ASSERTIONS=45187',
        'STAGE46_RUNTIME_VERIFICATION=NOT_RUN',
        'STAGE46_ACTIVATION=NOT_ACTIVATED',
        'STAGE46_NATIVE_ACCEPTANCE=NOT_CLAIMED',
        'STAGE46_SEAL_COMMIT_NATIVE_RECHECK=NOT_RUN'
    )
}
function Get-Stage46ResearchAncestorMetadataBytes {
    param([Parameter(Mandatory=$true)][AllowEmptyCollection()][byte[]]$Bytes)
    $utf8 = [Text.UTF8Encoding]::new($false,$true)
    $text = $utf8.GetString($Bytes)
    $crlf = ([string][char]13) + ([string][char]10)
    $lf = [string][char]10
    if ($text.Contains([char]13)) {
        $text = $text.Replace($crlf,$lf)
        if ($text.Contains([char]13)) { throw 'STAGE46_MIXED_OR_INVALID_LINE_ENDINGS' }
    }
    $marker = 'STAGE46_DISCOVERY=THIRD_NEIGHBOR_YEAR5000_GATE_INTERACTION'
    $suffixStart = $text.IndexOf($marker,[StringComparison]::Ordinal)
    if ($suffixStart -lt 0 -or $text.LastIndexOf($marker,[StringComparison]::Ordinal) -ne $suffixStart) {
        throw 'STAGE46_SUFFIX_MISSING_OR_DUPLICATED'
    }
    if ($suffixStart -gt 0 -and $text[$suffixStart-1] -ne [char]10) {
        throw 'STAGE46_SUFFIX_NOT_LINE_ALIGNED'
    }
    $expectedSuffix = (Get-Stage46MetadataSuffixLines) -join ([string][char]10)
    $expectedSuffix += [string][char]10
    $actualSuffix = $text.Substring($suffixStart)
    if ($actualSuffix -cne $expectedSuffix) { throw 'STAGE46_SUFFIX_NOT_EXACT' }
    $prefix = $text.Substring(0,$suffixStart)
    $prefixLines = $prefix.Split([char]10)
    if (@($prefixLines | Where-Object { $_ -ceq 'CURRENT_STAGE=46' }).Count -ne 1 -or
        @($prefixLines | Where-Object { $_ -ceq 'CURRENT_DISCOVERY=31' }).Count -ne 1 -or
        @($prefixLines | Where-Object { $_ -ceq 'LAST_COMPLETED_STAGE=45' }).Count -ne 1) {
        throw 'STAGE46_POINTERS_OR_LAST_COMPLETED_STAGE_INVALID'
    }
    $lf = [string][char]10
    $projectedText = $prefix.Replace(('CURRENT_STAGE=46' + $lf),('CURRENT_STAGE=45' + $lf)).Replace(('CURRENT_DISCOVERY=31' + $lf),('CURRENT_DISCOVERY=30' + $lf))
    [byte[]]$projected = $utf8.GetBytes($projectedText)
    if ((Get-Stage45MetadataRoute -Bytes $projected) -cne 'SEALED_RECHECK_CANDIDATE') {
        throw 'STAGE46_STAGE45_SEALED_ANCESTOR_MISMATCH'
    }
    return ,$projected
}
# Hiwalay na kandidato ng G3: eksaktong nakapirming LF bytes lamang.
# Ang digest ay hindi patunay ng pagtanggap o activation.
function Get-Stage46CandidateAncestorMetadataBytes {
    param([Parameter(Mandatory=$true)][AllowEmptyCollection()][byte[]]$Bytes)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { $digest = [BitConverter]::ToString($sha.ComputeHash($Bytes)).Replace('-','').ToLowerInvariant() }
    finally { $sha.Dispose() }
    if ($digest -cne 'e48272ebbf771ba3af027adf48cdba7e4448c36867d3bd8e123249d7cf9958d4') {
        throw 'STAGE46_CANDIDATE_FROZEN_DIGEST_MISMATCH'
    }
    $utf8 = [Text.UTF8Encoding]::new($false,$true)
    $text = $utf8.GetString($Bytes)
    $lf = [string][char]10
    $marker = 'STAGE46_G2_OWNER_DECISION=2026-12-11_A_EVIDENCE_ONLY' + $lf
    $start = $text.IndexOf($marker,[StringComparison]::Ordinal)
    if ($start -lt 1 -or $text[$start-1] -ne [char]10 -or $text.LastIndexOf($marker,[StringComparison]::Ordinal) -ne $start) {
        throw 'STAGE46_CANDIDATE_SUFFIX_MISMATCH'
    }
    $research = $text.Substring(0,$start).Replace(('STAGE46_PLANNING_STATUS=EVIDENCE_ONLY_CANDIDATE' + $lf),('STAGE46_PLANNING_STATUS=CONTRACT_OPEN' + $lf)).Replace(('STAGE46_RUNTIME_VERIFICATION=RESEARCH_PREFLIGHT_VERIFIED' + $lf),('STAGE46_RUNTIME_VERIFICATION=NOT_RUN' + $lf))
    [byte[]]$researchBytes = $utf8.GetBytes($research)
    [byte[]]$ancestor = Get-Stage46ResearchAncestorMetadataBytes -Bytes $researchBytes
    return ,$ancestor
}
# Kandidato sa G4: eksaktong nakapirming resibo at profile, hindi pinal na pagtanggap.
function Get-Stage46SealPendingAncestorMetadataBytes {
    param([Parameter(Mandatory=$true)][AllowEmptyCollection()][byte[]]$Bytes)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { $digest = [BitConverter]::ToString($sha.ComputeHash($Bytes)).Replace('-','').ToLowerInvariant() }
    finally { $sha.Dispose() }
    if ($digest -cne 'e6ab09fbadd59af73902d0134b6992b541cfb1fcff6a73b168ef083f1a649502') {
        throw 'STAGE46_SEAL_PENDING_FROZEN_DIGEST_MISMATCH'
    }
    $utf8 = [Text.UTF8Encoding]::new($false,$true)
    $text = $utf8.GetString($Bytes)
    $lf = [string][char]10
    $marker = 'STAGE46_G3_RECEIPT_SHA256=1ea7b6b670f49b8d2dc6104dab6075f21e20cb700ead572abe08267bdf6ba050' + $lf
    $start = $text.IndexOf($marker,[StringComparison]::Ordinal)
    if ($start -lt 1 -or $text[$start-1] -ne [char]10 -or $text.LastIndexOf($marker,[StringComparison]::Ordinal) -ne $start) {
        throw 'STAGE46_SEAL_PENDING_SUFFIX_MISMATCH'
    }
    $candidate = $text.Substring(0,$start)
    $old = 'STAGE46_PLANNING_STATUS=IMPLEMENTED_PREFLIGHT_VERIFIED' + $lf
    $new = 'STAGE46_PLANNING_STATUS=EVIDENCE_ONLY_CANDIDATE' + $lf
    if ($candidate.IndexOf($old,[StringComparison]::Ordinal) -lt 0 -or $candidate.IndexOf($old,[StringComparison]::Ordinal) -ne $candidate.LastIndexOf($old,[StringComparison]::Ordinal)) { throw 'STAGE46_SEAL_PENDING_PROJECTION_MISMATCH' }
    $candidate = $candidate.Replace($old,$new)
    $old = 'STAGE46_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED' + $lf
    $new = 'STAGE46_RUNTIME_VERIFICATION=RESEARCH_PREFLIGHT_VERIFIED' + $lf
    if ($candidate.IndexOf($old,[StringComparison]::Ordinal) -lt 0 -or $candidate.IndexOf($old,[StringComparison]::Ordinal) -ne $candidate.LastIndexOf($old,[StringComparison]::Ordinal)) { throw 'STAGE46_SEAL_PENDING_PROJECTION_MISMATCH' }
    $candidate = $candidate.Replace($old,$new)
    $old = 'STAGE46_G3_CANDIDATE_REGRESSION=PASS' + $lf
    $new = 'STAGE46_G3_CANDIDATE_REGRESSION=PENDING_NEW_SHA' + $lf
    if ($candidate.IndexOf($old,[StringComparison]::Ordinal) -lt 0 -or $candidate.IndexOf($old,[StringComparison]::Ordinal) -ne $candidate.LastIndexOf($old,[StringComparison]::Ordinal)) { throw 'STAGE46_SEAL_PENDING_PROJECTION_MISMATCH' }
    $candidate = $candidate.Replace($old,$new)
    $old = 'STAGE46_ACTIVATION=EVIDENCE_ONLY_CONFIRMED' + $lf
    $new = 'STAGE46_ACTIVATION=NOT_ACTIVATED' + $lf
    if ($candidate.IndexOf($old,[StringComparison]::Ordinal) -lt 0 -or $candidate.IndexOf($old,[StringComparison]::Ordinal) -ne $candidate.LastIndexOf($old,[StringComparison]::Ordinal)) { throw 'STAGE46_SEAL_PENDING_PROJECTION_MISMATCH' }
    $candidate = $candidate.Replace($old,$new)
    $old = 'STAGE46_NATIVE_ACCEPTANCE=IMPLEMENTING_SHA_ACCEPTED' + $lf
    $new = 'STAGE46_NATIVE_ACCEPTANCE=NOT_CLAIMED' + $lf
    if ($candidate.IndexOf($old,[StringComparison]::Ordinal) -lt 0 -or $candidate.IndexOf($old,[StringComparison]::Ordinal) -ne $candidate.LastIndexOf($old,[StringComparison]::Ordinal)) { throw 'STAGE46_SEAL_PENDING_PROJECTION_MISMATCH' }
    $candidate = $candidate.Replace($old,$new)
    $old = 'STAGE46_SEAL_COMMIT_NATIVE_RECHECK=PENDING_NEW_SHA' + $lf
    $new = 'STAGE46_SEAL_COMMIT_NATIVE_RECHECK=NOT_RUN' + $lf
    if ($candidate.IndexOf($old,[StringComparison]::Ordinal) -lt 0 -or $candidate.IndexOf($old,[StringComparison]::Ordinal) -ne $candidate.LastIndexOf($old,[StringComparison]::Ordinal)) { throw 'STAGE46_SEAL_PENDING_PROJECTION_MISMATCH' }
    $candidate = $candidate.Replace($old,$new)
    [byte[]]$candidateBytes = $utf8.GetBytes($candidate)
    [byte[]]$ancestor = Get-Stage46CandidateAncestorMetadataBytes -Bytes $candidateBytes
    return ,$ancestor
}
# Tanging ang mga byte ng pinal na selyo ang maaaring ibalik sa nakapirming G4.
function Get-Stage46PendingBytesFromSeal {
    param([Parameter(Mandatory=$true)][AllowEmptyCollection()][byte[]]$Bytes)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { $digest = [BitConverter]::ToString($sha.ComputeHash($Bytes)).Replace('-','').ToLowerInvariant() }
    finally { $sha.Dispose() }
    if ($digest -cne '62907b0c3f87910a0af46274d316b9e594b13f419c2856590780454aba6a3d2e') { throw 'STAGE46_SEALED_FROZEN_DIGEST_MISMATCH' }
    $utf8 = [Text.UTF8Encoding]::new($false,$true)
    $text = $utf8.GetString($Bytes)
    $lf = [string][char]10
    $marker = 'STAGE46_G4_RECEIPT_SHA256=ff2ece03761fdda8bd19bf8a72adcf134c1ef17ed911bc0dceb35e01ed8c22a7' + $lf
    $start = $text.IndexOf($marker,[StringComparison]::Ordinal)
    if ($start -lt 1 -or $text[$start-1] -ne [char]10 -or $text.LastIndexOf($marker,[StringComparison]::Ordinal) -ne $start) {
        throw 'STAGE46_SEALED_SUFFIX_MISMATCH'
    }
    $pending = $text.Substring(0,$start)
    $pending = $pending.Replace(('LAST_COMPLETED_STAGE=46' + $lf),('LAST_COMPLETED_STAGE=45' + $lf))
    $pending = $pending.Replace(('STAGE46_SEAL_COMMIT_NATIVE_RECHECK=PASS' + $lf),('STAGE46_SEAL_COMMIT_NATIVE_RECHECK=PENDING_NEW_SHA' + $lf))
    [byte[]]$pendingBytes = $utf8.GetBytes($pending)
    return ,$pendingBytes
}
function Get-Stage46SealedAncestorMetadataBytes {
    param([Parameter(Mandatory=$true)][AllowEmptyCollection()][byte[]]$Bytes)
    [byte[]]$pending = Get-Stage46PendingBytesFromSeal -Bytes $Bytes
    [byte[]]$ancestor = Get-Stage46SealPendingAncestorMetadataBytes -Bytes $pending
    return ,$ancestor
}
function Get-Stage46MetadataRoute {
    param([Parameter(Mandatory=$true)][AllowEmptyCollection()][byte[]]$Bytes)
    try {
        $null = Get-Stage46ResearchAncestorMetadataBytes -Bytes $Bytes
        return 'RESEARCH_PREFLIGHT'
    } catch {}
    try {
        $null = Get-Stage46CandidateAncestorMetadataBytes -Bytes $Bytes
        return 'EVIDENCE_ONLY_CANDIDATE'
    } catch {}
    try {
        $null = Get-Stage46SealPendingAncestorMetadataBytes -Bytes $Bytes
        return 'SEAL_PENDING_CANDIDATE'
    } catch {}
    try {
        $null = Get-Stage46SealedAncestorMetadataBytes -Bytes $Bytes
        return 'SEALED_RECHECK_CANDIDATE'
    } catch {
        return 'REJECT_STATE'
    }
}
function Get-Stage46AncestorMetadataBytes {
    param([Parameter(Mandatory=$true)][AllowEmptyCollection()][byte[]]$Bytes)
    $route = Get-Stage46MetadataRoute -Bytes $Bytes
    switch -CaseSensitive ($route) {
        'RESEARCH_PREFLIGHT' {
            [byte[]]$result = Get-Stage46ResearchAncestorMetadataBytes -Bytes $Bytes
            return ,$result
        }
        'EVIDENCE_ONLY_CANDIDATE' {
            [byte[]]$result = Get-Stage46CandidateAncestorMetadataBytes -Bytes $Bytes
            return ,$result
        }
        'SEAL_PENDING_CANDIDATE' {
            [byte[]]$result = Get-Stage46SealPendingAncestorMetadataBytes -Bytes $Bytes
            return ,$result
        }
        'SEALED_RECHECK_CANDIDATE' {
            [byte[]]$result = Get-Stage46SealedAncestorMetadataBytes -Bytes $Bytes
            return ,$result
        }
        default { throw 'STAGE46_PROJECTION_REQUIRES_EXACT_ROUTE' }
    }
}

# Stage44 is classified independently; predecessor consumers see only the frozen
# Stage43 map. Shape compatibility must not be interpreted as Stage44 acceptance.
function Get-Stage43PredecessorCompatibilityState {
    [CmdletBinding()]
    param([Parameter(Mandatory=$true)][AllowNull()][AllowEmptyCollection()][byte[]]$Bytes,
          [Parameter(Mandatory=$true)][string]$RepositoryRoot)

    # Unang i-project ang eksaktong Stage46 open-research state sa selyadong Stage45.
    $stage46Route = 'REJECT_STATE'
    if ($null -ne $Bytes) { $stage46Route = Get-Stage46MetadataRoute -Bytes $Bytes }
    if ($stage46Route -cin @('RESEARCH_PREFLIGHT','EVIDENCE_ONLY_CANDIDATE','SEAL_PENDING_CANDIDATE','SEALED_RECHECK_CANDIDATE')) {
        [byte[]]$stage45Bytes = Get-Stage46AncestorMetadataBytes -Bytes $Bytes
        $ancestor = Get-Stage43PredecessorCompatibilityState -Bytes $stage45Bytes -RepositoryRoot $RepositoryRoot
        if (-not $ancestor.Success -or $ancestor.Profile -cne 'SEALED_SHAPE_ONLY' -or
            $ancestor.Stage44Profile -cne 'STAGE44_SEALED_SHAPE_ONLY' -or
            $ancestor.Stage45Profile -cne 'SEALED_EXACT_ANCESTOR_ONLY') {
            return New-StageMetadataStateResult -Success $false -ReasonCode 'STAGE46_INVALID_STAGE45_ANCESTOR' -Profile 'REJECT_STATE'
        }
        $ancestor | Add-Member -NotePropertyName Stage46Profile -NotePropertyValue ($stage46Route + '_ANCESTOR_ONLY')
        return $ancestor
    }

    # Tanging eksaktong pending, implementing o sealed na Stage45 bytes ang maaaring i-project para sa mga consumer ng ninuno.
    $stage45Route = 'REJECT_STATE'
    if ($null -ne $Bytes) { $stage45Route = Get-Stage45MetadataRoute -Bytes $Bytes }
    if ($stage45Route -cin @('PENDING_NATIVE_CANDIDATE','IMPLEMENTING_SEAL_CANDIDATE','SEALED_RECHECK_CANDIDATE')) {
        [byte[]]$ancestorBytes = Get-Stage45AncestorMetadataBytes -Bytes $Bytes
        $ancestor = Get-Stage43PredecessorCompatibilityState -Bytes $ancestorBytes -RepositoryRoot $RepositoryRoot
        if (-not $ancestor.Success -or $ancestor.Profile -cne 'SEALED_SHAPE_ONLY' -or
            $ancestor.Stage44Profile -cne 'STAGE44_SEALED_SHAPE_ONLY') {
            return New-StageMetadataStateResult -Success $false -ReasonCode 'STAGE45_INVALID_ANCESTOR' -Profile 'REJECT_STATE'
        }
        $stage45Profile = 'PENDING_NATIVE_EXACT_ANCESTOR_ONLY'
        if ($stage45Route -ceq 'IMPLEMENTING_SEAL_CANDIDATE') { $stage45Profile = 'IMPLEMENTING_EXACT_ANCESTOR_ONLY' }
        if ($stage45Route -ceq 'SEALED_RECHECK_CANDIDATE') { $stage45Profile = 'SEALED_EXACT_ANCESTOR_ONLY' }
        $ancestor | Add-Member -NotePropertyName Stage45Profile -NotePropertyValue $stage45Profile
        return $ancestor
    }
    $parsed = ConvertFrom-StrictStageMetadataBytes -Bytes $Bytes -RequiredKeys @('CURRENT_STAGE')
    if (-not $parsed.Success) {
        return Get-StageMetadataState -Bytes $Bytes -RepositoryRoot $RepositoryRoot
    }
    if ($parsed.Values['CURRENT_STAGE'] -ceq '46' -or @($parsed.Values.Keys | Where-Object { $_.StartsWith('STAGE46_',[StringComparison]::Ordinal) }).Count -gt 0) {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'STAGE46_EXACT_ROUTE_REQUIRED' -Profile 'REJECT_STATE'
    }
    $has44 = $parsed.Values['CURRENT_STAGE'] -ceq '44'
    foreach ($key in $parsed.Values.Keys) {
        if ($key.StartsWith('STAGE44_', [StringComparison]::Ordinal)) { $has44 = $true; break }
    }
    if (-not $has44) {
        return Get-StageMetadataState -Bytes $Bytes -RepositoryRoot $RepositoryRoot
    }
    $next = Get-Stage44MetadataState -Bytes $Bytes -RepositoryRoot $RepositoryRoot
    if (-not $next.Success) {
        return New-StageMetadataStateResult -Success $false -ReasonCode ('STAGE44_' + $next.ReasonCode) -Profile 'REJECT_STATE'
    }
    [byte[]]$frozen43 = Get-Stage44FrozenBytes -RepositoryRoot $RepositoryRoot
    $predecessor = Get-StageMetadataState -Bytes $frozen43 -RepositoryRoot $RepositoryRoot
    if (-not $predecessor.Success -or $predecessor.Profile -cne 'SEALED_SHAPE_ONLY') {
        return New-StageMetadataStateResult -Success $false -ReasonCode 'STAGE44_INVALID_PREDECESSOR' -Profile 'REJECT_STATE'
    }
    $predecessor | Add-Member -NotePropertyName Stage44Profile -NotePropertyValue $next.Profile
    return $predecessor
}

function Assert-Stage43MetadataCompatibility {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory=$true)]
        [ValidateNotNullOrEmpty()]
        [string]$RepositoryRoot
    )
    $path = Join-Path $RepositoryRoot 'DEVELOPMENT_STAGE.md'
    try {
        [byte[]]$bytes = [System.IO.File]::ReadAllBytes($path)
    } catch {
        throw ('STAGE_METADATA_READ_FAILED: ' + $_.Exception.GetType().FullName)
    }
    $state = Get-Stage43PredecessorCompatibilityState -Bytes $bytes -RepositoryRoot $RepositoryRoot
    if (-not $state.Success) {
        throw ('STAGE_METADATA_STATE_REJECTED: ' + $state.ReasonCode + ':' + $state.Detail)
    }
    return $state
}

# One snapshot, validated lifecycle and exact frozen content in either supported checkout representation.
function Assert-Stage44PreflightMetadata {
    param([Parameter(Mandatory=$true)][AllowEmptyCollection()][byte[]]$Bytes,
          [Parameter(Mandatory=$true)][string]$RepositoryRoot)
    $state = Get-Stage43PredecessorCompatibilityState -Bytes $Bytes -RepositoryRoot $RepositoryRoot
    if (-not $state.Success -or $state.Profile -cne 'SEALED_SHAPE_ONLY') {
        throw 'Stage44 preflight requires sealed Stage43 shape'
    }
    if ($null -ne $state.PSObject.Properties['Stage44Profile']) {
        throw 'Stage44 phase-specific execution is not wired; preflight entry point refuses activated metadata'
    }
    [byte[]]$frozen = Get-Stage44FrozenBytes -RepositoryRoot $RepositoryRoot
    $actual = [Convert]::ToBase64String($Bytes)
    if ($actual -ceq [Convert]::ToBase64String($frozen)) { return }
    # Git's Windows checkout may expand every LF to CRLF. Permit exactly that
    # transformation of the hash-verified LF blob, not arbitrary normalization.
    $utf8 = [Text.UTF8Encoding]::new($false,$true)
    $text = $utf8.GetString($frozen)
    if ($text.Contains([string][char]13)) { throw 'Stage44 frozen metadata must be LF for checkout conversion' }
    [byte[]]$windows = $utf8.GetBytes($text.Replace([string][char]10,([string][char]13+[char]10)))
    if ($actual -cne [Convert]::ToBase64String($windows)) {
        throw 'Stage44 preflight requires frozen Stage43 metadata bytes (LF or uniform CRLF checkout)'
    }
}

# Candidate routes are not evidence acceptance. No route is emitted for invalid input.
function Get-Stage44ExecutionRoute {
    param([Parameter(Mandatory=$true)][AllowEmptyCollection()][byte[]]$Bytes,
          [Parameter(Mandatory=$true)][string]$RepositoryRoot)
    $state = Get-Stage43PredecessorCompatibilityState -Bytes $Bytes -RepositoryRoot $RepositoryRoot
    if (-not $state.Success -or $state.Profile -cne 'SEALED_SHAPE_ONLY') {
        throw 'Stage44 routing requires a valid sealed predecessor'
    }
    if ($null -eq $state.PSObject.Properties['Stage44Profile']) {
        Assert-Stage44PreflightMetadata -Bytes $Bytes -RepositoryRoot $RepositoryRoot
        return 'RESEARCH_PREFLIGHT'
    }
    switch -CaseSensitive ($state.Stage44Profile) {
        'STAGE44_PENDING_SHAPE_ONLY' { return 'IMPLEMENTATION_CANDIDATE' }
        'STAGE44_IMPLEMENTING_SHAPE_ONLY' { return 'NATIVE_EVIDENCE_CANDIDATE' }
        'STAGE44_SEALED_SHAPE_ONLY' { return 'SEAL_RECHECK_CANDIDATE' }
        default { throw 'Unknown Stage44 execution profile' }
    }
}

# Result labels describe numerical completion only, never lifecycle acceptance.
# Call only after the numerical count gate and route authorization have succeeded.
function Get-Stage44NumericalCompletionLines {
    param([Parameter(Mandatory=$true)][AllowEmptyString()][string]$Route)
    switch -CaseSensitive ($Route) {
        'RESEARCH_PREFLIGHT' {
            return @('STAGE44_PREFLIGHT=BOUNDED_ORACLE_PASS','STAGE44_ACTIVATION=NOT_ACTIVATED')
        }
        'IMPLEMENTATION_CANDIDATE' {
            return @('STAGE44_CANDIDATE_PHASE=IMPLEMENTATION_CANDIDATE','STAGE44_CANDIDATE_NUMERICAL_RESULT=BOUNDED_ORACLE_PASS','STAGE44_CANDIDATE_ACCEPTANCE=NOT_CLAIMED')
        }
        'NATIVE_EVIDENCE_CANDIDATE' {
            return @('STAGE44_CANDIDATE_PHASE=NATIVE_EVIDENCE_CANDIDATE','STAGE44_CANDIDATE_NUMERICAL_RESULT=BOUNDED_ORACLE_PASS','STAGE44_CANDIDATE_ACCEPTANCE=NOT_CLAIMED')
        }
        'SEAL_RECHECK_CANDIDATE' {
            return @('STAGE44_CANDIDATE_PHASE=SEAL_RECHECK_CANDIDATE','STAGE44_CANDIDATE_NUMERICAL_RESULT=BOUNDED_ORACLE_PASS','STAGE44_CANDIDATE_ACCEPTANCE=NOT_CLAIMED')
        }
        default { throw 'Unknown Stage44 numerical completion route' }
    }
}
