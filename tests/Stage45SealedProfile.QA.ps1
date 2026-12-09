[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$ProposalPath)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
if ($PSVersionTable.PSVersion.Major -ne 5 -or $PSVersionTable.PSVersion.Minor -ne 1) { throw 'Kailangan ang Windows PowerShell 5.1' }
$root=Split-Path -Parent $PSScriptRoot
. (Join-Path $root 'src/StageMetadataState.ps1')
. (Join-Path $root 'src/Stage44TrustedExecution.ps1')
$utf=[Text.UTF8Encoding]::new($false,$true)
[byte[]]$live=[IO.File]::ReadAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'))
[byte[]]$sealed=[IO.File]::ReadAllBytes($ProposalPath)
function Check([bool]$ok,[string]$why) { if (-not $ok) { throw $why } }
function Hash([byte[]]$b) {
    $h=[Security.Cryptography.SHA256]::Create()
    try { return [BitConverter]::ToString($h.ComputeHash($b)).Replace('-','').ToLowerInvariant() } finally { $h.Dispose() }
}
Check ((Hash $sealed) -ceq '436a33e82c432bf23f983a11d08de995fa899012756379709c68d3b15fdf4e5b') 'Maling digest ng panukala'
Check ((Hash $live) -ceq '5c5f1abbc1f435d6c9a9e5cbc0414fb98846e31d8e6642cc3e4cd01a66653025') 'Maling implementing metadata'
Check ((Get-Stage45MetadataRoute -Bytes $live) -ceq 'IMPLEMENTING_SEAL_CANDIDATE') 'Nawala ang implementing ruta'
Check ((Get-Stage45MetadataRoute -Bytes $sealed) -ceq 'SEALED_RECHECK_CANDIDATE') 'Hindi tinanggap ang eksaktong panukala'
[byte[]]$ancestor=Get-Stage45AncestorMetadataBytes -Bytes $sealed
Check ((Hash $ancestor) -ceq '0d2d139811849348943aa14019e5a80256dbd49a690c2ae6773b11e8457f8f05') 'Maling projection'
Check ((Hash (Get-Stage45AncestorMetadataBytes -Bytes $live)) -ceq (Hash $ancestor)) 'Nagbago ang implementing projection'
Check ((Get-Stage45MetadataRoute -Bytes $ancestor) -ceq 'PRODUCTION_READINESS_CANDIDATE') 'Nawala ang readiness ruta'
$compat=Get-Stage43PredecessorCompatibilityState -Bytes $sealed -RepositoryRoot $root
Check ($compat.Success -and $compat.Profile -ceq 'SEALED_SHAPE_ONLY' -and $compat.Stage44Profile -ceq 'STAGE44_SEALED_SHAPE_ONLY' -and $compat.Stage45Profile -ceq 'SEALED_EXACT_ANCESTOR_ONLY') 'Maling profile ng ninuno'
Check (-not (Get-Stage44MetadataState -Bytes $sealed -RepositoryRoot $root).Success) 'Lumuwag ang hilaw na Stage44 classifier'
Check ((Get-Stage44ExecutionRoute -Bytes $sealed -RepositoryRoot $root) -ceq 'SEAL_RECHECK_CANDIDATE') 'Maling ruta ng Stage44'
$bind=[System.Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
foreach ($line in ($utf.GetString($ancestor) -split "`n")) {
    if ($line -cmatch '\A(STAGE44_(?:PREFLIGHT|NATIVE|SEAL)_[A-Z0-9_]+)=(.*)\z' -and $Matches[1] -cnotin @('STAGE44_NATIVE_ACCEPTANCE','STAGE44_SEAL_COMMIT_NATIVE_RECHECK')) { $bind.Add($Matches[1],$Matches[2]) }
}
Check ($bind.Count -eq 60) 'Maling bilang ng mga ugnayan'
Check ((Assert-Stage44TrustedCandidateRoute -Bytes $sealed -RepositoryRoot $root -ExpectedRoute SEAL_RECHECK_CANDIDATE -TrustedEvidence $bind) -ceq 'SEAL_RECHECK_CANDIDATE') 'Maling synthetic binding'
$badBind=[System.Collections.Generic.Dictionary[string,string]]::new($bind,[StringComparer]::Ordinal)
$badBind['STAGE44_SEAL_CI_SHA']='0000000000000000000000000000000000000000'
$rejected=$false
try { $null=Assert-Stage44TrustedCandidateRoute -Bytes $sealed -RepositoryRoot $root -ExpectedRoute SEAL_RECHECK_CANDIDATE -TrustedEvidence $badBind } catch { $rejected=$true }
Check $rejected 'Tinanggap ang maling binding'
$s=$utf.GetString($sealed)
$neg=@(
    ($s+"UNAUTHORIZED=YES`n"),
    ($s+"CURRENT_STAGE=45`n"),
    $s.Replace("CURRENT_STAGE=45`n","CURRENT_STAGE=46`n"),
    $s.Replace("LAST_COMPLETED_STAGE=45`n","LAST_COMPLETED_STAGE=44`n"),
    $s.Replace("STAGE45_SEAL_ASSERTIONS_FAILED=0`n","STAGE45_SEAL_ASSERTIONS_FAILED=1`n"),
    $s.Replace("STAGE45_SEAL_DEDICATED_ARTIFACT=16313508065`n","STAGE45_SEAL_DEDICATED_ARTIFACT=16313508066`n"),
    $s.Replace("STAGE45_SEAL_COMMIT_NATIVE_RECHECK=PASS`n","STAGE45_SEAL_COMMIT_NATIVE_RECHECK=PENDING_NEW_SHA`n"),
    $s.Replace("STAGE44_SEAL_COMMIT_NATIVE_RECHECK=PASS`n","STAGE44_SEAL_COMMIT_NATIVE_RECHECK=NOT_RUN`n"),
    $s.Replace("STAGE45_SEAL_ASSERTIONS_PASSED=45187`n",''),
    $s.Replace("`n","`r`n"),
    ([string][char]0xFEFF+$s),
    ($s+' ')
)
# Ihambing ang mga byte, hindi ang tekstong nakasalalay sa kultura.
Check ($neg.Count -eq 12) 'Maling bilang ng mga negatibong kontrol'
$seenDigests=[System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
$sealedDigest=Hash $sealed
$negativeIndex=0
foreach ($n in $neg) {
    $negativeIndex++
    [byte[]]$b=$utf.GetBytes($n)
    $negativeDigest=Hash $b
    Check ($negativeDigest -cne $sealedDigest) ('Hindi nagbago ang mga byte ng negatibong kontrol: '+$negativeIndex)
    Check ($seenDigests.Add($negativeDigest)) ('Dobleng digest ng negatibong kontrol: '+$negativeIndex)
    Write-Host ('STAGE45_NEGATIVE_BYTE_DIGEST='+$negativeIndex+':'+$negativeDigest)
    Check ((Get-Stage45MetadataRoute -Bytes $b) -ceq 'REJECT_STATE') 'Tinanggap ang maling ruta'
    Check (-not (Get-Stage43PredecessorCompatibilityState -Bytes $b -RepositoryRoot $root).Success) 'Tinanggap ang maling compatibility'
    $rejected=$false
    try { $null=Get-Stage45AncestorMetadataBytes -Bytes $b } catch { $rejected=$true }
    Check $rejected 'Tinanggap ang maling projection'
}
Check ((Hash ([IO.File]::ReadAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md')))) -ceq (Hash $live)) 'Nabago ang metadata'
Write-Host 'STAGE45_SEALED_PROFILE_QA=PASS_3_ROUTES_12_NEGATIVE_60_BINDINGS_1_FORGED_REJECTED'
