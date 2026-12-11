param(
 [Parameter(Mandatory=$true)][string]$RepoRoot,
 [Parameter(Mandatory=$true)][string]$GitHubToken,
 [Parameter(Mandatory=$true)][string]$PrivateRoot,
 [Parameter(Mandatory=$true)][string]$ProbeSha256
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
Add-Type -AssemblyName System.IO.Compression
$script:totalWatch=[Diagnostics.Stopwatch]::StartNew()
$script:inventoryWatch=$null
$script:bytesHashed=[long]0
$script:manifestFiles=[Collections.Generic.List[object]]::new()
$script:manifestSeen=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
$script:fixtureResults=[Collections.Generic.List[string]]::new()
$script:suite=[ordered]@{
 status='FAIL';run_id=$env:GITHUB_RUN_ID;commit=$env:GITHUB_SHA;attempt=$env:GITHUB_RUN_ATTEMPT;image=$env:ImageVersion
 compiler_executed=$false;link_executed=$false;native_executed=$false;compile_authority_used=$false
 execution_gate_open=$false;runtime_module_admission='NOT_AUTHORIZED';acl_policy_changed=$false
 existing_acl_mutations=$false;new_private_directories_created=1
}
$RepoRoot=[IO.Path]::GetFullPath($RepoRoot)
$privateRoot=[IO.Path]::GetFullPath($PrivateRoot)
$expectedPrivateRoot=[IO.Path]::GetFullPath((Join-Path $env:RUNNER_TEMP ('v450-clang-q2c04b-'+$env:GITHUB_RUN_ID)))
if($privateRoot -cne $expectedPrivateRoot){throw 'Private root path binding mismatch'}
$launchDir=Join-Path $privateRoot 'bootstrap-launch'
$probeSource=[IO.Path]::GetFullPath($PSCommandPath)
if(-not $probeSource.StartsWith([IO.Path]::GetFullPath($launchDir).TrimEnd([char]92)+[string][char]92,[StringComparison]::OrdinalIgnoreCase)){throw 'Probe is not running from protected launch directory'}
if($ProbeSha256 -notmatch '^[0-9a-f]{64}$' -or (Get-FileHash -LiteralPath $probeSource -Algorithm SHA256).Hash.ToLowerInvariant() -ne $ProbeSha256){throw 'Protected launch script SHA-256 mismatch'}
$sourceDir=Join-Path $privateRoot 'source'
$inputsDir=Join-Path $privateRoot 'inputs'
$outputDir=Join-Path $privateRoot 'output'
$workDir=Join-Path $privateRoot 'work'
$tempDir=Join-Path $privateRoot 'temp'
$evidenceDir=Join-Path $privateRoot 'evidence'
$bootstrapDir=Join-Path $privateRoot 'bootstrap'
$artifactPath=Join-Path $inputsDir 'q2c02-closed-evidence.zip'
$sourceCopyPath=Join-Path $inputsDir 'compile-v448.zip'
$artifactEvidenceCopy=Join-Path $evidenceDir 'q2c02-closed-evidence.zip'
$sourceEvidenceCopy=Join-Path $evidenceDir 'compile-v448.zip'
$manifestPath=Join-Path $evidenceDir 'clang-acl-manifest.json'
$expectedPathFile=Join-Path $evidenceDir 'expected-paths.json'
$prepareReceipt=Join-Path $evidenceDir 'prepare.json'
$journal=Join-Path $evidenceDir 'acl_audit_progress.jsonl'
$auditReceiptPath=Join-Path $evidenceDir 'acl_audit_v450.json'
$coverageReceiptPath=Join-Path $evidenceDir 'acl_coverage.json'
$fixtureReceiptPath=Join-Path $evidenceDir 'fixture-tests.json'
$suitePath=Join-Path $evidenceDir 'suite.json'
$hashesPath=Join-Path $evidenceDir 'hashes.json'
$outerSha='329f4aa7d4538ef73b7afa7c6735223ef3e14114b1f83d961a6bec80423bf6f0'
$nestedSha='33e604daa5eec7891abfc515e5f16c78c90abe599d8ea5f115a332a1ddb84537'
$headerSha='afa8a459ae08b3cafe2da0b449685d0b4a67d2d8302933271952cf5077cfe1a0'
$peSha='3451f3a9aced66375a7434f2badccba1a190a8d49ba18525c9e457005100bd47'
$gateBlob='aa36a4524ae80ef17cd7c97982869bb55850adeb'
$contractBlob='2b513c6873671eae5a10dbb17d00e94bf71fa05a'
$mappingBlob='799609d2f3789113f91466c9a88e03b86ebeea0d'
$auditBlob='f136b77e6f092a1517af5ae8684e238ef5062c00'
$attributesBlob='37ae0d1898eeede6e3143e8b1933c158711a1fdb'
$sourceBlob='44b2e1ad68c265ba65b6fcefe0c87d611d549a68'
$expectedRootSddl='999c2eed17859fd121bddda19208fd0c066db52e04381878eacf87655a3363a8'
$expectedWorkspaceRoot='2ab9a243e147f4dbad3c6bc75f084c124d24ea7dc8b12403d88aaa78d77fc342'
$expectedWorkspaceParent='b866c50b73bee39b6186d461a103af0b060ad5e4c03056e23e2a16bca0cf9e65'
$sourcePins=[ordered]@{
 'diagnostic_sdk_abi_v417.c'='f9d90ff4c2fb0d44bd9ca86efedd6e0fc558ab492d9ed1504f0b1bfdc0d08448'
 'diagnostic_launch_v410.c'='8bc2a67b40766be1fba06d3adb046cdb971cf5c420b83e3b60997ad707f9a92d'
 'diagnostic_job_observe_v417.c'='ceaed43ace2a15685ed8de65074b13f08d7312e12ffb91fc91311aa9c159a1c7'
}
function Save-Json([string]$Path,$Value){
 $json=ConvertTo-Json -InputObject $Value -Depth 100
 [IO.File]::WriteAllText($Path,$json+[Environment]::NewLine,[Text.UTF8Encoding]::new($false))
}
function Assert-GlobalBudget{
 if($script:totalWatch.Elapsed.TotalSeconds -ge 300){throw 'Total diagnostic budget'}
}
function Get-Sha256Bytes([byte[]]$Bytes){
 [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($Bytes)).ToLowerInvariant()
}
function Get-GitBlobSha1([byte[]]$Bytes){
 $prefix=[Text.Encoding]::ASCII.GetBytes(('blob '+$Bytes.Length)+[char]0)
 $ms=[IO.MemoryStream]::new()
 try{
  $ms.Write($prefix,0,$prefix.Length);$ms.Write($Bytes,0,$Bytes.Length)
  [Convert]::ToHexString([Security.Cryptography.SHA1]::HashData($ms.ToArray())).ToLowerInvariant()
 }finally{$ms.Dispose()}
}
function Assert-GitBlob([string]$Path,[string]$Expected){
 $full=[IO.Path]::GetFullPath($Path)
 $relative=[IO.Path]::GetRelativePath($RepoRoot,$full).Replace('\','/')
 if($relative -eq '..' -or $relative.StartsWith('../',[StringComparison]::Ordinal) -or [IO.Path]::IsPathRooted($relative)){throw "Git pin path outside checkout: $Path"}
 $item=Get-Item -LiteralPath $full -Force -ErrorAction Stop
 if($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "Git-pinned source is not a regular file: $Path"}
 $actual=(& git -C $RepoRoot hash-object ('--path='+$relative) $full 2>$null)
 if($LASTEXITCODE -ne 0 -or ([string]$actual).Trim() -cne $Expected){throw "Git blob pin mismatch: $Path expected=$Expected actual=$([string]$actual)"}
 return [IO.File]::ReadAllBytes($full)
}
function Get-ZipMap([byte[]]$Bytes,[int]$MaxEntries,[long]$MaxExpanded){
 $ms=[IO.MemoryStream]::new($Bytes)
 $zip=$null;$map=@{};$expanded=[long]0
 try{
  $zip=[IO.Compression.ZipArchive]::new($ms,[IO.Compression.ZipArchiveMode]::Read,$true)
  if($zip.Entries.Count -gt $MaxEntries){throw 'ZIP entry budget'}
  foreach($entry in $zip.Entries){
   $name=[string]$entry.FullName
   if([string]::IsNullOrWhiteSpace($name) -or $name.EndsWith('/') -or $name.Contains('\') -or $name.Contains(':') -or $name.Split('/') -contains '..' -or $name.Split('/') -contains '.'){throw "Unsafe ZIP member: $name"}
   if($map.ContainsKey($name)){throw "Duplicate ZIP member: $name"}
   $expanded+=$entry.Length
   if($expanded -gt $MaxExpanded -or $entry.Length -gt 16MB){throw 'ZIP expansion budget'}
   $stream=$entry.Open();$mem=[IO.MemoryStream]::new()
   try{$stream.CopyTo($mem);$data=$mem.ToArray()}finally{$stream.Dispose();$mem.Dispose()}
   if($data.LongLength -ne $entry.Length){throw "ZIP member length mismatch: $name"}
   $map[$name]=$data
  }
 }finally{if($null -ne $zip){$zip.Dispose()};$ms.Dispose()}
 return ,$map
}
function Verify-ZipHashManifest($Map,$Expected){
 if(-not $Map.ContainsKey('hashes.json')){throw 'ZIP hash manifest missing'}
 $rows=ConvertFrom-Json -InputObject ([Text.Encoding]::UTF8.GetString($Map['hashes.json'])) -AsHashtable
 if($rows.Count -ne $Expected.Count){throw 'ZIP hash manifest count'}
 $seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
 foreach($row in $rows){
  $name=[IO.Path]::GetFileName([string]$row.Path)
  if(-not $Expected.ContainsKey($name) -or -not $seen.Add($name)){throw "Unexpected/duplicate ZIP hash row: $name"}
  if(([string]$row.Hash).ToLowerInvariant() -ne $Expected[$name]){throw "ZIP hash receipt mismatch: $name"}
  if((Get-Sha256Bytes $Map[$name]) -ne $Expected[$name]){throw "ZIP member SHA-256 mismatch: $name"}
 }
 if($seen.Count -ne $Expected.Count){throw 'ZIP hash receipt incomplete'}
}
function New-ProtectedDirectory([string]$Path){
 if(Test-Path -LiteralPath $Path){throw "Private directory already exists: $Path"}
 $sid=[Security.Principal.WindowsIdentity]::GetCurrent().User
 $security=[Security.AccessControl.DirectorySecurity]::new()
 $security.SetOwner($sid);$security.SetAccessRuleProtection($true,$false)
 $ids=[Collections.Generic.List[string]]::new()
 foreach($id in @($sid.Value,'S-1-5-18','S-1-5-32-544')){if(-not $ids.Contains($id)){$ids.Add($id)}}
 foreach($id in $ids){
  $rule=[Security.AccessControl.FileSystemAccessRule]::new([Security.Principal.SecurityIdentifier]::new($id),[Security.AccessControl.FileSystemRights]::FullControl,([Security.AccessControl.InheritanceFlags]::ContainerInherit -bor [Security.AccessControl.InheritanceFlags]::ObjectInherit),[Security.AccessControl.PropagationFlags]::None,[Security.AccessControl.AccessControlType]::Allow)
  [void]$security.AddAccessRule($rule)
 }
 [void][IO.FileSystemAclExtensions]::CreateDirectory($security,$Path)
 $created=Get-Item -LiteralPath $Path -Force
 if(($created.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "New private directory is a reparse point: $Path"}
 $acl=Get-Acl -LiteralPath $Path
 $actual=@($acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]))
 if(-not $acl.AreAccessRulesProtected -or $acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $sid.Value -or $actual.Count -ne $ids.Count -or @($actual | Where-Object {$_.IdentityReference.Value -notin $ids -or $_.IsInherited -or $_.AccessControlType -ne [Security.AccessControl.AccessControlType]::Allow -or $_.FileSystemRights -ne [Security.AccessControl.FileSystemRights]::FullControl}).Count -ne 0){throw "New private directory ACL rejected: $Path"}
 $script:suite.new_private_directories_created++
}
function Test-ProtectedDirectory([string]$Path){
 if(-not (Test-Path -LiteralPath $Path -PathType Container)){throw "Protected root missing: $Path"}
 $item=Get-Item -LiteralPath $Path -Force
 if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "Protected root is a reparse point: $Path"}
 $sid=[Security.Principal.WindowsIdentity]::GetCurrent().User
 $ids=[Collections.Generic.List[string]]::new()
 foreach($id in @($sid.Value,'S-1-5-18','S-1-5-32-544')){if(-not $ids.Contains($id)){$ids.Add($id)}}
 $acl=Get-Acl -LiteralPath $Path
 $actual=@($acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]))
 if(-not $acl.AreAccessRulesProtected -or $acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $sid.Value -or $actual.Count -ne $ids.Count -or @($actual | Where-Object {$_.IdentityReference.Value -notin $ids -or $_.IsInherited -or $_.AccessControlType -ne [Security.AccessControl.AccessControlType]::Allow -or $_.FileSystemRights -ne [Security.AccessControl.FileSystemRights]::FullControl}).Count -ne 0){throw "Protected root ACL rejected: $Path"}
}
function Test-NoCheckoutPaths([Collections.Generic.HashSet[string]]$Paths,[string]$Root){
 $rootPath=[IO.Path]::GetFullPath($Root).TrimEnd([char]92)
 $workspaceRoot=[IO.Path]::GetDirectoryName($rootPath)
 $excludedRoots=@($rootPath,$workspaceRoot)
 foreach($excluded in $excludedRoots){
  $excludedPath=[IO.Path]::GetFullPath($excluded).TrimEnd([char]92)
  $prefix=$excludedPath+[string][char]92
  foreach($path in $Paths){if($path.Equals($excludedPath,[StringComparison]::OrdinalIgnoreCase) -or $path.StartsWith($prefix,[StringComparison]::OrdinalIgnoreCase)){throw "Checkout workspace path leaked into ACL projection: $path"}}
 }
}
function New-PlainDirectory([string]$Path){
 if(Test-Path -LiteralPath $Path){throw "Private child directory already exists: $Path"}
 [void][IO.Directory]::CreateDirectory($Path)
 $item=Get-Item -LiteralPath $Path -Force
 if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "Private child directory is reparse point: $Path"}
}
function Write-Placeholder([string]$Path,[string]$Text){
 [IO.File]::WriteAllText($Path,$Text,[Text.UTF8Encoding]::new($false))
}
function Add-ManifestFile([string]$Path,[string]$Kind,[long]$Size=-1,[string]$Sha256=''){
 $full=[IO.Path]::GetFullPath($Path)
 if($full -cne $Path){throw "Noncanonical manifest path: $Path"}
 if(-not $script:manifestSeen.Add($full)){throw "Duplicate manifest path: $full"}
 $row=[ordered]@{path=$full;kind=$Kind}
 if($Size -ge 0){$row.size=$Size;$row.sha256=$Sha256}
 $script:manifestFiles.Add($row)
}
function Add-PathAndParents([Collections.Generic.HashSet[string]]$Set,[string]$Value){
 $p=[IO.Path]::GetFullPath($Value)
 while($p -and $p -ne [IO.Path]::GetPathRoot($p)){
  [void]$Set.Add($p)
  $next=[IO.Path]::GetDirectoryName($p)
  if(-not $next -or $next -eq $p){break}
  $p=$next
 }
 if($p){[void]$Set.Add($p)}
}
function Build-ExpectedPathSet($Manifest,[string]$ManifestPath,[string]$SourceDir,[string]$OutputDir,[string]$WorkDir,[string]$TempDir,[string]$EvidenceDir,[string]$BootstrapDir){
 $set=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
 foreach($row in $Manifest.files){Add-PathAndParents $set ([string]$row.path)}
 Add-PathAndParents $set ([string]$Manifest.schema.path)
 foreach($name in $Manifest.source_pins.Keys){Add-PathAndParents $set (Join-Path $SourceDir ([string]$name))}
 Add-PathAndParents $set $ManifestPath
 Add-PathAndParents $set $BootstrapDir
 foreach($base in @((Split-Path -Path $SourceDir -Parent),$EvidenceDir,$BootstrapDir)){
  $entries=@(Get-ChildItem -LiteralPath $base -Recurse -Force -ErrorAction Stop)
  if($entries.Count -gt 512){throw "Private tree entry budget: $base"}
  foreach($entry in $entries){
   if(($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "Private tree reparse point: $($entry.FullName)"}
   Add-PathAndParents $set $entry.FullName
  }
 }
 foreach($path in @($SourceDir,$OutputDir,$WorkDir,$TempDir,$EvidenceDir)){Add-PathAndParents $set $path}
 return ,$set
}
function Test-FilePin([string]$Path,[long]$Size,[string]$Sha256){
 Assert-GlobalBudget
 if($script:inventoryWatch -and $script:inventoryWatch.Elapsed.TotalSeconds -ge 120){throw 'Shared file identity verification deadline'}
 $item=Get-Item -LiteralPath $Path -Force -ErrorAction Stop
 if($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "Pinned path is not a regular file: $Path"}
 if($item.Length -ne $Size){throw "Pinned file size mismatch: $Path"}
 $actual=(Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
 if($actual -ne $Sha256){throw "Pinned file SHA-256 mismatch: $Path"}
 $script:bytesHashed+=$item.Length
}
function Verify-HeaderRoot($Root){
 $rootPath=[IO.Path]::GetFullPath([string]$Root.path)
 $rootItem=Get-Item -LiteralPath $rootPath -Force
 if(-not $rootItem.PSIsContainer -or ($rootItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "Header root rejected: $rootPath"}
 $expectedDirs=@{}
 foreach($relValue in $Root.directories){
  $rel=[string]$relValue
  if([string]::IsNullOrWhiteSpace($rel) -or $rel.Contains('\') -or $rel.Contains(':') -or $rel.StartsWith('/') -or $rel.Split('/') -contains '..' -or $rel.Split('/') -contains '.'){throw "Unsafe header directory: $rel"}
  $key=$rel.ToLowerInvariant()
  if($expectedDirs.ContainsKey($key)){throw "Duplicate header directory: $rel"}
  $expectedDirs[$key]=$rel
 }
 $expectedFiles=@{}
 foreach($row in $Root.files){
  $rel=[string]$row.relative
  if([string]::IsNullOrWhiteSpace($rel) -or $rel.Contains('\') -or $rel.Contains(':') -or $rel.StartsWith('/') -or $rel.Split('/') -contains '..' -or $rel.Split('/') -contains '.'){throw "Unsafe header file: $rel"}
  $key=$rel.ToLowerInvariant()
  if($expectedFiles.ContainsKey($key)){throw "Duplicate header file: $rel"}
  $expectedFiles[$key]=$row
 }
 $actualDirs=@(Get-ChildItem -LiteralPath $rootPath -Directory -Recurse -Force -ErrorAction Stop)
 $actualFiles=@(Get-ChildItem -LiteralPath $rootPath -File -Recurse -Force -ErrorAction Stop)
 if($actualDirs.Count -ne $expectedDirs.Count -or $actualFiles.Count -ne $expectedFiles.Count){throw "Header namespace cardinality mismatch: $rootPath"}
 $actualDirMap=@{}
 foreach($item in $actualDirs){
  if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "Header directory reparse point: $($item.FullName)"}
  $rel=$item.FullName.Substring($rootPath.Length).TrimStart('\').Replace('\','/')
  $key=$rel.ToLowerInvariant()
  if($actualDirMap.ContainsKey($key) -or -not $expectedDirs.ContainsKey($key) -or $expectedDirs[$key] -cne $rel){throw "Header directory set mismatch: $rel"}
  $actualDirMap[$key]=$rel
 }
 $actualFileMap=@{}
 foreach($item in $actualFiles){
  if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "Header file reparse point: $($item.FullName)"}
  $rel=$item.FullName.Substring($rootPath.Length).TrimStart('\').Replace('\','/')
  $key=$rel.ToLowerInvariant()
  if($actualFileMap.ContainsKey($key) -or -not $expectedFiles.ContainsKey($key) -or $expectedFiles[$key].relative -cne $rel){throw "Header file set mismatch: $rel"}
  $actualFileMap[$key]=$item.FullName
 }
 foreach($key in $expectedFiles.Keys){
  $row=$expectedFiles[$key]
  Test-FilePin $actualFileMap[$key] ([long]$row.size) ([string]$row.sha256)
 }
 return [ordered]@{path=$rootPath;files=$actualFiles.Count;directories=$actualDirs.Count}
}
function Test-JournalData($Rows,[Collections.Generic.HashSet[string]]$Expected,[int]$PathsChecked){
 if($PathsChecked -ne $Expected.Count -or $Rows.Count -ne $PathsChecked){throw 'ACL journal cardinality mismatch'}
 $seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
 $lastElapsed=[long]-1;$index=0
 foreach($row in $Rows){
  $index++
  if([int]$row.index -ne $index){throw 'ACL journal index sequence'}
  $elapsed=[long]$row.elapsed_ms
  if($elapsed -lt $lastElapsed -or $elapsed -lt 0 -or $elapsed -ge 150000){throw 'ACL journal elapsed sequence'}
  $lastElapsed=$elapsed
  $path=[string]$row.path
  if([string]::IsNullOrWhiteSpace($path) -or [IO.Path]::GetFullPath($path) -cne $path){throw 'ACL journal noncanonical path'}
  if(-not $Expected.Contains($path)){throw "ACL journal unexpected path: $path"}
  if(-not $seen.Add($path)){throw "ACL journal duplicate path: $path"}
 }
 if($seen.Count -ne $Expected.Count){throw 'ACL journal path set incomplete'}
 foreach($path in $Expected){if(-not $seen.Contains($path)){throw "ACL journal missing path: $path"}}
}
function Test-AuditReceipt($Receipt,[int]$PathsChecked){
 if($Receipt.status -ne 'ACL_AUDIT_PASS_WITH_EXACT_ROOT_AND_WORKSPACE_EXCEPTIONS' -or [int]$Receipt.paths_checked -ne $PathsChecked -or [long]$Receipt.elapsed_ms -ge 150000){throw 'ACL audit status/count/deadline rejected'}
 if($Receipt.root_hash_matches -ne $true -or $Receipt.root_sddl_sha256 -ne $script:expectedRootSddl -or $Receipt.expected_root_sddl_sha256 -ne $script:expectedRootSddl -or $Receipt.root_exception_matches -ne $true -or [int]$Receipt.exact_root_ace_count -ne 2 -or [int]$Receipt.inherited_root_ace_copy_count -ne 0){throw 'C root ACL exception rejected'}
 if($Receipt.root_owner_sid -notin $Receipt.owner_allowlist){throw 'C root owner rejected'}
 if($Receipt.workspace_exception_matches -ne $true -or $Receipt.workspace_root_sddl_sha256 -ne $script:expectedWorkspaceRoot -or $Receipt.workspace_root_owner_sid -ne 'S-1-5-20' -or [int]$Receipt.workspace_safe_ace_count -ne 6){throw 'D workspace ACL exception rejected'}
 if($Receipt.expected_workspace_parent_dacl_sha256 -ne $script:expectedWorkspaceParent){throw 'D workspace expected DACL pin'}
 if(@($Receipt.workspace_parent_dacl_hashes.Keys).Count -ne 2 -or @($Receipt.workspace_parent_owner_sids.Keys).Count -ne 2 -or @($Receipt.workspace_parent_group_sids.Keys).Count -ne 2){throw 'D workspace parent receipt cardinality'}
 $a='D:\a';$t='D:\a\_temp'
 if($Receipt.workspace_parent_dacl_hashes[$a] -ne $script:expectedWorkspaceParent -or $Receipt.workspace_parent_dacl_hashes[$t] -ne $script:expectedWorkspaceParent){throw 'D workspace parent DACL mismatch'}
 if($Receipt.workspace_parent_owner_sids[$a] -ne 'S-1-5-32-544' -or $Receipt.workspace_parent_owner_sids[$t] -ne 'S-1-5-32-544'){throw 'D workspace parent owner mismatch'}
 $ga=[string]$Receipt.workspace_parent_group_sids[$a];$gt=[string]$Receipt.workspace_parent_group_sids[$t]
 if($ga -notmatch '^S-1-5-21-[0-9]+-[0-9]+-[0-9]+-513$' -or $ga -cne $gt){throw 'D workspace group SID mismatch'}
 if([int]$Receipt.private_directory_protected_count -ne 3 -or [int]$Receipt.untrusted_writable_ace_count -ne 0 -or [int]$Receipt.untrusted_owner_count -ne 0){throw 'Private directory/owner/write ACE check failed'}
 if(@($Receipt.workspace_ancestor_acls).Count -ne 3){throw 'Workspace ancestor ACL coverage'}
}
function Assert-Rejected([string]$Name,[scriptblock]$Action){
 $rejected=$false
 try{& $Action}catch{$rejected=$true}
 if(-not $rejected){throw "Negative fixture accepted: $Name"}
 $script:fixtureResults.Add($Name)
}
function Run-FixtureTests{
 $set=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
 $null=$set.Add('C:\Fixture\one.txt');$null=$set.Add('D:\Fixture\two.txt')
 $rows=@(
  [ordered]@{path='C:\Fixture\one.txt';index=1;elapsed_ms=1},
  [ordered]@{path='D:\Fixture\two.txt';index=2;elapsed_ms=2}
 )
 Test-JournalData $rows $set 2;$script:fixtureResults.Add('positive_exact_path_coverage')
 Test-NoCheckoutPaths $set 'D:\a\repo';$script:fixtureResults.Add('positive_checkout_workspace_excluded')
 $leak=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
 $null=$leak.Add('D:\a\repo\untrusted.txt');$null=$leak.Add('D:\a\other\workspace.log')
 Assert-Rejected 'checkout_workspace_path_leak' {Test-NoCheckoutPaths $leak 'D:\a\repo'}
 $bad=@([ordered]@{path='C:\Fixture\one.txt';index=1;elapsed_ms=1},[ordered]@{path='C:\Elsewhere\missing.txt';index=2;elapsed_ms=2})
 Assert-Rejected 'missing_path' {Test-JournalData $bad $set 2}
 $bad=@([ordered]@{path='C:\Fixture\one.txt';index=1;elapsed_ms=1},[ordered]@{path='C:\Elsewhere\extra.txt';index=2;elapsed_ms=2})
 Assert-Rejected 'extra_path' {Test-JournalData $bad $set 3}
 $bad=@([ordered]@{path='C:\Fixture\one.txt';index=1;elapsed_ms=1},[ordered]@{path='C:\Fixture\one.txt';index=2;elapsed_ms=2})
 Assert-Rejected 'duplicate_path' {Test-JournalData $bad $set 2}
 $bad=@([ordered]@{path='C:\Fixture\one.txt';index=2;elapsed_ms=1},[ordered]@{path='D:\Fixture\two.txt';index=3;elapsed_ms=2})
 Assert-Rejected 'index_gap' {Test-JournalData $bad $set 2}
 $bad=@([ordered]@{path='C:\Fixture\one.txt';index=1;elapsed_ms=2},[ordered]@{path='D:\Fixture\two.txt';index=2;elapsed_ms=1})
 Assert-Rejected 'elapsed_regression' {Test-JournalData $bad $set 2}
 $bad=@([ordered]@{path='C:\Fixture\..\Fixture\one.txt';index=1;elapsed_ms=1},[ordered]@{path='D:\Fixture\two.txt';index=2;elapsed_ms=2})
 Assert-Rejected 'noncanonical_path' {Test-JournalData $bad $set 2}
 Assert-Rejected 'count_mismatch' {Test-JournalData $rows $set 1}
 $good=[ordered]@{
  status='ACL_AUDIT_PASS_WITH_EXACT_ROOT_AND_WORKSPACE_EXCEPTIONS';paths_checked=2;elapsed_ms=100
  root_hash_matches=$true;root_sddl_sha256=$script:expectedRootSddl;expected_root_sddl_sha256=$script:expectedRootSddl
  root_exception_matches=$true;exact_root_ace_count=2;inherited_root_ace_copy_count=0;root_owner_sid='S-1-5-32-544'
  owner_allowlist=@('S-1-5-32-544','S-1-5-18')
  workspace_exception_matches=$true;workspace_root_sddl_sha256=$script:expectedWorkspaceRoot;workspace_root_owner_sid='S-1-5-20'
  workspace_safe_ace_count=6;expected_workspace_parent_dacl_sha256=$script:expectedWorkspaceParent
  workspace_parent_dacl_hashes=@{'D:\a'=$script:expectedWorkspaceParent;'D:\a\_temp'=$script:expectedWorkspaceParent}
  workspace_parent_owner_sids=@{'D:\a'='S-1-5-32-544';'D:\a\_temp'='S-1-5-32-544'}
  workspace_parent_group_sids=@{'D:\a'='S-1-5-21-1-2-3-513';'D:\a\_temp'='S-1-5-21-1-2-3-513'}
  private_directory_protected_count=3;untrusted_writable_ace_count=0;untrusted_owner_count=0
  workspace_ancestor_acls=@(@{},@{},@{})
 }
 Test-AuditReceipt $good 2;$script:fixtureResults.Add('positive_exact_acl_receipt')
 foreach($case in @(
  @{name='wrong_status';field='status';value='ACL_AUDIT_REJECTED'},
  @{name='wrong_root_hash';field='root_sddl_sha256';value='0'},
  @{name='wrong_root_ace_count';field='exact_root_ace_count';value=1},
  @{name='inherited_root_copy';field='inherited_root_ace_copy_count';value=1},
  @{name='workspace_exception';field='workspace_exception_matches';value=$false},
  @{name='workspace_private_count';field='private_directory_protected_count';value=2},
  @{name='untrusted_write_ace';field='untrusted_writable_ace_count';value=1},
  @{name='untrusted_owner';field='untrusted_owner_count';value=1},
  @{name='wrong_paths_checked';field='paths_checked';value=3},
  @{name='audit_deadline';field='elapsed_ms';value=150000},
  @{name='untrusted_root_owner';field='root_owner_sid';value='S-1-5-11'},
  @{name='wrong_workspace_parent_owner';field='workspace_parent_owner_sids';value=@{'D:\a'='S-1-5-11';'D:\a\_temp'='S-1-5-32-544'}},
  @{name='wrong_workspace_group';field='workspace_parent_group_sids';value=@{'D:\a'='S-1-5-21-1-2-3-514';'D:\a\_temp'='S-1-5-21-1-2-3-513'}},
  @{name='extra_workspace_parent';field='workspace_parent_dacl_hashes';value=@{'D:\a'=$script:expectedWorkspaceParent;'D:\a\_temp'=$script:expectedWorkspaceParent;'D:\other'=$script:expectedWorkspaceParent}},
  @{name='workspace_ancestor_missing';field='workspace_ancestor_acls';value=@(@{},@{})}
 )){
  $bad=ConvertFrom-Json -InputObject (ConvertTo-Json -InputObject $good -Depth 20) -AsHashtable
  $bad[$case.field]=$case.value
  Assert-Rejected $case.name {Test-AuditReceipt $bad 2}
 }
 return $script:fixtureResults.Count
}
try{
 if($env:GITHUB_REF -ne 'refs/heads/qa/issue29-27-v425-sdk-inventory' -or $env:GITHUB_EVENT_NAME -ne 'push' -or $env:GITHUB_RUN_ATTEMPT -ne '1' -or $env:ImageOS -ne 'win22' -or $env:ImageVersion -ne '20261207.389.1' -or $env:RUNNER_ARCH -ne 'X64'){throw 'Scope/image drift'}
 if([string]::IsNullOrWhiteSpace($GitHubToken)){throw 'GitHub Actions token missing'}
 $gitHead=(& git -C $RepoRoot rev-parse HEAD 2>$null)
 if($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace([string]$gitHead) -or $gitHead.Trim() -cne $env:GITHUB_SHA){throw 'Checkout commit identity mismatch'}
 $gitStatus=@(& git -C $RepoRoot status --porcelain --untracked-files=all 2>$null)
 if($LASTEXITCODE -ne 0 -or $gitStatus.Count -ne 0){throw 'Checkout worktree is not clean'}
 $gatePath=Join-Path $RepoRoot 'qa/v450/compile_approval_gate.json'
 $contractPath=Join-Path $RepoRoot 'qa/v450/clang_q2c04b_acl_adapter_contract.json'
 $mappingPath=Join-Path $RepoRoot 'qa/v450/clang_q2c04a_monitor_mapping.json'
 $auditSource=Join-Path $RepoRoot 'qa/v450/acl_inheritance_audit_v450.ps1'
 $probeRepoSource=Join-Path $RepoRoot 'qa/v450/clang_q2c04b_acl_probe.ps1'
 $workflowSource=Join-Path $RepoRoot '.github/workflows/issue29-v450-clang-q2c04b.yml'
 $attributesPath=Join-Path $RepoRoot '.gitattributes'
 $sourceBundle=Join-Path $RepoRoot 'qa/v448/compile_v448.zip'
 $gateBytes=Assert-GitBlob $gatePath $script:gateBlob
 $contractBytes=Assert-GitBlob $contractPath $script:contractBlob
 $mappingBytes=Assert-GitBlob $mappingPath $script:mappingBlob
 $null=Assert-GitBlob $attributesPath $script:attributesBlob
 $auditSourceBytes=Assert-GitBlob $auditSource $script:auditBlob
 $probeRelative='qa/v450/clang_q2c04b_acl_probe.ps1'
 $probeGitBlob=(& git -C $RepoRoot rev-parse ('HEAD:'+ $probeRelative) 2>$null)
 if($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace([string]$probeGitBlob)){throw 'Probe commit blob missing'}
 $probeRepoBytes=Assert-GitBlob $probeRepoSource $probeGitBlob.Trim()
 if((Get-Sha256Bytes $probeRepoBytes) -ne $ProbeSha256){throw 'Protected launch probe differs from committed source bytes'}
 $workflowRelative='.github/workflows/issue29-v450-clang-q2c04b.yml'
 $workflowGitBlob=(& git -C $RepoRoot rev-parse ('HEAD:'+ $workflowRelative) 2>$null)
 if($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace([string]$workflowGitBlob)){throw 'Workflow commit blob missing'}
 $workflowBytes=Assert-GitBlob $workflowSource $workflowGitBlob.Trim()
 $sourceBundleBytes=Assert-GitBlob $sourceBundle $script:sourceBlob
 if($sourceBundleBytes.Length -ne 36296){throw 'Legacy source bundle size'}
 Test-ProtectedDirectory $privateRoot
 New-ProtectedDirectory $evidenceDir
 New-ProtectedDirectory $bootstrapDir
 New-PlainDirectory $sourceDir;New-PlainDirectory $inputsDir;New-PlainDirectory $outputDir;New-PlainDirectory $workDir;New-PlainDirectory $tempDir
 foreach($file in @($manifestPath,$expectedPathFile,$prepareReceipt,$journal,$auditReceiptPath,$coverageReceiptPath,$fixtureReceiptPath,$suitePath,$hashesPath)){Write-Placeholder $file '{}'}
 Write-Placeholder $journal ''
 Write-Placeholder $hashesPath '[]'
 $auditCopyPath=Join-Path $bootstrapDir 'acl_inheritance_audit_v450.ps1'
 $probeCopyPath=Join-Path $bootstrapDir 'clang_q2c04b_acl_probe.ps1'
 $gateCopyPath=Join-Path $bootstrapDir 'compile_approval_gate.json'
 $contractCopyPath=Join-Path $bootstrapDir 'clang_q2c04b_acl_adapter_contract.json'
 $mappingCopyPath=Join-Path $bootstrapDir 'clang_q2c04a_monitor_mapping.json'
 $workflowCopyPath=Join-Path $bootstrapDir 'issue29-v450-clang-q2c04b.yml'
 Copy-Item -LiteralPath $auditSource -Destination $auditCopyPath
 Copy-Item -LiteralPath $probeSource -Destination $probeCopyPath
 [IO.File]::WriteAllBytes($gateCopyPath,$gateBytes)
 [IO.File]::WriteAllBytes($contractCopyPath,$contractBytes)
 [IO.File]::WriteAllBytes($mappingCopyPath,$mappingBytes)
 [IO.File]::WriteAllBytes($workflowCopyPath,$workflowBytes)
 if((Get-Sha256Bytes ([IO.File]::ReadAllBytes($auditCopyPath))) -ne (Get-Sha256Bytes $auditSourceBytes)){throw 'Bootstrap ACL audit copy mismatch'}
 if((Get-Sha256Bytes ([IO.File]::ReadAllBytes($probeCopyPath))) -ne $ProbeSha256){throw 'Bootstrap probe copy mismatch'}
 if((Get-Sha256Bytes ([IO.File]::ReadAllBytes($gateCopyPath))) -ne (Get-Sha256Bytes $gateBytes)){throw 'Bootstrap gate copy mismatch'}
 if((Get-Sha256Bytes ([IO.File]::ReadAllBytes($contractCopyPath))) -ne (Get-Sha256Bytes $contractBytes)){throw 'Bootstrap contract copy mismatch'}
 if((Get-Sha256Bytes ([IO.File]::ReadAllBytes($mappingCopyPath))) -ne (Get-Sha256Bytes $mappingBytes)){throw 'Bootstrap mapping copy mismatch'}
 if((Get-Sha256Bytes ([IO.File]::ReadAllBytes($workflowCopyPath))) -ne (Get-Sha256Bytes $workflowBytes)){throw 'Bootstrap workflow copy mismatch'}
 $headers=@{Authorization="Bearer $GitHubToken";Accept='application/vnd.github+json';'X-GitHub-Api-Version'='2022-11-28'}
 Invoke-WebRequest -Uri 'https://api.github.com/repos/Sargon17-Green/Pastafarian-Calendar/actions/artifacts/16542237314/zip' -Headers $headers -OutFile $artifactPath -TimeoutSec 45 -MaximumRedirection 5
 Assert-GlobalBudget
 $artifactBytes=[IO.File]::ReadAllBytes($artifactPath)
 if($artifactBytes.Length -ne 375841 -or (Get-Sha256Bytes $artifactBytes) -ne $outerSha){throw 'Q2C02 evidence archive pin mismatch'}
 Copy-Item -LiteralPath $sourceBundle -Destination $sourceCopyPath
 if((Get-Sha256Bytes ([IO.File]::ReadAllBytes($sourceCopyPath))) -ne (Get-Sha256Bytes $sourceBundleBytes)){throw 'Source bundle copy mismatch'}
 Copy-Item -LiteralPath $artifactPath -Destination $artifactEvidenceCopy
 Copy-Item -LiteralPath $sourceCopyPath -Destination $sourceEvidenceCopy
 if((Get-Sha256Bytes ([IO.File]::ReadAllBytes($artifactEvidenceCopy))) -ne $outerSha){throw 'Preserved Q2C02 evidence copy mismatch'}
 if((Get-Sha256Bytes ([IO.File]::ReadAllBytes($sourceEvidenceCopy))) -ne (Get-Sha256Bytes $sourceBundleBytes)){throw 'Preserved source archive copy mismatch'}
 $outer=Get-ZipMap $artifactBytes 8 16MB
 $outerNames=@('fixture-tests.json','hashes.json','closed-manifest.json','suite.json','upstream-inventory.zip')
 if($outer.Count -ne $outerNames.Count -or @($outerNames | Where-Object {-not $outer.ContainsKey($_)}).Count -ne 0){throw 'Q2C02 archive member set'}
 Verify-ZipHashManifest $outer @{
  'closed-manifest.json'='f932d3f5c8cc1c61293c7d68fbead0db7c3e299037f8575d56e04ef79ea1d233'
  'fixture-tests.json'='a8b6bfc6dd56a21d656a8d8aff33223c30e7918093bc2d143a31b5d209e8fd24'
  'suite.json'='dbbb1698ece9c43571179b94cf029e1b7d69fb3cbcc6ee8c2d802d70362f5f7d'
  'upstream-inventory.zip'=$nestedSha
 }
 $closed=ConvertFrom-Json -InputObject ([Text.Encoding]::UTF8.GetString($outer['closed-manifest.json'])) -AsHashtable
 $outerSuite=ConvertFrom-Json -InputObject ([Text.Encoding]::UTF8.GetString($outer['suite.json'])) -AsHashtable
 $q2c02Fixtures=ConvertFrom-Json -InputObject ([Text.Encoding]::UTF8.GetString($outer['fixture-tests.json'])) -AsHashtable
 if($closed.status -ne 'CLOSED_CANDIDATE_MANIFEST_METADATA_BOUND_NOT_EXECUTION_AUTHORITY' -or $closed.execution_gate_open -ne $false -or $closed.runtime_module_admission -ne 'NOT_AUTHORIZED' -or $closed.image_version -ne '20261207.389.1'){throw 'Closed manifest state'}
 if($outerSuite.status -ne 'Q2C02_READ_ONLY_VALIDATION_PASS_NOT_EXECUTION_AUTHORITY' -or [long]$outerSuite.run_id -ne 48821646992 -or $outerSuite.compiler_executed -ne $false -or $outerSuite.execution_gate_open -ne $false){throw 'Q2C02 suite receipt'}
 if($q2c02Fixtures.status -ne 'PASS' -or [int]$q2c02Fixtures.count -ne 20){throw 'Q2C02 fixture receipt'}
 $nested=Get-ZipMap $outer['upstream-inventory.zip'] 8 16MB
 $nestedNames=@('candidate-manifest.json','header-namespaces.json','pe-candidates.json','suite.json','hashes.json')
 if($nested.Count -ne $nestedNames.Count -or @($nestedNames | Where-Object {-not $nested.ContainsKey($_)}).Count -ne 0){throw 'Nested inventory member set'}
 Verify-ZipHashManifest $nested @{
  'candidate-manifest.json'='3f9479761fbf77e4889cc70c014818009d1553abf14abead1922ec182fcab818'
  'header-namespaces.json'=$headerSha
  'pe-candidates.json'=$peSha
  'suite.json'='e1d796c6f04af19195b7d32272647e054ff8fbc478a8e68bc27ccd6a1c3e3abe'
 }
 $candidate=ConvertFrom-Json -InputObject ([Text.Encoding]::UTF8.GetString($nested['candidate-manifest.json'])) -AsHashtable
 $headerRoots=ConvertFrom-Json -InputObject ([Text.Encoding]::UTF8.GetString($nested['header-namespaces.json'])) -AsHashtable
 $pe=ConvertFrom-Json -InputObject ([Text.Encoding]::UTF8.GetString($nested['pe-candidates.json'])) -AsHashtable
 $nestedSuite=ConvertFrom-Json -InputObject ([Text.Encoding]::UTF8.GetString($nested['suite.json'])) -AsHashtable
 if($candidate.status -ne 'CLANG_CANDIDATE_INVENTORY_ONLY_NOT_AUTHORIZED_TO_EXECUTE' -or $candidate.execution_gate_open -ne $false -or $candidate.runtime_module_admission -ne 'NOT_AUTHORIZED'){throw 'Candidate inventory is not closed'}
 if($nestedSuite.status -ne 'Q2B_STATIC_INVENTORY_COMPLETE_NOT_QUALIFIED' -or [long]$nestedSuite.run_id -ne 48812557406 -or $nestedSuite.image -ne '20261207.389.1'){throw 'Q2B inventory receipt'}
 if($headerRoots.Count -ne 6 -or ($headerRoots | ForEach-Object {$_.files.Count} | Measure-Object -Sum).Sum -ne 4033 -or ($headerRoots | ForEach-Object {$_.directories.Count} | Measure-Object -Sum).Sum -ne 40){throw 'Header inventory dimensions'}
 if($pe.files.Count -ne 326 -or $pe.edges.Count -ne 12311 -or $pe.unresolved.Count -ne 91){throw 'PE inventory dimensions'}
 if((Get-Sha256Bytes $nested['header-namespaces.json']) -ne $headerSha -or (Get-Sha256Bytes $nested['pe-candidates.json']) -ne $peSha){throw 'Nested inventory pins'}
 $sourcePrivateBytes=[IO.File]::ReadAllBytes($sourceCopyPath)
 if((Get-Sha256Bytes $sourcePrivateBytes) -ne (Get-Sha256Bytes $sourceBundleBytes)){throw 'Private source archive bytes mismatch'}
 $sourceZip=Get-ZipMap $sourcePrivateBytes 16 8MB
 if($sourceZip.Count -ne 12){throw 'Legacy source archive member count'}
 foreach($name in $sourcePins.Keys){
  $entryName='source/'+$name
  if(-not $sourceZip.ContainsKey($entryName)){throw "Source bundle member missing: $entryName"}
  if((Get-Sha256Bytes $sourceZip[$entryName]) -ne $sourcePins[$name]){throw "Source pin mismatch: $name"}
  [IO.File]::WriteAllBytes((Join-Path $sourceDir $name),$sourceZip[$entryName])
 }
 $script:inventoryWatch=[Diagnostics.Stopwatch]::StartNew()
 $fixedEntries=[Collections.Generic.List[object]]::new()
 foreach($root in $headerRoots){
  Add-ManifestFile ([IO.Path]::GetFullPath([string]$root.path)) 'header-root-directory'
  $fixedEntries.Add([ordered]@{path=[IO.Path]::GetFullPath([string]$root.path);kind='header-root-directory'})
  foreach($relative in $root.directories){
   $rel=[string]$relative
   if($rel.Contains('\') -or $rel.Contains(':') -or $rel.StartsWith('/') -or $rel.Split('/') -contains '..' -or $rel.Split('/') -contains '.'){throw "Unsafe header directory in inventory: $rel"}
   $path=[IO.Path]::GetFullPath((Join-Path ([string]$root.path) ($rel.Replace('/','\'))))
   Add-ManifestFile $path 'header-directory'
   $fixedEntries.Add([ordered]@{path=$path;kind='header-directory'})
  }
  foreach($file in $root.files){
   $rel=[string]$file.relative
   if($rel.Contains('\') -or $rel.Contains(':') -or $rel.StartsWith('/') -or $rel.Split('/') -contains '..' -or $rel.Split('/') -contains '.'){throw "Unsafe header file in inventory: $rel"}
   $path=[IO.Path]::GetFullPath((Join-Path ([string]$root.path) ($rel.Replace('/','\'))))
   Add-ManifestFile $path 'header-file' ([long]$file.size) ([string]$file.sha256)
   $fixedEntries.Add([ordered]@{path=$path;kind='header-file';size=[long]$file.size;sha256=[string]$file.sha256})
  }
 }
 foreach($file in $pe.files){
  $path=[IO.Path]::GetFullPath([string]$file.path)
  if($path -ne 'C:\Program Files\LLVM\bin\clang-cl.exe' -and -not $path.StartsWith('C:\Windows\System32\',[StringComparison]::OrdinalIgnoreCase)){throw "PE candidate outside exact roots: $path"}
  if([int]$file.machine -ne 34404){throw "Non-AMD64 PE candidate: $path"}
  Add-ManifestFile $path 'static-pe-candidate' ([long]$file.size) ([string]$file.sha256)
  $fixedEntries.Add([ordered]@{path=$path;kind='static-pe-candidate';size=[long]$file.size;sha256=[string]$file.sha256})
 }
 $clPath='C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe'
 $clSize=[long]677736;$clSha='e87e78b3ef6580b75aebda843f8a22e874612d9f766344046551399f898eb226'
 Add-ManifestFile $clPath 'msvc-version-metadata' $clSize $clSha
 $fixedEntries.Add([ordered]@{path=$clPath;kind='msvc-version-metadata';size=$clSize;sha256=$clSha})
 $schema=$candidate.schema
 if($schema.path -ne 'C:\Windows\System32\apisetschema.dll' -or [long]$schema.size -ne 144800 -or $schema.sha256 -ne 'fd45c0d71100c8d2bff924fc7650b1c2c869fbeea6f8d1f521315e6781de4aaa'){throw 'API-set schema pin'}
 $fixedSet=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
 foreach($entry in $fixedEntries){Add-PathAndParents $fixedSet ([string]$entry.path)}
 Add-PathAndParents $fixedSet ([string]$schema.path)
 if($fixedEntries.Count -ne 4406 -or $fixedSet.Count -ne 4431){throw "Fixed ACL path projection mismatch: entries=$($fixedEntries.Count), closure=$($fixedSet.Count)"}
 $script:suite.fixed_inventory_entries=$fixedEntries.Count
 $script:suite.fixed_path_closure=$fixedSet.Count
 $script:suite.header_files_expected=4033
 $script:suite.header_subdirectories_expected=40
 $script:suite.header_root_directories_expected=6
 $script:suite.header_directory_entries_including_roots=46
 $script:suite.pe_files_expected=326
 $script:suite.unresolved_delay_edges=91
 $script:suite.unresolved_forwarders=4
 $script:suite.source_pins_expected=$sourcePins.Count
 $pwshPath=(Get-Process -Id $PID).Path
 if([string]::IsNullOrWhiteSpace($pwshPath)){throw 'Current PowerShell image path unavailable'}
 $pwshDll=Join-Path $PSHOME 'pwsh.dll'
 $automationDll=Join-Path $PSHOME 'System.Management.Automation.dll'
 foreach($path in @($pwshPath,$pwshDll,$automationDll)){
  if(-not (Test-Path -LiteralPath $path -PathType Leaf)){throw "PowerShell runtime file missing: $path"}
 }
 $extraPaths=@(
  @{path=$pwshPath;kind='audit-runtime'},
  @{path=$pwshDll;kind='audit-runtime'},
  @{path=$automationDll;kind='audit-runtime'},
  @{path=$gateCopyPath;kind='private-policy-control'},
  @{path=$contractCopyPath;kind='private-q2c04b-contract'},
  @{path=$mappingCopyPath;kind='private-q2c04a-mapping'},
  @{path=$auditCopyPath;kind='private-acl-audit-source'},
  @{path=$probeSource;kind='protected-launch-probe'},
  @{path=$probeCopyPath;kind='private-probe-copy'},
  @{path=$workflowCopyPath;kind='private-workflow-source'},
  @{path=$sourceCopyPath;kind='private-source-archive'},
  @{path=$artifactPath;kind='private-q2c02-evidence'},
  @{path=$artifactEvidenceCopy;kind='preserved-q2c02-evidence'},
  @{path=$sourceEvidenceCopy;kind='preserved-legacy-source-archive'}
 )
 foreach($extra in $extraPaths){
  $item=Get-Item -LiteralPath $extra.path -Force
  if($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "Audit tool/input path rejected: $($extra.path)"}
  $hash=(Get-FileHash -LiteralPath $extra.path -Algorithm SHA256).Hash.ToLowerInvariant()
  Add-ManifestFile ([IO.Path]::GetFullPath($extra.path)) ([string]$extra.kind) ([long]$item.Length) $hash
 }
 $manifest=[ordered]@{
  status='CLANG_ACL_AUDIT_PATH_PROJECTION_ONLY_NOT_RUNTIME_ADMISSION'
  image_os='win22';image_version='20261207.389.1';runner_arch='X64'
  execution_gate_open=$false;runtime_module_admission='NOT_AUTHORIZED'
  inventory_archive_sha256=$nestedSha;header_inventory_sha256=$headerSha;pe_inventory_sha256=$peSha
  compiler=$candidate.compiler;compiler_sha256=$candidate.compiler_sha256
  files=$script:manifestFiles.ToArray()
  schema=[ordered]@{path=[string]$schema.path;size=[long]$schema.size;sha256=[string]$schema.sha256}
  source_pins=$sourcePins
  fixed_path_closure_expected=4431
  header_roots=$headerRoots.Count;header_files=4033;header_directories=46;pe_files=326
  unresolved_delay_edges=91;unresolved_forwarders=4
  checkout_workspace_excluded=$true
  checkout_workspace_root=[IO.Path]::GetFullPath($RepoRoot)
  checkout_workspace_parent=[IO.Path]::GetDirectoryName([IO.Path]::GetFullPath($RepoRoot))
  protected_bootstrap_root=$privateRoot
  audit_scope='Exact ACL path coverage for pinned headers, directories, static PE candidates, schema, MSVC version metadata, source pins and protected private copies of all audit controls, launch code and evidence. Both the repository checkout and its runner workspace parent are excluded because neither is a runtime path; no runtime module admission.'
 }
 Save-Json $manifestPath $manifest
 $script:suite.inventory_watch_ms=$script:inventoryWatch.ElapsedMilliseconds
 $script:suite.inventory_bytes_hashed=$script:bytesHashed
 $script:suite.manifest_entries=$script:manifestFiles.Count
 $script:suite.header_root_results=@(foreach($root in $headerRoots){Verify-HeaderRoot $root})
 $script:suite.header_files_verified=0
 $script:suite.header_subdirectories_verified=0
 foreach($rootResult in $script:suite.header_root_results){
  $script:suite.header_files_verified += [int]$rootResult['files']
  $script:suite.header_subdirectories_verified += [int]$rootResult['directories']
 }
 if($script:suite.header_files_verified -ne 4033 -or $script:suite.header_subdirectories_verified -ne 40){throw 'Verified header namespace aggregate mismatch'}
 $script:suite.header_root_directories_verified=$headerRoots.Count
 $script:suite.header_directory_entries_verified=$script:suite.header_subdirectories_verified+$headerRoots.Count
 foreach($file in $pe.files){Test-FilePin ([string]$file.path) ([long]$file.size) ([string]$file.sha256)}
 Test-FilePin $clPath $clSize $clSha
 Test-FilePin ([string]$schema.path) ([long]$schema.size) ([string]$schema.sha256)
 foreach($name in $sourcePins.Keys){$entryName='source/'+$name;Test-FilePin (Join-Path $sourceDir $name) ([long]$sourceZip[$entryName].Length) $sourcePins[$name]}
 foreach($extra in $extraPaths){$item=Get-Item -LiteralPath $extra.path -Force;Test-FilePin $extra.path ([long]$item.Length) ((Get-FileHash -LiteralPath $extra.path -Algorithm SHA256).Hash.ToLowerInvariant())}
 foreach($path in @($auditCopyPath,$probeCopyPath)){$item=Get-Item -LiteralPath $path -Force;Test-FilePin $path ([long]$item.Length) ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant())}
 if($script:inventoryWatch.Elapsed.TotalSeconds -ge 120){throw 'Shared inventory/hash deadline'}
 $script:suite.inventory_watch_ms=$script:inventoryWatch.ElapsedMilliseconds
 $script:suite.bytes_hashed=$script:bytesHashed
 $script:suite.manifest_git_blob_sha1=Get-GitBlobSha1 ([IO.File]::ReadAllBytes($manifestPath))
 $expected=Build-ExpectedPathSet $manifest $manifestPath $sourceDir $outputDir $workDir $tempDir $evidenceDir $bootstrapDir
 Test-NoCheckoutPaths $expected $RepoRoot
 $script:suite.workspace_checkout_paths_in_acl=0
 $script:suite.checkout_workspace_parent_excluded=$true
 $script:suite.protected_bootstrap_root=$privateRoot
 $expectedArray=[string[]]@($expected)
 [Array]::Sort($expectedArray,[StringComparer]::OrdinalIgnoreCase)
 $expectedText=($expectedArray -join [Environment]::NewLine)+[Environment]::NewLine
 $expectedHash=Get-Sha256Bytes ([Text.Encoding]::UTF8.GetBytes($expectedText))
 Save-Json $expectedPathFile ([ordered]@{status='EXPECTED_PATH_SET';count=$expected.Count;sha256=$expectedHash;paths=$expectedArray})
 Save-Json $prepareReceipt ([ordered]@{status='PREPARED';fixed_path_closure=4431;expected_audit_paths=$expected.Count;expected_paths_sha256=$expectedHash;manifest_entries=$script:manifestFiles.Count;private_tree_entry_count=@(Get-ChildItem -LiteralPath $privateRoot -Recurse -Force).Count})
 $fixtureCount=Run-FixtureTests
 Save-Json $fixtureReceiptPath ([ordered]@{status='PASS';count=$fixtureCount;passed=$script:fixtureResults.ToArray();scope='Synthetic path/journal/ACL receipt fixtures only; actual ACL evidence is separately collected below.'})
 $script:suite.expected_audit_paths=$expected.Count
 $script:suite.expected_paths_sha256=$expectedHash
 $script:suite.fixture_tests=$fixtureCount
 Assert-GlobalBudget
 $auditCopy=Join-Path $bootstrapDir 'acl_inheritance_audit_v450.ps1'
 & $auditCopy -ManifestPath $manifestPath -SourceDir $sourceDir -OutputDir $outputDir -WorkDir $workDir -TempDir $tempDir -EvidenceDir $evidenceDir -BootstrapDir $bootstrapDir -ReceiptPath $auditReceiptPath
 if(-not (Test-Path -LiteralPath $auditReceiptPath -PathType Leaf) -or -not (Test-Path -LiteralPath $journal -PathType Leaf)){throw 'V450 ACL audit receipt/journal missing'}
 $auditReceipt=Get-Content -LiteralPath $auditReceiptPath -Raw | ConvertFrom-Json -AsHashtable
 Test-AuditReceipt $auditReceipt $expected.Count
 $journalRows=@(Get-Content -LiteralPath $journal | ForEach-Object {if(-not [string]::IsNullOrWhiteSpace($_)){ConvertFrom-Json -InputObject $_ -AsHashtable}})
 Test-JournalData $journalRows $expected ([int]$auditReceipt.paths_checked)
 $afterExpected=Build-ExpectedPathSet $manifest $manifestPath $sourceDir $outputDir $workDir $tempDir $evidenceDir $bootstrapDir
 if($afterExpected.Count -ne $expected.Count){throw 'Private path set changed during ACL audit'}
 foreach($path in $expected){if(-not $afterExpected.Contains($path)){throw "Private path disappeared during ACL audit: $path"}}
 Assert-GlobalBudget
 $script:suite.status='Q2C04B_READ_ONLY_ACL_AUDIT_PASS_NOT_EXECUTION_AUTHORITY'
 $script:suite.acl_audit_status=$auditReceipt.status
 $script:suite.acl_paths_expected=$expected.Count
 $script:suite.acl_paths_journaled=$journalRows.Count
 $script:suite.acl_paths_verified=$auditReceipt.paths_checked
 $script:suite.acl_elapsed_ms=$auditReceipt.elapsed_ms
 $script:suite.root_acl_exception_pass=$auditReceipt.root_exception_matches
 $script:suite.workspace_acl_exception_pass=$auditReceipt.workspace_exception_matches
 $script:suite.untrusted_writable_aces=$auditReceipt.untrusted_writable_ace_count
 $script:suite.untrusted_owners=$auditReceipt.untrusted_owner_count
 $script:suite.new_private_directories_created=3
 $script:suite.compiler_executed=$false;$script:suite.link_executed=$false;$script:suite.native_executed=$false
 $script:suite.compile_authority_used=$false;$script:suite.execution_gate_open=$false
 $script:suite.runtime_module_admission='NOT_AUTHORIZED';$script:suite.acl_policy_changed=$false
 Save-Json $coverageReceiptPath ([ordered]@{
  status='EXACT_ACL_PATH_COVERAGE_PASS_NOT_RUNTIME_ADMISSION'
  fixed_inventory_entries=4406;fixed_path_closure=4431
  header_files=4033;header_directories=46;pe_candidates=326;source_pins=3
  expected_audit_paths=$expected.Count;journal_rows=$journalRows.Count;paths_checked=$auditReceipt.paths_checked
  workspace_checkout_paths_in_acl=0
  checkout_workspace_parent_excluded=$true
  protected_bootstrap_root=$privateRoot
  expected_paths_sha256=$expectedHash
  audit_receipt_sha256=(Get-FileHash -LiteralPath $auditReceiptPath -Algorithm SHA256).Hash.ToLowerInvariant()
  journal_sha256=(Get-FileHash -LiteralPath $journal -Algorithm SHA256).Hash.ToLowerInvariant()
  untrusted_writable_aces=0;untrusted_owners=0
  existing_acl_mutations=$false;new_private_directories_created=3
  compiler_executed=$false;link_executed=$false;native_executed=$false
  execution_gate_open=$false;runtime_module_admission='NOT_AUTHORIZED'
 })
}catch{
 $script:suite.status='FAIL'
 $script:suite.error=$_.Exception.Message
 throw
}finally{
 $script:suite.elapsed_ms=$script:totalWatch.ElapsedMilliseconds
 if(Test-Path -LiteralPath $evidenceDir -PathType Container){
  try{Save-Json $suitePath $script:suite}catch{Write-Host ('Suite receipt write failed: '+$_.Exception.Message)}
  try{
   $hashRows=@(Get-ChildItem -LiteralPath $evidenceDir -File -Force | Where-Object {$_.FullName -ne $hashesPath} | Sort-Object Name | ForEach-Object {
    [ordered]@{path=$_.Name;bytes=$_.Length;sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}
   })
   Save-Json $hashesPath $hashRows
  }catch{Write-Host ('Evidence hash manifest write failed: '+$_.Exception.Message)}
 }
}
