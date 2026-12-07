$ErrorActionPreference='Stop'
if($env:GITHUB_ACTIONS -ne 'true' -or $env:OS -ne 'Windows_NT' -or -not [Environment]::Is64BitProcess){throw 'Windows CI only'}
$out=Join-Path $env:GITHUB_WORKSPACE 'evidence/v382r21'
$queries=@(Get-Content -LiteralPath (Join-Path $out 'signature-query.json') -Raw|ConvertFrom-Json)
if($queries.Count -gt 129){throw 'signature cap'}
$rows=[System.Collections.Generic.List[object]]::new()
$watch=[Diagnostics.Stopwatch]::StartNew()
$sys=Join-Path $env:SystemRoot 'System32'
$drivers=Join-Path $sys 'drivers'
$ver=Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
try{
  foreach($q in $queries){
    if($watch.Elapsed.TotalSeconds -gt 240){throw 'signature time cap'}
    $p=[IO.Path]::GetFullPath([string]$q.path)
    $parent=[IO.Path]::GetDirectoryName($p)
    if($parent -ine $sys -and $parent -ine $drivers){throw 'scope'}
    $h=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant()
    if($h -cne $q.sha256){throw 'parsed bytes changed'}
    $s=Get-AuthenticodeSignature -LiteralPath $p
    $h2=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant()
    $signer=$null;$timeSigner=$null
    if($s.SignerCertificate){$c=$s.SignerCertificate;$signer=[ordered]@{subject=$c.Subject;issuer=$c.Issuer;thumbprint=$c.Thumbprint;serialNumber=$c.SerialNumber;notBefore=$c.NotBefore.ToUniversalTime().ToString('o');notAfter=$c.NotAfter.ToUniversalTime().ToString('o')}}
    if($s.TimeStamperCertificate){$c=$s.TimeStamperCertificate;$timeSigner=[ordered]@{subject=$c.Subject;issuer=$c.Issuer;thumbprint=$c.Thumbprint;serialNumber=$c.SerialNumber;notBefore=$c.NotBefore.ToUniversalTime().ToString('o');notAfter=$c.NotAfter.ToUniversalTime().ToString('o')}}
    $kind='schema-or-prior';if($q.hostKind){$kind=[string]$q.hostKind}
    $rows.Add([ordered]@{path=$p;hostKind=$kind;sha256Before=$h;sha256After=$h2;status=$s.Status.ToString();signatureType=$s.SignatureType.ToString();signer=$signer;timeStamperCertificate=$timeSigner})
    if($h -cne $h2){throw 'signature observation drift'}
  }
  $status='STATIC_SIGNATURE_OBSERVATIONS_CAPTURED_NOT_ADMITTED'
}finally{
  ConvertTo-Json -InputObject $rows.ToArray() -Depth 8|Set-Content -LiteralPath (Join-Path $out 'signatures.json') -Encoding utf8
  [ordered]@{status=$status;build=$ver.CurrentBuild;ubr=$ver.UBR;count=$rows.Count;qualification=$false;historicalRevocationVerified=$false;activeSchemaObserved=$false}|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $out 'signature-result.json') -Encoding utf8
}
if($status -ne 'STATIC_SIGNATURE_OBSERVATIONS_CAPTURED_NOT_ADMITTED'){throw 'not accepted'}
