param([Parameter(Mandatory=$true)][string]$EvidenceRoot)
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$script:Schema='PC_ISSUE29_27_V382R4_WINDOWS_CI_ACL_DACL/1'
$script:MaxTotalObjects=12000
$script:MaxTotalSeconds=600
$script:MaxDepth=64
$script:MaxOutputBytes=536870912
$script:StartedUtc=[DateTime]::UtcNow
$script:Timer=[Diagnostics.Stopwatch]::StartNew()
$script:Records=[System.Collections.Hashtable]::new([StringComparer]::OrdinalIgnoreCase)
$script:Counts=@{OK=0;ERROR=0;PARTIAL=0;ENUMERATION_ERROR=0;ACCESSCHECK_ERROR=0;REVIEW_REQUIRED=0}
$script:Errors=[System.Collections.Generic.List[object]]::new()
$script:TargetResults=[System.Collections.Generic.List[object]]::new()
$script:LimitHit=$false
$script:StopReason=$null
$script:Writer=$null
$script:OutputDirectory=[IO.Path]::GetFullPath($EvidenceRoot)
$script:CurrentTargetCount=0
$script:CurrentTargetBudget=0
$script:CurrentTargetLimit=$false
$script:ReusedCount=0

$nativeSource=@'
using System;
using System.Collections;
using System.Collections.Generic;
using System.ComponentModel;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Principal;
using System.Security.Cryptography;
using System.Text;
using Microsoft.Win32.SafeHandles;
namespace V382R4Win32Audit {
 public static class Native {
  const uint READ_CONTROL=0x00020000, FILE_READ_ATTRIBUTES=0x00000080;
  const uint SHARE_READ=1, SHARE_WRITE=2, SHARE_DELETE=4, OPEN_EXISTING=3;
  const uint BACKUP_SEMANTICS=0x02000000, OPEN_REPARSE=0x00200000;
  const uint ATTR_DIRECTORY=0x10, ATTR_REPARSE=0x400;
  const uint OWNER_INFO=1, GROUP_INFO=2, DACL_INFO=4;
  const int FILE_ATTRIBUTE_TAG_INFO_CLASS=9, SE_FILE_OBJECT=1;
  const uint TOKEN_QUERY=8, TOKEN_DUPLICATE=2, TOKEN_IMPERSONATE=4;
  static IntPtr accessToken=IntPtr.Zero, restrictedToken=IntPtr.Zero;
  public static Dictionary<string,object> TokenEvidence;
  static string tokenSource="UNINITIALIZED";
  public static string TokenSource { get { return tokenSource; } }

  [StructLayout(LayoutKind.Sequential)] struct FILETIME_NATIVE { public uint Low; public uint High; }
  [StructLayout(LayoutKind.Sequential)] struct BY_HANDLE_FILE_INFORMATION {
   public uint FileAttributes; public FILETIME_NATIVE CreationTime; public FILETIME_NATIVE LastAccessTime;
   public FILETIME_NATIVE LastWriteTime; public uint VolumeSerialNumber; public uint FileSizeHigh;
   public uint FileSizeLow; public uint NumberOfLinks; public uint FileIndexHigh; public uint FileIndexLow;
  }
  [StructLayout(LayoutKind.Sequential)] struct FILE_ATTRIBUTE_TAG_INFO { public uint FileAttributes; public uint ReparseTag; }
  [StructLayout(LayoutKind.Sequential)] struct GENERIC_MAPPING { public uint GenericRead; public uint GenericWrite; public uint GenericExecute; public uint GenericAll; }

  [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)]
  static extern SafeFileHandle CreateFileW(string name,uint access,uint share,IntPtr sa,uint disposition,uint flags,IntPtr template);
  [DllImport("kernel32.dll",SetLastError=true)]
  static extern bool GetFileInformationByHandle(SafeFileHandle h,out BY_HANDLE_FILE_INFORMATION info);
  [DllImport("kernel32.dll",SetLastError=true)]
  static extern bool GetFileInformationByHandleEx(SafeFileHandle h,int cls,out FILE_ATTRIBUTE_TAG_INFO info,uint size);
  [DllImport("advapi32.dll",SetLastError=true)]
  static extern uint GetSecurityInfo(SafeFileHandle h,int type,uint info,out IntPtr owner,out IntPtr group,out IntPtr dacl,out IntPtr sacl,out IntPtr sd);
  [DllImport("advapi32.dll",SetLastError=true)] static extern uint GetSecurityDescriptorLength(IntPtr sd);
  [DllImport("kernel32.dll")] static extern IntPtr LocalFree(IntPtr p);
  [DllImport("kernel32.dll")] static extern IntPtr GetCurrentProcess();
  [DllImport("kernel32.dll")] static extern IntPtr GetCurrentThread();
  [DllImport("kernel32.dll",SetLastError=true)] static extern bool CloseHandle(IntPtr h);
  [DllImport("advapi32.dll",SetLastError=true)] static extern bool OpenProcessToken(IntPtr p,uint access,out IntPtr token);
  [DllImport("advapi32.dll",SetLastError=true)] static extern bool OpenThreadToken(IntPtr t,uint access,bool self,out IntPtr token);
  [DllImport("advapi32.dll",SetLastError=true)]
  static extern bool DuplicateTokenEx(IntPtr existing,uint access,IntPtr attrs,int level,int type,out IntPtr token);
  [DllImport("advapi32.dll",SetLastError=true)]
  static extern bool AccessCheck(IntPtr sd,IntPtr token,uint desired,ref GENERIC_MAPPING mapping,
    IntPtr privilegeSet,ref uint privilegeSetLength,out uint granted,out bool allowed);

  [StructLayout(LayoutKind.Sequential)] struct SID_AND_ATTRIBUTES { public IntPtr Sid; public uint Attributes; }
  [DllImport("advapi32.dll",SetLastError=true)]
  static extern bool CreateRestrictedToken(IntPtr existing,uint flags,uint disableCount,[In] SID_AND_ATTRIBUTES[] disable,uint deleteCount,IntPtr delete,uint restrictCount,IntPtr restrict,out IntPtr token);
  [DllImport("advapi32.dll",SetLastError=true)]
  static extern bool CheckTokenMembership(IntPtr token,IntPtr sid,out bool member);
  [DllImport("advapi32.dll",SetLastError=true)]
  static extern bool GetTokenInformation(IntPtr token,int cls,IntPtr buffer,uint len,out uint needed);
  static IntPtr SidPtr(string name) {
   SecurityIdentifier sid=new SecurityIdentifier(name); byte[] b=new byte[sid.BinaryLength]; sid.GetBinaryForm(b,0);
   IntPtr p=Marshal.AllocHGlobal(b.Length); Marshal.Copy(b,0,p,b.Length); return p;
  }
  static bool Member(IntPtr token,string name) {
   IntPtr p=SidPtr(name);
   try { bool yes; if(!CheckTokenMembership(token,p,out yes))throw new Win32Exception(Marshal.GetLastWin32Error(),"CheckTokenMembership");return yes; }
   finally {Marshal.FreeHGlobal(p);}
  }
  static Dictionary<string,uint> Groups(IntPtr token) {
   uint len; GetTokenInformation(token,2,IntPtr.Zero,0,out len);
   if(len==0||len>1048576)throw new InvalidOperationException("TokenGroups size");
   IntPtr p=Marshal.AllocHGlobal((int)len);
   try {
    if(!GetTokenInformation(token,2,p,len,out len))throw new Win32Exception(Marshal.GetLastWin32Error(),"TokenGroups");
    int n=Marshal.ReadInt32(p), stride=Marshal.SizeOf(typeof(SID_AND_ATTRIBUTES)); 
    if(n<0||IntPtr.Size+(long)n*stride>len)throw new InvalidOperationException("TokenGroups bounds");
    Dictionary<string,uint> d=new Dictionary<string,uint>();
    for(int i=0;i<n;i++){
     SID_AND_ATTRIBUTES a=(SID_AND_ATTRIBUTES)Marshal.PtrToStructure(IntPtr.Add(p,IntPtr.Size+i*stride),typeof(SID_AND_ATTRIBUTES));
     d.Add(new SecurityIdentifier(a.Sid).Value,a.Attributes);
    }
    return d;
   } finally {Marshal.FreeHGlobal(p);}
  }
  static string Control(IntPtr token,string sddl) {
   RawSecurityDescriptor sd=new RawSecurityDescriptor(sddl); byte[] b=new byte[sd.BinaryLength]; sd.GetBinaryForm(b,0);
   IntPtr p=Marshal.AllocHGlobal(b.Length);
   try {Marshal.Copy(b,0,p,b.Length);uint granted;int err;return AccessResult(p,2,out granted,out err,token);}
   finally{Marshal.FreeHGlobal(p);}
  }
  static void InitializeRestricted() {
   string admin="S-1-5-32-544",auth="S-1-5-11",localAdmin="S-1-5-114";
   SID_AND_ATTRIBUTES[] disable=new SID_AND_ATTRIBUTES[2];
   try {
    disable[0].Sid=SidPtr(admin);disable[1].Sid=SidPtr(localAdmin);
    if(!CreateRestrictedToken(accessToken,1,2,disable,0,IntPtr.Zero,0,IntPtr.Zero,out restrictedToken))
     throw new Win32Exception(Marshal.GetLastWin32Error(),"CreateRestrictedToken");
   } finally {foreach(SID_AND_ATTRIBUTES a in disable)if(a.Sid!=IntPtr.Zero)Marshal.FreeHGlobal(a.Sid);}
   Dictionary<string,uint> orig=Groups(accessToken), restricted=Groups(restrictedToken);
   bool a0=Member(accessToken,admin),a1=Member(restrictedToken,admin),u0=Member(accessToken,auth),u1=Member(restrictedToken,auth);
   if(!a0||a1||!u0||!u1||!restricted.ContainsKey(admin)||(restricted[admin]&0x10)==0||(restricted[admin]&0x4)!=0)
    throw new InvalidOperationException("Token group control failed");
   if(restricted.ContainsKey(localAdmin)&&((restricted[localAdmin]&0x10)==0||(restricted[localAdmin]&0x4)!=0))
    throw new InvalidOperationException("Local admin SID not deny-only");
   Dictionary<string,object> controls=new Dictionary<string,object>();
   string[] names={"ADMIN_ALLOW","AUTH_ALLOW","ADMIN_DENY_AUTH_ALLOW"};
   string[] sd={"O:SYG:SYD:(A;;0x2;;;BA)","O:SYG:SYD:(A;;0x2;;;AU)","O:SYG:SYD:(D;;0x2;;;BA)(A;;0x2;;;AU)"};
   string[] expectedOriginal={"ALLOW","ALLOW","DENY"},expectedRestricted={"DENY","ALLOW","DENY"};
   for(int i=0;i<names.Length;i++){
    string x=Control(accessToken,sd[i]),y=Control(restrictedToken,sd[i]);
    controls[names[i]]=new Dictionary<string,object>{{"sddl",sd[i]},{"original",x},{"restricted",y}};
    if(x!=expectedOriginal[i]||y!=expectedRestricted[i])throw new InvalidOperationException("Synthetic AccessCheck control failed: "+names[i]+" "+x+" "+y);
   }
   TokenEvidence=new Dictionary<string,object>{{"method","CreateRestrictedToken DISABLE_MAX_PRIVILEGE; BA and local-admin SID deny-only; no impersonation of filesystem operations"},
    {"originalAdminMember",a0},{"restrictedAdminMember",a1},{"originalAuthenticatedUsersMember",u0},{"restrictedAuthenticatedUsersMember",u1},
    {"originalGroups",orig},{"restrictedGroups",restricted},{"controls",controls},{"sameUserSid",true},
    {"scope","Filtered administrator token, not a distinct standard-user account; ownership and other groups remain."}};
  }
  public static void Initialize() {
   if(accessToken!=IntPtr.Zero) return;
   IntPtr source=IntPtr.Zero, duplicate=IntPtr.Zero;
   if(OpenThreadToken(GetCurrentThread(),TOKEN_QUERY|TOKEN_DUPLICATE,true,out source)) tokenSource="THREAD_IMPERSONATION_TOKEN";
   else {
    int e=Marshal.GetLastWin32Error();
    if(e!=1008) throw new Win32Exception(e,"OpenThreadToken failed");
    if(!OpenProcessToken(GetCurrentProcess(),TOKEN_QUERY|TOKEN_DUPLICATE,out source))
     throw new Win32Exception(Marshal.GetLastWin32Error(),"OpenProcessToken failed");
    tokenSource="PROCESS_PRIMARY_TOKEN";
   }
   try {
    if(!DuplicateTokenEx(source,TOKEN_QUERY|TOKEN_IMPERSONATE|TOKEN_DUPLICATE,IntPtr.Zero,2,2,out duplicate))
     throw new Win32Exception(Marshal.GetLastWin32Error(),"DuplicateTokenEx failed");
    accessToken=duplicate; duplicate=IntPtr.Zero; InitializeRestricted();
   } finally { if(source!=IntPtr.Zero) CloseHandle(source); if(duplicate!=IntPtr.Zero) CloseHandle(duplicate); }
  }
  public static void Close() { if(restrictedToken!=IntPtr.Zero){CloseHandle(restrictedToken);restrictedToken=IntPtr.Zero;} if(accessToken!=IntPtr.Zero){CloseHandle(accessToken);accessToken=IntPtr.Zero;} }
  static string ExtendedPath(string p) {
   if(p.StartsWith("\\\\?\\",StringComparison.Ordinal)) return p;
   if(p.StartsWith("\\\\",StringComparison.Ordinal)) return "\\\\?\\UNC\\"+p.Substring(2);
   return "\\\\?\\"+p;
  }
  static string Hex(byte[] b) { StringBuilder s=new StringBuilder(b.Length*2); foreach(byte x in b)s.Append(x.ToString("x2")); return s.ToString(); }
  static string AccessResult(IntPtr sd,uint mask,out uint granted,out int error,IntPtr token) {
   granted=0; error=0;
   GENERIC_MAPPING m=new GENERIC_MAPPING(); m.GenericRead=0x00120089; m.GenericWrite=0x00120116;
   m.GenericExecute=0x001200A0; m.GenericAll=0x001F01FF;
   uint size=8192; IntPtr buf=Marshal.AllocHGlobal((int)size);
   try {
    for(int i=0;i<size;i++) Marshal.WriteByte(buf,i,0);
    uint length=size; bool allowed;
    if(!AccessCheck(sd,token,mask,ref m,buf,ref length,out granted,out allowed)) {
     error=Marshal.GetLastWin32Error(); return "ERROR_"+error.ToString();
    }
    return allowed?"ALLOW":"DENY";
   } finally { Marshal.FreeHGlobal(buf); }
  }
  static Dictionary<string,object> CheckRights(IntPtr sd,bool dir,IntPtr token) {
   Dictionary<string,uint> masks=new Dictionary<string,uint>();
   masks["READ_CONTROL"]=0x00020000; masks["FILE_READ_ATTRIBUTES"]=0x00000080;
   masks[dir?"FILE_ADD_FILE":"FILE_WRITE_DATA"]=0x00000002;
   masks[dir?"FILE_ADD_SUBDIRECTORY":"FILE_APPEND_DATA"]=0x00000004;
   masks["FILE_WRITE_EA"]=0x00000010; masks["FILE_WRITE_ATTRIBUTES"]=0x00000100;
   masks["DELETE"]=0x00010000; masks["WRITE_DAC"]=0x00040000; masks["WRITE_OWNER"]=0x00080000;
   if(dir)masks["FILE_DELETE_CHILD"]=0x00000040;
   Dictionary<string,object> result=new Dictionary<string,object>();
   foreach(KeyValuePair<string,uint> item in masks) {
    uint granted; int error; string status=AccessResult(sd,item.Value,out granted,out error,token);
    result[item.Key]=new Dictionary<string,object>{{"requestedMask","0x"+item.Value.ToString("X8")},
      {"status",status},{"grantedMask","0x"+granted.ToString("X8")},{"win32Error",error}};
   }
   return result;
  }
  public static Dictionary<string,object> Inspect(string path) {
   Dictionary<string,object> row=new Dictionary<string,object>(); row["path"]=path; row["status"]="ERROR";
   SafeFileHandle h=CreateFileW(ExtendedPath(path),READ_CONTROL|FILE_READ_ATTRIBUTES,
    SHARE_READ|SHARE_WRITE|SHARE_DELETE,IntPtr.Zero,OPEN_EXISTING,BACKUP_SEMANTICS|OPEN_REPARSE,IntPtr.Zero);
   if(h==null||h.IsInvalid) {
    int e=Marshal.GetLastWin32Error(); row["stage"]="CreateFileW_OPEN_REPARSE_POINT";
    row["win32Error"]=e; row["error"]=new Win32Exception(e).Message; if(h!=null)h.Dispose(); return row;
   }
   try {
    BY_HANDLE_FILE_INFORMATION before;
    if(!GetFileInformationByHandle(h,out before)) {
     int e=Marshal.GetLastWin32Error(); row["stage"]="GetFileInformationByHandle";
     row["win32Error"]=e; row["error"]=new Win32Exception(e).Message; return row;
    }
    FILE_ATTRIBUTE_TAG_INFO tag; bool tagOk=GetFileInformationByHandleEx(h,FILE_ATTRIBUTE_TAG_INFO_CLASS,out tag,(uint)Marshal.SizeOf(typeof(FILE_ATTRIBUTE_TAG_INFO)));
    int tagError=tagOk?0:Marshal.GetLastWin32Error();
    bool dir=(before.FileAttributes&ATTR_DIRECTORY)!=0, reparse=(before.FileAttributes&ATTR_REPARSE)!=0;
    IntPtr owner,group,dacl,sacl,sd; owner=group=dacl=sacl=sd=IntPtr.Zero;
    uint sec=GetSecurityInfo(h,SE_FILE_OBJECT,OWNER_INFO|GROUP_INFO|DACL_INFO,out owner,out group,out dacl,out sacl,out sd);
    if(sec!=0||sd==IntPtr.Zero) {
     if(sd!=IntPtr.Zero)LocalFree(sd); row["stage"]="GetSecurityInfo_OWNER_GROUP_DACL";
     row["win32Error"]=(int)sec; row["error"]=new Win32Exception((int)sec).Message; return row;
    }
    try {
     uint len=GetSecurityDescriptorLength(sd); if(len==0||len>1048576){row["stage"]="GetSecurityDescriptorLength";row["error"]="Unexpected descriptor length";return row;}
     byte[] bytes=new byte[(int)len]; Marshal.Copy(sd,bytes,0,(int)len);
     RawSecurityDescriptor raw=new RawSecurityDescriptor(bytes,0);
     bool present=(raw.ControlFlags&ControlFlags.DiscretionaryAclPresent)!=0;
     bool nullDacl=present&&raw.DiscretionaryAcl==null; int aceCount=raw.DiscretionaryAcl==null?-1:raw.DiscretionaryAcl.Count;
     List<Dictionary<string,object>> aces=new List<Dictionary<string,object>>(); bool special=false;
     if(raw.DiscretionaryAcl!=null) for(int i=0;i<raw.DiscretionaryAcl.Count;i++) {
      GenericAce ace=raw.DiscretionaryAcl[i]; Dictionary<string,object> a=new Dictionary<string,object>();
      a["index"]=i; a["aceType"]=ace.AceType.ToString(); a["aceFlags"]=ace.AceFlags.ToString(); a["binaryLength"]=ace.BinaryLength;
      byte[] ab=new byte[ace.BinaryLength]; ace.GetBinaryForm(ab,0); a["binaryBase64"]=Convert.ToBase64String(ab);
      QualifiedAce qa=ace as QualifiedAce;
      if(ace is ObjectAce||(qa!=null&&qa.IsCallback)||qa==null)special=true;
      if(qa!=null){a["qualifier"]=qa.AceQualifier.ToString();a["accessMask"]="0x"+qa.AccessMask.ToString("X8");a["sid"]=qa.SecurityIdentifier==null?null:qa.SecurityIdentifier.Value;a["isCallback"]=qa.IsCallback;}
      else {a["qualifier"]=null;a["accessMask"]=null;a["sid"]=null;a["isCallback"]=null;}
      aces.Add(a);
     }
     BY_HANDLE_FILE_INFORMATION after; bool afterOk=GetFileInformationByHandle(h,out after);
     bool identityStable=afterOk&&before.VolumeSerialNumber==after.VolumeSerialNumber&&before.FileIndexHigh==after.FileIndexHigh&&before.FileIndexLow==after.FileIndexLow;
     bool attrsStable=afterOk&&before.FileAttributes==after.FileAttributes;
     IntPtr o2,g2,d2,s2,sd2; o2=g2=d2=s2=sd2=IntPtr.Zero;
     uint sec2=GetSecurityInfo(h,SE_FILE_OBJECT,OWNER_INFO|GROUP_INFO|DACL_INFO,out o2,out g2,out d2,out s2,out sd2);
     bool sdStable=false;
     try {
      if(sec2==0&&sd2!=IntPtr.Zero){uint len2=GetSecurityDescriptorLength(sd2);if(len2==len){byte[] b2=new byte[(int)len2];Marshal.Copy(sd2,b2,0,(int)len2);sdStable=StructuralComparisons.StructuralEqualityComparer.Equals(bytes,b2);}}
     } finally {if(sd2!=IntPtr.Zero)LocalFree(sd2);}
     Dictionary<string,object> rights=CheckRights(sd,dir,accessToken), restrictedRights=CheckRights(sd,dir,restrictedToken); bool accessOk=true;
     foreach(object v in new List<object>(rights.Values).Concat(restrictedRights.Values)){Dictionary<string,object> one=v as Dictionary<string,object>;if(one!=null&&Convert.ToString(one["status"]).StartsWith("ERROR_",StringComparison.Ordinal))accessOk=false;}
     List<string> reasons=new List<string>();
     if(!present)reasons.Add("DACL_NOT_PRESENT"); if(nullDacl)reasons.Add("NULL_DACL");
     if(present&&!nullDacl&&aceCount==0)reasons.Add("EMPTY_DACL"); if(special)reasons.Add("SPECIAL_OR_CALLBACK_ACE");
     if(!accessOk)reasons.Add("ACCESSCHECK_API_ERROR"); if(reparse)reasons.Add("REPARSE_POINT_NOT_FOLLOWED");
     if(reparse&&!tagOk)reasons.Add("REPARSE_TAG_UNAVAILABLE"); if(before.NumberOfLinks>1)reasons.Add("MULTIPLE_HARDLINKS");
     row["status"]=(identityStable&&attrsStable&&sdStable)?"OK":"PARTIAL";
     row["kind"]=dir?"DIRECTORY":"FILE"; row["fileAttributes"]=((FileAttributes)before.FileAttributes).ToString();
     row["isDirectory"]=dir; row["isReparsePoint"]=reparse; row["reparseTag"]=tagOk?(object)("0x"+tag.ReparseTag.ToString("X8")):null;
     row["reparseTagQueryError"]=tagError; row["volumeSerial"]=before.VolumeSerialNumber.ToString("X8");
     row["fileId"]=before.FileIndexHigh.ToString("X8")+before.FileIndexLow.ToString("X8"); row["hardLinkCount"]=before.NumberOfLinks;
     row["ownerSid"]=raw.Owner==null?null:raw.Owner.Value; row["groupSid"]=raw.Group==null?null:raw.Group.Value;
     row["daclPresent"]=present; row["daclIsNull"]=nullDacl; row["daclAceCount"]=aceCount;
     row["daclEmpty"]=present&&!nullDacl&&aceCount==0; row["controlFlags"]=raw.ControlFlags.ToString();
     row["daclProtected"]=(raw.ControlFlags&ControlFlags.DiscretionaryAclProtected)!=0;
     row["daclAutoInherited"]=(raw.ControlFlags&ControlFlags.DiscretionaryAclAutoInherited)!=0;
     row["sddlOwnerGroupDacl"]=raw.GetSddlForm(AccessControlSections.Owner|AccessControlSections.Group|AccessControlSections.Access);
     row["securityDescriptorSha256"]=Hex(SHA256.Create().ComputeHash(bytes)); row["daclAcesOrdered"]=aces;
     row["handleIdentityStableDuringRead"]=identityStable; row["handleAttributesStableDuringRead"]=attrsStable;
     row["securityDescriptorStableAcrossTwoReads"]=sdStable; row["accessCheckScope"]="CURRENT_PROCESS_TOKEN_DACL_ONLY_NOT_FULL_EFFECTIVE_ACCESS";
     row["accessCheckComplete"]=accessOk; row["accessCheckInterpretation"]=special?"REVIEW_REQUIRED_SPECIAL_OR_CALLBACK_ACE":"STANDARD_DACL_ACE_SET_ONLY";
     row["currentTokenDaclAccessCheck"]=rights; row["restrictedTokenDaclAccessCheck"]=restrictedRights; row["reviewRequired"]=reasons.Count>0; row["reviewReasons"]=reasons;
     if(!tagOk)row["warning"]="FileAttributeTagInfo query failed; reparse attribute bit still recorded";
     if(!identityStable||!attrsStable||!sdStable)row["warning"]="Same-handle before/after observations differed or failed";
    } catch(Exception ex) {row["stage"]="SECURITY_DESCRIPTOR_PARSE_OR_ACCESSCHECK";row["error"]=ex.GetType().FullName+": "+ex.Message;row["status"]="PARTIAL";}
    finally {if(sd!=IntPtr.Zero)LocalFree(sd);}
   } finally {h.Dispose();}
   return row;
  }
 }
}
'@

function Write-JsonLine {
 param([Parameter(Mandatory=$true)]$Value)
 $line=ConvertTo-Json -InputObject $Value -Depth 20 -Compress
 $script:Writer.WriteLine($line)
 if($script:Writer.BaseStream.Length -gt $script:MaxOutputBytes){$script:LimitHit=$true;$script:StopReason='MAX_OUTPUT_BYTES_REACHED'}
}
function Add-ErrorRecord {
 param([string]$Path,[string]$Stage,[string]$Message)
 $rec=[ordered]@{schema=$script:Schema;status='ENUMERATION_ERROR';path=$Path;stage=$Stage;error=$Message;timestampUtc=[DateTime]::UtcNow.ToString('o')}
 Write-JsonLine -Value $rec
 $script:Counts.ENUMERATION_ERROR++
 $script:Errors.Add([pscustomobject]$rec)|Out-Null
}
function Add-ObjectRecord {
 param([Parameter(Mandatory=$true)][string]$Path)
 $full=[IO.Path]::GetFullPath($Path)
 if($script:Records.ContainsKey($full)){$script:ReusedCount++;return ,$script:Records[$full]}
 if($script:LimitHit){return $null}
 if($script:CurrentTargetCount -ge $script:CurrentTargetBudget){$script:CurrentTargetLimit=$true;return $null}
 if($script:Records.Count -ge $script:MaxTotalObjects){$script:LimitHit=$true;$script:StopReason='MAX_TOTAL_OBJECTS_REACHED';return $null}
 if($script:Timer.Elapsed.TotalSeconds -ge $script:MaxTotalSeconds){$script:LimitHit=$true;$script:StopReason='MAX_TOTAL_RUNTIME_REACHED';return $null}
 $script:CurrentTargetCount++
 try{$rec=[V382R4Win32Audit.Native]::Inspect($full)}
 catch{$rec=[ordered]@{path=$full;status='ERROR';stage='POWERSHELL_NATIVE_CALL';error=$_.Exception.ToString()}}
 $rec['schema']=$script:Schema;$rec['observedUtc']=[DateTime]::UtcNow.ToString('o')
 $script:Records[$full]=$rec;Write-JsonLine -Value $rec
 $status=[string]$rec['status']
 if($script:Counts.ContainsKey($status)){$script:Counts[$status]++}else{$script:Counts.ERROR++}
 if($status -eq 'ERROR' -or $status -eq 'PARTIAL'){$script:Errors.Add([pscustomobject]@{path=$full;status=$status;stage=$rec['stage'];error=$rec['error']})|Out-Null}
 if($null -ne $rec['accessCheckComplete'] -and -not [bool]$rec['accessCheckComplete']){
  $script:Counts.ACCESSCHECK_ERROR++
  $script:Errors.Add([pscustomobject]@{path=$full;status='ACCESSCHECK_ERROR';reasons=$rec['reviewReasons']})|Out-Null
 }
 if([bool]$rec['reviewRequired']){$script:Counts.REVIEW_REQUIRED++}
 return ,$rec
}
function Get-ComponentChain {
 param([Parameter(Mandatory=$true)][string]$Path)
 $full=[IO.Path]::GetFullPath($Path);$root=[IO.Path]::GetPathRoot($full)
 if([string]::IsNullOrWhiteSpace($root)){throw "Cannot determine volume root: $Path"}
 $items=[System.Collections.Generic.List[string]]::new();$items.Add($root)
 $relative=$full.Substring($root.Length).TrimStart([char[]]@('\','/'))
 if($relative.Length -gt 0){$current=$root;foreach($part in $relative.Split([char[]]@('\','/'),[StringSplitOptions]::RemoveEmptyEntries)){$current=[IO.Path]::Combine($current,$part);$items.Add($current)}}
 return ,$items.ToArray()
}
function Capture-Target {
 param([Parameter(Mandatory=$true)]$Target)
 $watch=[Diagnostics.Stopwatch]::StartNew()
 $script:CurrentTargetCount=0;$script:CurrentTargetBudget=[int]$Target.MaxObjects
 $script:CurrentTargetLimit=$false;$script:ReusedCount=0
 $result=[ordered]@{name=$Target.Name;path=$Target.Path;mode=$Target.Mode;purpose=$Target.Purpose;maxObjects=$Target.MaxObjects;maxSeconds=$Target.MaxSeconds;status='PENDING';newObjects=0;reusedObjects=0;elapsedSeconds=0;stopReason=$null}
 try{
  $full=[IO.Path]::GetFullPath([string]$Target.Path)
  if($full.StartsWith('\\',[StringComparison]::Ordinal)){throw 'UNC/network targets are prohibited.'}
  $volume=[IO.Path]::GetPathRoot($full)
  if($full.TrimEnd([char[]]@('\','/')) -ieq $volume.TrimEnd([char[]]@('\','/'))){throw 'Volume-root target is prohibited.'}
  if(-not(Test-Path -LiteralPath $full)){throw 'TARGET_NOT_FOUND'}
  $chain=Get-ComponentChain -Path $full;$targetRecord=$null;$pathBlocked=$false
  for($i=0;$i -lt $chain.Count;$i++){
   if($watch.Elapsed.TotalSeconds -ge [int]$Target.MaxSeconds){$script:CurrentTargetLimit=$true;break}
   $component=$chain[$i];$componentRecord=Add-ObjectRecord -Path $component
   if($null -eq $componentRecord){$pathBlocked=$true;break}
   if([string]$componentRecord['status'] -ne 'OK'){
    Add-ErrorRecord -Path $full -Stage 'ANCESTOR_NOT_READABLE' -Message "Stopped at '$component' with status $($componentRecord['status'])."
    $pathBlocked=$true;break
   }
   if($i -lt ($chain.Count-1)){
    if([bool]$componentRecord['isReparsePoint']){Add-ErrorRecord -Path $full -Stage 'BLOCKED_ANCESTOR_REPARSE' -Message "Stopped below reparse component '$component'.";$pathBlocked=$true;break}
    if(-not [bool]$componentRecord['isDirectory']){Add-ErrorRecord -Path $full -Stage 'BLOCKED_NON_DIRECTORY_ANCESTOR' -Message "Ancestor '$component' is not a directory.";$pathBlocked=$true;break}
   }
   $targetRecord=$componentRecord
  }
  if(-not $pathBlocked -and -not $script:LimitHit -and -not $script:CurrentTargetLimit -and $null -ne $targetRecord -and [string]$targetRecord['status'] -eq 'OK'){
   if([string]$Target.Mode -eq 'RECURSIVE' -and [bool]$targetRecord['isDirectory'] -and -not [bool]$targetRecord['isReparsePoint']){
    $stack=[System.Collections.Generic.Stack[object]]::new()
    $stack.Push([pscustomobject]@{Path=$full;Depth=0;Record=$targetRecord})
    while($stack.Count -gt 0){
     if($script:CurrentTargetLimit -or $script:LimitHit){break}
     if($watch.Elapsed.TotalSeconds -ge [int]$Target.MaxSeconds){$script:CurrentTargetLimit=$true;break}
     $node=$stack.Pop();$rec=$node.Record
     if([string]$rec['status'] -ne 'OK' -or -not [bool]$rec['isDirectory'] -or [bool]$rec['isReparsePoint']){continue}
     if([int]$node.Depth -ge $script:MaxDepth){Add-ErrorRecord -Path ([string]$node.Path) -Stage 'MAX_DEPTH' -Message "Maximum depth $($script:MaxDepth) reached.";continue}
     try{
      foreach($child in [IO.Directory]::EnumerateFileSystemEntries([string]$node.Path)){
       if($script:CurrentTargetLimit -or $script:LimitHit){break}
       if($watch.Elapsed.TotalSeconds -ge [int]$Target.MaxSeconds){$script:CurrentTargetLimit=$true;break}
       $childPath=[IO.Path]::GetFullPath($child);$childRecord=Add-ObjectRecord -Path $childPath
       if($null -eq $childRecord){break}
       if([string]$childRecord['status'] -eq 'OK' -and [bool]$childRecord['isDirectory'] -and -not [bool]$childRecord['isReparsePoint']){
        $stack.Push([pscustomobject]@{Path=$childPath;Depth=([int]$node.Depth+1);Record=$childRecord})
       }
      }
     }catch{Add-ErrorRecord -Path ([string]$node.Path) -Stage 'ENUMERATE_DIRECTORY' -Message $_.Exception.ToString()}
    }
   }
   $result.status=if($script:CurrentTargetLimit){'PARTIAL_TARGET_BUDGET'}elseif($script:LimitHit){'PARTIAL_GLOBAL_LIMIT'}else{'COMPLETE'}
  }elseif($script:CurrentTargetLimit){$result.status='PARTIAL_TARGET_BUDGET'}
  elseif($script:LimitHit){$result.status='PARTIAL_GLOBAL_LIMIT'}
  else{$result.status='INCOMPLETE'}
 }catch{
  $message=$_.Exception.Message;$result.status=if($message -eq 'TARGET_NOT_FOUND'){'MISSING'}else{'ERROR'}
  Add-ErrorRecord -Path ([string]$Target.Path) -Stage 'TARGET_RESOLUTION' -Message $_.Exception.ToString()
 }
 $result.newObjects=$script:CurrentTargetCount;$result.reusedObjects=$script:ReusedCount
 $result.elapsedSeconds=[Math]::Round($watch.Elapsed.TotalSeconds,3)
 if($script:CurrentTargetLimit){$result.stopReason='PER_TARGET_BUDGET_OR_TIME'}elseif($script:LimitHit){$result.stopReason=$script:StopReason}
 $script:TargetResults.Add([pscustomobject]$result)|Out-Null
}

$exitCode=90;$transcriptStarted=$false
try{
 if($env:OS -ne 'Windows_NT'){throw 'This collector must run on Windows.'}
 if($PSVersionTable.PSVersion -lt [version]'5.1'){throw 'Windows PowerShell 5.1 or later is required.'}
 if(-not(Test-Path -LiteralPath $script:OutputDirectory -PathType Container)){New-Item -ItemType Directory -Path $script:OutputDirectory -Force|Out-Null}
 $logPath=Join-Path $script:OutputDirectory 'run.log'
 Start-Transcript -Path $logPath -Force|Out-Null;$transcriptStarted=$true
 Write-Host 'V382R4 — Windows CI ACL/DACL read-only collector' -ForegroundColor Green
 Write-Host 'No ACL changes, no file-content reads, no JVM/calendar/native/soak execution.'
 Write-Host "Evidence root: $script:OutputDirectory"
 $identity=[Security.Principal.WindowsIdentity]::GetCurrent()
 $principal=[Security.Principal.WindowsPrincipal]::new($identity)
 $isAdmin=$principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
 Write-Host "Identity: $($identity.Name); elevated Administrators role: $isAdmin"
 if(-not('V382R4Win32Audit.Native' -as [type])){
  Add-Type -TypeDefinition $nativeSource -Language CSharp -ReferencedAssemblies @('System.dll','System.Core.dll','System.Security.dll') -ErrorAction Stop
 }
 [V382R4Win32Audit.Native]::Initialize()
 [V382R4Win32Audit.Native]::TokenEvidence | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $script:OutputDirectory 'token-controls.json') -Encoding UTF8
 $repo=[IO.Path]::GetFullPath($env:GITHUB_WORKSPACE)
 $pyRoot=[IO.Path]::GetFullPath($env:V382R4_PYROOT)
 $pyExe=[IO.Path]::GetFullPath($env:V382R4_PYEXE)
 $javaHome=[IO.Path]::GetFullPath($env:JAVA_HOME)
 $javaExe=Join-Path $javaHome 'bin\java.exe';$javacExe=Join-Path $javaHome 'bin\javac.exe'
 $coord=Join-Path $repo 'coordinator';$out=$script:OutputDirectory
 $script:Writer=[IO.StreamWriter]::new((Join-Path $out 'objects.jsonl'),$false,[Text.UTF8Encoding]::new($false))
 $pythonLocationPath=$env:pythonLocation
 if([string]::IsNullOrWhiteSpace($pythonLocationPath)){$pythonLocationPath=$pyRoot}
 $targets=@(
  [pscustomobject]@{Name='PYTHON_RUNTIME_ROOT';Path=$pyRoot;Mode='RECURSIVE';MaxObjects=7500;MaxSeconds=300;Purpose='Python 3.12 runtime tree, matching V287 Windows setup-python.'},
  [pscustomobject]@{Name='PYTHON_EXECUTABLE';Path=$pyExe;Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Exact Python executable selected by setup-python.'},
  [pscustomobject]@{Name='PYTHON_LOCATION';Path=$pythonLocationPath;Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='setup-python location, falling back to sys.base_prefix when the environment variable is absent.'},
  [pscustomobject]@{Name='JAVA_HOME_RUNTIME_ROOT';Path=$javaHome;Mode='RECURSIVE';MaxObjects=2000;MaxSeconds=120;Purpose='Temurin 17 JDK tree, matching V287 Windows setup-java.'},
  [pscustomobject]@{Name='JAVA_EXECUTABLE';Path=$javaExe;Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Exact Java executable under JAVA_HOME.'},
  [pscustomobject]@{Name='JAVAC_EXECUTABLE';Path=$javacExe;Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Exact Java compiler executable under JAVA_HOME.'},
  [pscustomobject]@{Name='GITHUB_WORKSPACE';Path=$repo;Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='GitHub Actions workspace root.'},
  [pscustomobject]@{Name='RUNNER_TEMP';Path=$env:RUNNER_TEMP;Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='GitHub Actions temporary root.'},
  [pscustomobject]@{Name='COORDINATOR_ROOT';Path=$coord;Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Pinned coordinator checkout root.'},
  [pscustomobject]@{Name='COORDINATOR_RUNNER';Path=(Join-Path $coord 'soak\runner');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Coordinator runner source directory.'},
  [pscustomobject]@{Name='COORDINATOR_PYTHON_TRANSPORT';Path=(Join-Path $coord 'soak\runner\pilot_python_transport_v017.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Pinned V289 Python transport source; metadata only.'},
  [pscustomobject]@{Name='COORDINATOR_RECOVERY_STORE';Path=(Join-Path $coord 'soak\runner\recovery_store.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Pinned V289 recovery-store source; metadata only.'},
  [pscustomobject]@{Name='COORDINATOR_NATIVE_RECEIPT';Path=(Join-Path $coord 'soak\runner\native_execution_receipt_v038.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Pinned native receipt source; never imported or executed.'},
  [pscustomobject]@{Name='V287_DIRECTORY';Path=(Join-Path $repo 'qa\soak\pilot_v287');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V287 Windows runtime probe directory.'},
  [pscustomobject]@{Name='V287_RUNTIME_PROBE';Path=(Join-Path $repo 'qa\soak\pilot_v287\runtime_probe.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V287 runtime probe source; not executed.'},
  [pscustomobject]@{Name='V282_DIRECTORY';Path=(Join-Path $repo 'qa\soak\pilot_v282');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V282 process-observation directory.'},
  [pscustomobject]@{Name='V282_WIN_NON_KILLING';Path=(Join-Path $repo 'qa\soak\pilot_v282\win_non_killing.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V282 process helper source; not imported or executed.'},
  [pscustomobject]@{Name='V277_DIRECTORY';Path=(Join-Path $repo 'qa\soak\pilot_v277');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V277 native admission directory.'},
  [pscustomobject]@{Name='V277_NATIVE_PLAN';Path=(Join-Path $repo 'qa\soak\pilot_v277\native_plan.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V277 native gate source; not imported or executed.'},
  [pscustomobject]@{Name='V278_EVIDENCE_GATE';Path=(Join-Path $repo 'qa\soak\pilot_v278\evidence_gate.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V278 source-lock helper; not imported or executed.'},
  [pscustomobject]@{Name='V283_ANNUAL_STEP';Path=(Join-Path $repo 'qa\soak\pilot_v283\annual_step.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V283 annual planning source; not imported or executed.'},
  [pscustomobject]@{Name='V284_DETACHED_OWNER';Path=(Join-Path $repo 'qa\soak\pilot_v284\detached_owner.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V284 detached-owner source; not imported or executed.'},
  [pscustomobject]@{Name='V285_ATTEMPT_RECOVERY';Path=(Join-Path $repo 'qa\soak\pilot_v285\attempt_recovery.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V285 recovery audit source; not imported or executed.'},
  [pscustomobject]@{Name='V289_DIRECTORY';Path=(Join-Path $repo 'qa\soak\pilot_v289');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V289 annual-owner source directory.'},
  [pscustomobject]@{Name='V289_ANNUAL_OWNER';Path=(Join-Path $repo 'qa\soak\pilot_v289\annual_owner.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V289 owner/controller source; not imported or executed.'},
  [pscustomobject]@{Name='V289_OWNER_TEST';Path=(Join-Path $repo 'qa\soak\pilot_v289\test_annual_owner.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V289 fixture-only tests; not executed.'},
  [pscustomobject]@{Name='V272_ARCHIVE';Path=(Join-Path $repo 'qa\soak\archive\pilot-v053-v273\v272.zip');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Pinned archive metadata only; contents are not read.'},
  [pscustomobject]@{Name='PY_ORIGINAL_ROOT';Path=(Join-Path $repo 'py-original');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Pinned Python original-source checkout root.'},
  [pscustomobject]@{Name='PY_ORIGINAL_MARKER';Path=(Join-Path $repo 'py-original\tests\normative_reference.py');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Python source marker metadata only; contents are not read.'},
  [pscustomobject]@{Name='KT_ORIGINAL_ROOT';Path=(Join-Path $repo 'kt-original');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Pinned Kotlin original-source checkout root.'},
  [pscustomobject]@{Name='KT_ORIGINAL_EXACT_INT';Path=(Join-Path $repo 'kt-original\src\main\kotlin\pastafari\ExactInt.kt');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Kotlin source metadata only; contents are not read.'},
  [pscustomobject]@{Name='KT_ORIGINAL_MONSTER_BOOTSTRAP';Path=(Join-Path $repo 'kt-original\src\main\kotlin\pastafari\MonsterBootstrap.kt');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Kotlin source metadata only; contents are not read.'},
  [pscustomobject]@{Name='KT_ORIGINAL_YEAR5000_ENGINE';Path=(Join-Path $repo 'kt-original\src\main\kotlin\pastafari\ProductionGateYear5000Engine.kt');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Kotlin source metadata only; contents are not read.'},
  [pscustomobject]@{Name='EVIDENCE_ROOT';Path=(Join-Path $repo 'evidence');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Evidence output root.'},
  [pscustomobject]@{Name='V382R4_EVIDENCE_ROOT';Path=$out;Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='V382R4 evidence directory ACL.'},
  [pscustomobject]@{Name='PROBE_BUILD_DIRECTORY';Path=(Join-Path $out 'probe-build');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Reserved probe-build directory; no build performed.'},
  [pscustomobject]@{Name='PYTHON_PROBE_DIRECTORY';Path=(Join-Path $out 'python-probe');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Reserved Python evidence directory; no probe performed.'},
  [pscustomobject]@{Name='JVM_PROBE_DIRECTORY';Path=(Join-Path $out 'jvm-probe');Mode='EXACT';MaxObjects=32;MaxSeconds=30;Purpose='Reserved JVM evidence directory; no JVM started.'}
 )
 $manifest=@($targets|ForEach-Object{[ordered]@{name=$_.Name;path=$_.Path;mode=$_.Mode;maxObjects=$_.MaxObjects;maxSeconds=$_.MaxSeconds;purpose=$_.Purpose}})
 $manifest|ConvertTo-Json -Depth 8|Set-Content -LiteralPath (Join-Path $out 'targets.json') -Encoding UTF8
 foreach($target in $targets){
  if($script:LimitHit){break}
  Write-Host ("[TARGET] {0} [{1}] {2}" -f $target.Name,$target.Mode,$target.Path) -ForegroundColor Cyan
  Capture-Target -Target $target
 }
 $groups=@();if($identity.Groups){$groups=@($identity.Groups|ForEach-Object{$_.Value})}
 $reviewCount=[int]$script:Counts.REVIEW_REQUIRED
 $complete=(-not $script:LimitHit)-and($script:Errors.Count -eq 0)-and(@($script:TargetResults|Where-Object{$_.status -ne 'COMPLETE'}).Count -eq 0)-and($script:Counts.PARTIAL -eq 0)-and($script:Counts.ERROR -eq 0)-and($script:Counts.ACCESSCHECK_ERROR -eq 0)
 $status=if(-not $complete){'COMPLETE_WITH_ERRORS_OR_LIMITS'}elseif($reviewCount -gt 0){'COMPLETE_READONLY_REVIEW_REQUIRED'}else{'COMPLETE_READONLY'}
 $summary=[ordered]@{
  schema=$script:Schema;status=$status;collectionComplete=$complete
  startedUtc=$script:StartedUtc.ToString('o');completedUtc=[DateTime]::UtcNow.ToString('o');scanDurationSeconds=[Math]::Round($script:Timer.Elapsed.TotalSeconds,3)
  machineName=$env:COMPUTERNAME;osVersion=[Environment]::OSVersion.VersionString;powershellVersion=$PSVersionTable.PSVersion.ToString();processBitness=[IntPtr]::Size*8
  identityName=$identity.Name;identitySid=if($identity.User){$identity.User.Value}else{$null};identityGroupSids=$groups;elevatedAdministratorsRole=$isAdmin
  accessCheckScope='DACL_ONLY_FOR_DUPLICATED_CURRENT_THREAD_TOKEN_IF_PRESENT_ELSE_PROCESS_TOKEN; NOT FULL WINDOWS EFFECTIVE ACCESS; SACL/MIC NOT COLLECTED'
  accessCheckTokenSource=[V382R4Win32Audit.Native]::TokenSource; restrictedTokenEvidence=[V382R4Win32Audit.Native]::TokenEvidence
  githubRepository=$env:GITHUB_REPOSITORY;githubRef=$env:GITHUB_REF;githubSha=$env:GITHUB_SHA;githubRunId=$env:GITHUB_RUN_ID;githubRunAttempt=$env:GITHUB_RUN_ATTEMPT
  pythonRoot=$pyRoot;pythonExecutable=$pyExe;pythonLocationEnvironment=$env:pythonLocation;javaHome=$javaHome;javaExecutable=$javaExe;javacExecutable=$javacExe
  targets=@($script:TargetResults);counts=$script:Counts;uniquePathsInspectedOrAttempted=$script:Records.Count;errorCount=$script:Errors.Count
  limitHit=$script:LimitHit;stopReason=$script:StopReason;maxTotalObjects=$script:MaxTotalObjects;maxTotalSeconds=$script:MaxTotalSeconds;maxDepth=$script:MaxDepth;maxOutputBytes=$script:MaxOutputBytes
  aclModified=$false;sourceFilesModified=$false;fileContentsRead=$false;calendarJvmRuns=0;calendarNativeEngineRuns=0;soakRuns=0;calendarRuns=0
  evidenceClass='WINDOWS_CI_HOSTED_RUNNER_ONLY_NOT_USER_HOST_NOT_NATIVE_F'
  note='Read-only ACL/DACL evidence collection only. AccessCheck is DACL-only and is not authorization or admission to Native/Soak execution.'
  limitations=@(
   'SACL and Mandatory Integrity Control labels are not collected; this is not a complete Windows effective-access determination.',
   'Object-specific, callback, or unparsed ACEs are preserved and flagged for specialist review.',
   'Each first-seen path component is opened with OPEN_REPARSE_POINT; recursive enumeration is path-based, not an atomic handle-relative walk.',
   'Each security descriptor is read twice on the same handle; matching reads are an observation, not a lock against later changes.',
   'The process primary token is used unless the current PowerShell thread has an impersonation token; this is the hosted GitHub Actions runner identity, not the user local Windows identity.',
   'Only explicit workflow targets are inspected. No fixed-disk or broad user-profile search is performed.',
   'File contents are never read by this collector. Runtime setup and Git checkout occur before collection.'
  )
 }
 $script:Writer.Flush();$script:Writer.Dispose();$script:Writer=$null
 if($transcriptStarted){Stop-Transcript|Out-Null;$transcriptStarted=$false}
 $summary|ConvertTo-Json -Depth 16|Set-Content -LiteralPath (Join-Path $out 'summary.json') -Encoding UTF8
 $hashLines=[System.Collections.Generic.List[string]]::new()
 foreach($file in Get-ChildItem -LiteralPath $out -File|Sort-Object Name){
  if($file.Name -eq 'SHA256SUMS.txt'){continue}
  $hash=(Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
  $hashLines.Add("$hash  $($file.Name)")
 }
 [IO.File]::WriteAllLines((Join-Path $out 'SHA256SUMS.txt'),$hashLines,[Text.UTF8Encoding]::new($false))
 $zipPath=$out+'.zip'
 Compress-Archive -Path (Join-Path $out '*') -DestinationPath $zipPath -CompressionLevel Optimal -Force
 $zipHash=(Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash.ToLowerInvariant()
 [IO.File]::WriteAllText(($zipPath+'.sha256'),("$zipHash  "+[IO.Path]::GetFileName($zipPath)+[Environment]::NewLine),[Text.UTF8Encoding]::new($false))
 Write-Host "V382R4 status: $status" -ForegroundColor Green
 Write-Host "Evidence directory: $out"
 Write-Host "Evidence ZIP: $zipPath"
 Write-Host "Evidence ZIP SHA-256: $zipHash"
 $exitCode=if($complete){0}else{10}
}
catch{
 Write-Host ("FATAL: "+$_.Exception.ToString()) -ForegroundColor Red
 if($null -ne $script:Writer){try{$script:Writer.Flush();$script:Writer.Dispose()}catch{};$script:Writer=$null}
 if($transcriptStarted){try{Stop-Transcript|Out-Null}catch{};$transcriptStarted=$false}
 try{$fatal=[ordered]@{schema=$script:Schema;status='FATAL_WITH_PARTIAL_EVIDENCE';error=$_.Exception.ToString();completedUtc=[DateTime]::UtcNow.ToString('o');counts=$script:Counts;limitHit=$script:LimitHit;stopReason=$script:StopReason};$fatal|ConvertTo-Json -Depth 10|Set-Content -LiteralPath (Join-Path $script:OutputDirectory 'fatal.json') -Encoding UTF8}catch{}
 $exitCode=90
}
finally{try{[V382R4Win32Audit.Native]::Close()}catch{}}
exit $exitCode
