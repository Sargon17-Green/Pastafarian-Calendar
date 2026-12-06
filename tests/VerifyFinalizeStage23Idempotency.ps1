# Stage 23 PATCH 11: native Windows PowerShell 5.1 idempotency evidence.
# This runner does not finalize a new stage or modify repository files.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
. (Join-Path $root 'src/StageMetadataState.ps1')
$stage43State = Assert-Stage43MetadataCompatibility -RepositoryRoot $root
$stage43Allowed = @('PENDING_SHAPE_ONLY','IMPLEMENTING_SHA_SHAPE_ONLY','SEALED_SHAPE_ONLY') -ccontains $stage43State.Profile
$stage44CompletedShape = ($stage43Allowed -and ($null -ne $stage43State.PSObject.Properties['Stage44Profile']) -and (@('STAGE44_IMPLEMENTING_SHAPE_ONLY','STAGE44_SEALED_SHAPE_ONLY') -ccontains $stage43State.Stage44Profile))
$expectedBranch = 'PowerShell+Tagalog'
$expectedBaseHead = '7e895d374962dbc57a68035eef02f76a365af440'
$finalizer = Join-Path $root 'tests/FinalizeStage23.ps1'
$stageFile = Join-Path $root 'DEVELOPMENT_STAGE.md'
$downloads = Join-Path ([Environment]::GetFolderPath('UserProfile')) 'Downloads'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$evidence = Join-Path $downloads ("Stage23-Finalize-Idempotency-" + $stamp)
New-Item -ItemType Directory -Path $evidence -Force | Out-Null
$summary = Join-Path $evidence 'summary.txt'

function Write-Evidence {
    param([string]$Message)
    Add-Content -LiteralPath $summary -Value $Message -Encoding UTF8
    Write-Host $Message
}
function Invoke-GitSafe {
    param([string[]]$GitArguments)
    $lines = @(& git.exe -C $root @GitArguments 2>&1)
    if ($LASTEXITCODE -ne 0) { throw ("git " + ($GitArguments -join ' ') + " failed: " + ($lines -join '; ')) }
    return $lines
}
function Test-CleanCheckout {
    $changes = @(Invoke-GitSafe -GitArguments @('status','--porcelain=v1','--untracked-files=all'))
    if ($changes.Count -ne 0) {
        throw ("Checkout changed: " + ($changes -join '; '))
    }
}

$passed = $false
try {
    Write-Evidence "TEST=STAGE23_FINALIZE_IDEMPOTENCY"
    Write-Evidence ("TIME_UTC=" + (Get-Date).ToUniversalTime().ToString('o'))
    Write-Evidence ("LOG_DIR=" + $evidence)
    Write-Evidence ("ROOT=" + $root)
    Write-Evidence ("PS_VERSION=" + $PSVersionTable.PSVersion.ToString())
    if ($PSVersionTable.PSVersion.Major -ne 5 -or $PSVersionTable.PSVersion.Minor -ne 1) {
        throw 'Required runtime is Windows PowerShell 5.1.'
    }
    if (-not (Get-Command git.exe -ErrorAction SilentlyContinue)) { throw 'git.exe is unavailable.' }
    if (-not (Test-Path -LiteralPath $finalizer -PathType Leaf)) { throw 'Finalizer missing.' }
    if (-not (Test-Path -LiteralPath $stageFile -PathType Leaf)) { throw 'Stage metadata missing.' }

    $branch = ((Invoke-GitSafe -GitArguments @('branch','--show-current')) -join '').Trim()
    $head = ((Invoke-GitSafe -GitArguments @('rev-parse','HEAD')) -join '').Trim()
    Write-Evidence ("BRANCH=" + $branch)
    Write-Evidence ("HEAD=" + $head)
    Write-Evidence ("KNOWN_PATCH11_HEAD=" + $expectedBaseHead)
    if ($branch -cne $expectedBranch) { throw 'Wrong branch.' }
    # HEAD may advance only through a recorded Stage23 QA-only commit.
    # The script never resets or mutates HEAD.
    Test-CleanCheckout

    $lines = @(Get-Content -LiteralPath $stageFile -Encoding UTF8)
    # Only the validated exact Stage45 pending profile gets its sealed ancestor view.
    if ($null -ne $stage43State.PSObject.Properties['Stage45Profile']) {
        [byte[]]$ancestorMetadata45 = Get-Stage45AncestorMetadataBytes -Bytes ([IO.File]::ReadAllBytes($stageFile))
        $lines = @([Text.UTF8Encoding]::new($false,$true).GetString($ancestorMetadata45) -split '\r?\n')
    }
    $stage35Allowed = (($lines -contains 'CURRENT_STAGE=35') -and ($lines -contains 'LAST_COMPLETED_STAGE=34') -and ($lines -contains 'STAGE35_RUNTIME_VERIFICATION=PENDING_NATIVE') -and ($lines -contains 'STAGE34_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED')) -or (($lines -contains 'CURRENT_STAGE=35') -and ($lines -contains 'LAST_COMPLETED_STAGE=35') -and ($lines -contains 'STAGE35_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and ($lines -contains 'STAGE34_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))
    if (($lines -contains 'CURRENT_STAGE=35') -and (-not $stage35Allowed)) { throw 'Stage35 metadata mismatch' }
    # Stage36 is valid only with its exact predecessor seal and consistent Native state.
    $stage36Pending = (($lines -contains 'CURRENT_STAGE=36') -and
                       ($lines -contains 'LAST_COMPLETED_STAGE=35') -and
                       ($lines -contains 'STAGE36_RUNTIME_VERIFICATION=PENDING_NATIVE') -and
                       ($lines -contains 'STAGE35_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and
                       ($lines -contains 'STAGE34_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))
    $stage36Sealed = (($lines -contains 'CURRENT_STAGE=36') -and
                      ($lines -contains 'LAST_COMPLETED_STAGE=36') -and
                      ($lines -contains 'STAGE36_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and
                      ($lines -contains 'STAGE35_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and
                      ($lines -contains 'STAGE34_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))
    $stage36Allowed = ($stage36Pending -or $stage36Sealed)
    if (($lines -contains 'CURRENT_STAGE=36') -and (-not $stage36Allowed)) { throw 'Stage36 metadata mismatch' }
    $stage38Pending = (($lines -contains 'CURRENT_STAGE=38') -and ($lines -contains 'LAST_COMPLETED_STAGE=37') -and ($lines -contains 'STAGE38_RUNTIME_VERIFICATION=PENDING_NATIVE') -and ($lines -contains 'STAGE37_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and ($lines -contains 'STAGE36_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))
    $stage38Sealed = (($lines -contains 'CURRENT_STAGE=38') -and ($lines -contains 'LAST_COMPLETED_STAGE=38') -and ($lines -contains 'STAGE38_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and ($lines -contains 'STAGE37_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and ($lines -contains 'STAGE36_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))
    $stage39Pending = (($lines -contains 'CURRENT_STAGE=39') -and ($lines -contains 'LAST_COMPLETED_STAGE=38') -and ($lines -contains 'STAGE39_RUNTIME_VERIFICATION=PENDING_NATIVE') -and ($lines -contains 'STAGE38_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and ($lines -contains 'STAGE37_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and ($lines -contains 'STAGE36_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))
    $stage39Sealed = ((($lines -contains 'CURRENT_STAGE=39') -or ($lines -contains 'CURRENT_STAGE=40') -or ($lines -contains 'CURRENT_STAGE=41') -or ($lines -contains 'CURRENT_STAGE=42')) -and (($lines -contains 'LAST_COMPLETED_STAGE=39') -or (($lines -contains 'LAST_COMPLETED_STAGE=40') -and ($lines -contains 'STAGE40_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED')) -or ((($lines -contains 'LAST_COMPLETED_STAGE=41') -or (($lines -contains 'LAST_COMPLETED_STAGE=42') -and ($lines -contains 'STAGE42_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))) -and ($lines -contains 'STAGE41_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))) -and ($lines -contains 'STAGE39_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and ($lines -contains 'STAGE38_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and ($lines -contains 'STAGE37_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and ($lines -contains 'STAGE36_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))
    $stage39Sealed = $stage39Sealed -or $stage43Allowed
    # Accept Stage41 only with a sealed Stage40 predecessor and consistent status.
    $stage41Pending = (($lines -contains 'CURRENT_STAGE=41') -and
                       ($lines -contains 'LAST_COMPLETED_STAGE=40') -and
                       ($lines -contains 'STAGE41_RUNTIME_VERIFICATION=PENDING_NATIVE') -and
                       ($lines -contains 'STAGE40_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and
                       $stage39Sealed)
    $stage41Sealed = ((($lines -contains 'CURRENT_STAGE=41') -or ($lines -contains 'CURRENT_STAGE=42')) -and
                      (($lines -contains 'LAST_COMPLETED_STAGE=41') -or (($lines -contains 'LAST_COMPLETED_STAGE=42') -and ($lines -contains 'STAGE42_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))) -and
                      ($lines -contains 'STAGE41_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and
                      ($lines -contains 'STAGE40_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and
                      $stage39Sealed)
    $stage41Sealed = $stage41Sealed -or $stage43Allowed
    $stage41Allowed = ($stage41Pending -or $stage41Sealed)
    if (($lines -contains 'CURRENT_STAGE=41') -and (-not $stage41Allowed)) { throw 'Stage41 pending/sealed metadata mismatch' }
    $stage37Allowed = (($lines -contains 'CURRENT_STAGE=37') -and ($lines -contains 'LAST_COMPLETED_STAGE=36') -and ($lines -contains 'STAGE37_RUNTIME_VERIFICATION=PENDING_NATIVE') -and ($lines -contains 'STAGE36_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and ($lines -contains 'STAGE35_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED')) -or (($lines -contains 'CURRENT_STAGE=37') -and ($lines -contains 'LAST_COMPLETED_STAGE=37') -and ($lines -contains 'STAGE37_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and ($lines -contains 'STAGE36_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED') -and ($lines -contains 'STAGE35_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED')) -or $stage38Pending -or $stage38Sealed -or $stage39Pending -or $stage39Sealed
    if (($lines -contains 'CURRENT_STAGE=37') -and (-not $stage37Allowed)) { throw 'Stage37 metadata mismatch' }
    if (($lines -contains 'CURRENT_STAGE=38') -and (-not ($stage38Pending -or $stage38Sealed))) { throw 'Stage38 metadata mismatch' }
    if (($lines -contains 'CURRENT_STAGE=39') -and (-not ($stage39Pending -or $stage39Sealed))) { throw 'Stage39 pending/sealed metadata mismatch' }
    if (($lines -contains 'CURRENT_STAGE=40') -and (-not ((((($lines -contains 'LAST_COMPLETED_STAGE=39') -and ($lines -contains 'STAGE40_RUNTIME_VERIFICATION=PENDING_NATIVE')) -or (($lines -contains 'LAST_COMPLETED_STAGE=40') -and ($lines -contains 'STAGE40_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))) -and $stage39Sealed)))) { throw 'Stage40 pending/sealed metadata mismatch' }
    # Stage44 compatibility is shape-only: preserve Stage23's independent seal guard.
    $stage44CompletedPair = ($stage44CompletedShape -and ($lines -contains 'CURRENT_STAGE=44') -and ($lines -contains 'LAST_COMPLETED_STAGE=44'))
    # A sealed Stage23 remains sealed through later stages, including Stage38.
    # Never accept awaiting Stage23 or a predecessor LAST_COMPLETED_STAGE.
    if (-not ((($lines -contains 'LAST_COMPLETED_STAGE=23') -or ($lines -contains 'LAST_COMPLETED_STAGE=24') -or ($lines -contains 'LAST_COMPLETED_STAGE=25') -or ($lines -contains 'LAST_COMPLETED_STAGE=26') -or ($lines -contains 'LAST_COMPLETED_STAGE=27') -or ($lines -contains 'LAST_COMPLETED_STAGE=28') -or ($lines -contains 'LAST_COMPLETED_STAGE=29') -or (($lines -contains 'LAST_COMPLETED_STAGE=30') -or (($lines -contains 'LAST_COMPLETED_STAGE=31') -or ($lines -contains 'LAST_COMPLETED_STAGE=32') -or ($lines -contains 'LAST_COMPLETED_STAGE=33') -or ($lines -contains 'LAST_COMPLETED_STAGE=34') -or ($lines -contains 'LAST_COMPLETED_STAGE=43') -or $stage44CompletedPair -or ($lines -contains 'LAST_COMPLETED_STAGE=35') -or ($lines -contains 'LAST_COMPLETED_STAGE=36') -or ($lines -contains 'LAST_COMPLETED_STAGE=37') -or (($lines -contains 'LAST_COMPLETED_STAGE=38') -or (($lines -contains 'LAST_COMPLETED_STAGE=39') -or (($lines -contains 'LAST_COMPLETED_STAGE=40') -and ($lines -contains 'STAGE40_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED')) -or ((($lines -contains 'LAST_COMPLETED_STAGE=41') -or (($lines -contains 'LAST_COMPLETED_STAGE=42') -and ($lines -contains 'STAGE42_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))) -and ($lines -contains 'STAGE41_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED'))))))) -and
              ($lines -contains 'STAGE23_RUNTIME_VERIFICATION=GREEN_CONFIRMED') -and
              (($lines -contains 'CURRENT_STAGE=23') -or ($lines -contains 'CURRENT_STAGE=24') -or ($lines -contains 'CURRENT_STAGE=25') -or ($lines -contains 'CURRENT_STAGE=26') -or ($lines -contains 'CURRENT_STAGE=27') -or ($lines -contains 'CURRENT_STAGE=29') -or (($lines -contains 'CURRENT_STAGE=30') -or (($lines -contains 'CURRENT_STAGE=31') -or ($lines -contains 'CURRENT_STAGE=32') -or (($lines -contains 'CURRENT_STAGE=33') -or ($lines -contains 'CURRENT_STAGE=34') -or ($lines -contains 'CURRENT_STAGE=43') -or $stage44CompletedPair -or $stage35Allowed -or $stage36Allowed -or $stage37Allowed -or $stage41Allowed)))))) {
        throw 'Stage23 is not in the expected sealed state.'
    }
    $originalHash = (Get-FileHash -LiteralPath $stageFile -Algorithm SHA256).Hash
    Write-Evidence ("SHA256_BEFORE=" + $originalHash)

    $shell = Join-Path $PSHOME 'powershell.exe'
    if (-not (Test-Path -LiteralPath $shell)) { throw 'Windows PowerShell executable missing.' }
    $arguments = '-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' + $finalizer + '"'
    for ($iteration = 1; $iteration -le 2; $iteration++) {
        $stdout = Join-Path $evidence ("run" + $iteration + "-stdout.txt")
        $stderr = Join-Path $evidence ("run" + $iteration + "-stderr.txt")
        $process = Start-Process -FilePath $shell -ArgumentList $arguments -WorkingDirectory $root -Wait -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
        $output = Get-Content -LiteralPath $stdout -Raw -Encoding UTF8
        Write-Evidence ("RUN_" + $iteration + "_EXIT_CODE=" + $process.ExitCode)
        Write-Evidence ("RUN_" + $iteration + "_ALREADY_FINALIZED=" + [bool]($output -match '(?m)^STAGE23_ALREADY_FINALIZED=YES\s*$'))
        $stderrFileLength = (Get-Item -LiteralPath $stderr).Length
        Write-Evidence ("RUN_" + $iteration + "_STDERR_LENGTH=" + $stderrFileLength)
        $nowHash = (Get-FileHash -LiteralPath $stageFile -Algorithm SHA256).Hash
        Write-Evidence ("RUN_" + $iteration + "_SHA256_AFTER=" + $nowHash)
        $diff = @(Invoke-GitSafe -GitArguments @('diff','--binary','HEAD','--','DEVELOPMENT_STAGE.md'))
        $diffFile = Join-Path $evidence ("run" + $iteration + "-stage-diff.txt")
        Set-Content -LiteralPath $diffFile -Value $diff -Encoding UTF8
        Test-CleanCheckout
        if ($process.ExitCode -ne 0) { throw ("Finalizer run " + $iteration + " returned nonzero exit code.") }
        if ($stderrFileLength -ne 0) { throw ("Finalizer run " + $iteration + " wrote stderr (" + $stderrFileLength + " bytes).") }
        if ($output -notmatch '(?m)^STAGE23_ALREADY_FINALIZED=YES\s*$') {
            throw ("Run " + $iteration + " did not report STAGE23_ALREADY_FINALIZED=YES.")
        }
        if ($nowHash -cne $originalHash) { throw ("Stage metadata hash changed in run " + $iteration + ".") }
        if ($diff.Count -ne 0) { throw ("Stage metadata git diff detected in run " + $iteration + ".") }
    }

    $endHead = ((Invoke-GitSafe -GitArguments @('rev-parse','HEAD')) -join '').Trim()
    if ($endHead -cne $head) { throw 'Branch HEAD changed during verification.' }
    Write-Evidence 'RESULT=PASS'
    $passed = $true
}
catch {
    Write-Evidence ("RESULT=FAIL; REASON=" + $_.Exception.Message)
}
Write-Host ("EVIDENCE_DIRECTORY=" + $evidence)
if ($passed) { exit 0 }
exit 1
