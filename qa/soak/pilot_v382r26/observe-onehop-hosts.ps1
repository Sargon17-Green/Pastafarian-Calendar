param(
  [Parameter(Mandatory=$true)][string]$DependencyGraphFile,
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
  schema='V382R26_ONE_HOP_DEPENDENCY_FILE_OBSERVATION/1'
  status='NOT_ACCEPTED'
  sources=[ordered]@{
    r25Run=47916243936
    r25ArtifactId=16102462475
    r25ArtifactSha256='6b5db0c54256987d92bb1c4416879ddab77c74568c84b06682381a1c2752824b'
  }
  operatingSystem=$null
  expectedModules=@()
  observations=@()
  totals=$null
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
    throw 'R26 runner differs from frozen Windows 26100.33828 AMD64 image'
  }
  $graph=Get-Content -LiteralPath $DependencyGraphFile -Raw -Encoding UTF8 | ConvertFrom-Json
  if($graph.schema -ne 'V382R25_ONE_HOP_STATIC_PE_DEPENDENCIES/1'){throw 'R25 graph schema mismatch'}
  $selected=@($graph.edges | Where-Object {$_.classification -eq 'NOT_IN_R21_IMAGE_INVENTORY'})
  $modules=@($selected | Select-Object -ExpandProperty module -Unique | Sort-Object)
  $expected=@('combase.dll','container.dll','mpr.dll','ntoskrnl.exe','securekernel.exe','vid.dll','virtdisk.dll','vmsvc.dll','vmwpctrl.dll','wc_storage.dll','wer.dll','xmllite.dll')
  if(($modules -join '|') -ne ($expected -join '|')){
    throw "unexpected one-hop physical dependency set: $($modules -join '|')"
  }
  $result.expectedModules=$modules
  $system32=Join-Path $env:SystemRoot 'System32'
  $observations=New-Object System.Collections.Generic.List[object]
  foreach($moduleName in $modules){
    $extension=[IO.Path]::GetExtension($moduleName).ToLowerInvariant()
    if($extension -notin @('.dll','.exe')){throw "unsupported dependency extension: $moduleName"}
    $path=Join-Path $system32 $moduleName
    $sources=@($selected | Where-Object {$_.module -eq $moduleName} | Sort-Object source,relation)
    if(-not (Test-Path -LiteralPath $path -PathType Leaf)){
      $observations.Add([ordered]@{module=$moduleName;path=$path;exists=$false;status='MISSING';sources=$sources})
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
      $observations.Add([ordered]@{
        module=$moduleName
        path=$path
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
        sources=$sources
      })
    }catch{
      $observations.Add([ordered]@{module=$moduleName;path=$path;exists=$true;status='OBSERVATION_ERROR';error=$_.Exception.ToString();sources=$sources})
    }
  }
  $all=@($observations.ToArray())
  $existing=@($all | Where-Object {$_.exists -eq $true})
  $valid=@($existing | Where-Object {$_.authenticodeStatus -eq 'Valid'})
  $notSigned=@($existing | Where-Object {$_.authenticodeStatus -eq 'NotSigned'})
  $stable=@($existing | Where-Object {$_.hashStableDuringObservation -eq $true})
  $errors=@($all | Where-Object {$_.status -eq 'OBSERVATION_ERROR'})
  $missing=@($all | Where-Object {$_.exists -eq $false})
  $result.observations=$all
  $result.totals=[ordered]@{
    uniqueModules=$modules.Count
    existingFiles=$existing.Count
    missingFiles=$missing.Count
    authenticodeValid=$valid.Count
    authenticodeNotSigned=$notSigned.Count
    stableHashes=$stable.Count
    observationErrors=$errors.Count
  }
  $result.status='ONE_HOP_DEPENDENCY_FILES_OBSERVED_NOT_ADMITTED'
}catch{
  $result.failure=[ordered]@{type=$_.Exception.GetType().FullName;message=$_.Exception.ToString()}
}
$out=Join-Path $OutputDirectory 'one-hop-dependency-files.json'
[System.IO.File]::WriteAllText($out,(ConvertTo-Json -InputObject $result -Depth 24),[System.Text.UTF8Encoding]::new($false))
Write-Host ("V382R26_STATUS={0}" -f $result.status)
if($null -ne $result.totals){Write-Host ("V382R26_TOTALS={0}" -f (ConvertTo-Json -Compress -InputObject $result.totals))}
Write-Host ("V382R26_OUTPUT={0}" -f $out)
if($result.status -ne 'ONE_HOP_DEPENDENCY_FILES_OBSERVED_NOT_ADMITTED'){exit 1}
