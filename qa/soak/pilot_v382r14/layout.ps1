$ErrorActionPreference='Stop'
if($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_OS -ne 'Windows'){throw 'disposable CI only'}
$out=Join-Path $env:GITHUB_WORKSPACE 'evidence/v382r14'
New-Item -ItemType Directory $out -Force|Out-Null
$tmp=Join-Path $env:RUNNER_TEMP ('v382r14-'+[Guid]::NewGuid().ToString('N'))
$layout=Join-Path $tmp 'layout'
$exe=Join-Path $tmp 'python-3.12.10-amd64.exe'
$pin='67b5635e80ea51072b87941312d00ec8927c4db9ba18938f7ad2d27b328b95fb'
$r=[ordered]@{schema='V382R14_OFFLINE_LAYOUT/1';githubSha=$env:GITHUB_SHA;runId=$env:GITHUB_RUN_ID;status='NOT_ACCEPTED';layoutInvocations=0;normalInstallInvocations=0;msiInstallInvocations=0;directCandidateInterpreterInvocations=0;native_date_calls=0;whole_year_credit=0;qualification=$false;STOP_NEW_NATIVE_SOAK_DISPATCH=$true}
function Snapshot {
  $rows=[System.Collections.Generic.List[object]]::new()
  foreach($hive in @([Microsoft.Win32.RegistryHive]::CurrentUser,[Microsoft.Win32.RegistryHive]::LocalMachine)){
    foreach($view in @([Microsoft.Win32.RegistryView]::Registry64,[Microsoft.Win32.RegistryView]::Registry32)){
      $b=[Microsoft.Win32.RegistryKey]::OpenBaseKey($hive,$view)
      try{
        $k=$b.OpenSubKey('SOFTWARE\Python\PythonCore')
        if($k){try{
          foreach($tag in @($k.GetSubKeyNames()|Sort-Object)){
            $p=$k.OpenSubKey($tag+'\InstallPath')
            if($p){try{$rows.Add([ordered]@{hive=$hive.ToString();view=$view.ToString();tag=$tag;path=$p.GetValue('');exe=$p.GetValue('ExecutablePath')})}finally{$p.Dispose()}}
          }
        }finally{$k.Dispose()}}
      }finally{$b.Dispose()}
    }
  }
  return @($rows.ToArray())
}
function Bounded([string]$file,[string[]]$argv,[int]$seconds){
  $p=Start-Process -FilePath $file -ArgumentList $argv -PassThru -NoNewWindow
  if(-not $p.WaitForExit($seconds*1000)){
    & taskkill.exe /PID $p.Id /T /F|Out-Null
    throw 'process timeout'
  }
  if($p.ExitCode -ne 0){throw "process exit $($p.ExitCode)"}
}
try{
  $r.registryBefore=@(Snapshot)
  $audit=(Get-Command python.exe -ErrorAction Stop).Source
  $r.auditPath=$audit
  $r.auditHashBefore=(Get-FileHash -LiteralPath $audit -Algorithm SHA256).Hash.ToLowerInvariant()
  New-Item -ItemType Directory $tmp,$layout|Out-Null
  curl.exe -fSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 40000000 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -o $exe
  if($LASTEXITCODE -ne 0 -or (Get-Item -LiteralPath $exe).Length -ne 26964224 -or (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant() -ne $pin){throw 'installer pin'}
  $sig=Get-AuthenticodeSignature -LiteralPath $exe
  if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Thumbprint -ne 'DE01DAAE82D04F466A576E178F6B07A839238953' -or -not $sig.TimeStamperCertificate){throw 'installer signature'}
  $r.layoutInvocations=1
  Bounded $exe @('/quiet','/layout',('"'+$layout+'"'),'/norestart','/log',('"'+(Join-Path $out 'layout.log')+'"')) 240
  $files=@(Get-ChildItem -LiteralPath $layout -File -Recurse -Force)
  if($files.Count -eq 0 -or ($files|Measure-Object -Property Length -Sum).Sum -gt 1GB){throw 'layout cap'}
  $script=Join-Path $env:GITHUB_WORKSPACE 'qa\soak\pilot_v382r14\msi_inventory.py'
  Bounded $audit @('-I','-B','-S',('"'+$script+'"'),('"'+$layout+'"'),('"'+$out+'"')) 200
  $sigs=@(foreach($f in $files|Where-Object {$_.Extension -in @('.msi','.exe')}){
    $s=Get-AuthenticodeSignature -LiteralPath $f.FullName
    [ordered]@{path=[IO.Path]::GetRelativePath($layout,$f.FullName);status=$s.Status.ToString();subject=$s.SignerCertificate.Subject;thumbprint=$s.SignerCertificate.Thumbprint}
  })
  $sigs|ConvertTo-Json -Depth 8|Set-Content -LiteralPath (Join-Path $out 'payload-signatures.json') -Encoding utf8
  if((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant() -ne $pin){throw 'installer changed'}
  $r.status='OFFLINE_LAYOUT_AND_MSI_TABLES_CAPTURED_NOT_ADMITTED'
}catch{$r.error=$_.Exception.ToString();Write-Host $r.error}
finally{
  try{
    $r.registryAfter=@(Snapshot)
    $r.registryUnchanged=(ConvertTo-Json -InputObject $r.registryBefore -Compress -Depth 8) -ceq (ConvertTo-Json -InputObject $r.registryAfter -Compress -Depth 8)
    if($audit){$r.auditHashAfter=(Get-FileHash -LiteralPath $audit -Algorithm SHA256).Hash.ToLowerInvariant()}
    if(-not $r.registryUnchanged -or $r.auditHashBefore -ne $r.auditHashAfter){throw 'existing installation observation changed'}
    $r.observedRegistryAndAuditExeUnchanged=$true
  }catch{$r.status='NOT_ACCEPTED';$r.postError=$_.Exception.ToString()}
  try{if(Test-Path -LiteralPath $tmp){Remove-Item -LiteralPath $tmp -Recurse -Force};$r.cleanup=if(Test-Path -LiteralPath $tmp){'FAILED'}else{'PASS'}}catch{$r.cleanup='FAILED';$r.cleanupError=$_.Exception.Message}
  if($r.cleanup -ne 'PASS'){$r.status='NOT_ACCEPTED'}
  $r|ConvertTo-Json -Depth 12|Set-Content -LiteralPath (Join-Path $out 'result.json') -Encoding utf8
}
if($r.status -ne 'OFFLINE_LAYOUT_AND_MSI_TABLES_CAPTURED_NOT_ADMITTED'){throw 'layout not accepted'}
