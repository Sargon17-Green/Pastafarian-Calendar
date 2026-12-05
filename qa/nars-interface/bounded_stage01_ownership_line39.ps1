param(
    [string]$Runtime = 'verified_runtime',
    [string]$Evidence = 'ownership_line39_evidence'
)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$source = 'b93ba0b9e4e15ba8fa7903b8bff827763b39507c'
$expectedExe = '192b7bd3c06a64ef57bfe1ea7f04e5d5d511ae9cd07323cfd211710891e2069d'
New-Item -ItemType Directory -Force -Path $Evidence | Out-Null
$r = [ordered]@{
    schema = 'APL_GERMAN_STAGE01_OWNERSHIP_LINE39_NATIVE_V1'
    status = 'STARTED'
    stage01 = 'NOT_ACCEPTED'
    source_commit = $source
    qa_commit = $env:GITHUB_SHA
    runtime_verified = $false
    interpreter_executed = $false
    process_id = $null
    process_was_running_at_done = $false
    deadline_elapsed = $false
    candidate_sha256 = $null
    loaded_function_count = $null
    load_gate_exact = $false
    setup_success_exact = $false
    trace_header_written_exact = $false
    trace_value_helper_fx = $null
    trace_values_header_exact = $false
    ownership_line59_probe_values = $null
    ownership_line59_probe_values_captured = $false
    setup_et = $null
    setup_ec_full = $null
    setup_ec = $null
    trace_helper_fx = $null
    ownership_trace_main_fx = $null
    ownership_trace_definition_count = $null
    ownership_trace_compile_ec = $null
    ownership_trace_compile_et = $null
    ownership_diag_ec = $null
    ownership_diag_et = $null
    ownership_trace_header_exact = $false
    ownership_trace_prefix_exact = $false
    ownership_line39_alias_passed = $false
    ownership_trace_status = 'UNVERIFIED'
    ownership_trace_events = @()
    ownership_trace_event_count = 0
    ownership_trace_completed_statements = 0
    ownership_trace_failure_source_line = $null
    ownership_trace_failure_statement = $null
    ownership_trace_next_expected = $null
    done_marker_exact = $false
    original_suite_invoked = $false
    a_b_probes_reexecuted = $false
    helper_diagnostics_reexecuted = $false
    per_chunk_checkpoint_receipts_generated = 0
    final_113_byte_marker_generated = $false
    diagnostic_complete = $false
    errors = @()
}
try {
    if (-not $env:RUNNER_TEMP) { throw 'RUNNER_TEMP_MISSING' }
    $root = (Resolve-Path -LiteralPath $Runtime).Path
    $exe = Join-Path $root 'NARS2000.exe'
    if (@(Get-ChildItem -LiteralPath $root -File).Count -ne 4) { throw 'RUNTIME_FILE_COUNT_NOT_FOUR' }
    if ((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant() -cne $expectedExe) { throw 'NARS_EXE_SHA_MISMATCH' }
    if ((Get-Item -LiteralPath $exe).VersionInfo.FileVersion -cne '0.5.14.11') { throw 'NARS_VERSION_MISMATCH' }
    $r['runtime_verified'] = $true

    $ws = Join-Path $env:RUNNER_TEMP 'official_2by2_ownership_line39.ws.nars'
    Invoke-WebRequest -Uri 'https://www.nars2000.org/download/workspaces/2by2.ws.nars' -OutFile $ws -MaximumRedirection 3 -TimeoutSec 90
    $workspaceBytes = (Get-Item -LiteralPath $ws).Length
    if ($workspaceBytes -lt 50 -or $workspaceBytes -gt 25000000) { throw 'REFERENCE_WORKSPACE_SIZE_OUT_OF_BOUNDS' }

    $prefix = Join-Path $env:RUNNER_TEMP 'apl_german_ownership_line39_candidate'
    $candidate = $prefix + '.ws.nars'
    $receipt = Join-Path $Evidence 'ownership_candidate.json'
    $unusedMarker = Join-Path $env:RUNNER_TEMP 'apl_german_ownership_line39_unused_marker.txt'
    $done = Join-Path $env:RUNNER_TEMP 'apl_german_ownership_line39_unused_marker_done.txt'
    if (Test-Path -LiteralPath $candidate) { throw 'CANDIDATE_PREEXISTS' }
    if (Test-Path -LiteralPath $done) { throw 'DONE_MARKER_PREEXISTS' }

    & python qa/nars-interface/stage01_authorized_import.py --ownership-line39-diagnostic --qa-commit $env:GITHUB_SHA --repo-root . --source $ws --candidate $candidate --receipt $receipt --marker $unusedMarker
    if ($LASTEXITCODE -ne 0) { throw 'OWNERSHIP_LINE39_CANDIDATE_GENERATION_FAILED' }
    $meta = Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
    if ($meta.schema -cne 'APL_GERMAN_STAGE01_OWNERSHIP_LINE39_CANDIDATE_V1' -or
        $meta.status -cne 'GENERATED_NOT_NATIVE_VALIDATED' -or
        $meta.stage01 -cne 'NOT_ACCEPTED' -or
        $meta.source_commit -cne $source -or
        $meta.qa_commit -cne $env:GITHUB_SHA -or
        $meta.function_count -ne 95 -or $meta.unique_function_count -ne 95 -or
        $meta.chunk_count -ne 23 -or $meta.per_chunk_checkpoint_receipts_generated -ne 0 -or
        $meta.original_suite_invoked -ne $false -or $meta.a_b_probes_reexecuted -ne $false -or
        $meta.helper_diagnostics_reexecuted -ne $false -or $meta.final_113_byte_marker_generated -ne $false) {
        throw 'OWNERSHIP_LINE39_CANDIDATE_METADATA_CONTRACT_FAILED'
    }
    $candidateSha = (Get-FileHash -LiteralPath $candidate -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($candidateSha -cne $meta.candidate_sha256) { throw 'OWNERSHIP_LINE39_CANDIDATE_HASH_MISMATCH' }
    Copy-Item -LiteralPath $candidate -Destination (Join-Path $Evidence 'candidate.ws.nars') -Force
    $r['candidate_sha256'] = $candidateSha
    $r['ownership_line39_alias_header'] = [string]$meta.ownership_line39_alias_header
    $r['original_suite_invoked'] = [bool]$meta.original_suite_invoked
    $r['a_b_probes_reexecuted'] = [bool]$meta.a_b_probes_reexecuted
    $r['helper_diagnostics_reexecuted'] = [bool]$meta.helper_diagnostics_reexecuted
    $r['per_chunk_checkpoint_receipts_generated'] = [int]$meta.per_chunk_checkpoint_receipts_generated
    $r['final_113_byte_marker_generated'] = [bool]$meta.final_113_byte_marker_generated

    $p = Start-Process -FilePath $exe -ArgumentList ('"' + $prefix + '"') -WorkingDirectory $root -PassThru
    $r['interpreter_executed'] = $true
    $r['process_id'] = $p.Id
    $deadline = [DateTime]::UtcNow.AddSeconds(120)
    $donePath = [string]$meta.evidence_paths.done
    while ([DateTime]::UtcNow -lt $deadline) {
        if (Test-Path -LiteralPath $donePath -PathType Leaf) {
            if ((Get-Item -LiteralPath $donePath).Length -gt 0) { break }
        }
        Start-Sleep -Milliseconds 250
        $p.Refresh()
        if ($p.HasExited) { break }
    }
    $p.Refresh()
    $r['process_was_running_at_done'] = -not $p.HasExited
    $r['deadline_elapsed'] = ([DateTime]::UtcNow -ge $deadline)
    if (-not $p.HasExited) {
        & taskkill.exe /PID $p.Id /T /F 2>&1 | Out-Null
        try { Wait-Process -Id $p.Id -Timeout 8 -ErrorAction Stop } catch {}
        $p.Refresh()
    }
    if (-not $p.HasExited) { throw 'NARS_PROCESS_NOT_TERMINATED' }

    foreach ($key in $meta.evidence_paths.PSObject.Properties.Name) {
        $path = [string]$meta.evidence_paths.$key
        if (Test-Path -LiteralPath $path -PathType Leaf) {
            Copy-Item -LiteralPath $path -Destination (Join-Path $Evidence ($key + '.txt')) -Force
        }
    }
    $doneText = if (Test-Path -LiteralPath $donePath -PathType Leaf) { [IO.File]::ReadAllText($donePath) } else { $null }
    $r['done_marker_exact'] = ($doneText -ceq [string]$meta.done_token)

    function Read-EvidenceText([string]$Path) {
        if (Test-Path -LiteralPath $Path -PathType Leaf) { return [IO.File]::ReadAllText($Path) }
        return $null
    }
    $loadCountText = Read-EvidenceText ([string]$meta.evidence_paths.load_count)
    $loadGateText = Read-EvidenceText ([string]$meta.evidence_paths.load_gate)
    $traceHeaderWrittenText = Read-EvidenceText ([string]$meta.evidence_paths.trace_header_written)
    $traceValueHelperFxText = Read-EvidenceText ([string]$meta.evidence_paths.trace_value_helper_fx)
    $traceValuesText = Read-EvidenceText ([string]$meta.evidence_paths.trace_values)
    $traceValuesFirstLine = if ($null -ne $traceValuesText) { ($traceValuesText -split "\`n", 2)[0].TrimEnd("\`r") } else { $null }
    $setupSuccessText = Read-EvidenceText ([string]$meta.evidence_paths.setup_success)
    $setupEcText = Read-EvidenceText ([string]$meta.evidence_paths.setup_ec)
    $setupEtText = Read-EvidenceText ([string]$meta.evidence_paths.setup_et)
    $setupEcFullText = Read-EvidenceText ([string]$meta.evidence_paths.setup_ec_full)
    $traceText = Read-EvidenceText ([string]$meta.evidence_paths.trace)
    $r['loaded_function_count'] = if ($null -ne $loadCountText) { [int]$loadCountText.Trim() } else { $null }
    $r['load_gate_exact'] = ($loadGateText -ceq [string]$meta.load_gate_token)
    $r['trace_header_written_exact'] = ($traceHeaderWrittenText -ceq [string]$meta.trace_header_token)
    $r['trace_value_helper_fx'] = if ($null -ne $traceValueHelperFxText) { $traceValueHelperFxText.Trim() } else { $null }
    $r['trace_values_header_exact'] = ($traceValuesFirstLine -ceq [string]$meta.trace_values_header_token)
    $r['ownership_line59_probe_values'] = $traceValuesText
    $r['ownership_line59_probe_values_captured'] = ($null -ne $traceValuesText -and $traceValuesText.Contains('A3_PENDING_EMPTY='))
    $r['setup_success_exact'] = ($setupSuccessText -ceq [string]$meta.setup_success_token)
    $r['setup_ec'] = if ($null -ne $setupEcText) { $setupEcText.Trim() } else { $null }
    $r['setup_et'] = if ($null -ne $setupEtText) { $setupEtText.Trim() } else { $null }
    $r['setup_ec_full'] = if ($null -ne $setupEcFullText) { $setupEcFullText.Trim() } else { $null }
    $r['trace_helper_fx'] = Read-EvidenceText ([string]$meta.evidence_paths.trace_helper_fx)
    $r['ownership_trace_main_fx'] = Read-EvidenceText ([string]$meta.evidence_paths.trace_main_fx)
    $r['ownership_trace_definition_count'] = Read-EvidenceText ([string]$meta.evidence_paths.trace_def_count)
    $r['ownership_trace_compile_ec'] = Read-EvidenceText ([string]$meta.evidence_paths.trace_compile_ec)
    $r['ownership_trace_compile_et'] = Read-EvidenceText ([string]$meta.evidence_paths.trace_compile_et)
    $r['ownership_diag_ec'] = Read-EvidenceText ([string]$meta.evidence_paths.diag_ec)
    $r['ownership_diag_et'] = Read-EvidenceText ([string]$meta.evidence_paths.diag_et)

    $header = [string]$meta.ownership_line39_alias_header
    $r['ownership_trace_header_exact'] = ($null -ne $traceText -and $traceText.StartsWith($header, [StringComparison]::Ordinal))
    $r['ownership_trace_prefix_exact'] = $false
    $events = @()
    $traceStatus = 'UNVERIFIED'
    $failureLine = $null
    $failureStatement = $null
    $nextExpected = $null
    if ($r['ownership_trace_header_exact']) {
        $body = $traceText.Substring($header.Length)
        if (($body.Length % 5) -eq 0 -and $body.Length -le (5 * $meta.ownership_trace_tokens.Count)) {
            $count = [int]($body.Length / 5)
            $valid = $true
            for ($i = 0; $i -lt $count; $i++) {
                $event = $body.Substring(5 * $i, 5)
                $events += $event
                if ($event -cne [string]$meta.ownership_trace_tokens[$i]) { $valid = $false }
            }
            $r['ownership_trace_prefix_exact'] = $valid
            if ($valid -and $count -lt $meta.ownership_trace_tokens.Count) {
                $nextExpected = [string]$meta.ownership_trace_tokens[$count]
            }
            if ($valid -and $count -eq $meta.ownership_trace_tokens.Count) {
                $traceStatus = 'COMPLETED'
            } elseif ($valid -and $count -gt 0 -and $events[-1].EndsWith('S')) {
                $traceStatus = 'STOPPED_IN_STATEMENT'
                $failure = @($meta.ownership_trace_source_map | Where-Object { $_.start_token -ceq $events[-1] } | Select-Object -First 1)
                if ($failure.Count -eq 1) {
                    $failureLine = [int]$failure[0].source_line
                    $failureStatement = [string]$failure[0].statement
                }
            } elseif ($valid) {
                $traceStatus = 'INCOMPLETE'
            }
        }
    }
    $line39 = @($meta.ownership_trace_source_map | Where-Object { $_.source_line -eq 39 } | Select-Object -First 1)
    $line39Passed = $false
    if ($line39.Count -eq 1 -and $r['ownership_trace_prefix_exact']) {
        $line39StartIndex = [Array]::IndexOf([string[]]$meta.ownership_trace_tokens, [string]$line39[0].start_token)
        $line39Passed = ($line39StartIndex -ge 0 -and $events.Count -ge ($line39StartIndex + 2) -and
            $events[$line39StartIndex] -ceq [string]$line39[0].start_token -and
            $events[$line39StartIndex + 1] -ceq [string]$line39[0].end_token)
    }
    $r['ownership_line39_alias_passed'] = $line39Passed
    $r['ownership_trace_status'] = $traceStatus
    $r['ownership_trace_events'] = $events
    $r['ownership_trace_event_count'] = $events.Count
    $r['ownership_trace_completed_statements'] = [int][Math]::Floor($events.Count / 2)
    $r['ownership_trace_failure_source_line'] = $failureLine
    $r['ownership_trace_failure_statement'] = $failureStatement
    $r['ownership_trace_next_expected'] = $nextExpected
    $diagCompleteStatus = @('STOPPED_IN_STATEMENT', 'COMPLETED') -contains $traceStatus
    $r['diagnostic_complete'] = (
        $r['runtime_verified'] -and $r['interpreter_executed'] -and $r['done_marker_exact'] -and
        -not $r['deadline_elapsed'] -and $r['load_gate_exact'] -and $r['trace_header_written_exact'] -and
        $r['trace_value_helper_fx'] -ceq 'QAS01TracePV' -and $r['trace_values_header_exact'] -and
        $r['ownership_line59_probe_values_captured'] -and $r['setup_success_exact'] -and
        $r['loaded_function_count'] -eq 95 -and $r['trace_helper_fx'] -ceq 'QAS01T' -and
        $r['ownership_trace_main_fx'] -ceq 'QAS01OwnershipTraceMain' -and
        $r['ownership_trace_header_exact'] -and $r['ownership_trace_prefix_exact'] -and
        $line39Passed -and $diagCompleteStatus -and
        ($traceStatus -ne 'STOPPED_IN_STATEMENT' -or $failureLine -gt 39) -and
        -not $r['original_suite_invoked'] -and -not $r['a_b_probes_reexecuted'] -and
        -not $r['helper_diagnostics_reexecuted'] -and $r['per_chunk_checkpoint_receipts_generated'] -eq 0 -and
        -not $r['final_113_byte_marker_generated']
    )
    $r['status'] = if ($r['diagnostic_complete']) {
        'NATIVE_OWNERSHIP_LINE39_DIAGNOSTIC_COMPLETE_NOT_ACCEPTED'
    } else {
        'NATIVE_OWNERSHIP_LINE39_DIAGNOSTIC_INCOMPLETE'
    }
    if (-not $r['diagnostic_complete']) { throw 'OWNERSHIP_LINE39_DIAGNOSTIC_INCOMPLETE' }
} catch {
    $r['status'] = 'DIAGNOSTIC_RUNNER_ERROR'
    $r['errors'] += $_.Exception.Message
    Write-Output ('OWNERSHIP_LINE39_RUNNER_ERROR=' + $_.Exception.Message)
} finally {
    $r['stage01'] = 'NOT_ACCEPTED'
    $r | ConvertTo-Json -Depth 40 | Set-Content -LiteralPath (Join-Path $Evidence 'native_ownership_progress.json') -Encoding utf8
}
if (-not $r['diagnostic_complete']) { exit 1 }
exit 0
