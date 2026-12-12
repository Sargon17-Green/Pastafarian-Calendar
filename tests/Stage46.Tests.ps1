[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidatePattern('\A[0-9a-f]{40}\z')]
    [string]$ExpectedHead
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$baseSha46 = '3228badbd362788f85d1da0fa86548aaae4c4ba0'
$baseBlob46 = 'ffced91511a6797d08323121786d1b64e80af6c4'
$baseMetadataSha46 = '436a33e82c432bf23f983a11d08de995fa899012756379709c68d3b15fdf4e5b'
if ($env:GITHUB_RUN_ID -cnotmatch '\A[1-9][0-9]*\z') { throw 'Walang wastong canonical run ID ang Stage46' }
if ([string]::IsNullOrWhiteSpace($env:RUNNER_TEMP) -or -not (Test-Path -LiteralPath $env:RUNNER_TEMP -PathType Container)) {
    throw 'Hindi available ang pansamantalang direktoryo ng runner'
}
if ($env:STAGE45_PREDECESSOR_RECHECK -cne 'success') { throw 'Hindi pumasa ang naka-pin na Stage45 predecessor recheck' }
if ($env:WINDOWS_NATIVE_BASELINE -cne 'success') { throw 'Hindi pumasa ang Windows native baseline regression' }
$transcriptPath46 = Join-Path $root 'stage46-third-neighbor-transcript.txt'
$metadataPath46 = Join-Path $root 'stage46-third-neighbor-metadata.txt'
$tempTranscriptPath46 = Join-Path $env:RUNNER_TEMP ('stage46-third-neighbor-' + $env:GITHUB_RUN_ID + '.txt')
Start-Transcript -Path $tempTranscriptPath46 -Force | Out-Null
try {
    if ($env:OS -cne 'Windows_NT') { throw 'Kailangan ng Stage46 ang Windows' }
    if ($PSVersionTable.PSVersion.Major -ne 5 -or $PSVersionTable.PSVersion.Minor -ne 1) {
        throw 'Kailangan ng Stage46 ang Windows PowerShell 5.1'
    }
    $head46Output = & git -C $root rev-parse HEAD 2>&1
    if ($LASTEXITCODE -ne 0) { throw 'Hindi mabasa ang HEAD ng Stage46 checkout' }
    $head46 = ([string]($head46Output -join '')).Trim()
    if ($head46 -cne $ExpectedHead) { throw 'Hindi tugma ang eksaktong SHA ng Stage46 checkout' }
    $dirty46 = @(& git -C $root status --porcelain --untracked-files=no 2>&1)
    if ($LASTEXITCODE -ne 0 -or $dirty46.Count -ne 0) { throw 'May binagong tracked file bago magsimula ang Stage46' }
    & git -C $root merge-base --is-ancestor $baseSha46 $head46
    if ($LASTEXITCODE -ne 0) { throw 'Hindi ninuno ng Stage46 ang selyadong Stage45 SHA' }
    $blob46Output = & git -C $root rev-parse ($baseSha46 + ':DEVELOPMENT_STAGE.md') 2>&1
    if ($LASTEXITCODE -ne 0 -or ([string]($blob46Output -join '')).Trim() -cne $baseBlob46) {
        throw 'Hindi tugma ang nakapirming Stage45 metadata blob'
    }
    $changed46Output = & git -C $root diff --name-only ($baseSha46 + '..' + $head46) 2>&1
    if ($LASTEXITCODE -ne 0) { throw 'Hindi masuri ang limitadong pagbabago ng Stage46' }
    $changed46 = @($changed46Output | ForEach-Object { [string]$_ } | Sort-Object)
    $expectedChanged46 = @(
        '.github/workflows/canonical-names-lock.yml',
        'DEVELOPMENT_STAGE.md',
        'docs/STAGE46_DISCOVERY31_THIRD_NEIGHBOR_GATE_CONTRACT_20261211.md',
        'src/StageMetadataState.ps1',
        'tests/Stage46.Tests.ps1',
        'tests/StrictUtf8StageMetadata.Tests.ps1',
        'tests/VerifyStage46Evidence.ps1'
    )
    if ($changed46.Count -ne $expectedChanged46.Count) { throw 'Hindi eksakto ang allowlist ng mga Stage46 file' }
    for ($p46=0; $p46 -lt $expectedChanged46.Count; $p46++) {
        if ($changed46[$p46] -cne $expectedChanged46[$p46]) { throw ('Hindi pinahihintulutang Stage46 path: ' + $changed46[$p46]) }
    }
    . (Join-Path $root 'src/StageMetadataState.ps1')
    [byte[]]$metadataBytes46 = [IO.File]::ReadAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'))
    $route46 = Get-Stage46MetadataRoute -Bytes $metadataBytes46
    if ($route46 -cnotin @('RESEARCH_PREFLIGHT','EVIDENCE_ONLY_CANDIDATE','SEAL_PENDING_CANDIDATE','SEALED_RECHECK_CANDIDATE')) { throw 'Hindi eksakto ang Stage46 metadata route' }
    $candidate46 = $route46 -cin @('EVIDENCE_ONLY_CANDIDATE','SEAL_PENDING_CANDIDATE','SEALED_RECHECK_CANDIDATE')
    $final46 = $route46 -ceq 'SEALED_RECHECK_CANDIDATE'
    $sealPending46 = $route46 -ceq 'SEAL_PENDING_CANDIDATE'
    $expectedLast46 = '45'
    $result46 = 'BOUNDED_ORACLE_PASS_NOT_ACCEPTED'
    $expectedPlanning46 = 'CONTRACT_OPEN'
    $expectedRuntime46 = 'NOT_RUN'
    $expectedActivation46 = 'NOT_ACTIVATED'
    $expectedAcceptance46 = 'NOT_CLAIMED'
    $expectedSeal46 = 'NOT_RUN'
    if ($candidate46) {
        if ($env:STAGE46_EXECUTION_ROUTE -cne $route46 -or $env:STAGE44_PREDECESSOR_RECHECK -cne 'success' -or $env:GITHUB_RUN_ATTEMPT -cne '1') { throw 'Kailangan ang eksaktong G3 route at tunay na same-run Stage44 regression' }
        $result46 = 'G3_CANDIDATE_MATRIX_PASS_NOT_ACCEPTED'
        $expectedPlanning46 = 'EVIDENCE_ONLY_CANDIDATE'
        $expectedRuntime46 = 'RESEARCH_PREFLIGHT_VERIFIED'
    }
    if ($sealPending46 -or $final46) {
        if ($head46 -ceq '7ffee844b7b7eec2eaceadf7ecf2e530ac90cd6a' -or $env:GITHUB_RUN_ID -ceq '48824531013') { throw 'Kailangan ang bagong G4 SHA at run' }
        $result46 = 'G4_SEAL_MATRIX_PASS_NOT_ACCEPTED'
        $expectedPlanning46 = 'IMPLEMENTED_PREFLIGHT_VERIFIED'
        $expectedRuntime46 = 'EVIDENCE_ONLY_CONFIRMED'
        $expectedActivation46 = 'EVIDENCE_ONLY_CONFIRMED'
        $expectedAcceptance46 = 'IMPLEMENTING_SHA_ACCEPTED'
        $expectedSeal46 = 'PENDING_NEW_SHA'
    }
    if ($final46) {
        if ($head46 -ceq '0ea60fea8e75316eeec55a8481537c4d86587be6' -or $env:GITHUB_RUN_ID -ceq '48987703603') { throw 'Kailangan ang bagong SHA at takbo para sa pinal na pagsusuri' }
        $expectedLast46 = '46'
        $expectedSeal46 = 'PASS'
        $result46 = 'FINAL_SEAL_MATRIX_PASS_NOT_ACCEPTED'
    }
    $strictUtf8Check46 = [Text.UTF8Encoding]::new($false,$true)
    $metadataTextCheck46 = $strictUtf8Check46.GetString($metadataBytes46)
    $lfTextCheck46 = $metadataTextCheck46.Replace((([string][char]13)+([string][char]10)),([string][char]10))
    if ($lfTextCheck46.Contains([char]13)) { throw 'May mixed line endings sa Stage46 metadata' }
    $crlfTextCheck46 = $lfTextCheck46.Replace(([string][char]10),(([string][char]13)+([string][char]10)))
    [byte[]]$crlfBytesCheck46 = [Text.UTF8Encoding]::new($false).GetBytes($crlfTextCheck46)
    if ($candidate46) {
        if ((Get-Stage46MetadataRoute -Bytes $crlfBytesCheck46) -cne 'REJECT_STATE') { throw 'Tinanggap ang hindi eksaktong CRLF candidate' }
        [byte[]]$crlfAncestorCheck46 = Get-Stage46AncestorMetadataBytes -Bytes $metadataBytes46
    } else {
        if ((Get-Stage46MetadataRoute -Bytes $crlfBytesCheck46) -cne 'RESEARCH_PREFLIGHT') { throw 'Hindi pumasa ang Stage46 CRLF projection check' }
        [byte[]]$crlfAncestorCheck46 = Get-Stage46AncestorMetadataBytes -Bytes $crlfBytesCheck46
    }
    $shaCrLfCheck46 = [Security.Cryptography.SHA256]::Create()
    try { $crlfAncestorDigest46 = [BitConverter]::ToString($shaCrLfCheck46.ComputeHash($crlfAncestorCheck46)).Replace('-','').ToLowerInvariant() }
    finally { $shaCrLfCheck46.Dispose() }
    if ($crlfAncestorDigest46 -cne $baseMetadataSha46) { throw 'Hindi byte-identical ang CRLF Stage45 projection' }
    [byte[]]$ancestorBytes46 = Get-Stage46AncestorMetadataBytes -Bytes $metadataBytes46
    $sha46 = [Security.Cryptography.SHA256]::Create()
    try { $ancestorDigest46 = [BitConverter]::ToString($sha46.ComputeHash($ancestorBytes46)).Replace('-','').ToLowerInvariant() }
    finally { $sha46.Dispose() }
    if ($ancestorDigest46 -cne $baseMetadataSha46 -or (Get-Stage45MetadataRoute -Bytes $ancestorBytes46) -cne 'SEALED_RECHECK_CANDIDATE') {
        throw 'Hindi eksaktong selyadong Stage45 metadata ang ninuno ng Stage46'
    }
    $compat46 = Get-Stage43PredecessorCompatibilityState -Bytes $metadataBytes46 -RepositoryRoot $root
    if (-not $compat46.Success -or $compat46.Profile -cne 'SEALED_SHAPE_ONLY' -or
        $compat46.Stage44Profile -cne 'STAGE44_SEALED_SHAPE_ONLY' -or
        $compat46.Stage45Profile -cne 'SEALED_EXACT_ANCESTOR_ONLY' -or
        $compat46.Stage46Profile -cne ($route46 + '_ANCESTOR_ONLY')) {
        throw 'Hindi napanatili ng Stage46 ang sealed predecessor chain'
    }
    $parsed46 = ConvertFrom-StrictStageMetadataBytes -Bytes $metadataBytes46 -RequiredKeys @(
        'CURRENT_STAGE','CURRENT_DISCOVERY','LAST_COMPLETED_STAGE',
        'STAGE46_DISCOVERY','STAGE46_PLANNING_STATUS','STAGE46_RUNTIME_VERIFICATION',
        'STAGE46_ACTIVATION','STAGE46_NATIVE_ACCEPTANCE','STAGE46_SEAL_COMMIT_NATIVE_RECHECK'
    )
    if (-not $parsed46.Success -or $parsed46.Values['CURRENT_STAGE'] -cne '46' -or
        $parsed46.Values['CURRENT_DISCOVERY'] -cne '31' -or $parsed46.Values['LAST_COMPLETED_STAGE'] -cne $expectedLast46 -or
        $parsed46.Values['STAGE46_DISCOVERY'] -cne 'THIRD_NEIGHBOR_YEAR5000_GATE_INTERACTION' -or
        $parsed46.Values['STAGE46_PLANNING_STATUS'] -cne $expectedPlanning46 -or
        $parsed46.Values['STAGE46_RUNTIME_VERIFICATION'] -cne $expectedRuntime46 -or
        $parsed46.Values['STAGE46_ACTIVATION'] -cne $expectedActivation46 -or
        $parsed46.Values['STAGE46_NATIVE_ACCEPTANCE'] -cne $expectedAcceptance46 -or
        $parsed46.Values['STAGE46_SEAL_COMMIT_NATIVE_RECHECK'] -cne $expectedSeal46) {
        throw 'Hindi tugma ang mga pointer o lifecycle guard ng Stage46'
    }

    if (($sealPending46 -or $final46) -and ($parsed46.Values['STAGE46_G3_RECEIPT_SHA256'] -cne '1ea7b6b670f49b8d2dc6104dab6075f21e20cb700ead572abe08267bdf6ba050' -or $parsed46.Values['STAGE46_G3_CANDIDATE_REGRESSION'] -cne 'PASS')) { throw 'Hindi eksakto ang nakapirming G3 resibo' }

    if ($final46 -and ($parsed46.Values.Count -ne 1031 -or $parsed46.Values['STAGE46_G4_RECEIPT_SHA256'] -cne 'ff2ece03761fdda8bd19bf8a72adcf134c1ef17ed911bc0dceb35e01ed8c22a7' -or
        $parsed46.Values['STAGE46_G4_HEAD_SHA'] -cne '0ea60fea8e75316eeec55a8481537c4d86587be6' -or $parsed46.Values['STAGE46_G4_RUN_ID'] -cne '48987703603' -or
        $parsed46.Values['STAGE46_G4_RESULT'] -cne 'G4_PASS')) { throw 'Hindi eksakto ang nakapirming resibo ng G4' }

    . (Join-Path $root 'src/MonsterSkeleton.ps1')
    . (Join-Path $root 'oracle/NormativeScroll.ps1')
    . (Join-Path $root 'tests/TestHarness.ps1')

    function Check46 {
        param([bool]$Ok,[string]$Label)
        Assert-StageTrue -Condition $Ok -Name $Label
        if (-not $Ok) { throw ('Stage46 assertion failed: ' + $Label) }
    }
    function Guard46 {
        param([bool]$Ok,[string]$Label)
        $script:GuardCount46++
        Check46 $Ok $Label
    }
    function Mod46 {
        param([System.Numerics.BigInteger]$X,[System.Numerics.BigInteger]$M)
        return [System.Numerics.BigInteger]((($X % $M) + $M) % $M)
    }
    function Mixed46 {
        param($A00,$A01,$A10,$A11,[System.Numerics.BigInteger]$M)
        $value = ([System.Numerics.BigInteger]$A11.First) - ([System.Numerics.BigInteger]$A10.First) - ([System.Numerics.BigInteger]$A01.First) + ([System.Numerics.BigInteger]$A00.First)
        return (Mod46 $value $M)
    }
    function Parity46 {
        param($A00,$A01,$A10,$A11)
        $negative = 0
        foreach ($entry in @($A00,$A01,$A10,$A11)) {
            if ($entry.Step -eq -1) { $negative++ }
        }
        return ($negative % 2)
    }
    function Key46 {
        param([int]$DayIndex,[int]$GateIndex,[int]$OffsetIndex,[int]$Seal)
        return ('{0}|{1}|{2}|{3}' -f $DayIndex,$GateIndex,$OffsetIndex,$Seal)
    }

    # Independiyenteng inaasahang aritmetika mula sa normative stream, hindi sa output ng DUT.
    function ExpectedRank46 {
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

    $script:GuardCount46 = 0
    $modulus46 = [System.Numerics.BigInteger](Get-NormM)
    if ($modulus46 -le 5) { throw 'Stage46 normative modulus is too small for distinct family probes' }
    $space46 = $modulus46 * $modulus46
    $two46 = [System.Numerics.BigInteger]2
    $shortFamilies46 = @([System.Numerics.BigInteger]1, ([System.Numerics.BigInteger]::Divide($modulus46,$two46)+1), ($modulus46-1), $modulus46)
    $wideFamilies46 = @(($modulus46+1), ([System.Numerics.BigInteger]::Divide($space46,$two46)+1), ($space46-1), $space46)
    $shortCount46 = 0
    $wideCount46 = 0
    $shortReject46 = 0
    $wideReject46 = 0

    $foundation46 = [System.Numerics.BigInteger](Get-NormFoundationDay)
    $seed46 = Get-NormYear5000 -CalculationDay $foundation46
    $open46 = [System.Numerics.BigInteger]$seed46.OpenGateDay
    $close46 = [System.Numerics.BigInteger]$seed46.CloseGateDay
    $days46 = @(
        ($open46 - 1),$open46,($open46 + 1),
        ($close46 - 1),$close46,($close46 + 1)
    )
    Guard46 (@($days46 | ForEach-Object { $_.ToString() } | Select-Object -Unique).Count -eq 6) 'Six distinct calculation days'

    $offsets46 = @(-5,-4,4,5)
    $grid46 = @{}
    $sourceCount46 = 0
    $oracleCount46 = 0
    $endpointCount46 = 0
    $rectangleCount46 = 0

    for ($i46=0; $i46 -lt 6; $i46++) {
        $day46 = [System.Numerics.BigInteger]$days46[$i46]
        $year46 = Get-NormYear5000 -CalculationDay $day46
        $prior46 = Get-NormPreviousYear -CalculationDay $day46 -KnownYear $year46
        $next46 = Get-NormNextYear -CalculationDay $day46 -KnownYear $year46

        Guard46 ($prior46.Number -eq 4999) "Prior number $i46"
        Guard46 ($year46.Number -eq 5000) "Current number $i46"
        Guard46 ($next46.Number -eq 5001) "Next number $i46"
        Guard46 ($prior46.CloseGateDay -eq $year46.OpenGateDay) "Prior seam $i46"
        Guard46 ($year46.CloseGateDay -eq $next46.OpenGateDay) "Next seam $i46"
        Guard46 ($prior46.CloseGateDay -gt $prior46.OpenGateDay) "Prior span $i46"
        Guard46 ($year46.CloseGateDay -gt $year46.OpenGateDay) "Current span $i46"
        Guard46 ($next46.CloseGateDay -gt $next46.OpenGateDay) "Next span $i46"

        $gates46 = @(
            [System.Numerics.BigInteger]$prior46.OpenGateDay,
            [System.Numerics.BigInteger]$prior46.CloseGateDay,
            [System.Numerics.BigInteger]$year46.CloseGateDay,
            [System.Numerics.BigInteger]$next46.CloseGateDay
        )
        Guard46 ($gates46.Count -eq 4 -and $gates46[0] -lt $gates46[1] -and
            $gates46[1] -lt $gates46[2] -and $gates46[2] -lt $gates46[3]) "Ordered gates $i46"

        $targets46 = @()
        for ($gate46=0; $gate46 -lt 4; $gate46++) {
            foreach ($offset46 in $offsets46) {
                $targets46 += [System.Numerics.BigInteger]($gates46[$gate46] + $offset46)
            }
        }
        $uniqueTargets46 = @($targets46 | ForEach-Object { $_.ToString() } | Select-Object -Unique)
        $calculationDayTargets46 = @($targets46 | Where-Object { $_ -eq $day46 })
        Guard46 ($targets46.Count -eq 16 -and $uniqueTargets46.Count -eq 16 -and $calculationDayTargets46.Count -eq 0) "Distinct third-neighbor targets $i46"
        Guard46 ($year46.OpenGateDay -lt $day46 -and $day46 -le $year46.CloseGateDay) "Recomputed year membership $i46"

        Write-Host ('STAGE46_CONTEXT={0};DAY={1};GATES={2};OFFSETS={3}' -f $i46,$day46,($gates46 -join ','),($offsets46 -join ','))
        for ($gate46=0; $gate46 -lt 4; $gate46++) {
            for ($offsetIndex46=0; $offsetIndex46 -lt 4; $offsetIndex46++) {
                $target46 = [System.Numerics.BigInteger]($gates46[$gate46] + $offsets46[$offsetIndex46])
                $actualContext46 = Invoke-CalendarDateSpaghetti -CalculationDay $day46 -TargetDay $target46
                $sourceCount46++
                $oracleContext46 = Invoke-NormSauce $day46 $target46
                $oracleCount46++

                for ($seal46=1; $seal46 -le 10; $seal46++) {
                    $actual46 = Get-Discovery13AnswerStreamFromContext -Context $actualContext46 -QueriedBowlId 1 -Seal $seal46
                    $expected46 = Get-NormAnswerStream -SauceResult $oracleContext46 -QueriedBowlId 1 -Seal $seal46
                    $key46 = Key46 $i46 $gate46 $offsetIndex46 $seal46

                    Check46 ($actual46.First -eq $expected46.First) "First $key46"
                    Check46 ($actual46.Step -eq $expected46.Step) "Step $key46"
                    Check46 ($actual46.First -ge 1 -and $actual46.First -le $modulus46) "First domain $key46"
                    Check46 ($actual46.Step -eq -1 -or $actual46.Step -eq 1) "Step domain $key46"
                    Check46 ($actualContext46.legacyOrderMemoryWriteCount -eq 58) "Legacy writes $key46"
                    Check46 ($actualContext46.patch12InvocationCount -eq 1) "Patch12 count $key46"

                    foreach ($n46 in $shortFamilies46) {
                        $rank46 = Get-Patch13AcceptedRank -First $actual46.First -Step $actual46.Step -N $n46
                        $wantRank46 = ExpectedRank46 $expected46 $modulus46 $n46 $false
                        $rankLabel46 = "Short $key46 N=$n46"
                        Check46 ($rank46.Rank -eq $wantRank46.Rank) "$rankLabel46 rank"
                        Check46 ($rank46.Accepted -eq $wantRank46.Accepted) "$rankLabel46 accepted"
                        Check46 ($rank46.RejectedAnswers -eq $wantRank46.Rejected) "$rankLabel46 rejected"
                        Check46 ($rank46.Limit -eq $wantRank46.Limit) "$rankLabel46 limit"
                        if ($wantRank46.Rejected -gt 0) { $shortReject46++ }
                        $shortCount46++
                    }
                    foreach ($n46 in $wideFamilies46) {
                        $rank46 = Get-Patch14WideAcceptedRank -First $actual46.First -Step $actual46.Step -N $n46
                        $wantRank46 = ExpectedRank46 $expected46 $modulus46 $n46 $true
                        $rankLabel46 = "Wide $key46 N=$n46"
                        Check46 ($rank46.Rank -eq $wantRank46.Rank) "$rankLabel46 rank"
                        Check46 ($rank46.Accepted -eq $wantRank46.Accepted) "$rankLabel46 accepted"
                        Check46 ($rank46.RejectedCompositeWords -eq $wantRank46.Rejected) "$rankLabel46 rejected"
                        Check46 ($rank46.Limit -eq $wantRank46.Limit) "$rankLabel46 limit"
                        Check46 ($rank46.Composite -eq $wantRank46.Composite) "$rankLabel46 composite"
                        Check46 ($rank46.Space -eq $wantRank46.Space) "$rankLabel46 space"
                        if ($wantRank46.Rejected -gt 0) { $wideReject46++ }
                        $wideCount46++
                    }
                    $grid46[$key46] = [pscustomobject]@{ A=$actual46; W=$expected46 }
                    $endpointCount46++
                }
            }
        }
    }

    foreach ($left46 in @(0,1,3,4)) {
        $right46 = $left46 + 1
        for ($gate46=0; $gate46 -lt 4; $gate46++) {
            for ($edge46=0; $edge46 -lt 3; $edge46++) {
                for ($seal46=1; $seal46 -le 10; $seal46++) {
                    $p00 = $grid46[(Key46 $left46 $gate46 $edge46 $seal46)]
                    $p01 = $grid46[(Key46 $left46 $gate46 ($edge46 + 1) $seal46)]
                    $p10 = $grid46[(Key46 $right46 $gate46 $edge46 $seal46)]
                    $p11 = $grid46[(Key46 $right46 $gate46 ($edge46 + 1) $seal46)]
                    $label46 = '{0}|{1}|{2}|{3}' -f $left46,$gate46,$edge46,$seal46

                    $actualMixed46 = Mixed46 $p00.A $p01.A $p10.A $p11.A $modulus46
                    $oracleMixed46 = Mixed46 $p00.W $p01.W $p10.W $p11.W $modulus46
                    Check46 ($actualMixed46 -eq $oracleMixed46) "Mixed First $label46"
                    Check46 ((Parity46 $p00.A $p01.A $p10.A $p11.A) -eq (Parity46 $p00.W $p01.W $p10.W $p11.W)) "Mixed Step parity $label46"
                    $rectangleCount46++
                }
            }
        }
    }

    Write-Host "STAGE46_SHORT_RANK_CASES=$shortCount46"
    Write-Host "STAGE46_WIDE_RANK_CASES=$wideCount46"
    Write-Host "STAGE46_SHORT_REJECTING_CASES=$shortReject46"
    Write-Host "STAGE46_WIDE_REJECTING_CASES=$wideReject46"
    Write-Host "STAGE46_SOURCE_CONTEXTS=$sourceCount46"
    Write-Host "STAGE46_ORACLE_CONTEXTS=$oracleCount46"
    Write-Host "STAGE46_ENDPOINTS=$endpointCount46"
    Write-Host "STAGE46_RECTANGLES=$rectangleCount46"
    Write-Host "STAGE46_STRUCTURAL_GUARDS=$script:GuardCount46"
    Write-Host "STAGE46_ASSERTIONS_PASSED=$script:StageTestPassed"
    Write-Host "STAGE46_ASSERTIONS_FAILED=$script:StageTestFailed"

    if ($sourceCount46 -ne 96 -or $oracleCount46 -ne 96 -or $endpointCount46 -ne 960 -or
        $grid46.Count -ne 960 -or $rectangleCount46 -ne 480 -or $script:GuardCount46 -ne 67 -or
        $shortCount46 -ne 3840 -or $wideCount46 -ne 3840 -or
        $shortReject46 -le 0 -or $shortReject46 -ge $shortCount46 -or
        $wideReject46 -le 0 -or $wideReject46 -ge $wideCount46 -or
        $script:StageTestPassed -ne 45187 -or $script:StageTestFailed -ne 0) {
        throw 'Stage46 count gate mismatch'
    }
    if ($sourceCount46 -ne 96 -or $oracleCount46 -ne 96 -or $endpointCount46 -ne 960 -or
        $grid46.Count -ne 960 -or $rectangleCount46 -ne 480 -or $script:GuardCount46 -ne 67 -or
        $shortCount46 -ne 3840 -or $wideCount46 -ne 3840 -or
        $shortReject46 -le 0 -or $shortReject46 -ge $shortCount46 -or
        $wideReject46 -le 0 -or $wideReject46 -ge $wideCount46 -or
        $script:StageTestPassed -ne 45187 -or $script:StageTestFailed -ne 0) {
        throw 'Hindi tugma ang eksaktong bilang ng Stage46 matrix'
    }
    if ($candidate46 -and ($shortReject46 -ne 480 -or $wideReject46 -ne 480)) { throw 'Hindi eksaktong 480/480 ang G3 rejection counts' }
    [byte[]]$metadataAfter46 = [IO.File]::ReadAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'))
    if ([Convert]::ToBase64String($metadataAfter46) -cne [Convert]::ToBase64String($metadataBytes46)) {
        throw 'Binago ng Stage46 test ang DEVELOPMENT_STAGE.md'
    }
    $headAfter46 = ((& git -C $root rev-parse HEAD) -join '').Trim()
    if ($LASTEXITCODE -ne 0 -or $headAfter46 -cne $head46) { throw 'Nagbago ang HEAD habang isinasagawa ang Stage46' }
    $evidenceLines46 = @(
        'PROJECT_ID=PC-BRANCH-POWERSHELL-TAGALOG',
        ('STAGE46_PHASE=' + $route46),
        ('STAGE46_RESULT=' + $result46),
        ('STAGE46_CHECKED_OUT_SHA=' + $head46),
        'STAGE46_BASE_SEALED_SHA=3228badbd362788f85d1da0fa86548aaae4c4ba0',
        'STAGE46_BASE_METADATA_BLOB=ffced91511a6797d08323121786d1b64e80af6c4',
        'STAGE46_BASE_METADATA_SHA256=436a33e82c432bf23f983a11d08de995fa899012756379709c68d3b15fdf4e5b',
        ('STAGE46_CURRENT_CANONICAL_RUN_ID=' + $env:GITHUB_RUN_ID),
        ('STAGE46_STAGE45_PREDECESSOR_RECHECK=' + $env:STAGE45_PREDECESSOR_RECHECK.ToUpperInvariant()),
        ('STAGE46_WINDOWS_NATIVE_BASELINE=' + $env:WINDOWS_NATIVE_BASELINE.ToUpperInvariant()),
        'STAGE46_DISCOVERY=DISCOVERY31_THIRD_NEIGHBOR_YEAR5000_GATE_INTERACTION',
        'STAGE46_CALCULATION_DAYS=6',
        'STAGE46_GATES_PER_CONTEXT=4',
        'STAGE46_TARGET_OFFSETS=-5,-4,4,5',
        'STAGE46_TARGETS_PER_CONTEXT=16',
        'STAGE46_SEALS=10',
        ('STAGE46_SHORT_RANK_CASES=' + $shortCount46),
        ('STAGE46_WIDE_RANK_CASES=' + $wideCount46),
        ('STAGE46_SHORT_REJECTING_CASES=' + $shortReject46),
        ('STAGE46_WIDE_REJECTING_CASES=' + $wideReject46),
        ('STAGE46_RUNTIME=' + $PSVersionTable.PSVersion.ToString()),
        ('STAGE46_SOURCE_CONTEXTS=' + $sourceCount46),
        ('STAGE46_ORACLE_CONTEXTS=' + $oracleCount46),
        ('STAGE46_ENDPOINTS=' + $endpointCount46),
        ('STAGE46_RECTANGLES=' + $rectangleCount46),
        ('STAGE46_STRUCTURAL_GUARDS=' + $script:GuardCount46),
        ('STAGE46_ASSERTIONS_PASSED=' + $script:StageTestPassed),
        ('STAGE46_ASSERTIONS_FAILED=' + $script:StageTestFailed),
        'STAGE46_ACTIVATION=NOT_ACTIVATED',
        'STAGE46_ACCEPTANCE=NOT_CLAIMED'
    )
    if ($candidate46) { $evidenceLines46 += @('STAGE46_STAGE44_PREDECESSOR_RECHECK=SUCCESS','STAGE46_RUN_ATTEMPT=1') }
    if ($sealPending46 -or $final46) {
        $evidenceLines46 += @(
            'STAGE46_G3_RECEIPT_SHA256=1ea7b6b670f49b8d2dc6104dab6075f21e20cb700ead572abe08267bdf6ba050',
            'STAGE46_METADATA_ACTIVATION=EVIDENCE_ONLY_CONFIRMED',
            'STAGE46_METADATA_NATIVE_ACCEPTANCE=IMPLEMENTING_SHA_ACCEPTED',
            ('STAGE46_SEAL_COMMIT_NATIVE_RECHECK=' + $expectedSeal46)
        )
    }
    if ($final46) { $evidenceLines46 += 'STAGE46_G4_RECEIPT_SHA256=ff2ece03761fdda8bd19bf8a72adcf134c1ef17ed911bc0dceb35e01ed8c22a7' }
    [IO.File]::WriteAllLines($metadataPath46,[string[]]$evidenceLines46,[Text.Encoding]::ASCII)
    Write-Host ('STAGE46_RESULT=' + $result46)
}
finally {
    Stop-Transcript | Out-Null
    if (Test-Path -LiteralPath $tempTranscriptPath46 -PathType Leaf) {
        Copy-Item -LiteralPath $tempTranscriptPath46 -Destination $transcriptPath46 -Force
    }
}
