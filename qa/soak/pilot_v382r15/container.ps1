param([Parameter(Mandatory=$true)][ValidateSet('Layout','Install')][string]$Phase)
$ErrorActionPreference='Stop'
$work='C:\work';$layout=Join-Path $work 'layout';$evidence=Join-Path $work 'evidence'
$installer=Join-Path $work 'python-3.12.10-amd64.exe'
$pin='67b5635e80ea51072b87941312d00ec8927c4db9ba18938f7ad2d27b328b95fb'
New-Item -ItemType Directory -Force $evidence|Out-Null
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
function Run-Bounded([string]$file,[string[]]$argv,[int]$seconds){
  $exitFile='C:\work\process.exit';$batchFile='C:\work\run-installer.cmd'
  Remove-Item -LiteralPath $exitFile -Force -ErrorAction SilentlyContinue
  $parts=@($file)+$argv
  $quoted=@(foreach($part in $parts){
    if([string]$part -match '[\s&()<>^|]'){'"'+([string]$part).Replace('"','""')+'"'}else{[string]$part}
  })
  $command=$quoted -join ' '
  $batch="@echo off`r`n$command`r
echo %errorlevel%>$exitFile`r`n"
  Set-Content -LiteralPath $batchFile -Value $batch -Encoding ASCII
  $cmdExe='C:\Windows\System32\cmd.exe'
  $p=Start-Process -FilePath $cmdExe -ArgumentList @('/d','/c',$batchFile) -PassThru -NoNewWindow
  if(-not $p.WaitForExit($seconds*1000)){
    & taskkill.exe /PID $p.Id /T /F|Out-Null
    throw "process timeout $seconds"
  }
  [void]$p.WaitForExit()
  if(-not (Test-Path -LiteralPath $exitFile)){throw "wrapper did not publish process exit code; PID $($p.Id)"}
  $exitText=(Get-Content -LiteralPath $exitFile -Raw).Trim()
  if($exitText -notmatch '^\d+
if($Phase -eq 'Layout'){
  $before=@(Snapshot)
  if($before.Count -ne 0){throw 'clean container unexpectedly has PythonCore registration'}
  if((Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash.ToLowerInvariant() -ne $pin){throw 'installer SHA'}
  $sig=Get-AuthenticodeSignature -LiteralPath $installer
  if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Thumbprint -ne 'DE01DAAE82D04F466A576E178F6B07A839238953' -or -not $sig.TimeStamperCertificate){throw 'installer Authenticode'}
  New-Item -ItemType Directory -Force $layout|Out-Null
  $args=@('/quiet','/layout',$layout,'/norestart','/log',(Join-Path $evidence 'layout.log'),
    'InstallAllUsers=1','Include_core=1','Include_exe=1','Include_lib=1','Include_dev=1',
    'Include_doc=1','Include_pip=1','Include_test=1','Include_tcltk=1','Include_tools=1',
    'Include_debug=0','Include_symbols=0','Include_launcher=0','InstallLauncherAllUsers=0',
    'AssociateFiles=0','PrependPath=0','AppendPath=0','Shortcuts=0','CompileAll=0')
  Run-Bounded $installer $args 360
  $files=[System.Collections.Generic.List[object]]::new();$total=0
  foreach($f in Get-ChildItem -LiteralPath $layout -File -Recurse -Force){
    if($f.Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'layout reparse'}
    $total+=$f.Length
    if($files.Count -ge 5000 -or $total -gt 1GB){throw 'layout cap'}
    $rel=$f.FullName.Substring($layout.Length).TrimStart('\').Replace('\','/')
    $files.Add([ordered]@{path=$rel;bytes=$f.Length;sha256=(Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLowerInvariant()})
  }
  $names=@($files|ForEach-Object {[IO.Path]::GetFileName($_.path).ToLowerInvariant()})
  $required=@('python-3.12.10-amd64.exe','core.msi','exe.msi','lib.msi','dev.msi','doc.msi','pip.msi','test.msi','tcltk.msi','ucrt.msi')
  foreach($n in $required){if($names -notcontains $n){throw "layout component missing $n"}}
  $after=@(Snapshot)
  if((ConvertTo-Json -InputObject $before -Compress -Depth 8) -cne (ConvertTo-Json -InputObject $after -Compress -Depth 8)){throw 'layout changed registry'}
  $result=[ordered]@{schema='V382R15_CONTAINER_LAYOUT/1';phase='LAYOUT';status='LAYOUT_CAPTURED';installerSha256=$pin;authenticodeStatus=$sig.Status.ToString();signer=$sig.SignerCertificate.Subject;thumbprint=$sig.SignerCertificate.Thumbprint;files=$files.Count;bytes=$total;manifest=$files.ToArray();registryBefore=$before;registryAfter=$after;installerInvocations=1;candidatePythonDirectInvocations=0;nativeDateCalls=0;wholeYearCredit=0;qualification=$false}
  $result|ConvertTo-Json -Depth 12|Set-Content -LiteralPath (Join-Path $evidence 'container-layout.json') -Encoding utf8
  exit 0
}
if($Phase -eq 'Install'){
  $before=@(Snapshot)
  if($before.Count -ne 0){throw 'PythonCore appeared before isolated install'}
  $offlineExe=Join-Path $layout 'python-3.12.10-amd64.exe'
  if(-not (Test-Path -LiteralPath $offlineExe -PathType Leaf)){throw 'offline bundle missing'}
  if((Get-FileHash -LiteralPath $offlineExe -Algorithm SHA256).Hash.ToLowerInvariant() -ne $pin){throw 'offline bundle hash'}
  $args=@('/quiet','/norestart','/log',(Join-Path $evidence 'install.log'),
    'InstallAllUsers=1','TargetDir=C:\Python312','Include_core=1','Include_exe=1','Include_lib=1',
    'Include_dev=1','Include_doc=1','Include_pip=1','Include_test=1','Include_tcltk=1','Include_tools=1',
    'Include_debug=0','Include_symbols=0','Include_launcher=0','InstallLauncherAllUsers=0',
    'AssociateFiles=0','PrependPath=0','AppendPath=0','Shortcuts=0','CompileAll=0')
  Run-Bounded $offlineExe $args 420
  $after=@(Snapshot)
  $reg=@($after|Where-Object {$_.hive -eq 'LocalMachine' -and $_.view -eq 'Registry64' -and $_.tag -eq '3.12'})
  if($reg.Count -ne 1 -or [IO.Path]::GetFullPath([string]$reg[0].path).TrimEnd('\') -ine 'C:\Python312'){throw 'candidate registration mismatch'}
  if(-not (Test-Path -LiteralPath 'C:\Python312\python.exe' -PathType Leaf)){throw 'python executable absent'}
  $version=(Get-Item -LiteralPath 'C:\Python312\python.exe').VersionInfo
  if($version.FileVersion -notlike '3.12.10*' -and $version.FileVersion -notlike '3.12.10150*'){throw "unexpected python.exe file version $($version.FileVersion)"}
  $files=[System.Collections.Generic.List[object]]::new();$dirs=[System.Collections.Generic.List[string]]::new();$total=0;$watch=[Diagnostics.Stopwatch]::StartNew()
  foreach($item in Get-ChildItem -LiteralPath 'C:\Python312' -Recurse -Force){
    if($watch.Elapsed.TotalSeconds -gt 240){throw 'installed tree time budget'}
    if($item.Attributes -band [IO.FileAttributes]::ReparsePoint){throw "installed reparse $($item.FullName)"}
    $rel=$item.FullName.Substring('C:\Python312'.Length).TrimStart('\').Replace('\','/')
    if($item.PSIsContainer){$dirs.Add($rel);continue}
    $total+=$item.Length
    if($files.Count -ge 50000 -or $total -gt 3GB){throw 'installed tree cap'}
    $files.Add([ordered]@{path=$rel;bytes=$item.Length;sha256=(Get-FileHash -LiteralPath $item.FullName -Algorithm SHA256).Hash.ToLowerInvariant()})
  }
  $manifest=[ordered]@{schema='V382R15_INSTALLED_PYTHON_TREE/1';root='C:\Python312';files=$files.ToArray();directories=@($dirs.ToArray()|Sort-Object);fileCount=$files.Count;directoryCount=$dirs.Count;bytes=$total}
  $manifest|ConvertTo-Json -Depth 8|Set-Content -LiteralPath (Join-Path $evidence 'installed-manifest.json') -Encoding utf8
  $result=[ordered]@{schema='V382R15_CONTAINER_INSTALL/1';phase='INSTALL';status='CANDIDATE_INSTALLED_IN_DISPOSABLE_CONTAINER';installerSha256=$pin;offlineInstallExit=0;registryBefore=$before;registryAfter=$after;registeredPath=$reg[0].path;pythonFileVersion=$version.FileVersion;pythonExeSha256=(Get-FileHash -LiteralPath 'C:\Python312\python.exe' -Algorithm SHA256).Hash.ToLowerInvariant();files=$files.Count;directories=$dirs.Count;bytes=$total;installerInvocations=1;candidatePythonDirectInvocations=0;installerInternalCandidatePythonInvocationUnknown=$true;nativeDateCalls=0;wholeYearCredit=0;qualification=$false}
  $result|ConvertTo-Json -Depth 12|Set-Content -LiteralPath (Join-Path $evidence 'container-install.json') -Encoding utf8
  exit 0
}
){throw "invalid wrapper exit code: $exitText"}
  $exitCode=[int]$exitText
  if($exitCode -ne 0){throw "process exit $exitCode"}
  return $exitCode
}
if($Phase -eq 'Layout'){
  $before=@(Snapshot)
  if($before.Count -ne 0){throw 'clean container unexpectedly has PythonCore registration'}
  if((Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash.ToLowerInvariant() -ne $pin){throw 'installer SHA'}
  $sig=Get-AuthenticodeSignature -LiteralPath $installer
  if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Thumbprint -ne 'DE01DAAE82D04F466A576E178F6B07A839238953' -or -not $sig.TimeStamperCertificate){throw 'installer Authenticode'}
  New-Item -ItemType Directory -Force $layout|Out-Null
  $args=@('/quiet','/layout',$layout,'/norestart','/log',(Join-Path $evidence 'layout.log'),
    'InstallAllUsers=1','Include_core=1','Include_exe=1','Include_lib=1','Include_dev=1',
    'Include_doc=1','Include_pip=1','Include_test=1','Include_tcltk=1','Include_tools=1',
    'Include_debug=0','Include_symbols=0','Include_launcher=0','InstallLauncherAllUsers=0',
    'AssociateFiles=0','PrependPath=0','AppendPath=0','Shortcuts=0','CompileAll=0')
  Run-Bounded $installer $args 360
  $files=[System.Collections.Generic.List[object]]::new();$total=0
  foreach($f in Get-ChildItem -LiteralPath $layout -File -Recurse -Force){
    if($f.Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'layout reparse'}
    $total+=$f.Length
    if($files.Count -ge 5000 -or $total -gt 1GB){throw 'layout cap'}
    $rel=$f.FullName.Substring($layout.Length).TrimStart('\').Replace('\','/')
    $files.Add([ordered]@{path=$rel;bytes=$f.Length;sha256=(Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLowerInvariant()})
  }
  $names=@($files|ForEach-Object {[IO.Path]::GetFileName($_.path).ToLowerInvariant()})
  $required=@('python-3.12.10-amd64.exe','core.msi','exe.msi','lib.msi','dev.msi','doc.msi','pip.msi','test.msi','tcltk.msi','ucrt.msi')
  foreach($n in $required){if($names -notcontains $n){throw "layout component missing $n"}}
  $after=@(Snapshot)
  if((ConvertTo-Json -InputObject $before -Compress -Depth 8) -cne (ConvertTo-Json -InputObject $after -Compress -Depth 8)){throw 'layout changed registry'}
  $result=[ordered]@{schema='V382R15_CONTAINER_LAYOUT/1';phase='LAYOUT';status='LAYOUT_CAPTURED';installerSha256=$pin;authenticodeStatus=$sig.Status.ToString();signer=$sig.SignerCertificate.Subject;thumbprint=$sig.SignerCertificate.Thumbprint;files=$files.Count;bytes=$total;manifest=$files.ToArray();registryBefore=$before;registryAfter=$after;installerInvocations=1;candidatePythonDirectInvocations=0;nativeDateCalls=0;wholeYearCredit=0;qualification=$false}
  $result|ConvertTo-Json -Depth 12|Set-Content -LiteralPath (Join-Path $evidence 'container-layout.json') -Encoding utf8
  exit 0
}
if($Phase -eq 'Install'){
  $before=@(Snapshot)
  if($before.Count -ne 0){throw 'PythonCore appeared before isolated install'}
  $offlineExe=Join-Path $layout 'python-3.12.10-amd64.exe'
  if(-not (Test-Path -LiteralPath $offlineExe -PathType Leaf)){throw 'offline bundle missing'}
  if((Get-FileHash -LiteralPath $offlineExe -Algorithm SHA256).Hash.ToLowerInvariant() -ne $pin){throw 'offline bundle hash'}
  $args=@('/quiet','/norestart','/log',(Join-Path $evidence 'install.log'),
    'InstallAllUsers=1','TargetDir=C:\Python312','Include_core=1','Include_exe=1','Include_lib=1',
    'Include_dev=1','Include_doc=1','Include_pip=1','Include_test=1','Include_tcltk=1','Include_tools=1',
    'Include_debug=0','Include_symbols=0','Include_launcher=0','InstallLauncherAllUsers=0',
    'AssociateFiles=0','PrependPath=0','AppendPath=0','Shortcuts=0','CompileAll=0')
  Run-Bounded $offlineExe $args 420
  $after=@(Snapshot)
  $reg=@($after|Where-Object {$_.hive -eq 'LocalMachine' -and $_.view -eq 'Registry64' -and $_.tag -eq '3.12'})
  if($reg.Count -ne 1 -or [IO.Path]::GetFullPath([string]$reg[0].path).TrimEnd('\') -ine 'C:\Python312'){throw 'candidate registration mismatch'}
  if(-not (Test-Path -LiteralPath 'C:\Python312\python.exe' -PathType Leaf)){throw 'python executable absent'}
  $version=(Get-Item -LiteralPath 'C:\Python312\python.exe').VersionInfo
  if($version.FileVersion -notlike '3.12.10*' -and $version.FileVersion -notlike '3.12.10150*'){throw "unexpected python.exe file version $($version.FileVersion)"}
  $files=[System.Collections.Generic.List[object]]::new();$dirs=[System.Collections.Generic.List[string]]::new();$total=0;$watch=[Diagnostics.Stopwatch]::StartNew()
  foreach($item in Get-ChildItem -LiteralPath 'C:\Python312' -Recurse -Force){
    if($watch.Elapsed.TotalSeconds -gt 240){throw 'installed tree time budget'}
    if($item.Attributes -band [IO.FileAttributes]::ReparsePoint){throw "installed reparse $($item.FullName)"}
    $rel=$item.FullName.Substring('C:\Python312'.Length).TrimStart('\').Replace('\','/')
    if($item.PSIsContainer){$dirs.Add($rel);continue}
    $total+=$item.Length
    if($files.Count -ge 50000 -or $total -gt 3GB){throw 'installed tree cap'}
    $files.Add([ordered]@{path=$rel;bytes=$item.Length;sha256=(Get-FileHash -LiteralPath $item.FullName -Algorithm SHA256).Hash.ToLowerInvariant()})
  }
  $manifest=[ordered]@{schema='V382R15_INSTALLED_PYTHON_TREE/1';root='C:\Python312';files=$files.ToArray();directories=@($dirs.ToArray()|Sort-Object);fileCount=$files.Count;directoryCount=$dirs.Count;bytes=$total}
  $manifest|ConvertTo-Json -Depth 8|Set-Content -LiteralPath (Join-Path $evidence 'installed-manifest.json') -Encoding utf8
  $result=[ordered]@{schema='V382R15_CONTAINER_INSTALL/1';phase='INSTALL';status='CANDIDATE_INSTALLED_IN_DISPOSABLE_CONTAINER';installerSha256=$pin;offlineInstallExit=0;registryBefore=$before;registryAfter=$after;registeredPath=$reg[0].path;pythonFileVersion=$version.FileVersion;pythonExeSha256=(Get-FileHash -LiteralPath 'C:\Python312\python.exe' -Algorithm SHA256).Hash.ToLowerInvariant();files=$files.Count;directories=$dirs.Count;bytes=$total;installerInvocations=1;candidatePythonDirectInvocations=0;installerInternalCandidatePythonInvocationUnknown=$true;nativeDateCalls=0;wholeYearCredit=0;qualification=$false}
  $result|ConvertTo-Json -Depth 12|Set-Content -LiteralPath (Join-Path $evidence 'container-install.json') -Encoding utf8
  exit 0
}
