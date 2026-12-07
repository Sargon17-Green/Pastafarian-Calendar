param(
  [Parameter(Mandatory=$true)][string]$CngCensusFile,
  [Parameter(Mandatory=$true)][string]$OutputDirectory
)
$ErrorActionPreference='Stop'
New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
function Get-CertSummary($Certificate) {
  if($null -eq $Certificate){return $null}
  return [ordered]@{
    subject=$Certificate.Subject
    issuer=$Certificate.Issuer
    thumbprint=$Certificate.Thumbprint
    serialNumber=$Certificate.SerialNumber
    notBeforeUtc=$Certificate.NotBefore.ToUniversalTime().ToString('o')
    notAfterUtc=$Certificate.NotAfter.ToUniversalTime().ToString('o')
  }
}
$result=[ordered]@{
  schema='V382R31_CNG_IMPORT_FILE_OBSERVATION/1'
  status='NOT_ACCEPTED'
  source=[ordered]@{
    r30Run=47919403294
    r30ArtifactId=16104573090
    r30ArtifactSha256='7b6fc9f1a0c24af90e7e7c7dd55b20eae6174c3976e356c5c2462d6b10ddfb79'
  }
  operatingSystem=$null
  imports=@('hal.dll','symcryptk.dll')
  candidateFiles=@()
  targetModulesLoaded=@()
  targetExecutions=0
  nativeDateCalls=0
  wholeYearCredit=0
  independentEngineCredit=0
  historicalRevocationVerified=$false
  trustAdmitted=$false
  systemImagesQualified=$false
  admittedEngines=0
  STOP_NEW_NATIVE_SOAK_DISPATCH=$true
}
try{
  $os=Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
  $osInfo=[ordered]@{
    productName=[string]$os.ProductName
    build=[string]$os.CurrentBuildNumber
    ubr=[int]$os.UBR
    architecture=$env:PROCESSOR_ARCHITECTURE
  }
  $result.operatingSystem=$osInfo
  if($osInfo.build -ne '26100' -or $osInfo.ubr -ne 33828 -or $osInfo.architecture -ne 'AMD64'){
    throw 'R31 runner differs from frozen Windows 26100.33828 AMD64 image'
  }
  $census=Get-Content -LiteralPath $CngCensusFile -Raw -Encoding UTF8 | ConvertFrom-Json
  if($census.schema -ne 'V382R30_CNG_STATIC_PE_CENSUS/1' -or $census.status -ne 'CNG_STATIC_PE_CENSUS_CAPTURED_NOT_ADMITTED'){
    throw 'R30 cng PE census schema/status mismatch'
  }
  if($census.image.name -ne 'cng.sys' -or $census.image.sha256 -ne '0d2ce674fef68d695945e3836cec22264160d6f92977417a6f437c4f6a56ae7f'){
    throw 'R30 cng identity/hash mismatch'
  }
  foreach($moduleName in @('hal.dll','symcryptk.dll')){
    $edges=@($census.oneHopDependencies | Where-Object {$_.module -eq $moduleName -and $_.relation -eq 'normal-import'})
    if($edges.Count -ne 1){throw "expected one normal import edge cng.sys -> $moduleName"}
  }
  $system32=Join-Path $env:SystemRoot 'System32'
  $drivers=Join-Path $system32 'drivers'
  $candidatePaths=@(
    (Join-Path $system32 'hal.dll'),
    (Join-Path $drivers 'hal.dll'),
    (Join-Path $system32 'symcryptk.dll'),
    (Join-Path $drivers 'symcryptk.dll')
  )
  $files=New-Object System.Collections.Generic.List[object]
  foreach($path in $candidatePaths){
    if(-not (Test-Path -LiteralPath $path -PathType Leaf)){
      $files.Add([ordered]@{path=$path;exists=$false;status='MISSING'})
      continue
    }
    try{
      $before=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
      $item=Get-Item -LiteralPath $path
      $version=[Diagnostics.FileVersionInfo]::GetVersionInfo($path)
      $signature=Get-AuthenticodeSignature -FilePath $path
      $after=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
      $signer=Get-CertSummary $signature.SignerCertificate
      $timestampSigner=Get-CertSummary $signature.TimeStamperCertificate
      $files.Add([ordered]@{
        path=$path
        module=$item.Name.ToLowerInvariant()
        exists=$true
        bytes=[long]$item.Length
        lastWriteTimeUtc=$item.LastWriteTimeUtc.ToString('o')
        sha256Before=$before
        sha256After=$after
        hashStableDuringObservation=($before -eq $after)
        fileVersion=$version.FileVersion
        productVersion=$version.ProductVersion
        authenticodeStatus=[string]$signature.Status
        authenticodeStatusMessage=[string]$signature.StatusMessage
        signer=$signer
        timestampSigner=$timestampSigner
      })
    }catch{
      $files.Add([ordered]@{path=$path;exists=$true;status='OBSERVATION_ERROR';error=$_.Exception.ToString()})
    }
  }
  $all=@($files.ToArray())
  $existing=@($all | Where-Object {$_.exists -eq $true})
  $result.candidateFiles=$all
  $result.totals=[ordered]@{
    exactCandidatePaths=$candidatePaths.Count
    existingFiles=$existing.Count
    missingPaths=@($all | Where-Object {$_.exists -eq $false}).Count
    authenticodeValid=@($existing | Where-Object {$_.authenticodeStatus -eq 'Valid'}).Count
    stableHashes=@($existing | Where-Object {$_.hashStableDuringObservation -eq $true}).Count
    observationErrors=@($all | Where-Object {$_.status -eq 'OBSERVATION_ERROR'}).Count
  }
  $result.status='CNG_IMPORT_FILES_OBSERVED_NOT_ADMITTED'
}catch{
  $result.failure=[ordered]@{type=$_.Exception.GetType().FullName;message=$_.Exception.ToString()}
}
$out=Join-Path $OutputDirectory 'cng-import-files.json'
[System.IO.File]::WriteAllText($out,(ConvertTo-Json -InputObject $result -Depth 20),[System.Text.UTF8Encoding]::new($false))
Write-Host ("V382R31_STATUS={0}" -f $result.status)
if($null -ne $result.totals){Write-Host ("V382R31_TOTALS={0}" -f (ConvertTo-Json -Compress -InputObject $result.totals))}
Write-Host ("V382R31_OUTPUT={0}" -f $out)
if($result.status -ne 'CNG_IMPORT_FILES_OBSERVED_NOT_ADMITTED'){exit 1}
