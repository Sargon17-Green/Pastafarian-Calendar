[CmdletBinding()]
param()
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
. (Join-Path $root 'src/StageMetadataState.ps1')
. (Join-Path $root 'src/Stage44TrustedExecution.ps1')
$utf8 = [Text.UTF8Encoding]::new($false,$true)
[byte[]]$pending = [IO.File]::ReadAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'))
if ((Get-Stage45MetadataRoute -Bytes $pending) -cne 'PENDING_NATIVE_CANDIDATE') { throw 'Expected original exact pending metadata' }
$text = $utf8.GetString($pending)
$replacements = [ordered]@{
 'LAST_COMPLETED_STAGE=44'='LAST_COMPLETED_STAGE=45'
 'STAGE45_RUNTIME_VERIFICATION=PENDING_NATIVE'='STAGE45_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'
 'STAGE45_ACTIVATION=PENDING_NATIVE'='STAGE45_ACTIVATION=EVIDENCE_ONLY_CONFIRMED'
 'STAGE45_NATIVE_ACCEPTANCE=NOT_CLAIMED'='STAGE45_NATIVE_ACCEPTANCE=IMPLEMENTING_SHA_ACCEPTED'
 'STAGE45_SEAL_COMMIT_NATIVE_RECHECK=NOT_RUN'='STAGE45_SEAL_COMMIT_NATIVE_RECHECK=PENDING_NEW_SHA'
}
foreach ($old in $replacements.Keys) {
 if ([regex]::Matches($text,[regex]::Escape($old + "`n")).Count -ne 1) { throw 'Non-unique transition anchor' }
 $text = $text.Replace($old + "`n",$replacements[$old] + "`n")
}
$fields = @(
 'STAGE45_NATIVE_ASSERTIONS_PASSED=45187'
 'STAGE45_NATIVE_ASSERTIONS_FAILED=0'
 'STAGE45_NATIVE_ENDPOINTS=960'
 'STAGE45_NATIVE_RECTANGLES=480'
 'STAGE45_NATIVE_STRUCTURAL_GUARDS=67'
 'STAGE45_NATIVE_SOURCE_CONTEXTS=96'
 'STAGE45_NATIVE_ORACLE_CONTEXTS=96'
 'STAGE45_NATIVE_CANONICAL_JOBS=22_TOTAL_19_SUCCESS_3_SKIPPED_0_FAILED'
 'STAGE45_NATIVE_STAGE44_RECHECK=PASS_NOT_ACCEPTED'
 'STAGE45_NATIVE_FINALIZER_IDEMPOTENCY=PASS'
 'STAGE45_NATIVE_CANONICAL_VERIFY=SUCCESS'
 'STAGE45_NATIVE_CI_SHA=7776d3f823c40190b89c71e7f619520df1790563'
 'STAGE45_NATIVE_DEDICATED_RUN=47878301365'
 'STAGE45_NATIVE_DEDICATED_JOB=146849830659'
 'STAGE45_NATIVE_CANONICAL_RUN=47878301365'
 'STAGE45_NATIVE_DEDICATED_ARTIFACT=16088816946'
 'STAGE45_NATIVE_DEDICATED_ARTIFACT_SHA256=9508c033f7cd8e4ae340e64a7b96d004deb211d6999a0920baf2d54807f16204'
 'STAGE45_NATIVE_FINALIZER_ARTIFACT=16084499126'
 'STAGE45_NATIVE_FINALIZER_SHA256=b6330feffc2063dc0ceb0286b3e1f4885176f97da985f190645725a16a12c316'
 'STAGE45_NATIVE_RUNTIME=5.1.26100.33822'
)
$text += "`n" + ($fields -join "`n") + "`n"
[byte[]]$proposed = $utf8.GetBytes($text)
$hash = [Security.Cryptography.SHA256]::Create()
try { $digest = [BitConverter]::ToString($hash.ComputeHash($proposed)).Replace('-','').ToLowerInvariant() } finally { $hash.Dispose() }
if ($digest -cne '5c5f1abbc1f435d6c9a9e5cbc0414fb98846e31d8e6642cc3e4cd01a66653025') { throw 'Exact reviewed proposal digest mismatch' }
if ((Get-Stage45MetadataRoute -Bytes $proposed) -cne 'IMPLEMENTING_SEAL_CANDIDATE') { throw 'Implementing route rejected' }
[byte[]]$frozen = Get-Stage45AncestorMetadataBytes -Bytes $pending
[byte[]]$projection = Get-Stage45AncestorMetadataBytes -Bytes $proposed
if ([Convert]::ToBase64String($frozen) -cne [Convert]::ToBase64String($projection)) { throw 'Ancestor projections differ' }
if ((Get-Stage44MetadataState -Bytes $proposed -RepositoryRoot $root).Success) { throw 'Raw predecessor accepted unprojected bytes' }
$state = Get-Stage43PredecessorCompatibilityState -Bytes $proposed -RepositoryRoot $root
if (-not $state.Success -or $state.Profile -cne 'SEALED_SHAPE_ONLY' -or $state.Stage44Profile -cne 'STAGE44_SEALED_SHAPE_ONLY' -or $state.Stage45Profile -cne 'IMPLEMENTING_EXACT_ANCESTOR_ONLY') { throw 'Ancestor bridge mismatch' }
if ((Get-Stage44ExecutionRoute -Bytes $proposed -RepositoryRoot $root) -cne 'SEAL_RECHECK_CANDIDATE') { throw 'Stage44 regression route mismatch' }
$trusted = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
foreach ($line in ($utf8.GetString($frozen) -split "`n")) {
 if ($line -cmatch '\A(STAGE44_(?:PREFLIGHT|NATIVE|SEAL)_[A-Z0-9_]+)=(.*)\z' -and $Matches[1] -cnotin @('STAGE44_NATIVE_ACCEPTANCE','STAGE44_SEAL_COMMIT_NATIVE_RECHECK')) { $trusted.Add($Matches[1],$Matches[2]) }
}
if ($trusted.Count -ne 60) { throw 'Synthetic binding field count' }
if ((Assert-Stage44TrustedCandidateRoute -Bytes $proposed -RepositoryRoot $root -ExpectedRoute SEAL_RECHECK_CANDIDATE -TrustedEvidence $trusted) -cne 'SEAL_RECHECK_CANDIDATE') { throw 'Trusted binding refused exact candidate' }
$trusted['STAGE44_SEAL_CI_SHA'] = '0000000000000000000000000000000000000000'
$rejected = $false
try { $null = Assert-Stage44TrustedCandidateRoute -Bytes $proposed -RepositoryRoot $root -ExpectedRoute SEAL_RECHECK_CANDIDATE -TrustedEvidence $trusted } catch { $rejected = $true }
if (-not $rejected) { throw 'Forged trusted binding accepted' }
$negative = @(
 $text.Replace('LAST_COMPLETED_STAGE=45','LAST_COMPLETED_STAGE=44')
 $text.Replace('STAGE45_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED','STAGE45_RUNTIME_VERIFICATION=PENDING_NATIVE')
 $text.Replace('STAGE45_ACTIVATION=EVIDENCE_ONLY_CONFIRMED','STAGE45_ACTIVATION=PENDING_NATIVE')
 $text.Replace('STAGE45_NATIVE_ACCEPTANCE=IMPLEMENTING_SHA_ACCEPTED','STAGE45_NATIVE_ACCEPTANCE=NOT_CLAIMED')
 $text.Replace('STAGE45_SEAL_COMMIT_NATIVE_RECHECK=PENDING_NEW_SHA','STAGE45_SEAL_COMMIT_NATIVE_RECHECK=PASS')
 $text.Replace('STAGE44_NATIVE_ASSERTIONS_PASSED=5027','STAGE44_NATIVE_ASSERTIONS_PASSED=5028')
 $text.Replace('STAGE45_NATIVE_DEDICATED_ARTIFACT=16088816946','STAGE45_NATIVE_DEDICATED_ARTIFACT=1')
 $text.Replace('STAGE45_NATIVE_DEDICATED_JOB=146849830659','STAGE45_NATIVE_DEDICATED_JOB=146847168671')
 $text.Replace('STAGE45_NATIVE_STAGE44_RECHECK=PASS_NOT_ACCEPTED','STAGE45_NATIVE_STAGE44_RECHECK=FAIL')
 $text.Replace('STAGE44_SEAL_ASSERTIONS_PASSED=5027','STAGE44_SEAL_ASSERTIONS_PASSED=5026')
 $text.Replace('STAGE45_READINESS_ASSERTIONS_PASSED=45187','STAGE45_READINESS_ASSERTIONS_PASSED=45186')
 ($text + "EXTRA=1`n")
 ($text + "LAST_COMPLETED_STAGE=45`n")
 ($text + "STAGE45_SEAL_CI_SHA=" + ('1' * 40) + "`n")
 $text.Replace("`n","`r`n")
 ([string][char]0xFEFF + $text)
)
if ($negative.Count -ne 16) { throw 'Mutation inventory mismatch' }
$seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
$caseIndex = 0
foreach ($bad in $negative) {
 $caseIndex++
 if ([string]::Equals($bad,$text,[StringComparison]::Ordinal) -or -not $seen.Add($bad)) { throw ('Negative did not mutate uniquely: ' + $caseIndex) }
 Write-Host ('STAGE45_LIVE_BRIDGE_NEGATIVE_CASE=' + $caseIndex)
 [byte[]]$bytes = $utf8.GetBytes($bad)
 if ((Get-Stage45MetadataRoute -Bytes $bytes) -cne 'REJECT_STATE') { throw 'Mutation accepted by route' }
 if ((Get-Stage43PredecessorCompatibilityState -Bytes $bytes -RepositoryRoot $root).Success) { throw 'Mutation accepted by predecessor bridge' }
 $rejected = $false
 try { $null = Get-Stage45AncestorMetadataBytes -Bytes $bytes } catch { $rejected = $true }
 if (-not $rejected) { throw 'Mutation accepted by projection' }
}
if ([Convert]::ToBase64String([IO.File]::ReadAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'))) -cne [Convert]::ToBase64String($pending)) { throw 'Metadata mutated' }
Write-Host 'STAGE45_LIVE_BRIDGE_QA=PASS_2_PROFILES_16_NEGATIVE_60_BINDINGS_1_FORGED_BINDING_REJECTED'
