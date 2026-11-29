$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
Add-Type -AssemblyName System.IO.Compression
. (Join-Path (Split-Path -Parent $PSScriptRoot) 'src\Stage44CompletedCandidateEvidence.ps1')
$script:Stage44E2ECases = 0
$script:Stage44E2ERepo = 'Sargon17-Green/Pastafarian-Calendar'

function Assert-E2E {
    param([bool]$Condition,[string]$Label)
    if (-not $Condition) { throw ('E2E_ASSERT:' + $Label) }
    $script:Stage44E2ECases++
}
function Expect-E2EThrow {
    param([scriptblock]$Action,[string]$Expected)
    $caught = $false
    try { & $Action } catch {
        $caught = $true
        if ($_.Exception.Message -notlike ('*' + $Expected + '*')) { throw ('E2E_WRONG_REJECTION:' + $Expected + ':' + $_.Exception.Message) }
    }
    if (-not $caught) { throw ('E2E_MISSING_REJECTION:' + $Expected) }
    $script:Stage44E2ECases++
}
function Get-E2ESha256 {
    param([byte[]]$Bytes)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { return [BitConverter]::ToString($sha.ComputeHash($Bytes)).Replace('-','').ToLowerInvariant() }
    finally { $sha.Dispose() }
}
function Convert-E2ETextBytes {
    param([string]$Text)
    return ,([Text.UTF8Encoding]::new($false).GetBytes($Text + [char]10))
}
function Convert-E2EMapBytes {
    param([System.Collections.IDictionary]$Map)
    $keys = @($Map.Keys)
    [Array]::Sort($keys,[StringComparer]::Ordinal)
    $lines = [Collections.Generic.List[string]]::new()
    foreach ($key in $keys) { $lines.Add(([string]$key + '=' + [string]$Map[$key])) }
    return ,([Text.UTF8Encoding]::new($false).GetBytes(($lines -join [char]10) + [char]10))
}
function Copy-E2EMap {
    param([System.Collections.IDictionary]$Map)
    $copy = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    foreach ($key in $Map.Keys) { $copy.Add([string]$key,[string]$Map[$key]) }
    return ,$copy
}
function New-E2EPhaseMap {
    param([string]$Phase,[string]$Sha,[long]$RunId,[long]$JobId,[long]$ArtifactId,[string]$ArtifactDigest,[long]$FinalizerArtifactId,[string]$FinalizerSha256)
    $values = [ordered]@{
        ASSERTIONS_PASSED='5027'; ASSERTIONS_FAILED='0'; ENDPOINTS='720'; RECTANGLES='320'
        STRUCTURAL_GUARDS='67'; SOURCE_CONTEXTS='72'; ORACLE_CONTEXTS='72'
        CANONICAL_JOBS='18_OF_18_SUCCESS'; STAGE43_ASSERTIONS='2215'
        FINALIZER_IDEMPOTENCY='PASS'; CANONICAL_VERIFY='SUCCESS'
        CI_SHA=$Sha; DEDICATED_RUN=[string]$RunId; DEDICATED_JOB=[string]$JobId
        CANONICAL_RUN=[string]$RunId; DEDICATED_ARTIFACT=[string]$ArtifactId
        DEDICATED_ARTIFACT_SHA256=$ArtifactDigest; FINALIZER_ARTIFACT=[string]$FinalizerArtifactId
        FINALIZER_SHA256=$FinalizerSha256; RUNTIME='5.1.26100.1'
    }
    $map = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    foreach ($key in $values.Keys) { $map.Add(('STAGE44_' + $Phase + '_' + $key),[string]$values[$key]) }
    return ,$map
}
function New-E2EMetadataStateBytes {
    param([string]$Shape,[string]$RepositoryRoot,[System.Collections.IDictionary]$PreflightMap,[System.Collections.IDictionary]$NativeMap,[System.Collections.IDictionary]$SealMap)
    [byte[]]$frozenBytes = Get-Stage44FrozenBytes -RepositoryRoot $RepositoryRoot
    $frozen = ConvertFrom-StrictStageMetadataBytes -Bytes $frozenBytes -RequiredKeys @()
    if (-not $frozen.Success -or $frozen.Values.Count -ne 796) { throw 'E2E_FROZEN_BASELINE' }
    $values = New-StrictStageMetadataDictionary
    foreach ($key in $frozen.Values.Keys) { $values.Add($key,[string]$frozen.Values[$key]) }
    $values['CURRENT_STAGE'] = '44'
    $values['CURRENT_DISCOVERY'] = '29'
    $plan = @{
        DISCOVERY='MOVING_NEIGHBOR_YEAR_GATE_INTERACTION'; PLANNING_STATUS='IMPLEMENTED_PREFLIGHT_VERIFIED'
        PLANNED_CALC_DAYS='6'; PLANNED_GATES_PER_CONTEXT='4'; PLANNED_TARGET_OFFSETS='-1,0,1'
        PLANNED_TARGET_DAYS='12'; PLANNED_SEALS='10'; PLANNED_ENDPOINTS='720'; PLANNED_RECTANGLES='320'
        PLANNED_STRUCTURAL_GUARDS='67'; PLANNED_SOURCE_CONTEXTS='72'; PLANNED_ORACLE_CONTEXTS='72'; PLANNED_ASSERTIONS='5027'
    }
    foreach ($key in $plan.Keys) { $values.Add(('STAGE44_' + $key),[string]$plan[$key]) }
    switch -CaseSensitive ($Shape) {
        'PENDING' { $values['LAST_COMPLETED_STAGE']='43'; $runtime='PENDING_NATIVE'; $accept='NOT_CLAIMED'; $seal='NOT_RUN'; $maps=@($PreflightMap) }
        'IMPLEMENTING' { $values['LAST_COMPLETED_STAGE']='44'; $runtime='EVIDENCE_ONLY_CONFIRMED'; $accept='IMPLEMENTING_SHA_ACCEPTED'; $seal='PENDING_NEW_SHA'; $maps=@($PreflightMap,$NativeMap) }
        'SEALED' { $values['LAST_COMPLETED_STAGE']='44'; $runtime='EVIDENCE_ONLY_CONFIRMED'; $accept='IMPLEMENTING_SHA_ACCEPTED'; $seal='PASS'; $maps=@($PreflightMap,$NativeMap,$SealMap) }
        default { throw 'E2E_UNKNOWN_METADATA_SHAPE' }
    }
    $values.Add('STAGE44_RUNTIME_VERIFICATION',$runtime)
    $values.Add('STAGE44_ACTIVATION',$runtime)
    $values.Add('STAGE44_NATIVE_ACCEPTANCE',$accept)
    $values.Add('STAGE44_SEAL_COMMIT_NATIVE_RECHECK',$seal)
    foreach ($map in $maps) {
        if ($null -eq $map) { throw 'E2E_MISSING_PHASE_MAP' }
        foreach ($key in $map.Keys) { $values.Add([string]$key,[string]$map[$key]) }
    }
    return ,(Convert-E2EMapBytes $values)
}
function Invoke-E2EGit {
    param([string]$Root,[string[]]$Arguments)
    $output = & git -C $Root @Arguments 2>&1
    if ($LASTEXITCODE -ne 0) { throw ('E2E_GIT:' + ($Arguments -join ' ') + ':' + ($output -join ' ')) }
    return (($output | Out-String).Trim())
}
function Initialize-E2EGit {
    param([string]$Root)
    [void][IO.Directory]::CreateDirectory($Root)
    [void](Invoke-E2EGit $Root @('init','-q'))
    [void](Invoke-E2EGit $Root @('config','user.name','Stage44 E2E'))
    [void](Invoke-E2EGit $Root @('config','user.email','stage44-e2e@example.invalid'))
    [void](Invoke-E2EGit $Root @('config','commit.gpgsign','false'))
    [void](Invoke-E2EGit $Root @('config','core.autocrlf','false'))
}
function Commit-E2EBytes {
    param([string]$Root,[byte[]]$Bytes,[string]$Message)
    [IO.File]::WriteAllBytes((Join-Path $Root 'DEVELOPMENT_STAGE.md'),$Bytes)
    [void](Invoke-E2EGit $Root @('add','--','DEVELOPMENT_STAGE.md'))
    [void](Invoke-E2EGit $Root @('commit','-q','-m',$Message))
    return (Invoke-E2EGit $Root @('rev-parse','HEAD'))
}
function Get-E2EBlob {
    param([string]$Root,[string]$Sha)
    return (Invoke-E2EGit $Root @('rev-parse',('{0}:DEVELOPMENT_STAGE.md' -f $Sha)))
}
function New-E2EZipBytes {
    param([System.Collections.IDictionary]$Entries)
    $memory = [IO.MemoryStream]::new()
    $archive = [IO.Compression.ZipArchive]::new($memory,[IO.Compression.ZipArchiveMode]::Create,$true)
    try {
        foreach ($name in $Entries.Keys) {
            $entry = $archive.CreateEntry([string]$name)
            $stream = $entry.Open()
            try { [byte[]]$data = $Entries[$name]; if ($data.Length -gt 0) { $stream.Write($data,0,$data.Length) } }
            finally { $stream.Dispose() }
        }
    } finally { $archive.Dispose() }
    $bytes = $memory.ToArray()
    $memory.Dispose()
    return ,$bytes
}
function New-E2EArtifact {
    param([long]$Id,[string]$Name,[byte[]]$Bytes,[long]$RunId,[string]$Sha)
    return [pscustomobject]@{
        id=$Id; name=$Name; digest=('sha256:' + (Get-E2ESha256 $Bytes)); size_in_bytes=[long]$Bytes.Length; expired=$false
        workflow_run=[pscustomobject]@{id=$RunId;repository_id=9001;head_repository_id=9001;head_sha=$Sha;head_branch='PowerShell+Tagalog'}
    }
}
function New-E2EStep {
    param([string]$Name,[string]$Status='completed',[object]$Conclusion='success')
    return [pscustomobject]@{name=$Name;status=$Status;conclusion=$Conclusion}
}
function New-E2EJobs {
    param($Profile,[long]$RunId)
    $preflightName = 'Stage44 bounded moving-gate preflight (not activation) / stage44-preflight'
    $base = @($script:Stage44TrustedEvidenceRequiredJobs | Where-Object { $_ -cne $preflightName })
    $names = @($base); $names += $preflightName; $names += $Profile.NumericalJob; $names += $Profile.Adjudicator
    if ($names.Count -ne 20) { throw 'E2E_EXPECTED_20_JOBS' }
    $jobs = @(); $id = 15000
    foreach ($name in $names) {
        $steps = @(); $status = 'completed'; $conclusion = 'success'
        if ($name -ceq $preflightName) { $conclusion='skipped' }
        if ($name -ceq 'verify') { $steps += New-E2EStep 'Verify canonical names lock' }
        if ($name -ceq $Profile.NumericalJob) {
            $steps += New-E2EStep $Profile.NumericalStep
            $steps += New-E2EStep 'Require candidate evidence files'
            $steps += New-E2EStep $Profile.UploadStep
        }
        if ($name -ceq $Profile.Adjudicator) {
            $status='in_progress'; $conclusion=$null
            $steps += New-E2EStep 'Independently acquire candidate evidence' 'in_progress' $null
            $steps += New-E2EStep 'Retain candidate trusted manifest' 'queued' $null
        }
        if ($name -ceq 'Stage43 preflight: independent oracle at neighboring year gates') {
            foreach ($step in @(
                'Run 42-case fail-closed Stage43 metadata-state classifier regression',
                'Retain Stage43 classifier regression evidence',
                'Stage44 strict metadata classifier synthetic regression (not activation)',
                'Retain Stage44 synthetic classifier evidence',
                'Stage44 isolated candidate acquisition QA (not activation)',
                'Retain Stage44 isolated candidate acquisition QA',
                'Stage44 isolated completed candidate helper QA (not activation)',
                'Retain Stage44 isolated completed candidate helper QA',
                'Verify exact-SHA Windows PowerShell 5.1 Stage43 lifecycle profile and bounded oracle',
                'Require Stage43 lifecycle evidence files',
                'Retain Stage43 lifecycle regression evidence'
            )) { $steps += New-E2EStep $step }
        }
        if ($name -ceq 'Native Windows PowerShell 5.1 Stage29+Stage30 and regressions') {
            $steps += New-E2EStep 'Verify sealed Stage 23 finalizer idempotency twice'
            $steps += New-E2EStep 'Retain Stage 23 finalizer idempotency evidence'
        }
        $jobs += [pscustomobject]@{id=$id;name=$name;status=$status;conclusion=$conclusion;run_id=$RunId;steps=$steps}
        $id++
    }
    return ,$jobs
}

function Update-E2EArtifactZip {
    param($Fixture,[long]$Id,[byte[]]$Bytes)
    $Fixture.State.ZipBytes[$Id] = $Bytes
    $artifact = @($Fixture.State.Artifacts | Where-Object { [long]$_.id -eq $Id })[0]
    if ($null -eq $artifact) { throw 'E2E_ARTIFACT_NOT_FOUND' }
    $artifact.digest = 'sha256:' + (Get-E2ESha256 $Bytes)
    $artifact.size_in_bytes = [long]$Bytes.Length
}
function New-E2EFixture {
    param([ValidateSet('NATIVE','SEAL')][string]$Phase,[long]$RunId)
    $root = Join-Path ([IO.Path]::GetTempPath()) ('stage44-candidate-e2e-' + [Guid]::NewGuid().ToString('N'))
    Initialize-E2EGit $root
    [byte[]]$frozen = Get-Stage44FrozenBytes -RepositoryRoot (Split-Path -Parent $PSScriptRoot)
    $baseSha = Commit-E2EBytes $root $frozen 'frozen Stage43 baseline'
    $preflightMap = New-E2EPhaseMap 'PREFLIGHT' $baseSha ($RunId - 100) ($RunId - 99) ($RunId - 98) ('a'*64) ($RunId - 97) (Get-E2ESha256 $frozen)
    if ($Phase -ceq 'NATIVE') {
        [byte[]]$development = New-E2EMetadataStateBytes 'PENDING' $root $preflightMap $null $null
        $candidateSha = Commit-E2EBytes $root $development 'Stage44 native candidate metadata'
    } else {
        [byte[]]$pending = New-E2EMetadataStateBytes 'PENDING' $root $preflightMap $null $null
        $nativeSha = Commit-E2EBytes $root $pending 'Stage44 native candidate metadata'
        $nativeMap = New-E2EPhaseMap 'NATIVE' $nativeSha ($RunId - 200) ($RunId - 199) ($RunId - 198) ('b'*64) ($RunId - 197) (Get-E2ESha256 $pending)
        [byte[]]$development = New-E2EMetadataStateBytes 'IMPLEMENTING' $root $preflightMap $nativeMap $null
        $candidateSha = Commit-E2EBytes $root $development 'Stage44 seal candidate metadata'
    }
    $profile = Get-Stage44CandidateAcquisitionProfile $Phase
    $blob = Get-E2EBlob $root $candidateSha
    $run = [pscustomobject]@{
        id=$RunId; status='in_progress'; conclusion=$null; run_attempt=1
        head_sha=$candidateSha; head_branch='PowerShell+Tagalog'; event='push'
        path='.github/workflows/canonical-names-lock.yml'
        repository=[pscustomobject]@{full_name=$script:Stage44E2ERepo;id=9001}
        head_repository=[pscustomobject]@{full_name=$script:Stage44E2ERepo;id=9001}
    }
    $numericalMetadata = [ordered]@{
        PROJECT_ID='PC-BRANCH-POWERSHELL-TAGALOG'; STAGE44_PHASE=$Phase; STAGE44_ROUTE=$profile.Route
        STAGE44_CHECKED_OUT_SHA=$candidateSha; STAGE44_RUN_ID=[string]$RunId; STAGE44_RUN_ATTEMPT='1'
        STAGE44_RUNTIME='5.1.26100.1'; STAGE44_METADATA_BLOB=$blob; STAGE44_CANDIDATE_ACCEPTANCE='NOT_CLAIMED'
    }
    $numericalTranscript = @(
        ('STAGE44_AUTHORIZED_CANDIDATE_ROUTE=' + $profile.Route),
        ('STAGE44_NUMERICAL_EXECUTION_ROUTE=' + $profile.Route),
        ('STAGE44_CANDIDATE_PHASE=' + $profile.Route),
        'STAGE44_CANDIDATE_NUMERICAL_RESULT=BOUNDED_ORACLE_PASS',
        'STAGE44_CANDIDATE_ACCEPTANCE=NOT_CLAIMED',
        'STAGE44_ASSERTIONS_PASSED=5027','STAGE44_ASSERTIONS_FAILED=0',
        'STAGE44_SOURCE_CONTEXTS=72','STAGE44_ORACLE_CONTEXTS=72',
        'STAGE44_ENDPOINTS=720','STAGE44_RECTANGLES=320','STAGE44_STRUCTURAL_GUARDS=67'
    ) -join [char]10
    $numericalZip = New-E2EZipBytes ([ordered]@{
        'stage44-candidate-metadata.txt'=(Convert-E2EMapBytes $numericalMetadata)
        'stage44-candidate-transcript.txt'=(Convert-E2ETextBytes $numericalTranscript)
        'DEVELOPMENT_STAGE.md'=$development
    })
    $artifacts = @(); $zipBytes = @{}
    $artifacts += New-E2EArtifact 1001 $profile.Artifact $numericalZip $RunId $candidateSha
    $zipBytes[[long]1001] = $numericalZip

    $stage43Metadata = [ordered]@{
        PROJECT_ID='PC-BRANCH-POWERSHELL-TAGALOG'; STAGE43_CHECKED_OUT_SHA=$candidateSha
        STAGE43_RUNTIME='5.1.26100.1'; STAGE43_PLANNED_ASSERTIONS='2215'
        STAGE43_METADATA_PROFILE='SEALED_SHAPE_ONLY'; STAGE43_RUNTIME_VERIFICATION='EVIDENCE_ONLY_CONFIRMED'
        STAGE43_ACTIVATION='EVIDENCE_ONLY_CONFIRMED'; STAGE43_NATIVE_ACCEPTANCE='IMPLEMENTING_SHA_ACCEPTED'
        STAGE43_STAGE_SEAL='CLAIM_RECORDED_NOT_REVALIDATED'; STAGE43_SEALED_STATE_REGRESSION='PASS'
        STAGE43_SCOPE='2_CONTEXTS_4_GATES_3_OFFSETS_10_SEALS'; STAGE43_PLANNED_ENDPOINTS='240'
        STAGE43_PLANNED_TARGET_PAIRS='160'; STAGE43_PLANNED_SEAL_PAIRS='216'; STAGE43_PLANNED_STRUCTURAL_GUARDS='23'
    }
    $stage43Transcript = @(
        'STAGE43_ENDPOINTS=240','STAGE43_TARGET_PAIRS=160','STAGE43_SEAL_PAIRS=216'
        'STAGE43_STRUCTURAL_GUARDS=23','STAGE43_ASSERTIONS_PASSED=2215','STAGE43_ASSERTIONS_FAILED=0'
        'STAGE43_SEALED_STATE_REGRESSION=PASS','STAGE43_STAGE_SEAL=CLAIM_RECORDED_NOT_REVALIDATED'
    ) -join [char]10
    $stage43Zip = New-E2EZipBytes ([ordered]@{
        'stage43-lifecycle-metadata.txt'=(Convert-E2EMapBytes $stage43Metadata)
        'stage43-lifecycle-transcript.txt'=(Convert-E2ETextBytes $stage43Transcript)
        'DEVELOPMENT_STAGE.md'=$development
    })
    $artifacts += New-E2EArtifact 1002 'powershell-tagalog-stage43-lifecycle-regression' $stage43Zip $RunId $candidateSha
    $zipBytes[[long]1002] = $stage43Zip

    $classifierTranscript = @(
        'STAGE44_BOUNDARY_ASSERTIONS_PASSED=8','STAGE44_BOUNDARY_ASSERTIONS_FAILED=0'
        'STAGE44_CLASSIFIER_ASSERTIONS_PASSED=240','STAGE44_CLASSIFIER_ASSERTIONS_FAILED=0'
        'STAGE44_CLASSIFIER_RESULT=PASS_SHAPE_ONLY'
        'STAGE44_TRUSTED_EVIDENCE_CASES_PASSED=32','STAGE44_TRUSTED_EVIDENCE_CASES_FAILED=0'
        'STAGE44_TRUSTED_EVIDENCE_RESULT=PASS_SYNTHETIC_GATES'
    ) -join [char]10
    $classifierZip = New-E2EZipBytes ([ordered]@{'stage44-classifier-transcript.txt'=(Convert-E2ETextBytes $classifierTranscript)})
    $artifacts += New-E2EArtifact 1003 'powershell-tagalog-stage44-classifier-regression' $classifierZip $RunId $candidateSha
    $zipBytes[[long]1003] = $classifierZip

    $stateMetadata = [ordered]@{
        PROJECT_ID='PC-BRANCH-POWERSHELL-TAGALOG'; STAGE_METADATA_STATE_HEAD_SHA=$candidateSha
        STAGE_METADATA_STATE_RUNTIME='5.1.26100.1'; STAGE_METADATA_STATE_EXPECTED_CASES='42'
        STAGE_METADATA_STATE_REGRESSION='PASS'
    }
    $stateTranscript = @('STAGE_METADATA_STATE_CASES_PASSED=42','STAGE_METADATA_STATE_RESULT=PASS','STAGE43_ACCEPTANCE=NOT_CLAIMED_BY_SHAPE_TESTS') -join [char]10
    $stateZip = New-E2EZipBytes ([ordered]@{
        'stage-metadata-state-metadata.txt'=(Convert-E2EMapBytes $stateMetadata)
        'stage-metadata-state-transcript.txt'=(Convert-E2ETextBytes $stateTranscript)
        'DEVELOPMENT_STAGE.md'=$development
    })
    $artifacts += New-E2EArtifact 1004 'powershell-tagalog-stage43-metadata-state-regression' $stateZip $RunId $candidateSha
    $zipBytes[[long]1004] = $stateZip

    $historicalHash = (Get-E2ESha256 $development).ToUpperInvariant()
    $finalizerSummary = [ordered]@{
        TEST='STAGE23_FINALIZE_IDEMPOTENCY'; PS_VERSION='5.1.26100.1'; BRANCH='PowerShell+Tagalog'; HEAD=$candidateSha
        KNOWN_PATCH11_HEAD='7e895d374962dbc57a68035eef02f76a365af440'; SHA256_BEFORE=$historicalHash
        RUN_1_EXIT_CODE='0'; RUN_1_ALREADY_FINALIZED='True'; RUN_1_STDERR_LENGTH='0'; RUN_1_SHA256_AFTER=$historicalHash
        RUN_2_EXIT_CODE='0'; RUN_2_ALREADY_FINALIZED='True'; RUN_2_STDERR_LENGTH='0'; RUN_2_SHA256_AFTER=$historicalHash
        RESULT='PASS'
    }
    $finalizerPrefix='Stage23-Finalize-Idempotency-fixture/'
    $finalizerZip = New-E2EZipBytes ([ordered]@{
        ($finalizerPrefix+'summary.txt')=(Convert-E2EMapBytes $finalizerSummary)
        ($finalizerPrefix+'run1-stage-diff.txt')=([byte[]]@())
        ($finalizerPrefix+'run1-stderr.txt')=([byte[]]@())
        ($finalizerPrefix+'run1-stdout.txt')=(Convert-E2ETextBytes 'first finalizer invocation')
        ($finalizerPrefix+'run2-stage-diff.txt')=([byte[]]@())
        ($finalizerPrefix+'run2-stderr.txt')=([byte[]]@())
        ($finalizerPrefix+'run2-stdout.txt')=(Convert-E2ETextBytes 'second finalizer invocation')
    })
    $artifacts += New-E2EArtifact 1005 'native-powershell-tagalog-stage23-finalizer-idempotency' $finalizerZip $RunId $candidateSha
    $zipBytes[[long]1005] = $finalizerZip

    $state = @{Run=$run;Jobs=(New-E2EJobs $profile $RunId);Artifacts=$artifacts;ZipBytes=$zipBytes}
    $base = 'https://api.github.com/repos/' + $script:Stage44E2ERepo + '/actions/runs/' + $RunId
    $apiGet = {
        param($uri,$tokenValue)
        if ($uri -ceq $base) { return $state.Run }
        if ($uri -ceq ($base + '/jobs?per_page=100')) { return [pscustomobject]@{total_count=$state.Jobs.Count;jobs=$state.Jobs} }
        if ($uri -ceq ($base + '/artifacts?per_page=100')) { return [pscustomobject]@{total_count=$state.Artifacts.Count;artifacts=$state.Artifacts} }
        throw ('E2E_UNEXPECTED_API_URI:' + $uri)
    }.GetNewClosure()
    $artifactDownload = {
        param($repository,$artifactId,$tokenValue)
        $key = [long]$artifactId
        if (-not $state.ZipBytes.ContainsKey($key)) { throw ('E2E_UNKNOWN_ARTIFACT:' + $key) }
        return ,([byte[]]$state.ZipBytes[$key])
    }.GetNewClosure()
    return [pscustomobject]@{Root=$root;State=$state;Profile=$profile;Phase=$Phase;RunId=$RunId;Sha=$candidateSha;ApiGet=$apiGet;ArtifactDownload=$artifactDownload}
}
function Complete-E2EFixture {
    param($Fixture)
    $outputPath = Join-Path $Fixture.Root 'stage44-candidate-trusted-evidence.txt'
    $written = Invoke-Stage44CompletedCandidateManifest -Phase $Fixture.Phase -Repository $script:Stage44E2ERepo -RunId $Fixture.RunId -ExpectedSha $Fixture.Sha -RepositoryRoot $Fixture.Root -Token 'fixture-token' -OutputPath $outputPath -ApiGet $Fixture.ApiGet -ArtifactDownload $Fixture.ArtifactDownload
    Assert-E2E ($written.Status -ceq 'CURRENT_RUN_MANIFEST_WRITTEN') ($Fixture.Phase + '_current_run_manifest_status')
    Assert-E2E ($written.ManifestCount -eq 33) ($Fixture.Phase + '_manifest_33_keys')
    $manifestBytes = [IO.File]::ReadAllBytes($outputPath)
    $manifestZip = New-E2EZipBytes ([ordered]@{'stage44-candidate-trusted-evidence.txt'=$manifestBytes})
    $manifestArtifact = New-E2EArtifact 1006 $Fixture.Profile.ManifestArtifact $manifestZip $Fixture.RunId $Fixture.Sha
    $Fixture.State.Artifacts = @($Fixture.State.Artifacts) + @($manifestArtifact)
    $Fixture.State.ZipBytes[[long]1006] = $manifestZip
    $Fixture.State.Run.status = 'completed'; $Fixture.State.Run.conclusion = 'success'
    $adjudicator = @($Fixture.State.Jobs | Where-Object { $_.name -ceq $Fixture.Profile.Adjudicator })[0]
    $adjudicator.status = 'completed'; $adjudicator.conclusion = 'success'
    foreach ($step in $adjudicator.steps) { $step.status='completed'; $step.conclusion='success' }
    $completed = Get-Stage44CompletedCandidateEvidence -Phase $Fixture.Phase -Repository $script:Stage44E2ERepo -RunId $Fixture.RunId -ExpectedSha $Fixture.Sha -RepositoryRoot $Fixture.Root -Token 'fixture-token' -ApiGet $Fixture.ApiGet -ArtifactDownload $Fixture.ArtifactDownload
    Assert-E2E ($completed.Status -ceq 'COMPLETED_CANDIDATE_EVIDENCE_ONLY') ($Fixture.Phase + '_completed_run_status')
    Assert-E2E ($completed.ManifestValues.Count -eq 33) ($Fixture.Phase + '_completed_manifest_33_keys')
    Assert-E2E ($completed.Evidence.Count -eq 20) ($Fixture.Phase + '_completed_phase_map_20_keys')
    return $completed
}
function Test-E2ECandidatePhase {
    param([string]$Phase,[long]$RunId)
    $fixture = New-E2EFixture $Phase $RunId
    try {
        [void](Complete-E2EFixture $fixture)
        $originalStage43 = [byte[]]$fixture.State.ZipBytes[[long]1002]
        $stage43Entries = Read-Stage44CandidateZipEntries $originalStage43
        [byte[]]$raw = $stage43Entries['DEVELOPMENT_STAGE.md']
        [byte[]]$badRaw = [byte[]]::new($raw.Length + 1)
        [Array]::Copy($raw,$badRaw,$raw.Length)
        $badRaw[$badRaw.Length-1] = 10
        $stage43Entries['DEVELOPMENT_STAGE.md'] = $badRaw
        Update-E2EArtifactZip $fixture 1002 (New-E2EZipBytes $stage43Entries)
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'CANDIDATE_STAGE43_GIT_BYTES'
        Update-E2EArtifactZip $fixture 1002 $originalStage43

        $originalFinalizer = [byte[]]$fixture.State.ZipBytes[[long]1005]
        $finalizerEntries = Read-Stage44CandidateZipEntries $originalFinalizer
        $summaryPath = 'Stage23-Finalize-Idempotency-fixture/summary.txt'
        $summaryText = Get-Stage44TextFromBytes $finalizerEntries[$summaryPath]
        $badSummary = [regex]::Replace($summaryText,'(?m)^SHA256_BEFORE=[0-9A-Fa-f]{64}$',('SHA256_BEFORE=' + ('0'*64)))
        $finalizerEntries[$summaryPath] = Convert-E2ETextBytes $badSummary
        Update-E2EArtifactZip $fixture 1005 (New-E2EZipBytes $finalizerEntries)
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'CANDIDATE_FINALIZER_HISTORICAL_BYTES'
        Update-E2EArtifactZip $fixture 1005 $originalFinalizer

        $originalManifest = [byte[]]$fixture.State.ZipBytes[[long]1006]
        $manifestEntries = Read-Stage44CandidateZipEntries $originalManifest
        $manifestText = Get-Stage44TextFromBytes $manifestEntries['stage44-candidate-trusted-evidence.txt']
        $badManifestText = [regex]::Replace($manifestText,'(?m)^STAGE44_RUN_ID=[0-9]+$','STAGE44_RUN_ID=999999')
        $manifestEntries['stage44-candidate-trusted-evidence.txt'] = Convert-E2ETextBytes $badManifestText
        Update-E2EArtifactZip $fixture 1006 (New-E2EZipBytes $manifestEntries)
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'MANIFEST_STAGE44_RUN_ID'
        Update-E2EArtifactZip $fixture 1006 $originalManifest

        $fixture.State.Run.status='in_progress'; $fixture.State.Run.conclusion=$null
        $adjudicator = @($fixture.State.Jobs | Where-Object { $_.name -ceq $fixture.Profile.Adjudicator })[0]
        $adjudicator.status='in_progress'; $adjudicator.conclusion=$null
        $adjudicator.steps[0].status='in_progress'; $adjudicator.steps[0].conclusion=$null
        $adjudicator.steps[1].status='queued'; $adjudicator.steps[1].conclusion=$null
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload -CurrentRun } 'STAGE44_CANDIDATE_MANIFEST_ALREADY_EXISTS'
        Expect-E2EThrow { Invoke-Stage44CompletedCandidateManifest -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -OutputPath (Join-Path $fixture.Root 'stage44-candidate-trusted-evidence.txt') -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'STAGE44_CANDIDATE_ENTRY_OUTPUT_EXISTS'
    } finally {
        Remove-Item -LiteralPath $fixture.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
}
function New-E2EJoinFixture {
    param([ValidateSet('VALID','BAD_PRIOR','BAD_ORDER')][string]$Mode)
    $root = Join-Path ([IO.Path]::GetTempPath()) ('stage44-join-e2e-' + [Guid]::NewGuid().ToString('N'))
    Initialize-E2EGit $root
    [byte[]]$frozen = Get-Stage44FrozenBytes -RepositoryRoot (Split-Path -Parent $PSScriptRoot)
    $baseSha = Commit-E2EBytes $root $frozen 'frozen Stage43 baseline'
    $preflightMap = New-E2EPhaseMap 'PREFLIGHT' $baseSha 5101 5102 5103 ('a'*64) 5104 (Get-E2ESha256 $frozen)
    $historicalPreflight = $preflightMap
    if ($Mode -ceq 'BAD_PRIOR') {
        $historicalPreflight = Copy-E2EMap $preflightMap
        $historicalPreflight['STAGE44_PREFLIGHT_DEDICATED_ARTIFACT_SHA256'] = 'f'*64
    }
    [byte[]]$pendingBytes = New-E2EMetadataStateBytes 'PENDING' $root $historicalPreflight $null $null
    $pendingSha = Commit-E2EBytes $root $pendingBytes 'Stage44 native candidate SHA'
    $nativeBlob = Get-E2EBlob $root $pendingSha
    $nativeReceipt = [pscustomobject]@{
        Status='NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED'; Phase='NATIVE'; Route='IMPLEMENTATION_CANDIDATE'
        Attempt=1; RunId=5201; JobId=5202; ArtifactId=5203; ArtifactDigest=('b'*64)
        Sha=$pendingSha; MetadataBlob=$nativeBlob; Runtime='5.1.26100.1'
    }
    $nativeMap = New-Stage44CompletedCandidateMap $nativeReceipt ([pscustomobject]@{id=5204}) (Get-E2ESha256 $pendingBytes)
    [byte[]]$implementingBytes = New-E2EMetadataStateBytes 'IMPLEMENTING' $root $historicalPreflight $nativeMap $null
    if ($Mode -ceq 'BAD_ORDER') { [void](Invoke-E2EGit $root @('checkout','-q','--detach',$baseSha)) }
    $implementingSha = Commit-E2EBytes $root $implementingBytes 'Stage44 seal candidate SHA'
    $sealBlob = Get-E2EBlob $root $implementingSha
    $sealReceipt = [pscustomobject]@{
        Status='NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED'; Phase='SEAL'; Route='NATIVE_EVIDENCE_CANDIDATE'
        Attempt=1; RunId=5301; JobId=5302; ArtifactId=5303; ArtifactDigest=('c'*64)
        Sha=$implementingSha; MetadataBlob=$sealBlob; Runtime='5.1.26100.1'
    }
    $sealMap = New-Stage44CompletedCandidateMap $sealReceipt ([pscustomobject]@{id=5304}) (Get-E2ESha256 $implementingBytes)
    [byte[]]$sealedBytes = New-E2EMetadataStateBytes 'SEALED' $root $historicalPreflight $nativeMap $sealMap
    if ($Mode -ceq 'BAD_ORDER') {
        [IO.File]::WriteAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'),$sealedBytes)
        [void](Invoke-E2EGit $root @('add','--','DEVELOPMENT_STAGE.md'))
        $tree = Invoke-E2EGit $root @('write-tree')
        $currentHead = Invoke-E2EGit $root @('commit-tree',$tree,'-p',$pendingSha,'-p',$implementingSha,'-m','Stage44 test merge with out-of-order seal')
        [void](Invoke-E2EGit $root @('update-ref','HEAD',$currentHead))
    } else {
        $currentHead = Commit-E2EBytes $root $sealedBytes 'Stage44 sealed metadata'
    }
    $preflightRun = [pscustomobject]@{id=5101;head_sha=$baseSha;head_branch='PowerShell+Tagalog';run_attempt=1;status='completed';conclusion='success'}
    $nativeRun = [pscustomobject]@{id=5201;head_sha=$pendingSha;head_branch='PowerShell+Tagalog';run_attempt=1;status='completed';conclusion='success'}
    $sealRun = [pscustomobject]@{id=5301;head_sha=$implementingSha;head_branch='PowerShell+Tagalog';run_attempt=1;status='completed';conclusion='success'}
    $preflightItem = New-Stage44PreflightPhaseEvidence -TrustedResult ([pscustomobject]@{Run=$preflightRun;Evidence=$preflightMap}) -RepositoryRoot $root
    $nativeItem = [pscustomobject]@{Status='COMPLETED_CANDIDATE_EVIDENCE_ONLY';Phase='NATIVE';Evidence=$nativeMap;Receipt=$nativeReceipt;Run=$nativeRun;HistoricalBytes=$pendingBytes}
    $sealItem = [pscustomobject]@{Status='COMPLETED_CANDIDATE_EVIDENCE_ONLY';Phase='SEAL';Evidence=$sealMap;Receipt=$sealReceipt;Run=$sealRun;HistoricalBytes=$implementingBytes}
    $state = Get-Stage44MetadataState -Bytes $sealedBytes -RepositoryRoot $root
    return [pscustomobject]@{Root=$root;PreflightItem=$preflightItem;NativeItem=$nativeItem;SealItem=$sealItem;PendingSha=$pendingSha;ImplementingSha=$implementingSha;CurrentHead=$currentHead;State=$state;PendingBytes=$pendingBytes;ImplementingBytes=$implementingBytes}
}
function Test-E2EJoin {
    $fixture = New-E2EJoinFixture 'VALID'
    try {
        [void](Invoke-E2EGit $fixture.Root @('checkout','-q','--detach',$fixture.PendingSha))
        $pendingState = Get-Stage44MetadataState -Bytes $fixture.PendingBytes -RepositoryRoot $fixture.Root
        $joined20 = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem) -State $pendingState -RepositoryRoot $fixture.Root -ExpectedHead $fixture.PendingSha
        Assert-E2E ($joined20.Count -eq 20) 'ordinal_20_map'

        $badMap = Copy-E2EMap $fixture.PreflightItem.Evidence
        [void]$badMap.Remove('STAGE44_PREFLIGHT_RUNTIME')
        $badMap.Add('STAGE44_PREFLIGHT_EXTRA','unexpected')
        $badPreflight = [pscustomobject]@{Status=$fixture.PreflightItem.Status;Phase='PREFLIGHT';Evidence=$badMap;Run=$fixture.PreflightItem.Run;HistoricalBytes=$fixture.PreflightItem.HistoricalBytes}
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($badPreflight) -State $pendingState -RepositoryRoot $fixture.Root -ExpectedHead $fixture.PendingSha } 'STAGE44_CANDIDATE_JOIN_MAP_KEYSET'

        [void](Invoke-E2EGit $fixture.Root @('checkout','-q','--detach',$fixture.ImplementingSha))
        $implementingState = Get-Stage44MetadataState -Bytes $fixture.ImplementingBytes -RepositoryRoot $fixture.Root
        $joined40 = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$fixture.NativeItem) -State $implementingState -RepositoryRoot $fixture.Root -ExpectedHead $fixture.ImplementingSha
        Assert-E2E ($joined40.Count -eq 40) 'ordinal_40_map'

        [void](Invoke-E2EGit $fixture.Root @('checkout','-q','--detach',$fixture.CurrentHead))
        $joined60 = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$fixture.NativeItem,$fixture.SealItem) -State $fixture.State -RepositoryRoot $fixture.Root -ExpectedHead $fixture.CurrentHead
        Assert-E2E ($joined60.Count -eq 60) 'ordinal_60_map'

        [byte[]]$badRaw = [byte[]]::new($fixture.NativeItem.HistoricalBytes.Length + 1)
        [Array]::Copy($fixture.NativeItem.HistoricalBytes,$badRaw,$fixture.NativeItem.HistoricalBytes.Length)
        $badRaw[$badRaw.Length-1]=10
        $badNative = [pscustomobject]@{Status=$fixture.NativeItem.Status;Phase='NATIVE';Evidence=$fixture.NativeItem.Evidence;Receipt=$fixture.NativeItem.Receipt;Run=$fixture.NativeItem.Run;HistoricalBytes=$badRaw}
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$badNative,$fixture.SealItem) -State $fixture.State -RepositoryRoot $fixture.Root -ExpectedHead $fixture.CurrentHead } 'STAGE44_CANDIDATE_JOIN_HISTORICAL_RAW_BYTES'

        $badFinalizerMap = Copy-E2EMap $fixture.NativeItem.Evidence
        $badFinalizerMap['STAGE44_NATIVE_FINALIZER_SHA256'] = '0'*64
        $badFinalizerNative = [pscustomobject]@{Status=$fixture.NativeItem.Status;Phase='NATIVE';Evidence=$badFinalizerMap;Receipt=$fixture.NativeItem.Receipt;Run=$fixture.NativeItem.Run;HistoricalBytes=$fixture.NativeItem.HistoricalBytes}
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$badFinalizerNative,$fixture.SealItem) -State $fixture.State -RepositoryRoot $fixture.Root -ExpectedHead $fixture.CurrentHead } 'CANDIDATE_JOIN_FINALIZER_RAW_GIT_SHA256'
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem) -State $pendingState -RepositoryRoot $fixture.Root -ExpectedHead ('0'*40) } 'STAGE44_CANDIDATE_JOIN_CHECKOUT_HEAD'
    } finally {
        Remove-Item -LiteralPath $fixture.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
    $prior = New-E2EJoinFixture 'BAD_PRIOR'
    try {
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($prior.PreflightItem,$prior.NativeItem,$prior.SealItem) -State $prior.State -RepositoryRoot $prior.Root -ExpectedHead $prior.CurrentHead } 'STAGE44_CANDIDATE_JOIN_HISTORICAL_BINDING'
    } finally {
        Remove-Item -LiteralPath $prior.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
    $order = New-E2EJoinFixture 'BAD_ORDER'
    try {
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($order.PreflightItem,$order.NativeItem,$order.SealItem) -State $order.State -RepositoryRoot $order.Root -ExpectedHead $order.CurrentHead } 'STAGE44_CANDIDATE_JOIN_PHASE_ORDER'
    } finally {
        Remove-Item -LiteralPath $order.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
}

try {
    Test-E2ECandidatePhase 'NATIVE' 7100
    Test-E2ECandidatePhase 'SEAL' 8100
    Test-E2EJoin
    $entryScript = Get-Content -LiteralPath (Join-Path (Split-Path -Parent $PSScriptRoot) 'scripts\Stage44ProduceCandidateManifest.ps1') -Raw
    Assert-E2E ($entryScript.Contains('GITHUB_RUN_ID') -and $entryScript.Contains('GITHUB_SHA') -and $entryScript.Contains('GITHUB_REPOSITORY') -and $entryScript.Contains('Invoke-Stage44CompletedCandidateManifest')) 'independent_current_run_entrypoint'
    if ($script:Stage44E2ECases -ne 30) { throw ('E2E_CASE_COUNT:' + $script:Stage44E2ECases) }
    Write-Host ('STAGE44_COMPLETED_CANDIDATE_E2E_CASES_PASSED=' + $script:Stage44E2ECases)
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_CASES_FAILED=0'
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_RESULT=PASS_SYNTHETIC_API_ZIP_AND_GIT_FIXTURES_ONLY'
} catch {
    Write-Host ('STAGE44_COMPLETED_CANDIDATE_E2E_CASES_PASSED=' + $script:Stage44E2ECases)
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_CASES_FAILED=1'
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_RESULT=FAIL'
    throw
}
,('SHA256_BEFORE=' + ('0'*64)))
        $finalizerEntries[$summaryPath] = Convert-E2ETextBytes $badSummary
        Update-E2EArtifactZip $fixture 1005 (New-E2EZipBytes $finalizerEntries)
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'CANDIDATE_FINALIZER_HISTORICAL_BYTES'
        Update-E2EArtifactZip $fixture 1005 $originalFinalizer

        $originalManifest = [byte[]]$fixture.State.ZipBytes[[long]1006]
        $manifestEntries = Read-Stage44CandidateZipEntries $originalManifest
        $manifestText = Get-Stage44TextFromBytes $manifestEntries['stage44-candidate-trusted-evidence.txt']
        $badManifestText = [regex]::Replace($manifestText,'(?m)^STAGE44_RUN_ID=[0-9]+$','STAGE44_RUN_ID=999999')
        $manifestEntries['stage44-candidate-trusted-evidence.txt'] = Convert-E2ETextBytes $badManifestText
        Update-E2EArtifactZip $fixture 1006 (New-E2EZipBytes $manifestEntries)
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'MANIFEST_STAGE44_RUN_ID'
        Update-E2EArtifactZip $fixture 1006 $originalManifest

        $fixture.State.Run.status='in_progress'; $fixture.State.Run.conclusion=$null
        $adjudicator = @($fixture.State.Jobs | Where-Object { $_.name -ceq $fixture.Profile.Adjudicator })[0]
        $adjudicator.status='in_progress'; $adjudicator.conclusion=$null
        $adjudicator.steps[0].status='in_progress'; $adjudicator.steps[0].conclusion=$null
        $adjudicator.steps[1].status='queued'; $adjudicator.steps[1].conclusion=$null
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload -CurrentRun } 'STAGE44_CANDIDATE_MANIFEST_ALREADY_EXISTS'
        Expect-E2EThrow { Invoke-Stage44CompletedCandidateManifest -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -OutputPath (Join-Path $fixture.Root 'stage44-candidate-trusted-evidence.txt') -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'STAGE44_CANDIDATE_ENTRY_OUTPUT_EXISTS'
    } finally {
        Remove-Item -LiteralPath $fixture.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
}
function New-E2EJoinFixture {
    param([ValidateSet('VALID','BAD_PRIOR','BAD_ORDER')][string]$Mode)
    $root = Join-Path ([IO.Path]::GetTempPath()) ('stage44-join-e2e-' + [Guid]::NewGuid().ToString('N'))
    Initialize-E2EGit $root
    [byte[]]$frozen = Get-Stage44FrozenBytes -RepositoryRoot (Split-Path -Parent $PSScriptRoot)
    $baseSha = Commit-E2EBytes $root $frozen 'frozen Stage43 baseline'
    $preflightMap = New-E2EPhaseMap 'PREFLIGHT' $baseSha 5101 5102 5103 ('a'*64) 5104 (Get-E2ESha256 $frozen)
    $historicalPreflight = $preflightMap
    if ($Mode -ceq 'BAD_PRIOR') {
        $historicalPreflight = Copy-E2EMap $preflightMap
        $historicalPreflight['STAGE44_PREFLIGHT_DEDICATED_ARTIFACT_SHA256'] = 'f'*64
    }
    [byte[]]$pendingBytes = New-E2EMetadataStateBytes 'PENDING' $root $historicalPreflight $null $null
    $pendingSha = Commit-E2EBytes $root $pendingBytes 'Stage44 native candidate SHA'
    $nativeBlob = Get-E2EBlob $root $pendingSha
    $nativeReceipt = [pscustomobject]@{
        Status='NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED'; Phase='NATIVE'; Route='IMPLEMENTATION_CANDIDATE'
        Attempt=1; RunId=5201; JobId=5202; ArtifactId=5203; ArtifactDigest=('b'*64)
        Sha=$pendingSha; MetadataBlob=$nativeBlob; Runtime='5.1.26100.1'
    }
    $nativeMap = New-Stage44CompletedCandidateMap $nativeReceipt ([pscustomobject]@{id=5204}) (Get-E2ESha256 $pendingBytes)
    [byte[]]$implementingBytes = New-E2EMetadataStateBytes 'IMPLEMENTING' $root $historicalPreflight $nativeMap $null
    if ($Mode -ceq 'BAD_ORDER') { [void](Invoke-E2EGit $root @('checkout','-q','--detach',$baseSha)) }
    $implementingSha = Commit-E2EBytes $root $implementingBytes 'Stage44 seal candidate SHA'
    $sealBlob = Get-E2EBlob $root $implementingSha
    $sealReceipt = [pscustomobject]@{
        Status='NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED'; Phase='SEAL'; Route='NATIVE_EVIDENCE_CANDIDATE'
        Attempt=1; RunId=5301; JobId=5302; ArtifactId=5303; ArtifactDigest=('c'*64)
        Sha=$implementingSha; MetadataBlob=$sealBlob; Runtime='5.1.26100.1'
    }
    $sealMap = New-Stage44CompletedCandidateMap $sealReceipt ([pscustomobject]@{id=5304}) (Get-E2ESha256 $implementingBytes)
    [byte[]]$sealedBytes = New-E2EMetadataStateBytes 'SEALED' $root $historicalPreflight $nativeMap $sealMap
    if ($Mode -ceq 'BAD_ORDER') {
        [IO.File]::WriteAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'),$sealedBytes)
        [void](Invoke-E2EGit $root @('add','--','DEVELOPMENT_STAGE.md'))
        $tree = Invoke-E2EGit $root @('write-tree')
        $currentHead = Invoke-E2EGit $root @('commit-tree',$tree,'-p',$pendingSha,'-p',$implementingSha,'-m','Stage44 test merge with out-of-order seal')
        [void](Invoke-E2EGit $root @('update-ref','HEAD',$currentHead))
    } else {
        $currentHead = Commit-E2EBytes $root $sealedBytes 'Stage44 sealed metadata'
    }
    $preflightRun = [pscustomobject]@{id=5101;head_sha=$baseSha;head_branch='PowerShell+Tagalog';run_attempt=1;status='completed';conclusion='success'}
    $nativeRun = [pscustomobject]@{id=5201;head_sha=$pendingSha;head_branch='PowerShell+Tagalog';run_attempt=1;status='completed';conclusion='success'}
    $sealRun = [pscustomobject]@{id=5301;head_sha=$implementingSha;head_branch='PowerShell+Tagalog';run_attempt=1;status='completed';conclusion='success'}
    $preflightItem = New-Stage44PreflightPhaseEvidence -TrustedResult ([pscustomobject]@{Run=$preflightRun;Evidence=$preflightMap}) -RepositoryRoot $root
    $nativeItem = [pscustomobject]@{Status='COMPLETED_CANDIDATE_EVIDENCE_ONLY';Phase='NATIVE';Evidence=$nativeMap;Receipt=$nativeReceipt;Run=$nativeRun;HistoricalBytes=$pendingBytes}
    $sealItem = [pscustomobject]@{Status='COMPLETED_CANDIDATE_EVIDENCE_ONLY';Phase='SEAL';Evidence=$sealMap;Receipt=$sealReceipt;Run=$sealRun;HistoricalBytes=$implementingBytes}
    $state = Get-Stage44MetadataState -Bytes $sealedBytes -RepositoryRoot $root
    return [pscustomobject]@{Root=$root;PreflightItem=$preflightItem;NativeItem=$nativeItem;SealItem=$sealItem;PendingSha=$pendingSha;ImplementingSha=$implementingSha;CurrentHead=$currentHead;State=$state;PendingBytes=$pendingBytes;ImplementingBytes=$implementingBytes}
}
function Test-E2EJoin {
    $fixture = New-E2EJoinFixture 'VALID'
    try {
        [void](Invoke-E2EGit $fixture.Root @('checkout','-q','--detach',$fixture.PendingSha))
        $pendingState = Get-Stage44MetadataState -Bytes $fixture.PendingBytes -RepositoryRoot $fixture.Root
        $joined20 = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem) -State $pendingState -RepositoryRoot $fixture.Root -ExpectedHead $fixture.PendingSha
        Assert-E2E ($joined20.Count -eq 20) 'ordinal_20_map'

        $badMap = Copy-E2EMap $fixture.PreflightItem.Evidence
        [void]$badMap.Remove('STAGE44_PREFLIGHT_RUNTIME')
        $badMap.Add('STAGE44_PREFLIGHT_EXTRA','unexpected')
        $badPreflight = [pscustomobject]@{Status=$fixture.PreflightItem.Status;Phase='PREFLIGHT';Evidence=$badMap;Run=$fixture.PreflightItem.Run;HistoricalBytes=$fixture.PreflightItem.HistoricalBytes}
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($badPreflight) -State $pendingState -RepositoryRoot $fixture.Root -ExpectedHead $fixture.PendingSha } 'STAGE44_CANDIDATE_JOIN_MAP_KEYSET'

        [void](Invoke-E2EGit $fixture.Root @('checkout','-q','--detach',$fixture.ImplementingSha))
        $implementingState = Get-Stage44MetadataState -Bytes $fixture.ImplementingBytes -RepositoryRoot $fixture.Root
        $joined40 = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$fixture.NativeItem) -State $implementingState -RepositoryRoot $fixture.Root -ExpectedHead $fixture.ImplementingSha
        Assert-E2E ($joined40.Count -eq 40) 'ordinal_40_map'

        [void](Invoke-E2EGit $fixture.Root @('checkout','-q','--detach',$fixture.CurrentHead))
        $joined60 = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$fixture.NativeItem,$fixture.SealItem) -State $fixture.State -RepositoryRoot $fixture.Root -ExpectedHead $fixture.CurrentHead
        Assert-E2E ($joined60.Count -eq 60) 'ordinal_60_map'

        [byte[]]$badRaw = [byte[]]::new($fixture.NativeItem.HistoricalBytes.Length + 1)
        [Array]::Copy($fixture.NativeItem.HistoricalBytes,$badRaw,$fixture.NativeItem.HistoricalBytes.Length)
        $badRaw[$badRaw.Length-1]=10
        $badNative = [pscustomobject]@{Status=$fixture.NativeItem.Status;Phase='NATIVE';Evidence=$fixture.NativeItem.Evidence;Receipt=$fixture.NativeItem.Receipt;Run=$fixture.NativeItem.Run;HistoricalBytes=$badRaw}
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$badNative,$fixture.SealItem) -State $fixture.State -RepositoryRoot $fixture.Root -ExpectedHead $fixture.CurrentHead } 'STAGE44_CANDIDATE_JOIN_HISTORICAL_RAW_BYTES'

        $badFinalizerMap = Copy-E2EMap $fixture.NativeItem.Evidence
        $badFinalizerMap['STAGE44_NATIVE_FINALIZER_SHA256'] = '0'*64
        $badFinalizerNative = [pscustomobject]@{Status=$fixture.NativeItem.Status;Phase='NATIVE';Evidence=$badFinalizerMap;Receipt=$fixture.NativeItem.Receipt;Run=$fixture.NativeItem.Run;HistoricalBytes=$fixture.NativeItem.HistoricalBytes}
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$badFinalizerNative,$fixture.SealItem) -State $fixture.State -RepositoryRoot $fixture.Root -ExpectedHead $fixture.CurrentHead } 'CANDIDATE_JOIN_FINALIZER_RAW_GIT_SHA256'
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem) -State $pendingState -RepositoryRoot $fixture.Root -ExpectedHead ('0'*40) } 'STAGE44_CANDIDATE_JOIN_CHECKOUT_HEAD'
    } finally {
        Remove-Item -LiteralPath $fixture.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
    $prior = New-E2EJoinFixture 'BAD_PRIOR'
    try {
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($prior.PreflightItem,$prior.NativeItem,$prior.SealItem) -State $prior.State -RepositoryRoot $prior.Root -ExpectedHead $prior.CurrentHead } 'STAGE44_CANDIDATE_JOIN_HISTORICAL_BINDING'
    } finally {
        Remove-Item -LiteralPath $prior.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
    $order = New-E2EJoinFixture 'BAD_ORDER'
    try {
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($order.PreflightItem,$order.NativeItem,$order.SealItem) -State $order.State -RepositoryRoot $order.Root -ExpectedHead $order.CurrentHead } 'STAGE44_CANDIDATE_JOIN_PHASE_ORDER'
    } finally {
        Remove-Item -LiteralPath $order.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
}

try {
    Test-E2ECandidatePhase 'NATIVE' 7100
    Test-E2ECandidatePhase 'SEAL' 8100
    Test-E2EJoin
    $entryScript = Get-Content -LiteralPath (Join-Path (Split-Path -Parent $PSScriptRoot) 'scripts\Stage44ProduceCandidateManifest.ps1') -Raw
    Assert-E2E ($entryScript.Contains('GITHUB_RUN_ID') -and $entryScript.Contains('GITHUB_SHA') -and $entryScript.Contains('GITHUB_REPOSITORY') -and $entryScript.Contains('Invoke-Stage44CompletedCandidateManifest')) 'independent_current_run_entrypoint'
    if ($script:Stage44E2ECases -ne 30) { throw ('E2E_CASE_COUNT:' + $script:Stage44E2ECases) }
    Write-Host ('STAGE44_COMPLETED_CANDIDATE_E2E_CASES_PASSED=' + $script:Stage44E2ECases)
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_CASES_FAILED=0'
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_RESULT=PASS_SYNTHETIC_API_ZIP_AND_GIT_FIXTURES_ONLY'
} catch {
    Write-Host ('STAGE44_COMPLETED_CANDIDATE_E2E_CASES_PASSED=' + $script:Stage44E2ECases)
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_CASES_FAILED=1'
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_RESULT=FAIL'
    throw
}
,('SHA256_BEFORE=' + ('0'*64)))
        $finalizerEntries[$summaryPath] = Convert-E2ETextBytes $badSummary
        Update-E2EArtifactZip $fixture 1005 (New-E2EZipBytes $finalizerEntries)
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'CANDIDATE_FINALIZER_HISTORICAL_BYTES'
        Update-E2EArtifactZip $fixture 1005 $originalFinalizer

        $originalManifest = [byte[]]$fixture.State.ZipBytes[[long]1006]
        $manifestEntries = Read-Stage44CandidateZipEntries $originalManifest
        $manifestText = Get-Stage44TextFromBytes $manifestEntries['stage44-candidate-trusted-evidence.txt']
        $badManifestText = [regex]::Replace($manifestText,'(?m)^STAGE44_RUN_ID=[0-9]+$','STAGE44_RUN_ID=999999')
        $manifestEntries['stage44-candidate-trusted-evidence.txt'] = Convert-E2ETextBytes $badManifestText
        Update-E2EArtifactZip $fixture 1006 (New-E2EZipBytes $manifestEntries)
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'MANIFEST_STAGE44_RUN_ID'
        Update-E2EArtifactZip $fixture 1006 $originalManifest

        $fixture.State.Run.status='in_progress'; $fixture.State.Run.conclusion=$null
        $adjudicator = @($fixture.State.Jobs | Where-Object { $_.name -ceq $fixture.Profile.Adjudicator })[0]
        $adjudicator.status='in_progress'; $adjudicator.conclusion=$null
        $adjudicator.steps[0].status='in_progress'; $adjudicator.steps[0].conclusion=$null
        $adjudicator.steps[1].status='queued'; $adjudicator.steps[1].conclusion=$null
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload -CurrentRun } 'STAGE44_CANDIDATE_MANIFEST_ALREADY_EXISTS'
        Expect-E2EThrow { Invoke-Stage44CompletedCandidateManifest -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -OutputPath (Join-Path $fixture.Root 'stage44-candidate-trusted-evidence.txt') -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'STAGE44_CANDIDATE_ENTRY_OUTPUT_EXISTS'
    } finally {
        Remove-Item -LiteralPath $fixture.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
}
function New-E2EJoinFixture {
    param([ValidateSet('VALID','BAD_PRIOR','BAD_ORDER')][string]$Mode)
    $root = Join-Path ([IO.Path]::GetTempPath()) ('stage44-join-e2e-' + [Guid]::NewGuid().ToString('N'))
    Initialize-E2EGit $root
    [byte[]]$frozen = Get-Stage44FrozenBytes -RepositoryRoot (Split-Path -Parent $PSScriptRoot)
    $baseSha = Commit-E2EBytes $root $frozen 'frozen Stage43 baseline'
    $preflightMap = New-E2EPhaseMap 'PREFLIGHT' $baseSha 5101 5102 5103 ('a'*64) 5104 (Get-E2ESha256 $frozen)
    $historicalPreflight = $preflightMap
    if ($Mode -ceq 'BAD_PRIOR') {
        $historicalPreflight = Copy-E2EMap $preflightMap
        $historicalPreflight['STAGE44_PREFLIGHT_DEDICATED_ARTIFACT_SHA256'] = 'f'*64
    }
    [byte[]]$pendingBytes = New-E2EMetadataStateBytes 'PENDING' $root $historicalPreflight $null $null
    $pendingSha = Commit-E2EBytes $root $pendingBytes 'Stage44 native candidate SHA'
    $nativeBlob = Get-E2EBlob $root $pendingSha
    $nativeReceipt = [pscustomobject]@{
        Status='NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED'; Phase='NATIVE'; Route='IMPLEMENTATION_CANDIDATE'
        Attempt=1; RunId=5201; JobId=5202; ArtifactId=5203; ArtifactDigest=('b'*64)
        Sha=$pendingSha; MetadataBlob=$nativeBlob; Runtime='5.1.26100.1'
    }
    $nativeMap = New-Stage44CompletedCandidateMap $nativeReceipt ([pscustomobject]@{id=5204}) (Get-E2ESha256 $pendingBytes)
    [byte[]]$implementingBytes = New-E2EMetadataStateBytes 'IMPLEMENTING' $root $historicalPreflight $nativeMap $null
    if ($Mode -ceq 'BAD_ORDER') { [void](Invoke-E2EGit $root @('checkout','-q','--detach',$baseSha)) }
    $implementingSha = Commit-E2EBytes $root $implementingBytes 'Stage44 seal candidate SHA'
    $sealBlob = Get-E2EBlob $root $implementingSha
    $sealReceipt = [pscustomobject]@{
        Status='NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED'; Phase='SEAL'; Route='NATIVE_EVIDENCE_CANDIDATE'
        Attempt=1; RunId=5301; JobId=5302; ArtifactId=5303; ArtifactDigest=('c'*64)
        Sha=$implementingSha; MetadataBlob=$sealBlob; Runtime='5.1.26100.1'
    }
    $sealMap = New-Stage44CompletedCandidateMap $sealReceipt ([pscustomobject]@{id=5304}) (Get-E2ESha256 $implementingBytes)
    [byte[]]$sealedBytes = New-E2EMetadataStateBytes 'SEALED' $root $historicalPreflight $nativeMap $sealMap
    if ($Mode -ceq 'BAD_ORDER') {
        [IO.File]::WriteAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'),$sealedBytes)
        [void](Invoke-E2EGit $root @('add','--','DEVELOPMENT_STAGE.md'))
        $tree = Invoke-E2EGit $root @('write-tree')
        $currentHead = Invoke-E2EGit $root @('commit-tree',$tree,'-p',$pendingSha,'-p',$implementingSha,'-m','Stage44 test merge with out-of-order seal')
        [void](Invoke-E2EGit $root @('update-ref','HEAD',$currentHead))
    } else {
        $currentHead = Commit-E2EBytes $root $sealedBytes 'Stage44 sealed metadata'
    }
    $preflightRun = [pscustomobject]@{id=5101;head_sha=$baseSha;head_branch='PowerShell+Tagalog';run_attempt=1;status='completed';conclusion='success'}
    $nativeRun = [pscustomobject]@{id=5201;head_sha=$pendingSha;head_branch='PowerShell+Tagalog';run_attempt=1;status='completed';conclusion='success'}
    $sealRun = [pscustomobject]@{id=5301;head_sha=$implementingSha;head_branch='PowerShell+Tagalog';run_attempt=1;status='completed';conclusion='success'}
    $preflightItem = New-Stage44PreflightPhaseEvidence -TrustedResult ([pscustomobject]@{Run=$preflightRun;Evidence=$preflightMap}) -RepositoryRoot $root
    $nativeItem = [pscustomobject]@{Status='COMPLETED_CANDIDATE_EVIDENCE_ONLY';Phase='NATIVE';Evidence=$nativeMap;Receipt=$nativeReceipt;Run=$nativeRun;HistoricalBytes=$pendingBytes}
    $sealItem = [pscustomobject]@{Status='COMPLETED_CANDIDATE_EVIDENCE_ONLY';Phase='SEAL';Evidence=$sealMap;Receipt=$sealReceipt;Run=$sealRun;HistoricalBytes=$implementingBytes}
    $state = Get-Stage44MetadataState -Bytes $sealedBytes -RepositoryRoot $root
    return [pscustomobject]@{Root=$root;PreflightItem=$preflightItem;NativeItem=$nativeItem;SealItem=$sealItem;PendingSha=$pendingSha;ImplementingSha=$implementingSha;CurrentHead=$currentHead;State=$state;PendingBytes=$pendingBytes;ImplementingBytes=$implementingBytes}
}
function Test-E2EJoin {
    $fixture = New-E2EJoinFixture 'VALID'
    try {
        [void](Invoke-E2EGit $fixture.Root @('checkout','-q','--detach',$fixture.PendingSha))
        $pendingState = Get-Stage44MetadataState -Bytes $fixture.PendingBytes -RepositoryRoot $fixture.Root
        $joined20 = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem) -State $pendingState -RepositoryRoot $fixture.Root -ExpectedHead $fixture.PendingSha
        Assert-E2E ($joined20.Count -eq 20) 'ordinal_20_map'

        $badMap = Copy-E2EMap $fixture.PreflightItem.Evidence
        [void]$badMap.Remove('STAGE44_PREFLIGHT_RUNTIME')
        $badMap.Add('STAGE44_PREFLIGHT_EXTRA','unexpected')
        $badPreflight = [pscustomobject]@{Status=$fixture.PreflightItem.Status;Phase='PREFLIGHT';Evidence=$badMap;Run=$fixture.PreflightItem.Run;HistoricalBytes=$fixture.PreflightItem.HistoricalBytes}
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($badPreflight) -State $pendingState -RepositoryRoot $fixture.Root -ExpectedHead $fixture.PendingSha } 'STAGE44_CANDIDATE_JOIN_MAP_KEYSET'

        [void](Invoke-E2EGit $fixture.Root @('checkout','-q','--detach',$fixture.ImplementingSha))
        $implementingState = Get-Stage44MetadataState -Bytes $fixture.ImplementingBytes -RepositoryRoot $fixture.Root
        $joined40 = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$fixture.NativeItem) -State $implementingState -RepositoryRoot $fixture.Root -ExpectedHead $fixture.ImplementingSha
        Assert-E2E ($joined40.Count -eq 40) 'ordinal_40_map'

        [void](Invoke-E2EGit $fixture.Root @('checkout','-q','--detach',$fixture.CurrentHead))
        $joined60 = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$fixture.NativeItem,$fixture.SealItem) -State $fixture.State -RepositoryRoot $fixture.Root -ExpectedHead $fixture.CurrentHead
        Assert-E2E ($joined60.Count -eq 60) 'ordinal_60_map'

        [byte[]]$badRaw = [byte[]]::new($fixture.NativeItem.HistoricalBytes.Length + 1)
        [Array]::Copy($fixture.NativeItem.HistoricalBytes,$badRaw,$fixture.NativeItem.HistoricalBytes.Length)
        $badRaw[$badRaw.Length-1]=10
        $badNative = [pscustomobject]@{Status=$fixture.NativeItem.Status;Phase='NATIVE';Evidence=$fixture.NativeItem.Evidence;Receipt=$fixture.NativeItem.Receipt;Run=$fixture.NativeItem.Run;HistoricalBytes=$badRaw}
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$badNative,$fixture.SealItem) -State $fixture.State -RepositoryRoot $fixture.Root -ExpectedHead $fixture.CurrentHead } 'STAGE44_CANDIDATE_JOIN_HISTORICAL_RAW_BYTES'

        $badFinalizerMap = Copy-E2EMap $fixture.NativeItem.Evidence
        $badFinalizerMap['STAGE44_NATIVE_FINALIZER_SHA256'] = '0'*64
        $badFinalizerNative = [pscustomobject]@{Status=$fixture.NativeItem.Status;Phase='NATIVE';Evidence=$badFinalizerMap;Receipt=$fixture.NativeItem.Receipt;Run=$fixture.NativeItem.Run;HistoricalBytes=$fixture.NativeItem.HistoricalBytes}
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$badFinalizerNative,$fixture.SealItem) -State $fixture.State -RepositoryRoot $fixture.Root -ExpectedHead $fixture.CurrentHead } 'CANDIDATE_JOIN_FINALIZER_RAW_GIT_SHA256'
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem) -State $pendingState -RepositoryRoot $fixture.Root -ExpectedHead ('0'*40) } 'STAGE44_CANDIDATE_JOIN_CHECKOUT_HEAD'
    } finally {
        Remove-Item -LiteralPath $fixture.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
    $prior = New-E2EJoinFixture 'BAD_PRIOR'
    try {
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($prior.PreflightItem,$prior.NativeItem,$prior.SealItem) -State $prior.State -RepositoryRoot $prior.Root -ExpectedHead $prior.CurrentHead } 'STAGE44_CANDIDATE_JOIN_HISTORICAL_BINDING'
    } finally {
        Remove-Item -LiteralPath $prior.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
    $order = New-E2EJoinFixture 'BAD_ORDER'
    try {
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($order.PreflightItem,$order.NativeItem,$order.SealItem) -State $order.State -RepositoryRoot $order.Root -ExpectedHead $order.CurrentHead } 'STAGE44_CANDIDATE_JOIN_PHASE_ORDER'
    } finally {
        Remove-Item -LiteralPath $order.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
}

try {
    Test-E2ECandidatePhase 'NATIVE' 7100
    Test-E2ECandidatePhase 'SEAL' 8100
    Test-E2EJoin
    $entryScript = Get-Content -LiteralPath (Join-Path (Split-Path -Parent $PSScriptRoot) 'scripts\Stage44ProduceCandidateManifest.ps1') -Raw
    Assert-E2E ($entryScript.Contains('GITHUB_RUN_ID') -and $entryScript.Contains('GITHUB_SHA') -and $entryScript.Contains('GITHUB_REPOSITORY') -and $entryScript.Contains('Invoke-Stage44CompletedCandidateManifest')) 'independent_current_run_entrypoint'
    if ($script:Stage44E2ECases -ne 30) { throw ('E2E_CASE_COUNT:' + $script:Stage44E2ECases) }
    Write-Host ('STAGE44_COMPLETED_CANDIDATE_E2E_CASES_PASSED=' + $script:Stage44E2ECases)
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_CASES_FAILED=0'
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_RESULT=PASS_SYNTHETIC_API_ZIP_AND_GIT_FIXTURES_ONLY'
} catch {
    Write-Host ('STAGE44_COMPLETED_CANDIDATE_E2E_CASES_PASSED=' + $script:Stage44E2ECases)
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_CASES_FAILED=1'
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_RESULT=FAIL'
    throw
}
,('SHA256_BEFORE=' + ('0'*64)))
        $finalizerEntries[$summaryPath] = Convert-E2ETextBytes $badSummary
        Update-E2EArtifactZip $fixture 1005 (New-E2EZipBytes $finalizerEntries)
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'CANDIDATE_FINALIZER_HISTORICAL_BYTES'
        Update-E2EArtifactZip $fixture 1005 $originalFinalizer

        $originalManifest = [byte[]]$fixture.State.ZipBytes[[long]1006]
        $manifestEntries = Read-Stage44CandidateZipEntries $originalManifest
        $manifestText = Get-Stage44TextFromBytes $manifestEntries['stage44-candidate-trusted-evidence.txt']
        $badManifestText = [regex]::Replace($manifestText,'(?m)^STAGE44_RUN_ID=[0-9]+$','STAGE44_RUN_ID=999999')
        $manifestEntries['stage44-candidate-trusted-evidence.txt'] = Convert-E2ETextBytes $badManifestText
        Update-E2EArtifactZip $fixture 1006 (New-E2EZipBytes $manifestEntries)
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'MANIFEST_STAGE44_RUN_ID'
        Update-E2EArtifactZip $fixture 1006 $originalManifest

        $fixture.State.Run.status='in_progress'; $fixture.State.Run.conclusion=$null
        $adjudicator = @($fixture.State.Jobs | Where-Object { $_.name -ceq $fixture.Profile.Adjudicator })[0]
        $adjudicator.status='in_progress'; $adjudicator.conclusion=$null
        $adjudicator.steps[0].status='in_progress'; $adjudicator.steps[0].conclusion=$null
        $adjudicator.steps[1].status='queued'; $adjudicator.steps[1].conclusion=$null
        Expect-E2EThrow { Get-Stage44CompletedCandidateEvidence -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload -CurrentRun } 'STAGE44_CANDIDATE_MANIFEST_ALREADY_EXISTS'
        Expect-E2EThrow { Invoke-Stage44CompletedCandidateManifest -Phase $Phase -Repository $script:Stage44E2ERepo -RunId $RunId -ExpectedSha $fixture.Sha -RepositoryRoot $fixture.Root -Token 'fixture-token' -OutputPath (Join-Path $fixture.Root 'stage44-candidate-trusted-evidence.txt') -ApiGet $fixture.ApiGet -ArtifactDownload $fixture.ArtifactDownload } 'STAGE44_CANDIDATE_ENTRY_OUTPUT_EXISTS'
    } finally {
        Remove-Item -LiteralPath $fixture.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
}
function New-E2EJoinFixture {
    param([ValidateSet('VALID','BAD_PRIOR','BAD_ORDER')][string]$Mode)
    $root = Join-Path ([IO.Path]::GetTempPath()) ('stage44-join-e2e-' + [Guid]::NewGuid().ToString('N'))
    Initialize-E2EGit $root
    [byte[]]$frozen = Get-Stage44FrozenBytes -RepositoryRoot (Split-Path -Parent $PSScriptRoot)
    $baseSha = Commit-E2EBytes $root $frozen 'frozen Stage43 baseline'
    $preflightMap = New-E2EPhaseMap 'PREFLIGHT' $baseSha 5101 5102 5103 ('a'*64) 5104 (Get-E2ESha256 $frozen)
    $historicalPreflight = $preflightMap
    if ($Mode -ceq 'BAD_PRIOR') {
        $historicalPreflight = Copy-E2EMap $preflightMap
        $historicalPreflight['STAGE44_PREFLIGHT_DEDICATED_ARTIFACT_SHA256'] = 'f'*64
    }
    [byte[]]$pendingBytes = New-E2EMetadataStateBytes 'PENDING' $root $historicalPreflight $null $null
    $pendingSha = Commit-E2EBytes $root $pendingBytes 'Stage44 native candidate SHA'
    $nativeBlob = Get-E2EBlob $root $pendingSha
    $nativeReceipt = [pscustomobject]@{
        Status='NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED'; Phase='NATIVE'; Route='IMPLEMENTATION_CANDIDATE'
        Attempt=1; RunId=5201; JobId=5202; ArtifactId=5203; ArtifactDigest=('b'*64)
        Sha=$pendingSha; MetadataBlob=$nativeBlob; Runtime='5.1.26100.1'
    }
    $nativeMap = New-Stage44CompletedCandidateMap $nativeReceipt ([pscustomobject]@{id=5204}) (Get-E2ESha256 $pendingBytes)
    [byte[]]$implementingBytes = New-E2EMetadataStateBytes 'IMPLEMENTING' $root $historicalPreflight $nativeMap $null
    if ($Mode -ceq 'BAD_ORDER') { [void](Invoke-E2EGit $root @('checkout','-q','--detach',$baseSha)) }
    $implementingSha = Commit-E2EBytes $root $implementingBytes 'Stage44 seal candidate SHA'
    $sealBlob = Get-E2EBlob $root $implementingSha
    $sealReceipt = [pscustomobject]@{
        Status='NUMERICAL_RECEIPT_ONLY_NOT_ACCEPTED'; Phase='SEAL'; Route='NATIVE_EVIDENCE_CANDIDATE'
        Attempt=1; RunId=5301; JobId=5302; ArtifactId=5303; ArtifactDigest=('c'*64)
        Sha=$implementingSha; MetadataBlob=$sealBlob; Runtime='5.1.26100.1'
    }
    $sealMap = New-Stage44CompletedCandidateMap $sealReceipt ([pscustomobject]@{id=5304}) (Get-E2ESha256 $implementingBytes)
    [byte[]]$sealedBytes = New-E2EMetadataStateBytes 'SEALED' $root $historicalPreflight $nativeMap $sealMap
    if ($Mode -ceq 'BAD_ORDER') {
        [IO.File]::WriteAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'),$sealedBytes)
        [void](Invoke-E2EGit $root @('add','--','DEVELOPMENT_STAGE.md'))
        $tree = Invoke-E2EGit $root @('write-tree')
        $currentHead = Invoke-E2EGit $root @('commit-tree',$tree,'-p',$pendingSha,'-p',$implementingSha,'-m','Stage44 test merge with out-of-order seal')
        [void](Invoke-E2EGit $root @('update-ref','HEAD',$currentHead))
    } else {
        $currentHead = Commit-E2EBytes $root $sealedBytes 'Stage44 sealed metadata'
    }
    $preflightRun = [pscustomobject]@{id=5101;head_sha=$baseSha;head_branch='PowerShell+Tagalog';run_attempt=1;status='completed';conclusion='success'}
    $nativeRun = [pscustomobject]@{id=5201;head_sha=$pendingSha;head_branch='PowerShell+Tagalog';run_attempt=1;status='completed';conclusion='success'}
    $sealRun = [pscustomobject]@{id=5301;head_sha=$implementingSha;head_branch='PowerShell+Tagalog';run_attempt=1;status='completed';conclusion='success'}
    $preflightItem = New-Stage44PreflightPhaseEvidence -TrustedResult ([pscustomobject]@{Run=$preflightRun;Evidence=$preflightMap}) -RepositoryRoot $root
    $nativeItem = [pscustomobject]@{Status='COMPLETED_CANDIDATE_EVIDENCE_ONLY';Phase='NATIVE';Evidence=$nativeMap;Receipt=$nativeReceipt;Run=$nativeRun;HistoricalBytes=$pendingBytes}
    $sealItem = [pscustomobject]@{Status='COMPLETED_CANDIDATE_EVIDENCE_ONLY';Phase='SEAL';Evidence=$sealMap;Receipt=$sealReceipt;Run=$sealRun;HistoricalBytes=$implementingBytes}
    $state = Get-Stage44MetadataState -Bytes $sealedBytes -RepositoryRoot $root
    return [pscustomobject]@{Root=$root;PreflightItem=$preflightItem;NativeItem=$nativeItem;SealItem=$sealItem;PendingSha=$pendingSha;ImplementingSha=$implementingSha;CurrentHead=$currentHead;State=$state;PendingBytes=$pendingBytes;ImplementingBytes=$implementingBytes}
}
function Test-E2EJoin {
    $fixture = New-E2EJoinFixture 'VALID'
    try {
        [void](Invoke-E2EGit $fixture.Root @('checkout','-q','--detach',$fixture.PendingSha))
        $pendingState = Get-Stage44MetadataState -Bytes $fixture.PendingBytes -RepositoryRoot $fixture.Root
        $joined20 = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem) -State $pendingState -RepositoryRoot $fixture.Root -ExpectedHead $fixture.PendingSha
        Assert-E2E ($joined20.Count -eq 20) 'ordinal_20_map'

        $badMap = Copy-E2EMap $fixture.PreflightItem.Evidence
        [void]$badMap.Remove('STAGE44_PREFLIGHT_RUNTIME')
        $badMap.Add('STAGE44_PREFLIGHT_EXTRA','unexpected')
        $badPreflight = [pscustomobject]@{Status=$fixture.PreflightItem.Status;Phase='PREFLIGHT';Evidence=$badMap;Run=$fixture.PreflightItem.Run;HistoricalBytes=$fixture.PreflightItem.HistoricalBytes}
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($badPreflight) -State $pendingState -RepositoryRoot $fixture.Root -ExpectedHead $fixture.PendingSha } 'STAGE44_CANDIDATE_JOIN_MAP_KEYSET'

        [void](Invoke-E2EGit $fixture.Root @('checkout','-q','--detach',$fixture.ImplementingSha))
        $implementingState = Get-Stage44MetadataState -Bytes $fixture.ImplementingBytes -RepositoryRoot $fixture.Root
        $joined40 = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$fixture.NativeItem) -State $implementingState -RepositoryRoot $fixture.Root -ExpectedHead $fixture.ImplementingSha
        Assert-E2E ($joined40.Count -eq 40) 'ordinal_40_map'

        [void](Invoke-E2EGit $fixture.Root @('checkout','-q','--detach',$fixture.CurrentHead))
        $joined60 = Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$fixture.NativeItem,$fixture.SealItem) -State $fixture.State -RepositoryRoot $fixture.Root -ExpectedHead $fixture.CurrentHead
        Assert-E2E ($joined60.Count -eq 60) 'ordinal_60_map'

        [byte[]]$badRaw = [byte[]]::new($fixture.NativeItem.HistoricalBytes.Length + 1)
        [Array]::Copy($fixture.NativeItem.HistoricalBytes,$badRaw,$fixture.NativeItem.HistoricalBytes.Length)
        $badRaw[$badRaw.Length-1]=10
        $badNative = [pscustomobject]@{Status=$fixture.NativeItem.Status;Phase='NATIVE';Evidence=$fixture.NativeItem.Evidence;Receipt=$fixture.NativeItem.Receipt;Run=$fixture.NativeItem.Run;HistoricalBytes=$badRaw}
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$badNative,$fixture.SealItem) -State $fixture.State -RepositoryRoot $fixture.Root -ExpectedHead $fixture.CurrentHead } 'STAGE44_CANDIDATE_JOIN_HISTORICAL_RAW_BYTES'

        $badFinalizerMap = Copy-E2EMap $fixture.NativeItem.Evidence
        $badFinalizerMap['STAGE44_NATIVE_FINALIZER_SHA256'] = '0'*64
        $badFinalizerNative = [pscustomobject]@{Status=$fixture.NativeItem.Status;Phase='NATIVE';Evidence=$badFinalizerMap;Receipt=$fixture.NativeItem.Receipt;Run=$fixture.NativeItem.Run;HistoricalBytes=$fixture.NativeItem.HistoricalBytes}
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem,$badFinalizerNative,$fixture.SealItem) -State $fixture.State -RepositoryRoot $fixture.Root -ExpectedHead $fixture.CurrentHead } 'CANDIDATE_JOIN_FINALIZER_RAW_GIT_SHA256'
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($fixture.PreflightItem) -State $pendingState -RepositoryRoot $fixture.Root -ExpectedHead ('0'*40) } 'STAGE44_CANDIDATE_JOIN_CHECKOUT_HEAD'
    } finally {
        Remove-Item -LiteralPath $fixture.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
    $prior = New-E2EJoinFixture 'BAD_PRIOR'
    try {
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($prior.PreflightItem,$prior.NativeItem,$prior.SealItem) -State $prior.State -RepositoryRoot $prior.Root -ExpectedHead $prior.CurrentHead } 'STAGE44_CANDIDATE_JOIN_HISTORICAL_BINDING'
    } finally {
        Remove-Item -LiteralPath $prior.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
    $order = New-E2EJoinFixture 'BAD_ORDER'
    try {
        Expect-E2EThrow { Join-Stage44CompletedPhaseEvidence -PhaseEvidence @($order.PreflightItem,$order.NativeItem,$order.SealItem) -State $order.State -RepositoryRoot $order.Root -ExpectedHead $order.CurrentHead } 'STAGE44_CANDIDATE_JOIN_PHASE_ORDER'
    } finally {
        Remove-Item -LiteralPath $order.Root -Recurse -Force -ErrorAction SilentlyContinue
    }
}

try {
    Test-E2ECandidatePhase 'NATIVE' 7100
    Test-E2ECandidatePhase 'SEAL' 8100
    Test-E2EJoin
    $entryScript = Get-Content -LiteralPath (Join-Path (Split-Path -Parent $PSScriptRoot) 'scripts\Stage44ProduceCandidateManifest.ps1') -Raw
    Assert-E2E ($entryScript.Contains('GITHUB_RUN_ID') -and $entryScript.Contains('GITHUB_SHA') -and $entryScript.Contains('GITHUB_REPOSITORY') -and $entryScript.Contains('Invoke-Stage44CompletedCandidateManifest')) 'independent_current_run_entrypoint'
    if ($script:Stage44E2ECases -ne 30) { throw ('E2E_CASE_COUNT:' + $script:Stage44E2ECases) }
    Write-Host ('STAGE44_COMPLETED_CANDIDATE_E2E_CASES_PASSED=' + $script:Stage44E2ECases)
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_CASES_FAILED=0'
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_RESULT=PASS_SYNTHETIC_API_ZIP_AND_GIT_FIXTURES_ONLY'
} catch {
    Write-Host ('STAGE44_COMPLETED_CANDIDATE_E2E_CASES_PASSED=' + $script:Stage44E2ECases)
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_CASES_FAILED=1'
    Write-Host 'STAGE44_COMPLETED_CANDIDATE_E2E_RESULT=FAIL'
    throw
}
