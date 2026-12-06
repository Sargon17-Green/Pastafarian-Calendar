$ErrorActionPreference='Stop'
if($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_OS -ne 'Windows'){throw 'disposable Windows CI only'}
$out=Join-Path $env:GITHUB_WORKSPACE 'evidence/v382r16'
New-Item -ItemType Directory -Force $out|Out-Null
$tmp=Join-Path $env:RUNNER_TEMP ('v382r16-'+[Guid]::NewGuid().ToString('N'))
$pin='67b5635e80ea51072b87941312d00ec8927c4db9ba18938f7ad2d27b328b95fb'
$r=[ordered]@{schema='V382R16_EMBEDDED_MSI/1';status='NOT_ACCEPTED';githubSha=$env:GITHUB_SHA;runId=$env:GITHUB_RUN_ID;installerInvocations=0;msiInstallInvocations=0;candidateInterpreterInvocations=0;nativeDateCalls=0;wholeYearCredit=0;qualification=$false;STOP_NEW_NATIVE_SOAK_DISPATCH=$true}
function Hash([string]$p){return (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant()}
function Run([string]$file,[string[]]$argv,[int]$seconds,[string]$log){
  $psi=[Diagnostics.ProcessStartInfo]::new();$psi.FileName=$file;$psi.UseShellExecute=$false;$psi.CreateNoWindow=$true;$psi.RedirectStandardOutput=$true;$psi.RedirectStandardError=$true
  foreach($a in $argv){[void]$psi.ArgumentList.Add($a)}
  $p=[Diagnostics.Process]::new();$p.StartInfo=$psi
  if(-not $p.Start()){throw 'process did not start'}
  try{
    $ot=$p.StandardOutput.ReadToEndAsync();$et=$p.StandardError.ReadToEndAsync()
    if(-not $p.WaitForExit($seconds*1000)){try{$p.Kill($true)}catch{};throw "process timeout $seconds"}
    $p.WaitForExit()
    @("EXIT=$($p.ExitCode)","STDOUT:",$ot.GetAwaiter().GetResult(),"STDERR:",$et.GetAwaiter().GetResult())|Set-Content -LiteralPath $log -Encoding utf8
    if($p.ExitCode -ne 0){throw "process exit $($p.ExitCode)"}
  }finally{$p.Dispose()}
}
function Download([string]$url,[string]$dest,[long]$bytes,[string]$label){
  Run (Get-Command curl.exe).Source @('-fSL','--proto','=https','--proto-redir','=https','--max-time','90','--max-filesize',([string]$bytes),$url,'-o',$dest) 110 (Join-Path $out ($label+'.log'))
  if((Get-Item -LiteralPath $dest).Length -ne $bytes){throw "download size $label"}
}
try{
  New-Item -ItemType Directory -Force $tmp|Out-Null
  $exe=Join-Path $tmp 'python-3.12.10-amd64.exe'
  Download 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' $exe 26964224 'installer-download'
  if((Hash $exe) -ne $pin){throw 'installer hash'}
  $sig=Get-AuthenticodeSignature -LiteralPath $exe
  if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Thumbprint -ne 'DE01DAAE82D04F466A576E178F6B07A839238953' -or -not $sig.TimeStamperCertificate){throw 'installer signature'}
  $r.installerSha256=$pin
  $paths=@()
  if($env:WIX){$paths+=Join-Path $env:WIX 'bin\dark.exe'}
  $paths+=Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'WiX Toolset v3.14\bin\dark.exe'
  $found=Get-Command dark.exe -ErrorAction SilentlyContinue
  if($found){$paths+=$found.Source}
  $dark=@($paths|Where-Object {Test-Path -LiteralPath $_ -PathType Leaf}|ForEach-Object {(Resolve-Path -LiteralPath $_).Path}|Select-Object -Unique)
  if($dark.Count -ne 1){throw ('expected one QA WiX executable; found '+($dark -join '|'))}
  $dark=$dark[0]
  $ver=(Get-Item -LiteralPath $dark).VersionInfo
  $r.dark=[ordered]@{path=$dark;sha256=(Hash $dark);fileVersion=$ver.FileVersion;productVersion=$ver.ProductVersion;authenticode=(Get-AuthenticodeSignature -LiteralPath $dark).Status.ToString()}
  if($ver.FileVersion -notmatch '^3\.14\.1\.8722(?:\D|$)' -and $ver.ProductVersion -notmatch '^3\.14\.1\.8722(?:\D|$)'){throw 'QA WiX version mismatch'}
  if($r.dark.sha256 -ne 'a5717db404e5b7cf10c40272d3a206bbe39a579fdb1dd378ba20a0c7419078e7'){throw 'observed QA extractor hash changed'}
  $extract=Join-Path $tmp 'extracted'
  New-Item -ItemType Directory $extract|Out-Null
  Run $dark @('-nologo','-x',$extract,$exe) 120 (Join-Path $out 'dark.log')
  if((Hash $exe) -ne $pin -or (Hash $dark) -ne $r.dark.sha256){throw 'input or extractor changed'}
  $files=@(Get-ChildItem -LiteralPath $extract -Recurse -Force)
  if($files.Count -gt 5000 -or @($files|Where-Object {$_.Attributes -band [IO.FileAttributes]::ReparsePoint}).Count){throw 'extraction structure'}
  $regular=@($files|Where-Object {-not $_.PSIsContainer})
  if(($regular|Measure-Object -Property Length -Sum).Sum -gt 1GB){throw 'extraction size'}
  $all=@(foreach($f in $regular){[ordered]@{path=[IO.Path]::GetRelativePath($extract,$f.FullName).Replace('\','/');bytes=$f.Length;sha256=(Hash $f.FullName)}})
  ConvertTo-Json -InputObject $all -Depth 5|Set-Content -LiteralPath (Join-Path $out 'extraction-inventory.json') -Encoding utf8
  $pins=[ordered]@{
    'core.msi'='0075fe3c252b2af487443a7fbf666c8055e2d111ce7a75de7df0a5d45efb8794'
    'dev.msi'='77b151b8d36f8bb4cde20ee6f0ff0681a2f88b2072ceac6abaa8e173f5a1eb78'
    'doc.msi'='c6f9335641ce6556947e065bc68b168a7d517ec017588fa5a9d3d2cd4bc75bfa'
    'exe.msi'='64bef9bfc893cce8c697020fd4564a4e62c7f06e8f4b8ac3c5dfec37bdc56458'
    'lib.msi'='699b862a3a0330114f8ddae9b92e394b4ee93341ba90e19710982cae62cd4079'
    'pip.msi'='c508f2cbc48506a8ef518cb792c384bfa3634beae65cbfb2cf5f2a4ec1fca157'
    'tcltk.msi'='55c96ffad69b1c834aa52e11b9ce41637a178ba6ad6607e83956044834276e2a'
    'test.msi'='25d6055e5d4b1b8ffcfa1a746b55597ac2d1cb641ecd72efbd8208e0728d4457'
  }
  foreach($n in $pins.Keys){
    $entries=@($all|Where-Object {$_.path -ceq ('AttachedContainer/'+$n)})
    if($entries.Count -ne 1 -or $entries[0].sha256 -ne $pins[$n]){throw "prior observed payload hash mismatch $n"}
  }
  $burnManifest=Join-Path $extract 'UX\manifest.xml'
  if((Hash $burnManifest) -ne 'a4a778f4f1b52d4a5589f1f3fbb920ea6372785211438cfd206de6081ea6649b'){throw 'prior manifest hash mismatch'}
  Copy-Item -LiteralPath $burnManifest -Destination (Join-Path $out 'burn-manifest.xml')
  $required=[ordered]@{'core.msi'=2048000;'dev.msi'=397312;'doc.msi'=5963776;'exe.msi'=761856;'lib.msi'=7458816;'pip.msi'=294912;'tcltk.msi'=3584000;'test.msi'=5705728;'ucrt.msi'=552960}
  $selected=Join-Path $out 'payloads';New-Item -ItemType Directory $selected|Out-Null
  $official=Join-Path $tmp 'official';New-Item -ItemType Directory $official|Out-Null
  $rows=[System.Collections.Generic.List[object]]::new()
  foreach($name in $required.Keys){
    $url='https://www.python.org/ftp/python/3.12.10/amd64/'+$name
    $direct=Join-Path $official $name
    Download $url $direct $required[$name] ($name+'-download')
    $ds=Get-AuthenticodeSignature -LiteralPath $direct
    $dh=Hash $direct
    $embeddedFiles=@($regular|Where-Object {$_.Name -ieq $name})
    $embedded=@(foreach($f in $embeddedFiles){[ordered]@{path=[IO.Path]::GetRelativePath($extract,$f.FullName).Replace('\','/');sha256=(Hash $f.FullName);bytes=$f.Length}})
    $row=[ordered]@{name=$name;url=$url;officialBytes=$required[$name];officialSha256=$dh;officialSignature=$ds.Status.ToString();officialSigner=$ds.SignerCertificate.Subject;officialThumbprint=$ds.SignerCertificate.Thumbprint;embedded=$embedded;byteEqual=$false;origin='UNRESOLVED'}
    $rows.Add($row)
    ConvertTo-Json -InputObject $rows.ToArray() -Depth 8|Set-Content -LiteralPath (Join-Path $out 'payload-comparison.json') -Encoding utf8
    if($ds.Status -ne 'Valid' -or $ds.SignerCertificate.Subject -notmatch 'Python Software Foundation' -or -not $ds.TimeStamperCertificate){throw "official MSI signature $name"}
    if($name -eq 'ucrt.msi' -and $embeddedFiles.Count -eq 0){
      $row.origin='OFFICIAL_EXTERNAL';Copy-Item -LiteralPath $direct -Destination (Join-Path $selected $name)
    }else{
      if($embeddedFiles.Count -eq 0 -or @($embedded|Where-Object {$_.sha256 -ne $dh -or $_.bytes -ne $required[$name]}).Count){throw "embedded MSI missing or differs $name"}
      $row.byteEqual=$true;$row.origin='EMBEDDED_EQUALS_OFFICIAL'
      if($embeddedFiles.Count -ne 1 -or -not $embeddedFiles[0].FullName){throw "expected unique extracted payload $name"}
      Copy-Item -LiteralPath $embeddedFiles[0].FullName -Destination (Join-Path $selected $name)
      if((Hash (Join-Path $selected $name)) -ne $dh){throw "preserved payload mismatch $name"}
    }
    ConvertTo-Json -InputObject $rows.ToArray() -Depth 8|Set-Content -LiteralPath (Join-Path $out 'payload-comparison.json') -Encoding utf8
  }
  $audit=(Get-Command python.exe -ErrorAction Stop).Source
  $r.auditPython=$audit;$r.auditPythonSha256=Hash $audit
  $msi=Join-Path $env:GITHUB_WORKSPACE 'qa\soak\pilot_v382r15\msi_inventory.py'
  Run $audit @('-I','-B','-S',$msi,$selected,$out) 240 (Join-Path $out 'msi-audit.log')
  $r.payloadCount=$rows.Count;$r.status='EMBEDDED_AND_EXTERNAL_MSI_CAPTURED_NOT_ADMITTED'
}catch{$r.error=$_.Exception.ToString();$r.errorPosition=$_.InvocationInfo.PositionMessage;$r.scriptStackTrace=$_.ScriptStackTrace;Write-Host $r.error;Write-Host $r.errorPosition}
finally{
  try{if(Test-Path -LiteralPath $tmp){Remove-Item -LiteralPath $tmp -Recurse -Force};$r.cleanup=if(Test-Path -LiteralPath $tmp){'FAILED'}else{'PASS'}}catch{$r.cleanup='FAILED';$r.cleanupError=$_.Exception.Message}
  if($r.cleanup -ne 'PASS'){$r.status='NOT_ACCEPTED'}
  $r|ConvertTo-Json -Depth 12|Set-Content -LiteralPath (Join-Path $out 'result.json') -Encoding utf8
}
if($r.status -ne 'EMBEDDED_AND_EXTERNAL_MSI_CAPTURED_NOT_ADMITTED'){throw 'R16 not accepted'}
