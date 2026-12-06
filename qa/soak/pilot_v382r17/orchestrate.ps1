$ErrorActionPreference='Stop'
if($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_OS -ne 'Windows'){throw 'Windows CI only'}
$out=Join-Path $env:GITHUB_WORKSPACE 'evidence/v382r17';New-Item -ItemType Directory -Force $out|Out-Null
$tmp=Join-Path $env:RUNNER_TEMP ('v382r17-'+[Guid]::NewGuid().ToString('N'))
$containerName='v382r17-'+[Guid]::NewGuid().ToString('N').Substring(0,12)
$image='mcr.microsoft.com/windows/servercore@sha256:a43c2d41a3d6e940dec865731e2f5db5c3e03f705f5300ef0b5817d3e01ecfb1'
$pin='67b5635e80ea51072b87941312d00ec8927c4db9ba18938f7ad2d27b328b95fb'
$docker=$null;$audit=$null;$installer=Join-Path $tmp 'python-3.12.10-amd64.exe'
$containerCreated=$false;$imageWasPresent=$false;$pulled=$false;$dockerServiceStarted=$false
$r=[ordered]@{schema='V382R17_HOST_ORCHESTRATION/1';status='NOT_ACCEPTED';githubSha=$env:GITHUB_SHA;runId=$env:GITHUB_RUN_ID;containerImage=$image;containerIsolation='process';containerMemoryBytes=4294967296;containerCpuLimit=2;candidateInterpreterDirectInvocations=0;installerInternalCandidatePythonInvocationUnknown=$true;nativeDateCalls=0;wholeYearCredit=0;qualification=$false;STOP_NEW_NATIVE_SOAK_DISPATCH=$true}
function Invoke-Process([string]$file,[string[]]$argv,[int]$seconds,[string]$logPath=$null){
  $psi=[Diagnostics.ProcessStartInfo]::new();$psi.FileName=$file;$psi.UseShellExecute=$false;$psi.CreateNoWindow=$true;$psi.RedirectStandardOutput=$true;$psi.RedirectStandardError=$true
  foreach($a in $argv){[void]$psi.ArgumentList.Add([string]$a)}
  $p=[Diagnostics.Process]::new();$p.StartInfo=$psi
  if(-not $p.Start()){throw "cannot start $file"}
  $ot=$p.StandardOutput.ReadToEndAsync();$et=$p.StandardError.ReadToEndAsync()
  if(-not $p.WaitForExit($seconds*1000)){try{$p.Kill($true)}catch{};throw "timeout $($seconds): $file"}
  $p.WaitForExit();$stdout=$ot.GetAwaiter().GetResult();$stderr=$et.GetAwaiter().GetResult()
  if($logPath){@("EXIT=$($p.ExitCode)","STDOUT:",$stdout,"STDERR:",$stderr)|Set-Content -LiteralPath $logPath -Encoding utf8}
  if($p.ExitCode -ne 0){throw "$file exit $($p.ExitCode): $stderr"}
  return $stdout.Trim()
}
function Docker([string[]]$argv,[int]$seconds=120,[string]$log=$null){return Invoke-Process $docker $argv $seconds $log}
function Copy-ContainerEvidence {
  $dest=Join-Path $tmp ('container-evidence-'+[Guid]::NewGuid().ToString('N'))
  New-Item -ItemType Directory -Force $dest|Out-Null
  [void](Docker @('cp',("$($containerName):C:\work\evidence"),$dest) 120)
  $source=Join-Path $dest 'evidence'
  if(-not (Test-Path -LiteralPath $source)){$source=$dest}
  foreach($item in Get-ChildItem -LiteralPath $source -Force){
    Copy-Item -LiteralPath $item.FullName -Destination $out -Recurse -Force
  }
}
function HostSnapshot {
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
try{
  New-Item -ItemType Directory -Force $tmp|Out-Null
  $r.hostRegistryBefore=@(HostSnapshot)
  $docker=(Get-Command docker.exe -ErrorAction Stop).Source
  $svc=Get-Service -Name docker -ErrorAction Stop
  $r.dockerServiceInitial=$svc.Status.ToString()
  if($svc.Status -ne 'Running'){
    Start-Service -Name docker
    $dockerServiceStarted=$true
    $svc=Get-Service -Name docker
    $svc.WaitForStatus('Running',[TimeSpan]::FromSeconds(90))
  }
  $pipeWatch=[Diagnostics.Stopwatch]::StartNew()
  while(-not (Test-Path -LiteralPath '\\.\pipe\docker_engine')){
    if($pipeWatch.Elapsed.TotalSeconds -gt 90){throw 'Docker engine pipe did not appear'}
    Start-Sleep -Seconds 2
  }
  $r.dockerPipeReady=$true
  $audit=(Get-Command python.exe -ErrorAction Stop).Source
  $r.auditPython=$audit
  $ver=Invoke-Process $audit @('-I','-c','import sys;print(".".join(map(str,sys.version_info[:3])))') 15
  if($ver -ne '3.12.10'){throw "audit Python version $ver"}
  $r.auditPythonVersion=$ver
  $r.auditPythonHashBefore=(Get-FileHash -LiteralPath $audit -Algorithm SHA256).Hash.ToLowerInvariant()
  $free=[IO.DriveInfo]::new('C:\').AvailableFreeSpace;$r.hostFreeBytesBefore=$free
  if((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory*1024 -lt 3GB -or $free -lt 12GB){throw 'host resource gate'}
  $os=(Get-CimInstance Win32_OperatingSystem).Version;$r.hostOSVersion=$os
  $osType=Docker @('info','--format','{{.OSType}}') 30
  if($osType -ne 'windows'){throw "Docker OSType is $osType, expected windows"}
  $r.dockerInfo=Docker @('info','--format','{{.OperatingSystem}}|{{.ServerVersion}}|{{.DockerRootDir}}') 30
  try{[void](Docker @('image','inspect',$image) 30);$imageWasPresent=$true}catch{$imageWasPresent=$false}
  $r.imagePreexisting=$imageWasPresent
  if(-not $imageWasPresent){$r.dockerPull=Docker @('pull',$image) 600 (Join-Path $out 'docker-pull.log');$pulled=$true}
  $imgRaw=Docker @('image','inspect','--format','{{json .}}',$image) 30
  $img=$imgRaw|ConvertFrom-Json
  $r.imageId=$img.Id;$r.imageRepoDigests=$img.RepoDigests;$r.imageOsVersion=$img.OsVersion
  if($img.Os -ne 'windows' -or -not $img.OsVersion.StartsWith(($os.Split('.')[0..2] -join '.'))){throw 'container image/host OS mismatch'}
  $null=Invoke-Process (Get-Command curl.exe).Source @('-fSL','--proto','=https','--proto-redir','=https','--max-time','120','--max-filesize','40000000','https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe','-o',$installer) 150
  if((Get-Item -LiteralPath $installer).Length -ne 26964224 -or (Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash.ToLowerInvariant() -ne $pin){throw 'installer pin'}
  $sig=Get-AuthenticodeSignature -LiteralPath $installer
  if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Thumbprint -ne 'DE01DAAE82D04F466A576E178F6B07A839238953'){throw 'host installer signature'}
  if(-not $sig.TimeStamperCertificate){throw 'host installer timestamp absent'}
  $ucrt=Join-Path $tmp 'ucrt.msi'
  $ucrtPin='d5e66901416db2a5709bdfb9a7da7c511a68d490c0b6029e06b6b4091ced9616'
  $null=Invoke-Process (Get-Command curl.exe).Source @('-fSL','--proto','=https','--proto-redir','=https','--max-time','90','--max-filesize','552960','https://www.python.org/ftp/python/3.12.10/amd64/ucrt.msi','-o',$ucrt) 110 (Join-Path $out 'ucrt-download.log')
  if((Get-Item -LiteralPath $ucrt).Length -ne 552960 -or (Get-FileHash -LiteralPath $ucrt -Algorithm SHA256).Hash.ToLowerInvariant() -ne $ucrtPin){throw 'external payload pin'}
  $usig=Get-AuthenticodeSignature -LiteralPath $ucrt
  if($usig.Status -ne 'Valid' -or $usig.SignerCertificate.Thumbprint -ne 'DE01DAAE82D04F466A576E178F6B07A839238953' -or -not $usig.TimeStamperCertificate){throw 'external payload signature'}
  $r.offlineInputs=@(
    [ordered]@{name='python-3.12.10-amd64.exe';bytes=26964224;sha256=$pin;signature=$sig.Status.ToString();thumbprint=$sig.SignerCertificate.Thumbprint;timestampPresent=$true}
    [ordered]@{name='ucrt.msi';bytes=552960;sha256=$ucrtPin;signature=$usig.Status.ToString();thumbprint=$usig.SignerCertificate.Thumbprint;timestampPresent=$true}
  )
  $r.sourceEvidenceArtifact=16009514035
  $r.sourceEvidenceSha256='726a1f15ab9a8a697edc0e064e4cdba01c28dbb234c5c404f62c7c9280adde08'
  $r.repeatedLayoutInvocations=0;$r.repeatedExtractionInvocations=0
  Copy-Item -LiteralPath (Join-Path $env:GITHUB_WORKSPACE 'qa\soak\pilot_v382r17\offline-input-lock.json') -Destination $out
  $script=Join-Path $env:GITHUB_WORKSPACE 'qa\soak\pilot_v382r17\container.ps1'
  $null=Docker @('create','--isolation=process','--memory=4g','--cpus=2','--name',$containerName,$image,'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe','-NoLogo','-NoProfile','-Command','Start-Sleep -Seconds 1500') 60
  $containerCreated=$true
  $null=Docker @('start',$containerName) 60
  $state=(Docker @('inspect','--format','{{.State.Status}}|{{.State.ExitCode}}|{{.State.Error}}',$containerName) 30).Trim()
  $r.containerStateAfterStart=$state
  if(-not $state.StartsWith('running|')){$logs=Docker @('logs',$containerName) 30;throw "container did not stay running: $state $logs"}
  $powershell='C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
  $null=Docker @('exec',$containerName,$powershell,'-NoLogo','-NoProfile','-Command','New-Item -ItemType Directory -Force C:\work\layout | Out-Null') 60
  $null=Docker @('cp',$installer,("$($containerName):C:\work\layout\python-3.12.10-amd64.exe")) 120
  $null=Docker @('cp',$ucrt,("$($containerName):C:\work\layout\ucrt.msi")) 120
  $null=Docker @('cp',$script,("$($containerName):C:\work\container.ps1")) 120
  $copyRoot=Join-Path $tmp 'copy';New-Item -ItemType Directory $copyRoot|Out-Null
  $nets=(Docker @('inspect','--format','{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}',$containerName) 30).Trim()
  $r.networkBeforeInstall=$nets
  foreach($net in @($nets -split '\s+'|Where-Object {$_})){[void](Docker @('network','disconnect','-f',$net,$containerName) 60)}
  $netsAfter=(Docker @('inspect','--format','{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}',$containerName) 30).Trim()
  if($netsAfter){throw "container still network-attached: $netsAfter"}
  $r.networkDisconnectedBeforeInstall=$true
  $null=Docker @('exec',$containerName,'powershell.exe','-NoLogo','-NoProfile','-ExecutionPolicy','Bypass','-File','C:\work\container.ps1','-Phase','Install') 600 (Join-Path $out 'container-install-exec.log')
  $null=Docker @('cp',("$($containerName):C:\Python312"),$copyRoot) 240
  $candidateHost=Join-Path $copyRoot 'Python312'
  Copy-ContainerEvidence
  $archiveScript=Join-Path $env:GITHUB_WORKSPACE 'qa\soak\pilot_v382r17\archive_candidate.py'
  $null=Invoke-Process $audit @('-I','-B','-S',$archiveScript,$candidateHost,$out) 300 (Join-Path $out 'candidate-archive.log')
  $r.candidateArchive='PASS'
  $candidateScript=Join-Path $env:GITHUB_WORKSPACE 'qa\soak\pilot_v382r17\candidate_inventory.py'
  $reference=Join-Path $env:GITHUB_WORKSPACE 'qa\soak\archive\v294-admission-evidence\v287.zip'
  $manifest=Join-Path $out 'installed-manifest.json'
  $null=Invoke-Process $audit @('-I','-B','-S',$candidateScript,'--root',$candidateHost,'--reference',$reference,'--evidence',$out,'--container-manifest',$manifest) 360 (Join-Path $out 'candidate-audit.log')
  $summary=Get-Content -LiteralPath (Join-Path $out 'candidate-inventory-summary.json') -Raw|ConvertFrom-Json
  $archiveReceipt=Get-Content -LiteralPath (Join-Path $out 'candidate-archive.json') -Raw|ConvertFrom-Json
  if($summary.closure -cne $archiveReceipt.inventoryClosure -or $summary.files -ne $archiveReceipt.files -or $summary.bytes -ne $archiveReceipt.uncompressedBytes -or $summary.directories -ne $archiveReceipt.directories){throw 'archive and comparative audit disagree'}
  $r.candidateInventory='PASS'
  if((Get-FileHash -LiteralPath $audit -Algorithm SHA256).Hash.ToLowerInvariant() -ne $r.auditPythonHashBefore){throw 'host audit interpreter changed'}
  $r.hostRegistryAfter=@(HostSnapshot)
  $r.hostRegistryUnchanged=(ConvertTo-Json -InputObject $r.hostRegistryBefore -Compress -Depth 8) -ceq (ConvertTo-Json -InputObject $r.hostRegistryAfter -Compress -Depth 8)
  if(-not $r.hostRegistryUnchanged){throw 'host Python registry changed'}
  $r.auditPythonHashAfter=(Get-FileHash -LiteralPath $audit -Algorithm SHA256).Hash.ToLowerInvariant()
  $r.status='OFFLINE_PINNED_INSTALL_AND_FULL_INVENTORY_ARCHIVED_NOT_ADMITTED'
}catch{$r.error=$_.Exception.ToString();$r.errorPosition=$_.InvocationInfo.PositionMessage;$r.scriptStackTrace=$_.ScriptStackTrace;Write-Host $r.error;Write-Host $r.errorPosition}
finally{
  if($containerCreated){
    try{Copy-ContainerEvidence;$r.containerEvidenceCopied='PASS'}catch{$r.containerEvidenceCopied='FAILED';$r.containerEvidenceCopyError=$_.Exception.Message}
    try{$r.containerDockerLogs=Docker @('logs',$containerName) 30}catch{$r.containerDockerLogsError=$_.Exception.Message}
  }
  try{if($containerCreated){[void](Docker @('rm','-f',$containerName) 120)};$r.containerCleanup='PASS'}catch{$r.containerCleanup='FAILED';$r.containerCleanupError=$_.Exception.Message;$r.status='NOT_ACCEPTED'}
  if($pulled -and -not $imageWasPresent){try{[void](Docker @('image','rm','-f',$image) 180);$r.imageCleanup='PASS'}catch{$r.imageCleanup='FAILED';$r.imageCleanupError=$_.Exception.Message;$r.status='NOT_ACCEPTED'}}else{$r.imageCleanup='PREEXISTING_OR_NOT_PULLED'}
  if($dockerServiceStarted){
    try{Stop-Service -Name docker -Force -ErrorAction Stop;(Get-Service -Name docker).WaitForStatus('Stopped',[TimeSpan]::FromSeconds(90));$r.dockerServiceRestore='PASS'}catch{$r.dockerServiceRestore='FAILED';$r.dockerServiceRestoreError=$_.Exception.Message;$r.status='NOT_ACCEPTED'}
  }else{$r.dockerServiceRestore='NOT_STARTED_BY_JOB'}
  try{if(Test-Path -LiteralPath $tmp){Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction Stop};$r.tempCleanup=if(Test-Path -LiteralPath $tmp){'FAILED'}else{'PASS'}}catch{$r.tempCleanup='FAILED';$r.tempCleanupError=$_.Exception.Message}
  if($r.tempCleanup -ne 'PASS'){$r.status='NOT_ACCEPTED'}
  if(-not $r.hostRegistryAfter){$r.hostRegistryAfter=@(HostSnapshot);$r.hostRegistryUnchanged=(ConvertTo-Json -InputObject $r.hostRegistryBefore -Compress -Depth 8) -ceq (ConvertTo-Json -InputObject $r.hostRegistryAfter -Compress -Depth 8)}
  if($r.hostRegistryUnchanged -ne $true){$r.status='NOT_ACCEPTED'}
  if($audit -and $r.auditPythonHashBefore){
    try{$r.auditPythonHashAfter=(Get-FileHash -LiteralPath $audit -Algorithm SHA256).Hash.ToLowerInvariant();$r.auditPythonUnchanged=$r.auditPythonHashAfter -ceq $r.auditPythonHashBefore;if(-not $r.auditPythonUnchanged){$r.status='NOT_ACCEPTED'}}catch{$r.auditPythonCheckError=$_.Exception.Message;$r.status='NOT_ACCEPTED'}
  }
  $r|ConvertTo-Json -Depth 18|Set-Content -LiteralPath (Join-Path $out 'result.json') -Encoding utf8
}
if($r.status -ne 'OFFLINE_PINNED_INSTALL_AND_FULL_INVENTORY_ARCHIVED_NOT_ADMITTED' -or $r.containerCleanup -ne 'PASS' -or $r.tempCleanup -ne 'PASS'){throw 'V382R17 not accepted'}
