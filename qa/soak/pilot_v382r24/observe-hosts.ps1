param(
  [Parameter(Mandatory=$true)][string]$ActiveNamespaceFile,
  [Parameter(Mandatory=$true)][string]$StaticNamespaceFile,
  [Parameter(Mandatory=$true)][string]$OutputDirectory
)
$ErrorActionPreference='Stop'
New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null

function Get-CanonicalEntry([object]$Entry) {
  $values=@($Entry.values | Sort-Object alias,host,flags | ForEach-Object {
    ('{0}|{1}|{2}|{3}' -f [int]$_.flags,[string]$_.alias,[string]$_.host,[string]$_.hostKind)
  })
  return ('{0}|{1}|{2}' -f [int]$Entry.flags,[int]$Entry.hashedLength,($values -join ';'))
}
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
$active=Get-Content -LiteralPath $ActiveNamespaceFile -Raw -Encoding UTF8 | ConvertFrom-Json
$static=Get-Content -LiteralPath $StaticNamespaceFile -Raw -Encoding UTF8 | ConvertFrom-Json
$activeEntries=$active.entries
$staticEntries=$static.entries
$activeNames=@($activeEntries.PSObject.Properties.Name)
$staticNames=@($staticEntries.PSObject.Properties.Name)
$changedShared=New-Object System.Collections.Generic.List[string]
foreach($name in $staticNames){
  $a=$activeEntries.PSObject.Properties[$name]
  if($null -ne $a){
    $s=$staticEntries.PSObject.Properties[$name].Value
    if((Get-CanonicalEntry $s) -ne (Get-CanonicalEntry $a.Value)){$changedShared.Add($name)}
  }
}
$activeOnly=@($activeNames | Where-Object {$_ -notin $staticNames} | Sort-Object)
$staticOnly=@($staticNames | Where-Object {$_ -notin $activeNames} | Sort-Object)
$hostSources=New-Object System.Collections.Generic.List[object]
foreach($name in $changedShared){
  foreach($side in @('disk','active')){
    $entry=$null
    if($side -eq 'disk'){$entry=$staticEntries.PSObject.Properties[$name].Value}
    else{$entry=$activeEntries.PSObject.Properties[$name].Value}
    foreach($value in @($entry.values)){
      $hostName=[string]$value.host
      if(-not [string]::IsNullOrWhiteSpace($hostName)){
        $hostSources.Add([ordered]@{
          host=$hostName.ToLowerInvariant()
          side=$side
          entryName=$name
          alias=[string]$value.alias
          flags=[int]$value.flags
          hostKind=[string]$value.hostKind
        })
      }
    }
  }
}
$hosts=@($hostSources.ToArray() | Group-Object -Property { [string]$_.host } | Sort-Object Name)
$sysRoot=$env:SystemRoot
$system32=Join-Path $sysRoot 'System32'
$drivers=Join-Path $system32 'drivers'
$observations=New-Object System.Collections.Generic.List[object]
foreach($group in $hosts){
  $hostName=[string]$group.Name
  $sources=@($group.Group)
  $ext=[IO.Path]::GetExtension($hostName).ToLowerInvariant()
  $candidatePaths=@()
  if($ext -eq '.dll' -or $ext -eq '.drv'){$candidatePaths=@((Join-Path $system32 $hostName))}
  elseif($ext -eq '.sys'){$candidatePaths=@((Join-Path $drivers $hostName),(Join-Path $system32 $hostName))}
  else{
    $observations.Add([ordered]@{host=$hostName;sources=$sources;status='UNSUPPORTED_HOST_EXTENSION';candidatePaths=@();files=@()})
    continue
  }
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
    } catch {
      $files.Add([ordered]@{path=$path;exists=$true;status='OBSERVATION_ERROR';error=$_.Exception.ToString()})
    }
  }
  $observations.Add([ordered]@{
    host=$hostName
    sources=$sources
    extension=$ext
    candidatePaths=$candidatePaths
    existingPathCount=@($files.ToArray() | Where-Object { $_.exists -eq $true }).Count
    files=@($files.ToArray())
  })
}
$os=Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
$existing=@($observations.ToArray() | ForEach-Object {$_.files} | Where-Object {$_.exists -eq $true})
$valid=@($existing | Where-Object {$_.authenticodeStatus -eq 'Valid'})
$notSigned=@($existing | Where-Object {$_.authenticodeStatus -eq 'NotSigned'})
$stable=@($existing | Where-Object {$_.hashStableDuringObservation -eq $true})
$result=[ordered]@{
  schema='V382R24_CHANGED_HOST_FILE_OBSERVATION/1'
  status='CHANGED_HOST_FILES_OBSERVED_NOT_ADMITTED'
  operatingSystem=[ordered]@{
    productName=[string]$os.ProductName
    build=[string]$os.CurrentBuildNumber
    ubr=[int]$os.UBR
    architecture=$env:PROCESSOR_ARCHITECTURE
  }
  sources=[ordered]@{
    r21ArtifactId=16094536537
    r21ArtifactSha256='3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820'
    r23Run=47912416639
    r23ArtifactId=16101817249
    r23ArtifactSha256='be5c19b8e75cb3d2957707ed7f9cc7357143fd22c4d415bf5a4800180435d1e2'
  }
  namespaceDiff=[ordered]@{
    activeOnlyNames=$activeOnly
    staticOnlyNames=$staticOnly
    changedSharedNames=@($changedShared)
    changedSharedCount=$changedShared.Count
  }
  hostCount=$hosts.Count
  observations=@($observations.ToArray())
  totals=[ordered]@{
    uniqueHostNames=$hosts.Count
    existingPaths=$existing.Count
    missingPaths=@($observations.ToArray() | ForEach-Object {$_.files} | Where-Object {$_.status -eq 'MISSING'}).Count
    authenticodeValid=$valid.Count
    authenticodeNotSigned=$notSigned.Count
    stableHashes=$stable.Count
    observationErrors=@($observations.ToArray() | ForEach-Object {$_.files} | Where-Object {$_.status -eq 'OBSERVATION_ERROR'}).Count
  }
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
$out=Join-Path $OutputDirectory 'changed-host-observations.json'
[System.IO.File]::WriteAllText($out,(ConvertTo-Json -InputObject $result -Depth 20),[System.Text.UTF8Encoding]::new($false))
Write-Host ("V382R24_STATUS={0}" -f $result.status)
Write-Host ("V382R24_HOSTS={0}" -f $result.hostCount)
Write-Host ("V382R24_EXISTING_PATHS={0}" -f $result.totals.existingPaths)
Write-Host ("V382R24_VALID_SIGNATURES={0}" -f $result.totals.authenticodeValid)
Write-Host ("V382R24_OUTPUT={0}" -f $out)
