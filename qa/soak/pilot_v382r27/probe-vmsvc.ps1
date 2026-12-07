param(
  [Parameter(Mandatory=$true)][string]$R26ObservationFile,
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
  schema='V382R27_VMSVC_IMPORT_PATH_PROBE/1'
  status='NOT_ACCEPTED'
  source=[ordered]@{
    r26Run=47916711617
    r26ArtifactId=16103830676
    r26ArtifactSha256='06b524684ce7fb8e82882aa3c40b025b05b7068497c315d7866045fed82ad667'
  }
  operatingSystem=$null
  importSource=$null
  candidateFiles=@()
  winsxs=[ordered]@{manifestMatches=@();componentDirectoryMatches=@()}
  hyperVFeature=$null
  serviceRegistrations=@()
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
    throw 'R27 runner differs from frozen Windows 26100.33828 AMD64 image'
  }
  $prior=Get-Content -LiteralPath $R26ObservationFile -Raw -Encoding UTF8 | ConvertFrom-Json
  if($prior.schema -ne 'V382R26_ONE_HOP_DEPENDENCY_FILE_OBSERVATION/1'){throw 'R26 schema mismatch'}
  if($prior.sources.r25ArtifactId -ne 16102462475){throw 'R25 source artifact identity mismatch'}
  $missing=@($prior.observations | Where-Object {$_.module -eq 'vmsvc.dll' -and $_.exists -eq $false})
  if($missing.Count -ne 1){throw 'expected exactly one missing vmsvc.dll observation in R26'}
  $result.importSource=[ordered]@{
    module='vmsvc.dll'
    sourceImage='vmsvcext.sys'
    relation='normal-import'
    r26System32PathMissing=$true
  }
  $system32=Join-Path $env:SystemRoot 'System32'
  $candidatePaths=@(
    (Join-Path $system32 'vmsvc.dll'),
    (Join-Path (Join-Path $system32 'drivers') 'vmsvc.dll'),
    (Join-Path (Join-Path $system32 'vmms') 'vmsvc.dll'),
    (Join-Path (Join-Path $system32 'HostComputeService') 'vmsvc.dll'),
    (Join-Path (Join-Path $system32 'vmcompute') 'vmsvc.dll')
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
        exists=$true
        bytes=[long]$item.Length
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
  $result.candidateFiles=@($files.ToArray())

  $manifestDir=Join-Path $env:SystemRoot 'WinSxS\Manifests'
  if(Test-Path -LiteralPath $manifestDir -PathType Container){
    $manifests=@(Get-ChildItem -LiteralPath $manifestDir -Filter '*vmsvc*' -File -ErrorAction SilentlyContinue)
    $result.winsxs.manifestMatches=@($manifests | ForEach-Object {
      $text=Get-Content -LiteralPath $_.FullName -Raw -ErrorAction SilentlyContinue
      [ordered]@{
        name=$_.Name
        bytes=[long]$_.Length
        sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        mentionsVmsvcDll=([string]$text -match '(?i)vmsvc\.dll')
      }
    })
  }
  $winsxsRoot=Join-Path $env:SystemRoot 'WinSxS'
  if(Test-Path -LiteralPath $winsxsRoot -PathType Container){
    $dirs=@(Get-ChildItem -LiteralPath $winsxsRoot -Directory -Filter '*vmsvc*' -ErrorAction SilentlyContinue)
    $result.winsxs.componentDirectoryMatches=@($dirs | ForEach-Object {$_.Name})
  }

  try{
    $feature=Get-WindowsFeature -Name Hyper-V -ErrorAction Stop
    $result.hyperVFeature=[ordered]@{
      query='Get-WindowsFeature -Name Hyper-V'
      available=$true
      name=[string]$feature.Name
      installed=[bool]$feature.Installed
      installState=[string]$feature.InstallState
    }
  }catch{
    $result.hyperVFeature=[ordered]@{
      query='Get-WindowsFeature -Name Hyper-V'
      available=$false
      error=$_.Exception.Message
    }
  }
  foreach($serviceName in @('vmsvcext','vmms','vmcompute')){
    $keyPath="HKLM:\SYSTEM\CurrentControlSet\Services\$serviceName"
    if(Test-Path -LiteralPath $keyPath){
      $v=Get-ItemProperty -LiteralPath $keyPath
      $service=$null
      try{$service=Get-Service -Name $serviceName -ErrorAction Stop}catch{}
      $result.serviceRegistrations+=,[ordered]@{
        name=$serviceName
        registryPresent=$true
        imagePath=[string]$v.ImagePath
        start=$v.Start
        type=$v.Type
        displayName=[string]$v.DisplayName
        serviceStatus=if($null -ne $service){[string]$service.Status}else{$null}
      }
    }else{
      $result.serviceRegistrations+=,[ordered]@{name=$serviceName;registryPresent=$false}
    }
  }
  $existing=@($files.ToArray() | Where-Object {$_.exists -eq $true})
  $result.totals=[ordered]@{
    exactCandidatePaths=$candidatePaths.Count
    existingFiles=$existing.Count
    missingPaths=@($files.ToArray() | Where-Object {$_.exists -eq $false}).Count
    observationErrors=@($files.ToArray() | Where-Object {$_.status -eq 'OBSERVATION_ERROR'}).Count
    winsxsManifestMatches=@($result.winsxs.manifestMatches).Count
    winsxsComponentDirectories=@($result.winsxs.componentDirectoryMatches).Count
  }
  $result.status='VMSVC_IMPORT_PATH_PROBE_CAPTURED_NOT_ADMITTED'
}catch{
  $result.failure=[ordered]@{type=$_.Exception.GetType().FullName;message=$_.Exception.ToString()}
}
$out=Join-Path $OutputDirectory 'vmsvc-import-path-probe.json'
[System.IO.File]::WriteAllText($out,(ConvertTo-Json -InputObject $result -Depth 24),[System.Text.UTF8Encoding]::new($false))
Write-Host ("V382R27_STATUS={0}" -f $result.status)
if($null -ne $result.totals){Write-Host ("V382R27_TOTALS={0}" -f (ConvertTo-Json -Compress -InputObject $result.totals))}
Write-Host ("V382R27_OUTPUT={0}" -f $out)
if($result.status -ne 'VMSVC_IMPORT_PATH_PROBE_CAPTURED_NOT_ADMITTED'){exit 1}
