$ErrorActionPreference='Stop'
if($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_OS -ne 'Windows'){throw 'disposable Windows CI only'}
$out=Join-Path $env:GITHUB_WORKSPACE 'evidence/v382r13'
New-Item -ItemType Directory $out -Force|Out-Null
$tag=[Guid]::NewGuid().ToString('N')
$tmp=Join-Path $env:RUNNER_TEMP ('v382r13-input-'+$tag)
$root='C:\v382r13-'+$tag
$exe=Join-Path $tmp 'python-3.12.10-amd64.exe'
$pin='67b5635e80ea51072b87941312d00ec8927c4db9ba18938f7ad2d27b328b95fb'
$r=[ordered]@{schema='V382R13_INSTALL_AUDIT/1';githubSha=$env:GITHUB_SHA;runId=$env:GITHUB_RUN_ID;status='NOT_ACCEPTED';installerSha256=$pin;target=$root;installer_invocations=0;direct_candidate_interpreter_invocations=0;installer_internal_processes_not_attested=$true;native_date_calls=0;whole_year_credit=0;qualification=$false;STOP_NEW_NATIVE_SOAK_DISPATCH=$true}
$attempted=$false
$uninstallAllowed=$false
function Registrations {
  $items=[System.Collections.Generic.List[object]]::new()
  foreach($hive in @([Microsoft.Win32.RegistryHive]::CurrentUser,[Microsoft.Win32.RegistryHive]::LocalMachine)){
    foreach($view in @([Microsoft.Win32.RegistryView]::Registry64,[Microsoft.Win32.RegistryView]::Registry32)){
      $b=[Microsoft.Win32.RegistryKey]::OpenBaseKey($hive,$view)
      try{
        foreach($tag in @('3.12','3.12-32','3.12-64')){
          $k=$b.OpenSubKey('SOFTWARE\Python\PythonCore\'+$tag+'\InstallPath')
          if($k){try{$items.Add([ordered]@{hive=$hive.ToString();view=$view.ToString();tag=$tag;path=$k.GetValue('');exe=$k.GetValue('ExecutablePath')})}finally{$k.Dispose()}}
        }
      }finally{$b.Dispose()}
    }
  }
  return $items.ToArray()
}
function IsCandidateRegistration($item){
  return $item.hive -eq 'CurrentUser' -and $item.path -and ([IO.Path]::GetFullPath([string]$item.path).TrimEnd('\') -ieq $root)
}
function InvokeBounded([string]$file,[string[]]$argv,[int]$seconds){
  $p=Start-Process -FilePath $file -ArgumentList $argv -PassThru -NoNewWindow
  if(-not $p.WaitForExit($seconds*1000)){
    & taskkill.exe /PID $p.Id /T /F|Out-Null
    throw "bounded process exceeded $seconds seconds"
  }
  return $p.ExitCode
}
try{
  $r.registryBefore=@(Registrations)
  if($r.registryBefore.Count -ne 0){throw 'existing registered CPython 3.12: no install or uninstall attempted'}
  if(Test-Path -LiteralPath $root){throw 'target already exists'}
  $audit=(Get-Command python.exe -ErrorAction Stop).Source
  if(-not $audit -or $audit.StartsWith($root,[StringComparison]::OrdinalIgnoreCase)){throw 'audit interpreter invalid'}
  $r.auditInterpreter=$audit
  $r.auditInterpreterSha256=(Get-FileHash -LiteralPath $audit -Algorithm SHA256).Hash.ToLowerInvariant()
  New-Item -ItemType Directory $tmp|Out-Null
  curl.exe -fSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 40000000 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -o $exe
  if($LASTEXITCODE -ne 0 -or (Get-Item -LiteralPath $exe).Length -ne 26964224 -or (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant() -ne $pin){throw 'installer pin'}
  $sig=Get-AuthenticodeSignature -LiteralPath $exe
  if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Thumbprint -ne 'DE01DAAE82D04F466A576E178F6B07A839238953' -or -not $sig.TimeStamperCertificate){throw 'installer signature'}
  $env:PIP_NO_INDEX='1'
  $env:PIP_DISABLE_PIP_VERSION_CHECK='1'
  $opts=@('/quiet','/norestart','/log',('"' + (Join-Path $out 'install.log') + '"'),'InstallAllUsers=0',('TargetDir="'+$root+'"'),'Include_exe=1','Include_lib=1','Include_dev=1','Include_doc=1','Include_pip=1','Include_test=1','Include_tcltk=1','Include_tools=1','Include_debug=0','Include_symbols=0','Include_launcher=0','InstallLauncherAllUsers=0','AssociateFiles=0','PrependPath=0','AppendPath=0','Shortcuts=0','CompileAll=0')
  $r.options=$opts
  $attempted=$true;$r.installer_invocations=1
  $r.installExit=InvokeBounded $exe $opts 240
  $r.registryAfterInstall=@(Registrations)
  $uninstallAllowed=$r.registryAfterInstall.Count -gt 0 -and @($r.registryAfterInstall|Where-Object {-not (IsCandidateRegistration $_)}).Count -eq 0
  if($r.installExit -ne 0 -or -not $uninstallAllowed){throw 'install exit or registration mismatch'}
  if(-not (Test-Path -LiteralPath (Join-Path $root 'python.exe') -PathType Leaf)){throw 'installed executable missing'}
  $script=Join-Path $env:GITHUB_WORKSPACE 'qa\soak\pilot_v382r13\inventory.py'
  $ref=Join-Path $env:GITHUB_WORKSPACE 'qa\soak\archive\v294-admission-evidence\v287.zip'
  $r.inventoryExit=InvokeBounded $audit @('-I','-B','-S',('"'+$script+'"'),'--root',('"'+$root+'"'),'--reference',('"'+$ref+'"'),'--evidence',('"'+$out+'"')) 240
  if($r.inventoryExit -ne 0){throw 'inventory audit failed'}
  if((Get-FileHash -LiteralPath $audit -Algorithm SHA256).Hash.ToLowerInvariant() -ne $r.auditInterpreterSha256){throw 'audit executable changed'}
  $r.status='FULL_PYTHON_INSTALLATION_INVENTORY_CAPTURED_NOT_ADMITTED'
}catch{
  $r.error=$_.Exception.ToString()
  Write-Host $r.error
}finally{
  $r.cleanup='NOT_CREATED'
  if($attempted){
    try{
      $current=@(Registrations)
      if($current.Count -gt 0 -and @($current|Where-Object {-not (IsCandidateRegistration $_)}).Count -eq 0){
        if((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant() -ne $pin){throw 'uninstall installer pin'}
        $r.uninstallExit=InvokeBounded $exe @('/quiet','/uninstall','/norestart','/log',('"'+(Join-Path $out 'uninstall.log')+'"')) 180
        if($r.uninstallExit -ne 0){throw 'uninstall failure'}
      }elseif($current.Count -ne 0){throw 'noncandidate registration: no uninstall'}
      $r.registryAfterCleanup=@(Registrations)
      if($r.registryAfterCleanup.Count -ne 0){throw 'registration remains'}
      # Do not recursively delete a residual install tree blindly; preserve failure evidence on ephemeral runner.
      if(Test-Path -LiteralPath $root){
        $remaining=@(Get-ChildItem -LiteralPath $root -Force)
        $r.remainingRootEntries=@($remaining|ForEach-Object {$_.Name})
        if($remaining.Count -ne 0){throw 'installer left residual files'}
        Remove-Item -LiteralPath $root -Force
      }
      $r.cleanup='PASS'
    }catch{$r.cleanup='FAILED';$r.cleanupError=$_.Exception.ToString();$r.status='NOT_ACCEPTED'}
  }
  try{if(Test-Path -LiteralPath $tmp){Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction Stop};$r.inputCleanup=if(Test-Path -LiteralPath $tmp){'FAILED'}else{'PASS'}}catch{$r.inputCleanup='FAILED';$r.status='NOT_ACCEPTED'}
  $r|ConvertTo-Json -Depth 18|Set-Content -LiteralPath (Join-Path $out 'result.json') -Encoding utf8
}
if($r.status -ne 'FULL_PYTHON_INSTALLATION_INVENTORY_CAPTURED_NOT_ADMITTED' -or $r.cleanup -ne 'PASS' -or $r.inputCleanup -ne 'PASS'){throw 'not accepted'}
