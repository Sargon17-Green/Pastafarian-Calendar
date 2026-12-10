param(
 [Parameter(Mandatory=$true)][string]$ManifestPath,
 [Parameter(Mandatory=$true)][string]$SourceDir,
 [Parameter(Mandatory=$true)][string]$OutputDir,
 [Parameter(Mandatory=$true)][string]$WorkDir,
 [Parameter(Mandatory=$true)][string]$TempDir,
 [Parameter(Mandatory=$true)][string]$EvidenceDir,
 [Parameter(Mandatory=$true)][string]$ReceiptPath
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$sw=[Diagnostics.Stopwatch]::StartNew()
$deadline=150
$manifest=Get-Content -LiteralPath $ManifestPath -Raw | ConvertFrom-Json -AsHashtable
$identity=[Security.Principal.WindowsIdentity]::GetCurrent()
$currentSid=$identity.User.Value
$trustedOwner=@($currentSid,'S-1-5-18','S-1-5-32-544','S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464')
$trustedWrite=@($trustedOwner+'S-1-3-0')
$writeMask=[uint64]0x00000002 -bor [uint64]0x00000004 -bor [uint64]0x00000010 -bor [uint64]0x00000040 -bor [uint64]0x00000100 -bor [uint64]0x00010000 -bor [uint64]0x00040000 -bor [uint64]0x00080000 -bor [uint64]0x10000000 -bor [uint64]0x40000000
$paths=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
function Add-PathAndParents([string]$value){
 $p=[IO.Path]::GetFullPath($value)
 while($p -and $p -ne [IO.Path]::GetPathRoot($p)){
  [void]$paths.Add($p)
  $next=[IO.Path]::GetDirectoryName($p)
  if(-not $next -or $next -eq $p){break}
  $p=$next
 }
 if($p){[void]$paths.Add($p)}
}
foreach($x in $manifest.files){Add-PathAndParents $x.path}
Add-PathAndParents $manifest.schema.path
foreach($n in $manifest.source_pins.Keys){Add-PathAndParents (Join-Path $SourceDir $n)}
Add-PathAndParents $ManifestPath
foreach($p in @($SourceDir,$OutputDir,$WorkDir,$TempDir,$EvidenceDir)){Add-PathAndParents $p}
$bad=[Collections.Generic.List[object]]::new()
$rootAces=[Collections.Generic.List[object]]::new()
$workspaceAcls=[Collections.Generic.List[object]]::new()
$rootCopies=[Collections.Generic.List[object]]::new()
$ownersBad=[Collections.Generic.List[object]]::new()
$badCount=0;$rootCopiesCount=0;$ownerBadCount=0
$rootHash=$null;$rootOwner=$null;$rootHashMatches=$false
$rootPath=[IO.Path]::GetPathRoot('C:\')
$journal=Join-Path $EvidenceDir 'acl_audit_progress.jsonl'
$swriter=[IO.StreamWriter]::new($journal,$false,[Text.UTF8Encoding]::new($false))
try{
 $ordered=@($paths | Sort-Object)
 $index=0
 foreach($p in $ordered){
  $index++
  if($sw.Elapsed.TotalSeconds -ge $deadline){throw 'ACL audit deadline'}
  $swriter.WriteLine((ConvertTo-Json -Compress -InputObject ([ordered]@{path=$p;index=$index;elapsed_ms=$sw.ElapsedMilliseconds})))
  if(($index % 100) -eq 0){$swriter.Flush()}
  $item=Get-Item -LiteralPath $p -Force
  if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "ACL path is reparse point: $p"}
  $acl=Get-Acl -LiteralPath $p
  $owner=$acl.GetOwner([Security.Principal.SecurityIdentifier]).Value
  if($p -in @('D:\','D:\a','D:\a\_temp')){
   $wSections=[Security.AccessControl.AccessControlSections]::Owner -bor [Security.AccessControl.AccessControlSections]::Group -bor [Security.AccessControl.AccessControlSections]::Access
   $wSddl=$acl.GetSecurityDescriptorSddlForm($wSections)
   $wHash=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($wSddl))).ToLowerInvariant()
   $wAces=@($acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]) | ForEach-Object {
    $wr=[int32]$_.FileSystemRights
    $wm=[BitConverter]::ToUInt32([BitConverter]::GetBytes($wr),0)
    [ordered]@{sid=$_.IdentityReference.Value;type=[string]$_.AccessControlType;rights=[string]$_.FileSystemRights;mask_hex=('0x{0:X8}' -f $wm);inherited=$_.IsInherited;inheritance_flags=[string]$_.InheritanceFlags;propagation_flags=[string]$_.PropagationFlags}
   })
   $workspaceAcls.Add([ordered]@{path=$p;owner_sid=$owner;sddl=$wSddl;sddl_sha256=$wHash;aces=$wAces})
  }
  if($p -eq $rootPath){
   $rootOwner=$owner
   $sections=[Security.AccessControl.AccessControlSections]::Owner -bor [Security.AccessControl.AccessControlSections]::Group -bor [Security.AccessControl.AccessControlSections]::Access
   $sddl=$acl.GetSecurityDescriptorSddlForm($sections)
   $rootHash=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($sddl))).ToLowerInvariant()
   $rootHashMatches=($rootHash -eq '999c2eed17859fd121bddda19208fd0c066db52e04381878eacf87655a3363a8')
  }
  if($owner -notin $trustedOwner){$ownerBadCount++;if($ownersBad.Count -lt 250){$ownersBad.Add([ordered]@{path=$p;owner_sid=$owner})}}
  foreach($rule in $acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])){
   if($rule.AccessControlType -ne [Security.AccessControl.AccessControlType]::Allow){continue}
   $sid=$rule.IdentityReference.Value
   $rights=[int32]$rule.FileSystemRights
   $mask=[BitConverter]::ToUInt32([BitConverter]::GetBytes($rights),0)
   $inherit=[string]$rule.InheritanceFlags
   $prop=[string]$rule.PropagationFlags
   $row=[ordered]@{path=$p;sid=$sid;rights=[string]$rule.FileSystemRights;mask_hex=('0x{0:X8}' -f $mask);inherited=$rule.IsInherited;inheritance_flags=$inherit;propagation_flags=$prop}
   $isRoot=$p -eq $rootPath
   $exactRootAce=$false
   if($isRoot -and $rootHashMatches -and $sid -eq 'S-1-5-11' -and -not $rule.IsInherited){
    if(('0x{0:X8}' -f $mask) -eq '0x00000004' -and $inherit -eq 'None' -and $prop -eq 'None'){$exactRootAce=$true}
    if(('0x{0:X8}' -f $mask) -eq '0xE0010000' -and $inherit -eq 'ContainerInherit, ObjectInherit' -and $prop -eq 'InheritOnly'){$exactRootAce=$true}
   }
   if($exactRootAce){$rootAces.Add($row);continue}
   if(-not $isRoot -and $sid -eq 'S-1-5-11' -and ('0x{0:X8}' -f $mask) -eq '0xE0010000'){
    $rootCopiesCount++;if($rootCopies.Count -lt 250){$rootCopies.Add($row)}
   }
   if((([uint64]$mask -band $writeMask) -ne 0) -and $sid -notin $trustedWrite){
    $badCount++;if($bad.Count -lt 250){$bad.Add($row)}
   }
  }
 }
 $swriter.Flush()
} finally {$swriter.Dispose()}
$rootExceptionMatches=$rootHashMatches -and $rootOwner -in $trustedOwner -and $rootAces.Count -eq 2
$status=if($rootExceptionMatches -and $badCount -eq 0 -and $ownerBadCount -eq 0){'ACL_AUDIT_PASS_WITH_EXACT_ROOT_EXCEPTION'}else{'ACL_AUDIT_REJECTED'}
$receipt=[ordered]@{
 status=$status
 elapsed_ms=$sw.ElapsedMilliseconds
 paths_checked=$paths.Count
 root_path=$rootPath
 root_owner_sid=$rootOwner
 root_sddl_sha256=$rootHash
 expected_root_sddl_sha256='999c2eed17859fd121bddda19208fd0c066db52e04381878eacf87655a3363a8'
 root_hash_matches=$rootHashMatches
 exact_root_ace_count=$rootAces.Count
 exact_root_aces=$rootAces.ToArray()
 workspace_ancestor_acls=$workspaceAcls.ToArray()
 inherited_root_ace_copy_count=$rootCopiesCount
 inherited_root_ace_copies_sample=$rootCopies.ToArray()
 untrusted_writable_ace_count=$badCount
 untrusted_writable_aces_sample=$bad.ToArray()
 untrusted_owner_count=$ownerBadCount
 untrusted_owner_sample=$ownersBad.ToArray()
 owner_allowlist=$trustedOwner
 write_mask_hex=('0x{0:X16}' -f $writeMask)
 scope='All V430 pinned files, schema, source files, and their ancestor directories plus the exact V448 working/evidence paths. The C:\ root exception is accepted only if its exact SDDL and two ACE signatures match and no inherited or other untrusted writable ACE reaches any protected path. Read-only; no ACL mutation and no compiler launch.'
}
$receipt | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $ReceiptPath -Encoding utf8
if($sw.Elapsed.TotalSeconds -ge $deadline){throw 'ACL audit deadline'}
if($status -ne 'ACL_AUDIT_PASS_WITH_EXACT_ROOT_EXCEPTION'){throw "ACL audit rejected: $badCount untrusted writable ACEs; root copies $rootCopiesCount; owner count $ownerBadCount"}
