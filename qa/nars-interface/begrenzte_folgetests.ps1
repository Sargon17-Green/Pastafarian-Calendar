# Ein isolierter NARS-Prozess für die ausgewählte Diagnose. Keine Stufenabnahme.
param([switch]$Jahr)
$auswahl = @()
if ($Jahr) { $auswahl = @('--jahr') }
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$quelle = 'b93ba0b9e4e15ba8fa7903b8bff827763b39507c'
$ordner = 'folgebelege'
New-Item -ItemType Directory -Force -Path $ordner | Out-Null
$protokoll = [ordered]@{
    stage01='NOT_ACCEPTED'
    qa_commit=$env:GITHUB_SHA
    source_commit=$quelle
    runtime_verified=$false
    interpreter_executed=$false
    deadline_elapsed=$false
    process_terminated=$false
    done_marker_exact=$false
    original_suite_invoked=$false
    final_113_byte_marker_generated=$false
    fehler=@()
}
$prozess = $null
$pfade = @{}
try {
    if (-not $env:RUNNER_TEMP -or $env:GITHUB_RUN_ATTEMPT -ne '1') { throw 'LAUFKONTEXT' }
    $ort = (Resolve-Path -LiteralPath 'verified_runtime').Path
    $exe = Join-Path $ort 'NARS2000.exe'
    if (@(Get-ChildItem -LiteralPath $ort -File).Count -ne 4 -or
        (Get-Item -LiteralPath $exe).VersionInfo.FileVersion -cne '0.5.14.11' -or
        (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant() -cne '192b7bd3c06a64ef57bfe1ea7f04e5d5d511ae9cd07323cfd211710891e2069d') {
        throw 'LAUFZEITSPERRE'
    }
    $protokoll.runtime_verified = $true
    $temp = Join-Path $env:RUNNER_TEMP 'apl_folge'
    New-Item -ItemType Directory -Path $temp | Out-Null
    $ws = Join-Path $temp '2by2.ws.nars'
    Invoke-WebRequest -Uri 'https://www.nars2000.org/download/workspaces/2by2.ws.nars' -OutFile $ws -MaximumRedirection 3 -TimeoutSec 90
    $groesse = (Get-Item -LiteralPath $ws).Length
    if ($groesse -lt 50 -or $groesse -gt 25000000) { throw 'ARBEITSBEREICH_GROESSE' }
    $protokoll.vorlage_sha256 = (Get-FileHash -LiteralPath $ws -Algorithm SHA256).Hash.ToLowerInvariant()
    $prefix = Join-Path $temp 'kandidat'
    $datei = $prefix + '.ws.nars'
    $meta = Join-Path $ordner 'kandidat.json'
    $marker = Join-Path $temp 'nachweis.txt'
    python qa/nars-interface/stage01_folgetests.py --repo-root . --qa-commit $env:GITHUB_SHA --source $ws --marker $marker --candidate $datei --receipt $meta @auswahl
    if ($LASTEXITCODE -ne 0) { throw 'ERZEUGUNG' }
    $m = Get-Content -LiteralPath $meta -Raw | ConvertFrom-Json
    $protokoll.candidate_sha256 = (Get-FileHash -LiteralPath $datei -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($protokoll.candidate_sha256 -cne $m.candidate_sha256 -or $m.source_commit -cne $quelle -or
        $m.qa_commit -cne $env:GITHUB_SHA -or $m.stage01 -cne 'NOT_ACCEPTED' -or $m.function_count -ne 95 -or
        $m.unique_function_count -ne 95 -or $m.chunk_count -ne 23 -or $m.original_suite_invoked -ne $false -or
        $m.ownership_invoked -ne $false -or $m.final_113_byte_marker_generated -ne $false) { throw 'KANDIDATENSPERRE' }
    if ($Jahr -and ($m.jahr -ne $true -or $m.schema -cne 'APL_GERMAN_STAGE01_JAHR_V1' -or
        ($m.tests.PSObject.Properties.Name -join ',') -cne 'year' -or $m.tests.year.tokens.Count -ne 42)) {
        throw 'JAHRESUMFANG'
    }
    Copy-Item -LiteralPath $datei -Destination (Join-Path $ordner 'candidate.ws.nars')
    python qa/nars-interface/pruefe_folgetests.py $ordner $env:GITHUB_SHA --statisch @auswahl
    if ($LASTEXITCODE -ne 0) { throw 'STATISCHE_GEGENPRUEFUNG' }
    foreach ($k in $m.evidence_paths.PSObject.Properties.Name) {
        $pfad = [IO.Path]::GetFullPath([string]$m.evidence_paths.$k)
        if ($k -cnotmatch '^[a-z0-9_]+$' -or [IO.Path]::GetDirectoryName($pfad) -ine $temp -or
            $pfad -notlike '*.txt' -or (Test-Path -LiteralPath $pfad) -or $pfade.Values -icontains $pfad) { throw 'PFADSPERRE' }
        $pfade[$k] = $pfad
    }
    $ende = $pfade['done']
    $uhr = [Diagnostics.Stopwatch]::StartNew()
    $prozess = Start-Process -FilePath $exe -ArgumentList ('"' + $prefix + '"') -WorkingDirectory $ort -PassThru
    $protokoll.interpreter_executed = $true
    $protokoll.prozess_id = $prozess.Id
    while ($uhr.Elapsed.TotalSeconds -lt 120) {
        if (Test-Path -LiteralPath $ende -PathType Leaf) {
            if ((Get-Item -LiteralPath $ende).Length -gt 0) { break }
        }
        if ($prozess.HasExited) { break }
        Start-Sleep -Milliseconds 200
    }
    $protokoll.dauer_ms = $uhr.ElapsedMilliseconds
    $protokoll.deadline_elapsed = $uhr.Elapsed.TotalSeconds -ge 120
} catch {
    $protokoll.fehler += $_.Exception.Message
} finally {
    if ($null -ne $prozess) {
        try {
            if (-not $prozess.HasExited) { $prozess.Kill($true) }
            $protokoll.process_terminated = $prozess.WaitForExit(8000)
        } catch { $protokoll.fehler += $_.Exception.Message }
        foreach ($k in $pfade.Keys) {
            try {
                if (Test-Path -LiteralPath $pfade[$k] -PathType Leaf) {
                    Copy-Item -LiteralPath $pfade[$k] -Destination (Join-Path $ordner ($k + '.txt'))
                }
            } catch { $protokoll.fehler += $_.Exception.Message }
        }
        if (Test-Path -LiteralPath (Join-Path $ordner 'done.txt')) {
            $protokoll.done_marker_exact = [IO.File]::ReadAllText((Join-Path $ordner 'done.txt')) -ceq [string]$m.done_token
        }
    }
    $protokoll | ConvertTo-Json -Depth 8 | Set-Content -Encoding utf8 (Join-Path $ordner 'lauf.json')
    $protokoll | ConvertTo-Json -Depth 8 | Write-Output
}
if ($protokoll.fehler.Count -or $protokoll.deadline_elapsed -or -not $protokoll.process_terminated -or -not $protokoll.done_marker_exact) { exit 1 }
