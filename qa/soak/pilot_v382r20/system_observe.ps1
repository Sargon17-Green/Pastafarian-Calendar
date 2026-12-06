$ErrorActionPreference='Stop'
if($env:GITHUB_ACTIONS -ne 'true' -or $env:OS -ne 'Windows_NT' -or -not [Environment]::Is64BitProcess){throw '64-bit Windows CI only'}
$out=Join-Path $env:GITHUB_WORKSPACE 'evidence/v382r20'
$names=@(Get-Content -LiteralPath (Join-Path $out 'system-query.json') -Raw|ConvertFrom-Json)
if($names.Count -gt 512 -or $names.Count -ne @($names|Sort-Object -Unique).Count){throw 'system query bounds'}
$sys=Join-Path $env:SystemRoot 'System32';$rows=[System.Collections.Generic.List[object]]::new()
$watch=[Diagnostics.Stopwatch]::StartNew()
$os=Get-CimInstance Win32_OperatingSystem
$ver=Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
try{
  foreach($n in $names){
    if($watch.Elapsed.TotalSeconds -gt 240){throw 'system observation time cap'}
    if($n -cnotmatch '^[a-z0-9_.+-]{1,250}$' -or $n -in @('.','..') -or $n.EndsWith('.')){throw 'invalid module name'}
    $p=Join-Path $sys $n
    if(-not (Test-Path -LiteralPath $p -PathType Leaf)){$rows.Add([ordered]@{name=$n;path=$p;status='NOT_PRESENT_AT_SYSTEM32_PATH'});continue}
    $i=Get-Item -LiteralPath $p -Force
    if($i.Attributes -band [IO.FileAttributes]::ReparsePoint){$rows.Add([ordered]@{name=$n;path=$p;status='REPARSE_NOT_FOLLOWED'});continue}
    if($i.Length -gt 128MB){throw 'system file size cap'}
    $h=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant()
    $sig=Get-AuthenticodeSignature -LiteralPath $p
    $h2=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant()
    $rows.Add([ordered]@{name=$n;path=$p;status='OBSERVED_NOT_QUALIFIED';bytes=$i.Length;sha256Before=$h;sha256After=$h2;signatureStatus=$sig.Status.ToString();signatureType=$sig.SignatureType.ToString();signer=$sig.SignerCertificate.Subject;thumbprint=$sig.SignerCertificate.Thumbprint;timestampPresent=[bool]$sig.TimeStamperCertificate;fileVersion=$i.VersionInfo.FileVersion})
    if($h -cne $h2){throw 'system file bytes changed during observation'}
  }
  if($rows.Count -ne $names.Count){throw 'query count'}
  $status='STATIC_SYSTEM32_PATH_OBSERVATIONS_CAPTURED_NOT_ADMITTED'
}finally{
  ConvertTo-Json -InputObject $rows.ToArray() -Depth 8|Set-Content -LiteralPath (Join-Path $out 'system32-observations.json') -Encoding utf8
  [ordered]@{schema='V382R20_SYSTEM32_STATIC_OBSERVATION/1';status=$status;osVersion=$os.Version;build=$os.BuildNumber;ubr=$ver.UBR;systemRoot=$env:SystemRoot;count=$rows.Count;wallSeconds=$watch.Elapsed.TotalSeconds;qualification=$false;actualLoadedImagesObserved=$false;historicalRevocationVerified=$false;STOP_NEW_NATIVE_SOAK_DISPATCH=$true}|ConvertTo-Json -Depth 5|Set-Content -LiteralPath (Join-Path $out 'system32-result.json') -Encoding utf8
}
if($status -ne 'STATIC_SYSTEM32_PATH_OBSERVATIONS_CAPTURED_NOT_ADMITTED'){throw 'system observation not accepted'}
