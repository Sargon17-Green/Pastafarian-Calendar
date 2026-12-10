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
$auditScript=Join-Path $PSScriptRoot 'acl_inheritance_audit_v450.ps1'
$auditReceipt=Join-Path $EvidenceDir 'acl_audit_v450.json'
$audit=$null
try{
 if(-not (Test-Path -LiteralPath $auditScript -PathType Leaf)){throw 'V450 ACL audit script missing'}
 & $auditScript -ManifestPath $ManifestPath -SourceDir $SourceDir -OutputDir $OutputDir -WorkDir $WorkDir -TempDir $TempDir -EvidenceDir $EvidenceDir -BootstrapDir $PSScriptRoot -ReceiptPath $auditReceipt
 if(-not (Test-Path -LiteralPath $auditReceipt -PathType Leaf)){throw 'V450 ACL audit receipt missing'}
 $audit=Get-Content -LiteralPath $auditReceipt -Raw | ConvertFrom-Json
 if($audit.status -ne 'ACL_AUDIT_PASS_WITH_EXACT_ROOT_AND_WORKSPACE_EXCEPTIONS' -or $audit.paths_checked -lt 5499 -or $audit.root_hash_matches -ne $true -or $audit.root_exception_matches -ne $true -or $audit.exact_root_ace_count -ne 2 -or $audit.inherited_root_ace_copy_count -ne 0 -or $audit.workspace_exception_matches -ne $true -or $audit.workspace_safe_ace_count -ne 6 -or $audit.private_directory_protected_count -ne 3 -or $audit.untrusted_writable_ace_count -ne 0 -or $audit.untrusted_owner_count -ne 0){throw 'V450 ACL evidence rejected'}
 $auditHash=(Get-FileHash -LiteralPath $auditReceipt -Algorithm SHA256).Hash.ToLowerInvariant()
 [ordered]@{
  status='ACL_PREFLIGHT_PASS'
  untrusted_write_aces=[int]$audit.untrusted_writable_ace_count
  paths_checked=[int]$audit.paths_checked
  untrusted_owner_count=[int]$audit.untrusted_owner_count
  root_hash_matches=$audit.root_hash_matches
  root_exception_matches=$audit.root_exception_matches
  exact_root_ace_count=[int]$audit.exact_root_ace_count
  inherited_root_ace_copy_count=[int]$audit.inherited_root_ace_copy_count
  workspace_exception_matches=$audit.workspace_exception_matches
  workspace_safe_ace_count=[int]$audit.workspace_safe_ace_count
  private_directory_protected_count=[int]$audit.private_directory_protected_count
  audit_receipt='acl_audit_v450.json'
  audit_receipt_sha256=$auditHash
  scope='Exact V450 ACL audit; C root and D workspace exceptions are accepted only with exact pinned SDDL/DACL, owner and ACE constraints. No ACL mutation.'
 } | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $ReceiptPath -Encoding utf8
}catch{
 $failure=$_.Exception.Message
 if(Test-Path -LiteralPath $auditReceipt -PathType Leaf){try{$audit=Get-Content -LiteralPath $auditReceipt -Raw | ConvertFrom-Json}catch{$audit=$null}}
 $writeCount=if($null -ne $audit){[int]$audit.untrusted_writable_ace_count}else{-1}
 $ownerCount=if($null -ne $audit){[int]$audit.untrusted_owner_count}else{-1}
 $pathCount=if($null -ne $audit){[int]$audit.paths_checked}else{0}
 [ordered]@{
  status='ACL_PREFLIGHT_REJECTED'
  untrusted_write_aces=$writeCount
  untrusted_owner_count=$ownerCount
  paths_checked=$pathCount
  audit_receipt='acl_audit_v450.json'
  error=$failure
  scope='Rejected by exact V450 ACL audit; compiler must not launch.'
 } | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $ReceiptPath -Encoding utf8
 throw $failure
}
