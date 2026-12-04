[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidatePattern('\A[0-9a-f]{40}\z')]
    [string]$ExpectedHead
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$transcriptPath = Join-Path $root 'stage45-research-transcript.txt'
$metadataPath = Join-Path $root 'stage45-research-metadata.txt'
if ($env:GITHUB_RUN_ID -cnotmatch '\A[1-9][0-9]*\z') { throw 'Stage45 canonical run ID is missing or invalid' }
if ([string]::IsNullOrWhiteSpace($env:RUNNER_TEMP)) { throw 'Stage45 runner temporary directory is missing' }
if (-not (Test-Path -LiteralPath $env:RUNNER_TEMP -PathType Container)) { throw 'Stage45 runner temporary directory is unavailable' }
$tempTranscriptPath = Join-Path $env:RUNNER_TEMP ('stage45-research-transcript-' + $env:GITHUB_RUN_ID + '.txt')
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
        'tests/Stage45.Tests.ps1'
    )
    if ($changedPaths.Count -ne 3) { throw 'Stage45 change set must contain exactly three research-only paths' }
    for ($pathIndex=0; $pathIndex -lt 3; $pathIndex++) {
        if ($changedPaths[$pathIndex] -cne $expectedPaths[$pathIndex]) {
            throw ('Stage45 unexpected changed path: ' + $changedPaths[$pathIndex])
        }
    }

    $metadataBytes = [System.IO.File]::ReadAllBytes((Join-Path $root 'DEVELOPMENT_STAGE.md'))
    $strictUtf8 = [System.Text.UTF8Encoding]::new($false,$true)
    $metadataText = $strictUtf8.GetString($metadataBytes)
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

    $script:GuardCount45 = 0
    $modulus45 = [System.Numerics.BigInteger](Get-NormM)
    if ($modulus45 -le 0) { throw 'Stage45 normative modulus is not positive' }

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

    Write-Host "STAGE45_SOURCE_CONTEXTS=$sourceCount45"
    Write-Host "STAGE45_ORACLE_CONTEXTS=$oracleCount45"
    Write-Host "STAGE45_ENDPOINTS=$endpointCount45"
    Write-Host "STAGE45_RECTANGLES=$rectangleCount45"
    Write-Host "STAGE45_STRUCTURAL_GUARDS=$script:GuardCount45"
    Write-Host "STAGE45_ASSERTIONS_PASSED=$script:StageTestPassed"
    Write-Host "STAGE45_ASSERTIONS_FAILED=$script:StageTestFailed"

    if ($sourceCount45 -ne 96 -or $oracleCount45 -ne 96 -or $endpointCount45 -ne 960 -or
        $grid45.Count -ne 960 -or $rectangleCount45 -ne 480 -or $script:GuardCount45 -ne 67 -or
        $script:StageTestPassed -ne 6787 -or $script:StageTestFailed -ne 0) {
        throw 'Stage45 count gate mismatch'
    }

    $evidenceLines45 = @(
        'PROJECT_ID=PC-BRANCH-POWERSHELL-TAGALOG',
        'STAGE45_PHASE=RESEARCH_PREFLIGHT',
        ('STAGE45_CHECKED_OUT_SHA=' + $head),
        ('STAGE45_BASE_SEALED_SHA=' + $baseSha),
        'STAGE45_BASE_RECHECK_RUN=47411880079',
        'STAGE45_BASE_RECHECK_JOB=145326028916',
        'STAGE45_BASE_RECHECK_ARTIFACT=15884006241',
        'STAGE45_BASE_RECHECK_ARTIFACT_SHA256=71ce1cddaeb7e54df8f69014ed6c6422d6d3ec0290caa7a4531dc47a1916985f',
        'STAGE45_BASE_RECHECK_RUN_STATUS=COMPLETED_SUCCESS',
        'STAGE45_BASE_RECHECK_RESULT=PASS_NOT_ACCEPTED',
        ('STAGE45_CURRENT_CANONICAL_RUN_ID=' + $env:GITHUB_RUN_ID),
        'STAGE45_STAGE44_RECHECK_DEPENDENCY=SUCCESS',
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
        'STAGE45_ACTIVATION=NOT_ACTIVATED',
        'STAGE45_ACCEPTANCE=NOT_CLAIMED'
    )
    [System.IO.File]::WriteAllLines($metadataPath,[string[]]$evidenceLines45,[System.Text.Encoding]::ASCII)
    Write-Host 'STAGE45_RESULT=PASS_RESEARCH_ONLY'
}
finally {
    Stop-Transcript | Out-Null
    Copy-Item -LiteralPath $tempTranscriptPath -Destination $transcriptPath -Force
}
