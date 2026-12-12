[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('\A[0-9a-f]{40}\z')][string]$ExpectedHead,
    [Parameter(Mandatory=$true)][ValidatePattern('\A[1-9][0-9]*\z')][string]$RunId,
    [Parameter(Mandatory=$true)][ValidateSet('success')][string]$Stage45PredecessorRecheck,
    [Parameter(Mandatory=$true)][ValidateSet('success')][string]$WindowsNativeBaseline
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
. (Join-Path $root 'src/StageMetadataState.ps1')
$head = ((& git -C $root rev-parse HEAD) -join '').Trim()
if ($LASTEXITCODE -ne 0 -or $head -cne $ExpectedHead) { throw 'Hindi tugma ang eksaktong Stage46 checkout SHA' }
[byte[]]$liveBytes = [IO.File]::ReadAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'))
$route = Get-Stage46MetadataRoute -Bytes $liveBytes
if ($route -cnotin @('RESEARCH_PREFLIGHT','EVIDENCE_ONLY_CANDIDATE','SEAL_PENDING_CANDIDATE','SEALED_RECHECK_CANDIDATE')) { throw 'Hindi wasto ang live Stage46 metadata route' }
$candidate = $route -cin @('EVIDENCE_ONLY_CANDIDATE','SEAL_PENDING_CANDIDATE','SEALED_RECHECK_CANDIDATE')
$final = $route -ceq 'SEALED_RECHECK_CANDIDATE'
$sealPending = $route -ceq 'SEAL_PENDING_CANDIDATE'
$result = 'BOUNDED_ORACLE_PASS_NOT_ACCEPTED'
if ($candidate) {
    if ($env:STAGE46_EXECUTION_ROUTE -cne $route -or $env:STAGE44_PREDECESSOR_RECHECK -cne 'success' -or $env:GITHUB_RUN_ATTEMPT -cne '1') { throw 'Hindi wasto ang G3 same-run dependency' }
    $result = 'G3_CANDIDATE_MATRIX_PASS_NOT_ACCEPTED'
}
if ($sealPending -or $final) {
    if ($ExpectedHead -ceq '7ffee844b7b7eec2eaceadf7ecf2e530ac90cd6a' -or $RunId -ceq '48824531013' -or $RunId -cne $env:GITHUB_RUN_ID) { throw 'Hindi bagong eksaktong G4 run ang ebidensya' }
    $result = 'G4_SEAL_MATRIX_PASS_NOT_ACCEPTED'
}
if ($final) {
    if ($ExpectedHead -ceq '0ea60fea8e75316eeec55a8481537c4d86587be6' -or $RunId -ceq '48987703603') { throw 'Hindi bago ang SHA o takbo sa pinal na pagsusuri' }
    $result = 'FINAL_SEAL_MATRIX_PASS_NOT_ACCEPTED'
}
if (@(& git -C $root status --porcelain --untracked-files=no).Count -ne 0) { throw 'May binagong tracked file pagkatapos ng Stage46' }
$metadataPath = Join-Path $root 'stage46-third-neighbor-metadata.txt'
$transcriptPath = Join-Path $root 'stage46-third-neighbor-transcript.txt'
if (-not (Test-Path -LiteralPath $metadataPath -PathType Leaf) -or -not (Test-Path -LiteralPath $transcriptPath -PathType Leaf)) {
    throw 'Kulang ang Stage46 evidence file'
}
[byte[]]$metadataBytes = [IO.File]::ReadAllBytes($metadataPath)
$required = @(
    'PROJECT_ID','STAGE46_PHASE','STAGE46_RESULT','STAGE46_CHECKED_OUT_SHA',
    'STAGE46_BASE_SEALED_SHA','STAGE46_BASE_METADATA_BLOB','STAGE46_BASE_METADATA_SHA256',
    'STAGE46_CURRENT_CANONICAL_RUN_ID','STAGE46_STAGE45_PREDECESSOR_RECHECK','STAGE46_WINDOWS_NATIVE_BASELINE',
    'STAGE46_DISCOVERY','STAGE46_CALCULATION_DAYS','STAGE46_GATES_PER_CONTEXT','STAGE46_TARGET_OFFSETS',
    'STAGE46_TARGETS_PER_CONTEXT','STAGE46_SEALS','STAGE46_SHORT_RANK_CASES','STAGE46_WIDE_RANK_CASES',
    'STAGE46_SHORT_REJECTING_CASES','STAGE46_WIDE_REJECTING_CASES','STAGE46_RUNTIME',
    'STAGE46_SOURCE_CONTEXTS','STAGE46_ORACLE_CONTEXTS','STAGE46_ENDPOINTS','STAGE46_RECTANGLES',
    'STAGE46_STRUCTURAL_GUARDS','STAGE46_ASSERTIONS_PASSED','STAGE46_ASSERTIONS_FAILED',
    'STAGE46_ACTIVATION','STAGE46_ACCEPTANCE'
)
if ($candidate) { $required += @('STAGE46_STAGE44_PREDECESSOR_RECHECK','STAGE46_RUN_ATTEMPT') }
if ($sealPending -or $final) { $required += @('STAGE46_G3_RECEIPT_SHA256','STAGE46_METADATA_ACTIVATION','STAGE46_METADATA_NATIVE_ACCEPTANCE','STAGE46_SEAL_COMMIT_NATIVE_RECHECK') }
if ($final) { $required += 'STAGE46_G4_RECEIPT_SHA256' }
$parsed = ConvertFrom-StrictStageMetadataBytes -Bytes $metadataBytes -RequiredKeys $required
if (-not $parsed.Success -or $parsed.Values.Count -ne $required.Count) { throw 'Hindi eksakto ang Stage46 evidence inventory' }
$expected = @{
    PROJECT_ID='PC-BRANCH-POWERSHELL-TAGALOG'
    STAGE46_PHASE=$route
    STAGE46_RESULT=$result
    STAGE46_CHECKED_OUT_SHA=$ExpectedHead
    STAGE46_BASE_SEALED_SHA='3228badbd362788f85d1da0fa86548aaae4c4ba0'
    STAGE46_BASE_METADATA_BLOB='ffced91511a6797d08323121786d1b64e80af6c4'
    STAGE46_BASE_METADATA_SHA256='436a33e82c432bf23f983a11d08de995fa899012756379709c68d3b15fdf4e5b'
    STAGE46_CURRENT_CANONICAL_RUN_ID=$RunId
    STAGE46_STAGE45_PREDECESSOR_RECHECK='SUCCESS'
    STAGE46_WINDOWS_NATIVE_BASELINE='SUCCESS'
    STAGE46_DISCOVERY='DISCOVERY31_THIRD_NEIGHBOR_YEAR5000_GATE_INTERACTION'
    STAGE46_CALCULATION_DAYS='6'
    STAGE46_GATES_PER_CONTEXT='4'
    STAGE46_TARGET_OFFSETS='-5,-4,4,5'
    STAGE46_TARGETS_PER_CONTEXT='16'
    STAGE46_SEALS='10'
    STAGE46_SHORT_RANK_CASES='3840'
    STAGE46_WIDE_RANK_CASES='3840'
    STAGE46_SOURCE_CONTEXTS='96'
    STAGE46_ORACLE_CONTEXTS='96'
    STAGE46_ENDPOINTS='960'
    STAGE46_RECTANGLES='480'
    STAGE46_STRUCTURAL_GUARDS='67'
    STAGE46_ASSERTIONS_PASSED='45187'
    STAGE46_ASSERTIONS_FAILED='0'
    STAGE46_ACTIVATION='NOT_ACTIVATED'
    STAGE46_ACCEPTANCE='NOT_CLAIMED'
}
if ($candidate) {
    $expected['STAGE46_STAGE44_PREDECESSOR_RECHECK']='SUCCESS'
    $expected['STAGE46_RUN_ATTEMPT']='1'
    $expected['STAGE46_SHORT_REJECTING_CASES']='480'
    $expected['STAGE46_WIDE_REJECTING_CASES']='480'
}
if ($sealPending -or $final) {
    $expected['STAGE46_G3_RECEIPT_SHA256']='1ea7b6b670f49b8d2dc6104dab6075f21e20cb700ead572abe08267bdf6ba050'
    $expected['STAGE46_METADATA_ACTIVATION']='EVIDENCE_ONLY_CONFIRMED'
    $expected['STAGE46_METADATA_NATIVE_ACCEPTANCE']='IMPLEMENTING_SHA_ACCEPTED'
    $expected['STAGE46_SEAL_COMMIT_NATIVE_RECHECK']='PENDING_NEW_SHA'
}
if ($final) {
    $expected['STAGE46_SEAL_COMMIT_NATIVE_RECHECK']='PASS'
    $expected['STAGE46_G4_RECEIPT_SHA256']='ff2ece03761fdda8bd19bf8a72adcf134c1ef17ed911bc0dceb35e01ed8c22a7'
}
foreach ($key in $expected.Keys) {
    if (-not $parsed.Values.ContainsKey($key) -or $parsed.Values[$key] -cne $expected[$key]) {
        throw ('Hindi tugma ang Stage46 evidence field: ' + $key)
    }
}
foreach ($prefix in @('STAGE46_SHORT_REJECTING_CASES=','STAGE46_WIDE_REJECTING_CASES=')) {
    $key = $prefix.Substring(0,$prefix.Length-1)
    $count = 0
    if (-not [int]::TryParse($parsed.Values[$key],[ref]$count) -or $count -le 0 -or $count -ge 3840) {
        throw ('Hindi sapat ang rejection coverage: ' + $prefix)
    }
}
$transcriptLines = @(Get-Content -LiteralPath $transcriptPath)
if (@($transcriptLines | Where-Object { $_ -ceq ('STAGE46_RESULT=' + $result) }).Count -ne 1) {
    throw 'Nawawala o nadoble ang terminal marker ng Stage46 transcript'
}
if ($final) { Write-Host 'STAGE46_EVIDENCE_VALIDATION=PASS_FINAL_MATRIX_ONLY_NOT_ACCEPTED' }
elseif ($sealPending) { Write-Host 'STAGE46_EVIDENCE_VALIDATION=PASS_G4_MATRIX_ONLY_NOT_ACCEPTED' }
elseif ($candidate) { Write-Host 'STAGE46_EVIDENCE_VALIDATION=PASS_G3_MATRIX_ONLY_NOT_ACCEPTED' }
else { Write-Host 'STAGE46_EVIDENCE_VALIDATION=PASS_RESEARCH_ONLY_NOT_ACCEPTED' }
