param([Parameter(Mandatory=$true)][string]$Out)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$sw=[Diagnostics.Stopwatch]::StartNew()
$work=Join-Path $env:RUNNER_TEMP 'v450-clang-q2a-work'
$status='FAIL'; $failure=$null
$receipt=[ordered]@{status='FAIL';run_id=$env:GITHUB_RUN_ID;commit=$env:GITHUB_SHA;image=$env:ImageVersion;attempt=$env:GITHUB_RUN_ATTEMPT;package_verified=$false;signature_verified=$false;installed_member_match=$false;installer_executed=$false;compiler_executed=$false;link_executed=$false;native_executed=$false;installation_performed=$false;acl_policy_changed=$false;compile_authority_used=$false}
function Hash([string]$p){(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant()}
function Pin([string]$p,[long]$n,[string]$h){if((Get-Item -LiteralPath $p).Length -ne $n -or (Hash $p) -ne $h){throw "Pin mismatch: $p"}}
function PrivateDir([string]$p){
 if(Test-Path -LiteralPath $p){throw 'Directory exists'}
 $sid=[Security.Principal.WindowsIdentity]::GetCurrent().User
 $s=[Security.AccessControl.DirectorySecurity]::new()
 $s.SetOwner($sid);$s.SetAccessRuleProtection($true,$false)
 foreach($id in @($sid.Value,'S-1-5-18','S-1-5-32-544')|Select-Object -Unique){
 $rule=[Security.AccessControl.FileSystemAccessRule]::new([Security.Principal.SecurityIdentifier]::new($id),[Security.AccessControl.FileSystemRights]::FullControl,([Security.AccessControl.InheritanceFlags]::ContainerInherit -bor [Security.AccessControl.InheritanceFlags]::ObjectInherit),[Security.AccessControl.PropagationFlags]::None,[Security.AccessControl.AccessControlType]::Allow)
 $s.AddAccessRule($rule)
 }
 [void][IO.FileSystemAclExtensions]::CreateDirectory($s,$p)
 $acl=Get-Acl -LiteralPath $p
 $a=@($acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]))
 $ids=@(@($sid.Value,'S-1-5-18','S-1-5-32-544')|Select-Object -Unique)
 if(-not $acl.AreAccessRulesProtected -or $acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $sid.Value -or $a.Count -ne $ids.Count -or @($a|Where-Object{$_.IdentityReference.Value -notin $ids -or $_.IsInherited -or $_.AccessControlType -ne [Security.AccessControl.AccessControlType]::Allow -or $_.FileSystemRights -ne [Security.AccessControl.FileSystemRights]::FullControl}).Count){throw 'Work ACL verification'}
}
function Download([string]$url,[string]$file,[long]$max,[int]$seconds){
 & $curl --fail --silent --show-error --location --max-redirs 5 --proto '=https' --proto-redir '=https' --connect-timeout 20 --max-time $seconds --max-filesize $max --output $file $url
 if($LASTEXITCODE -ne 0){throw "Download failed: $url"}
 if((Get-Item -LiteralPath $file).Length -gt $max){throw 'Download size limit'}
}
try{
 if($env:GITHUB_RUN_ATTEMPT -ne '1' -or $env:ImageOS -ne 'win22' -or $env:RUNNER_ARCH -ne 'X64' -or $env:ImageVersion -notin @('20261129.381.1','20261207.389.1')){throw 'Scope/image drift'}
 PrivateDir $work
 $gpgHome=Join-Path $work 'gpg-home';PrivateDir $gpgHome
 $extract=Join-Path $work 'extract';PrivateDir $extract
 $curl='C:\Windows\System32\curl.exe'
 $gpg='C:\Program Files\Git\usr\bin\gpg.exe'
 $seven='C:\Program Files\7-Zip\7z.exe'
 foreach($tool in @($curl,$gpg,$seven)){if(-not(Test-Path -LiteralPath $tool -PathType Leaf)){throw "Required existing tool missing: $tool"}}
 $receipt.tools=@(foreach($tool in @($curl,$gpg,$seven)){[ordered]@{path=$tool;sha256=(Hash $tool)}})
 $candidate='C:\Program Files\LLVM\bin\clang-cl.exe'
 Pin $candidate 101879296 '57e32b1ea2456f12f97bf802453171bbff12d56b2c486b4eca0c75343c0cda2c'
 $receipt.installed_sha256=Hash $candidate
 $package=Join-Path $work 'LLVM-20.1.8-win64.exe'
 $sig="$package.sig"
 $keys=Join-Path $work 'release-keys.asc'
 $base='https://github.com/llvm/llvm-project/releases/download/llvmorg-20.1.8/'
 Download 'https://releases.llvm.org/release-keys.asc' $keys 4194304 30
 $receipt.key_source='https://releases.llvm.org/release-keys.asc'
 $receipt.keys_sha256=Hash $keys
 $receipt.keys_bytes=(Get-Item -LiteralPath $keys).Length
 Download ($base+'LLVM-20.1.8-win64.exe.sig') $sig 543 30
 Pin $sig 543 '71b99180765fd38bd961b69567ce41aedc1ea546e9a856cf337d1976d36fb2c0'
 Download ($base+'LLVM-20.1.8-win64.exe') $package 385658654 150
 Pin $package 385658654 '3197846a2b19063687dd56e93e34cd941e3548d907f23a6131571321bdf9fe7b'
 $receipt.package_verified=$true
 $receipt.package_sha256=Hash $package
 $receipt.signature_sha256=Hash $sig
 # Git for Windows GPG uses MSYS paths. Convert only its four path arguments.
 $cygpath='C:\Program Files\Git\usr\bin\cygpath.exe'
 if(-not(Test-Path -LiteralPath $cygpath -PathType Leaf)){throw 'Existing cygpath unavailable'}
 function GpgPath([string]$p){
  $v=@(& $cygpath -u -- $p)
  if($LASTEXITCODE -ne 0 -or $v.Count -ne 1 -or [string]$v[0] -notmatch '^/[a-zA-Z]/'){throw 'GPG path conversion failed'}
  $back=@(& $cygpath -w -- ([string]$v[0]))
  if($LASTEXITCODE -ne 0 -or $back.Count -ne 1 -or [IO.Path]::GetFullPath([string]$back[0]) -ne [IO.Path]::GetFullPath($p)){throw 'GPG path roundtrip failed'}
  return [string]$v[0]
 }
 $gpgHomePosix=GpgPath $gpgHome
 $keysPosix=GpgPath $keys
 $sigPosix=GpgPath $sig
 $packagePosix=GpgPath $package
 $receipt.gpg_path_roundtrip_verified=$true
 $receipt.cygpath_sha256=Hash $cygpath
 # Isolated keyring, no global config, no keyserver fetches.
 & $gpg --no-options --homedir $gpgHomePosix --batch --no-tty --no-auto-key-retrieve --import $keysPosix 2>&1 | Out-File -LiteralPath (Join-Path $Out 'gpg-import.txt') -Encoding utf8
 if($LASTEXITCODE -ne 0){throw 'Official key import failed'}
 $keylist=@(& $gpg --no-options --homedir $gpgHomePosix --batch --with-colons --fingerprint --list-keys 2>&1)
 if($LASTEXITCODE -ne 0){throw 'Key listing failed'}
 $keylist|Set-Content -LiteralPath (Join-Path $Out 'official-key-fingerprints.txt') -Encoding utf8
 $verify=@(& $gpg --no-options --homedir $gpgHomePosix --batch --no-tty --no-auto-key-retrieve --status-fd 1 --verify $sigPosix $packagePosix 2>&1)
 $verifyExit=$LASTEXITCODE
 $verify|Set-Content -LiteralPath (Join-Path $Out 'gpg-verify.txt') -Encoding utf8
 $valid=@($verify|Where-Object{[string]$_ -match '^\[GNUPG:\] VALIDSIG [0-9A-F]{40,64} '})
 $bad=@($verify|Where-Object{[string]$_ -match '^\[GNUPG:\] (BADSIG|ERRSIG|NO_PUBKEY|REVKEYSIG|EXPKEYSIG|EXPSIG|KEYREVOKED|KEYEXPIRED|SIGEXPIRED|FAILURE)\b'})
 if($verifyExit -ne 0 -or $valid.Count -ne 1 -or $bad.Count){throw 'Detached signature not accepted'}
 $receipt.signature_verified=$true
 $receipt.validsig=[string]$valid[0]
 # Extract a single exact archive member as data, never execute the installer.
 $list=@(& $seven l -slt $package 2>&1)
 if($LASTEXITCODE -ne 0){throw 'Archive listing failed'}
 $members=@($list|ForEach-Object{if([string]$_ -match '^Path = (.+)$'){$Matches[1]}}|Where-Object{$_ -match '(?i)(^|[\\/])clang-cl\.exe$'})
 $receipt.matching_members=$members
 if($members.Count -ne 1){throw 'Expected exactly one clang-cl.exe archive member'}
 $member=[string]$members[0]
 if($member -match '[\r\n*?]' -or $member.StartsWith('-') -or $member.StartsWith('@')){throw 'Unsafe archive member selector'}
 & $seven e -y -spd "-o$extract" $package $member 2>&1 | Out-File -LiteralPath (Join-Path $Out 'extract.txt') -Encoding utf8
 if($LASTEXITCODE -ne 0){throw 'Member extraction failed'}
 $files=@(Get-ChildItem -LiteralPath $extract -Force)
 if($files.Count -ne 1 -or $files[0].Name -ne 'clang-cl.exe' -or $files[0].PSIsContainer -or ($files[0].Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Extracted membership mismatch'}
 $receipt.extracted_bytes=$files[0].Length
 $receipt.extracted_sha256=Hash $files[0].FullName
 Pin $files[0].FullName 101879296 '57e32b1ea2456f12f97bf802453171bbff12d56b2c486b4eca0c75343c0cda2c'
 $receipt.installed_member_match=$true
 $receipt.authenticode_status=[string](Get-AuthenticodeSignature -LiteralPath $candidate).Status
 $status='Q2A_RELEASE_SIGNATURE_AND_MEMBER_MATCH_OBSERVED_NOT_COMPILE_AUTHORITY'
}catch{$failure=$_.Exception.Message;throw}
finally{
 $receipt.status=$status;$receipt.error=$failure;$receipt.elapsed_ms=$sw.ElapsedMilliseconds
 $receipt|ConvertTo-Json -Depth 8|Set-Content -LiteralPath (Join-Path $Out 'suite.json') -Encoding utf8
 if(Test-Path -LiteralPath $work){Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction Stop}
}
