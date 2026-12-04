# Isolated synthetic completed-candidate helper QA; no lifecycle acceptance.
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
. (Join-Path (Split-Path $PSScriptRoot -Parent) 'src/Stage44CompletedCandidateEvidence.ps1')
$passed=0
function Reject([scriptblock]$action,[string]$message) {
    $failed=$false
    try { & $action | Out-Null } catch { if ($_.Exception.Message -cnotlike ('*'+$message+'*')) { throw }; $failed=$true }
    if (-not $failed) { throw ('QA unexpectedly accepted '+$message) }
}
$receipt=[pscustomobject]@{Status='NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED';Phase='NATIVE';Route='IMPLEMENTATION_CANDIDATE';Attempt=1;RunId=12;JobId=13;ArtifactId=14;Sha=('a'*40);ArtifactDigest=('b'*64);Runtime='5.1.26100.1'}
$finalizer=[pscustomobject]@{id=15}
$map=New-Stage44CompletedCandidateMap $receipt $finalizer ('c'*64)
if ($map.Count -ne 20 -or $map['STAGE44_NATIVE_CANONICAL_JOBS'] -cne '18_OF_18_SUCCESS' -or $map.ContainsKey('stage44_native_ci_sha') -or $map['STAGE44_NATIVE_DEDICATED_RUN'] -cne '12' -or $map['STAGE44_NATIVE_FINALIZER_SHA256'] -cne ('c'*64)) { throw 'QA native map' }
$passed++
$receipt.Phase='SEAL';$receipt.Route='NATIVE_EVIDENCE_CANDIDATE'
$seal=New-Stage44CompletedCandidateMap $receipt $finalizer ('c'*64)
if ($seal.Count -ne 20 -or -not $seal.ContainsKey('STAGE44_SEAL_CI_SHA') -or $seal.ContainsKey('STAGE44_NATIVE_CI_SHA')) { throw 'QA seal map' }
$passed++
$receipt.Attempt=2
Reject { New-Stage44CompletedCandidateMap $receipt $finalizer ('c'*64) } 'STAGE44_CANDIDATE_MAP_INPUT'
$passed++
$receipt.Attempt=1
$receipt.Route='IMPLEMENTATION_CANDIDATE'
Reject { New-Stage44CompletedCandidateMap $receipt $finalizer ('c'*64) } 'STAGE44_CANDIDATE_MAP_INPUT'
$passed++
$receipt.Route='NATIVE_EVIDENCE_CANDIDATE'
$finalizer.id=14
Reject { New-Stage44CompletedCandidateMap $receipt $finalizer ('c'*64) } 'STAGE44_CANDIDATE_MAP_INPUT'
$passed++
$finalizer.id=15
$lines=@($seal.Keys | ForEach-Object { $_+'='+$seal[$_] })
$bytes=[Text.Encoding]::UTF8.GetBytes(($lines -join "`n")+"`n")
Assert-Stage44CompletedCandidateManifest $bytes $seal
$passed++
$bad=[Text.Encoding]::UTF8.GetBytes((($lines -join "`n").Replace('STAGE44_SEAL_ASSERTIONS_PASSED=5027','STAGE44_SEAL_ASSERTIONS_PASSED=5026'))+"`n")
Reject { Assert-Stage44CompletedCandidateManifest $bad $seal } 'MANIFEST_STAGE44_SEAL_ASSERTIONS_PASSED'
$passed++
$bad=[Text.Encoding]::UTF8.GetBytes(($lines -join "`n")+"`nEXTRA_KEY=1`n")
Reject { Assert-Stage44CompletedCandidateManifest $bad $seal } 'STAGE44_EVIDENCE_MANIFEST_KEY_COUNT'
$passed++
$bad=[Text.Encoding]::UTF8.GetBytes(($lines -join "`n")+"`nSTAGE44_SEAL_CI_SHA="+('a'*40)+"`n")
Reject { Assert-Stage44CompletedCandidateManifest $bad $seal } 'STAGE44_EVIDENCE_METADATA_REJECTED'
$passed++
# Mock raw GitHub API job objects, not historical CI.
$profile=Get-Stage44CandidateAcquisitionProfile 'NATIVE'
$jobNames=@($script:Stage44TrustedEvidenceRequiredJobs | Where-Object { $_ -cne 'Stage44 bounded moving-gate preflight (not activation) / stage44-preflight' })
$jobNames+=@($profile.NumericalJob,$profile.Adjudicator)
$jobs=@()
$id=100
foreach ($name in $jobNames) {
    $steps=@()
    $required=@()
    if ($name -ceq 'verify') { $required=@('Verify canonical names lock') }
    if ($name -ceq $profile.NumericalJob) { $required=@($profile.NumericalStep,'Require candidate evidence files',$profile.UploadStep) }
    if ($name -ceq $profile.Adjudicator) { $required=@('Independently acquire candidate evidence','Retain candidate trusted manifest') }
    foreach ($step in $required) { $steps+= [pscustomobject]@{name=$step;status='completed';conclusion='success'} }
    $jobs+= [pscustomobject]@{name=$name;id=$id;run_id=12;status='completed';conclusion='success';steps=$steps}
    $id++
}
$response=[pscustomobject]@{total_count=19;jobs=$jobs}
$jobSet=Get-Stage44CandidateCompletedJobSet $response 12 ('a'*40) $profile
if ($jobSet.Count -ne 19) { throw 'QA job set' }
$passed++
$preflightName='Stage44 bounded moving-gate preflight (not activation)'
$preflightAdjudicationName='Stage44 trusted evidence adjudication (preflight)'
$candidateCallName='Stage44 candidate workflow call'
$preflightJob=[pscustomobject]@{name=$preflightName;id=500;run_id=12;status='completed';conclusion='skipped';steps=@()}
$preflightAdjudicationJob=[pscustomobject]@{name=$preflightAdjudicationName;id=501;run_id=12;status='completed';conclusion='skipped';steps=@()}
$candidateCallJob=[pscustomobject]@{name=$candidateCallName;id=502;run_id=12;status='in_progress';conclusion=$null;steps=@()}
$candidateCurrentRunJobs=@($jobs | ForEach-Object {
    if ($_.name -ceq $profile.Adjudicator) {
        [pscustomobject]@{
            id=$_.id
            name=$_.name
            run_id=$_.run_id
            status='in_progress'
            conclusion=$null
            steps=@(
                [pscustomobject]@{name='Independently acquire candidate evidence';status='in_progress';conclusion=$null}
                [pscustomobject]@{name='Retain candidate trusted manifest';status='queued';conclusion=$null}
            )
        }
    } else { $_ }
})
$extendedJobs=@($candidateCurrentRunJobs+$preflightJob+$preflightAdjudicationJob+$candidateCallJob)
$extendedResponse=[pscustomobject]@{total_count=$extendedJobs.Count;jobs=$extendedJobs}
# Regression for actual Actions jobs API topology observed on run 47264111196.
$actualNames=@('Stage44 candidate workflow call / Stage44 candidate native','Stage44 candidate workflow call / Stage44 trusted evidence adjudication (native)')
$sealProfile=Get-Stage44CandidateAcquisitionProfile 'SEAL'
if ($profile.NumericalJob -cne $actualNames[0] -or $profile.Adjudicator -cne $actualNames[1] -or $sealProfile.NumericalJob -cne 'Stage44 candidate workflow call / Stage44 candidate seal' -or $sealProfile.Adjudicator -cne 'Stage44 candidate workflow call / Stage44 trusted evidence adjudication (seal)') { throw 'QA reusable workflow exact display names' }
$actualJobs=@($candidateCurrentRunJobs+$preflightJob+$preflightAdjudicationJob)
$actualResponse=[pscustomobject]@{total_count=21;jobs=$actualJobs}
$actualSet=Get-Stage44CandidateCompletedJobSet $actualResponse 12 ('a'*40) $profile -CurrentRun
if ($actualSet.Count -ne 21 -or -not $actualSet.ContainsKey($actualNames[0]) -or -not $actualSet.ContainsKey($actualNames[1])) { throw 'QA actual candidate topology' }

# GitHub may omit future steps or report them as pending while the acquisition step is current.
$currentStepCases=1 # The queued-retention shape was accepted by $actualSet above.
$adjudicator=@($candidateCurrentRunJobs | Where-Object { $_.name -ceq $profile.Adjudicator })[0]
$originalSteps=@($adjudicator.steps)
$adjudicator.steps=@($originalSteps | Where-Object { $_.name -cne 'Retain candidate trusted manifest' })
$missingStepSet=Get-Stage44CandidateCompletedJobSet $actualResponse 12 ('a'*40) $profile -CurrentRun
if ($missingStepSet.Count -ne 21) { throw 'QA omitted future manifest-retention step' }
$currentStepCases++
$adjudicator.steps=@(
    $originalSteps[0],
    [pscustomobject]@{name='Retain candidate trusted manifest';status='pending';conclusion=$null}
)
$pendingStepSet=Get-Stage44CandidateCompletedJobSet $actualResponse 12 ('a'*40) $profile -CurrentRun
if ($pendingStepSet.Count -ne 21) { throw 'QA pending future manifest-retention step' }
$currentStepCases++
$adjudicator.steps=@(
    $originalSteps[0],
    [pscustomobject]@{name='Retain candidate trusted manifest';status='in_progress';conclusion=$null}
)
Reject { Get-Stage44CandidateCompletedJobSet $actualResponse 12 ('a'*40) $profile -CurrentRun } 'STAGE44_CANDIDATE_MANIFEST_STEP_ALREADY_STARTED'
$currentStepCases++
$adjudicator.steps=@(
    $originalSteps[0],
    [pscustomobject]@{name='Retain candidate trusted manifest';status='completed';conclusion='success'}
)
Reject { Get-Stage44CandidateCompletedJobSet $actualResponse 12 ('a'*40) $profile -CurrentRun } 'STAGE44_CANDIDATE_MANIFEST_STEP_ALREADY_STARTED'
$currentStepCases++
$adjudicator.steps=@($originalSteps[0],$originalSteps[1],$originalSteps[1])
Reject { Get-Stage44CandidateCompletedJobSet $actualResponse 12 ('a'*40) $profile -CurrentRun } 'STAGE44_CANDIDATE_MANIFEST_STEP_DUPLICATE'
$currentStepCases++
$adjudicator.steps=@(
    [pscustomobject]@{name='Independently acquire candidate evidence';status='queued';conclusion=$null},
    $originalSteps[1]
)
Reject { Get-Stage44CandidateCompletedJobSet $actualResponse 12 ('a'*40) $profile -CurrentRun } 'STAGE44_CANDIDATE_ACQUISITION_STEP_NOT_CURRENT'
$currentStepCases++
$adjudicator.steps=$originalSteps
if ($currentStepCases -ne 7) { throw 'QA current-step case count' }
Write-Host ('STAGE44_CANDIDATE_CURRENT_STEP_CASES_PASSED=' + $currentStepCases)
Write-Host 'STAGE44_CANDIDATE_CURRENT_STEP_CASES_FAILED=0'
Write-Host 'STAGE44_CANDIDATE_CURRENT_STEP_RESULT=PASS_SYNTHETIC_IN_FLIGHT_API_SHAPES'
$preflightJob.name='Stage44 bounded moving-gate preflight (not activation) / stage44-preflight'
Reject { Get-Stage44CandidateCompletedJobSet $actualResponse 12 ('a'*40) $profile -CurrentRun } 'STAGE44_CANDIDATE_JOB_COUNT'
$preflightJob.name='Stage44 bounded moving-gate preflight (not activation)'
Write-Host 'STAGE44_ACTUAL_CANDIDATE_JOB_TOPOLOGY=PASS_SYNTHETIC_21_JOB_API_SHAPE'
$extendedSet=Get-Stage44CandidateCompletedJobSet $extendedResponse 12 ('a'*40) $profile -CurrentRun
if ($extendedSet.Count -ne 22) { throw 'QA extended job set' }
$passed++
$preflightAdjudicationJob.conclusion='success'
Reject { Get-Stage44CandidateCompletedJobSet $extendedResponse 12 ('a'*40) $profile -CurrentRun } 'STAGE44_CANDIDATE_PREFLIGHT_JOB_NOT_SKIPPED'
$passed++
$preflightAdjudicationJob.conclusion='skipped'
$candidateCallJob.status='completed';$candidateCallJob.conclusion='success'
Reject { Get-Stage44CandidateCompletedJobSet $extendedResponse 12 ('a'*40) $profile -CurrentRun } 'STAGE44_CANDIDATE_WORKFLOW_CALL_NOT_CURRENT'
$passed++
$jobs[0].run_id=13
Reject { Get-Stage44CandidateCompletedJobSet $response 12 ('a'*40) $profile } 'STAGE44_CANDIDATE_JOB_BINDING'
$passed++
$jobs[0].run_id=12
$old=$jobs[1].id;$jobs[1].id=$jobs[0].id
Reject { Get-Stage44CandidateCompletedJobSet $response 12 ('a'*40) $profile } 'STAGE44_CANDIDATE_JOB_ID'
$passed++
$jobs[1].id=$old
$jobs[0].conclusion='failure'
Reject { Get-Stage44CandidateCompletedJobSet $response 12 ('a'*40) $profile } 'STAGE44_CANDIDATE_JOB_NOT_SUCCESS'
$passed++
$jobs[0].conclusion='success'
$jobSet[$profile.NumericalJob].steps[0].conclusion='skipped'
Reject { Get-Stage44CandidateCompletedJobSet $response 12 ('a'*40) $profile } 'STAGE44_EVIDENCE_REQUIRED_STEP_NOT_SUCCESS'
$passed++
$jobSet[$profile.NumericalJob].steps[0].conclusion='success'
$entries=[Collections.Generic.Dictionary[string,byte[]]]::new([StringComparer]::Ordinal)
$entries.Add('stage44-candidate-trusted-evidence.txt',[byte[]]@(1))
Assert-Stage44ExactEntrySet $entries @('stage44-candidate-trusted-evidence.txt')
$passed++
$entries.Add('unexpected.txt',[byte[]]@(2))
Reject { Assert-Stage44ExactEntrySet $entries @('stage44-candidate-trusted-evidence.txt') } 'STAGE44_EVIDENCE_ZIP_ENTRY_COUNT'
$passed++
if ($passed -ne 19) { throw 'QA count' }
Write-Host 'STAGE44_COMPLETED_CANDIDATE_HELPER_CASES_PASSED=19'
Write-Host 'STAGE44_COMPLETED_CANDIDATE_HELPER_CASES_FAILED=0'
Write-Host 'STAGE44_COMPLETED_CANDIDATE_HELPER_RESULT=PASS_SYNTHETIC_ONLY'

# Independently verify frozen checkout digest via strict UTF-8, not the byte loop.
$historicalRoot = Split-Path $PSScriptRoot -Parent
[byte[]]$historicalRaw = Get-Stage44HistoricalMetadataBytes $historicalRoot '03d3da09fd6e67a62551f240f7ded18e4facb733' '91f8dd0237903bc4db9131ba506bc398c92c3258'
$strictUtf8 = [Text.UTF8Encoding]::new($false,$true)
$historicalText = $strictUtf8.GetString($historicalRaw)
if ($historicalText.Contains([string][char]13) -or $historicalRaw.Length -ne 33941) { throw 'QA frozen preflight raw shape' }
[byte[]]$historicalCheckout = $strictUtf8.GetBytes($historicalText.Replace("`n","`r`n"))
$historicalHash = [Security.Cryptography.SHA256]::Create()
try {
    $rawDigest = [BitConverter]::ToString($historicalHash.ComputeHash($historicalRaw)).Replace('-','').ToLowerInvariant()
    $checkoutDigest = [BitConverter]::ToString($historicalHash.ComputeHash($historicalCheckout)).Replace('-','').ToLowerInvariant()
} finally { $historicalHash.Dispose() }
if ($rawDigest -cne '0ce6bb5c95f29fa79a2e2c42f555280b6783e65ec477e7b607fa03a1df0bd6ae' -or $historicalCheckout.Length -ne 34743 -or $checkoutDigest -cne 'ef31c98a432ebf68275014fdbac26ee3927e5c5a5b1e0829a20779ea968d18ac') { throw 'QA frozen preflight digest' }
Write-Host 'STAGE44_FROZEN_PREFLIGHT_CHECKOUT_DIGEST=PASS_HISTORICAL_BYTES_ONLY'

& (Join-Path $PSScriptRoot 'Stage44CompletedCandidateEvidence.E2E.Tests.ps1')