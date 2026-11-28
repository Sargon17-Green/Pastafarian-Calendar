# Explicit, isolated candidate-boundary QA; not Stage44 activation.
# Run in Windows PowerShell 5.1: powershell.exe -NoProfile -File tests/Stage44CandidateAcquisition.Tests.ps1
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
. (Join-Path (Split-Path $PSScriptRoot -Parent) 'src/Stage44CandidateAcquisition.ps1')
Test-Stage44CandidateAcquisitionBoundary
Add-Type -AssemblyName System.IO.Compression

function New-CandidateTestZip {
    param([string[]]$Names)
    $memory = [IO.MemoryStream]::new()
    $archive = [IO.Compression.ZipArchive]::new($memory,[IO.Compression.ZipArchiveMode]::Create,$true)
    try {
        foreach ($name in $Names) {
            $entry = $archive.CreateEntry($name)
            $stream = $entry.Open()
            try { $stream.WriteByte(65) } finally { $stream.Dispose() }
        }
    } finally { $archive.Dispose() }
    try { return ,$memory.ToArray() } finally { $memory.Dispose() }
}
function Assert-CandidateReject {
    param([scriptblock]$Action,[string]$Expected)
    $rejected = $false
    try { & $Action | Out-Null }
    catch {
        if ($_.Exception.Message -cnotlike ('*' + $Expected + '*')) { throw }
        $rejected = $true
    }
    if (-not $rejected) { throw ('QA accepted invalid input: ' + $Expected) }
}
$passed = 0
$valid = New-CandidateTestZip @('a.txt','dir/b.txt')
$read = Read-Stage44CandidateZipEntries $valid
if ($read.Count -ne 2 -or $read['dir/b.txt'][0] -ne 65) { throw 'QA valid ZIP' }
$passed++
foreach ($bad in @('../evil.txt','../','/absolute.txt','C:/abs.txt','dir\alias.txt','dir//alias.txt','dir/','dir/./a.txt','dir/../a.txt','trailing.')) {
    $zip = New-CandidateTestZip @('a.txt',$bad)
    Assert-CandidateReject { Read-Stage44CandidateZipEntries $zip } 'STAGE44_CANDIDATE_ZIP_NONCANONICAL_PATH'
    $passed++
}
foreach ($bad in @('a.txt','A.TXT')) {
    $zip = New-CandidateTestZip @('a.txt',$bad)
    Assert-CandidateReject { Read-Stage44CandidateZipEntries $zip } 'STAGE44_CANDIDATE_ZIP_DUPLICATE_OR_ALIAS'
    $passed++
}
$zip = New-CandidateTestZip @('a','a/b.txt')
Assert-CandidateReject { Read-Stage44CandidateZipEntries $zip } 'STAGE44_CANDIDATE_ZIP_FILE_PREFIX_COLLISION'
$passed++

$sha = [Security.Cryptography.SHA256]::Create()
try { $digest = [BitConverter]::ToString($sha.ComputeHash($valid)).Replace('-','').ToLowerInvariant() }
finally { $sha.Dispose() }
$artifact = [pscustomobject]@{ id=123; digest=('sha256:' + $digest); size_in_bytes=$valid.Length }
$download = { param($repo,$id,$token) return ,$valid }.GetNewClosure()
$payload = Get-Stage44CandidateArtifactPayload $artifact 'fixture/repo' 'fixture' $download
if ($payload.Digest -cne $digest -or $payload.Entries.Count -ne 2) { throw 'QA artifact valid' }
$passed++
$artifact.size_in_bytes++
Assert-CandidateReject { Get-Stage44CandidateArtifactPayload $artifact 'fixture/repo' 'fixture' $download } 'STAGE44_CANDIDATE_ARTIFACT_BYTE_COUNT'
$passed++
$artifact.size_in_bytes--
$artifact.digest = 'sha256:' + ('0' * 64)
Assert-CandidateReject { Get-Stage44CandidateArtifactPayload $artifact 'fixture/repo' 'fixture' $download } 'CANDIDATE_ARTIFACT_ZIP_SHA256'
$passed++
if ($passed -ne 17) { throw ('QA count: ' + $passed) }
Write-Host ('STAGE44_CANDIDATE_ZIP_CASES_PASSED=' + $passed)
Write-Host 'STAGE44_CANDIDATE_ZIP_CASES_FAILED=0'
Write-Host 'STAGE44_CANDIDATE_ZIP_RESULT=PASS_SYNTHETIC_ONLY'
