param([Parameter(Mandatory=$true)][string]$EvidenceRoot)
$ErrorActionPreference='Stop'
$root=$null
$exitCode=90
$results=[System.Collections.Generic.List[object]]::new()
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
namespace V382R5Win32Audit {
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
  public static Dictionary<string,object> Operate(string root,string path,string operation) {
   string full=Path.GetFullPath(path), prefix=Path.GetFullPath(root).TrimEnd('\\')+"\\";
   if(!full.StartsWith(prefix,StringComparison.OrdinalIgnoreCase))throw new InvalidOperationException("Outside fixture root");
   Dictionary<string,object> result=new Dictionary<string,object>{{"path",full},{"operation",operation}};
   try {
    using(WindowsImpersonationContext context=WindowsIdentity.Impersonate(restrictedToken)) {
     if(operation=="APPEND")File.AppendAllText(full,"mutation");
     else if(operation=="DELETE")File.Delete(full);
     else if(operation=="CREATE") {using(FileStream fs=new FileStream(full,FileMode.CreateNew,FileAccess.Write)){fs.WriteByte(65);}}
     else if(operation=="RENAME"){string dst=full+".renamed";File.Move(full,dst);}
     else throw new InvalidOperationException("Unexpected operation");
    }
    result["status"]="ALLOW";
   } catch(UnauthorizedAccessException ex){result["status"]="DENY";result["error"]=ex.Message;result["hresult"]=ex.HResult;}
     catch(IOException ex){result["status"]=(ex.HResult==unchecked((int)0x80070005))?"DENY":"ERROR";result["error"]=ex.Message;result["hresult"]=ex.HResult;}
   return result;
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
function Set-FixtureAcl([string]$Path,[bool]$Directory,[bool]$Writable){
  $sddl=if($Directory){
    if($Writable){'O:BAG:BAD:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;0x1301bf;;;AU)'}
    else{'O:BAG:BAD:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;0x1200a9;;;AU)'}
  }else{
    if($Writable){'O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;0x1301bf;;;AU)'}
    else{'O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;0x1200a9;;;AU)'}
  }
  $acl=if($Directory){New-Object System.Security.AccessControl.DirectorySecurity}else{New-Object System.Security.AccessControl.FileSecurity}
  $acl.SetSecurityDescriptorSddlForm($sddl)
  Set-Acl -LiteralPath $Path -AclObject $acl
}
function Test-Operation([string]$Name,[string]$Path,[string]$Operation,[string]$Expected){
  $parent=Split-Path -Parent $Path
  $parentInfo=[V382R5Win32Audit.Native]::Inspect($parent)
  $exists=Test-Path -LiteralPath $Path
  $before=if($exists){[V382R5Win32Audit.Native]::Inspect($Path)}else{$null}
  $hashBefore=if($exists){(Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash}else{$null}
  if($parentInfo.status -ne 'OK' -or -not $parentInfo.accessCheckComplete -or ($exists -and ($before.status -ne 'OK' -or -not $before.accessCheckComplete))){throw "Inspect failed: $Name"}
  $actual=[V382R5Win32Audit.Native]::Operate($root,$Path,$Operation)
  $afterExists=Test-Path -LiteralPath $Path
  $renamed=Test-Path -LiteralPath ($Path+'.renamed')
  $hashAfter=if($afterExists){(Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash}else{$null}
  $effect=if($Operation -eq 'APPEND'){if($Expected -eq 'ALLOW'){$afterExists -and $hashBefore -ne $hashAfter}else{$afterExists -and $hashBefore -eq $hashAfter}}elseif($Operation -eq 'DELETE'){if($Expected -eq 'ALLOW'){-not $afterExists}else{$afterExists -and $hashBefore -eq $hashAfter}}elseif($Operation -eq 'CREATE'){if($Expected -eq 'ALLOW'){$afterExists}else{-not $afterExists}}else{if($Expected -eq 'ALLOW'){-not $afterExists -and $renamed}else{$afterExists -and -not $renamed -and $hashBefore -eq $hashAfter}}
  $pass=($actual.status -eq $Expected) -and $effect
  $results.Add([ordered]@{name=$Name;expected=$Expected;actual=$actual;pass=$pass;effectVerified=$effect;before=$before;parent=$parentInfo;hashBefore=$hashBefore;hashAfter=$hashAfter;existsAfter=$afterExists;renamedExists=$renamed})
  Write-Host "$Name expected=$Expected actual=$($actual.status) effect=$effect"
}
try{
  if($env:OS -ne 'Windows_NT' -or $env:GITHUB_ACTIONS -ne 'true'){throw 'CI Windows only'}
  New-Item -ItemType Directory -Force -Path $EvidenceRoot|Out-Null
  Add-Type -TypeDefinition $nativeSource -Language CSharp -ReferencedAssemblies @('System.dll','System.Core.dll','System.Security.dll')
  [V382R5Win32Audit.Native]::Initialize()
  $root=Join-Path $env:RUNNER_TEMP ('V382R5-fixture-'+[Guid]::NewGuid().ToString('N'))
  New-Item -ItemType Directory -Path $root|Out-Null
  Set-FixtureAcl $root $true $false
  $runtime=Join-Path $root 'runtime'
  $evidence=Join-Path $root 'evidence'
  $unsafe=Join-Path $root 'unsafe-parent'
  foreach($d in @($runtime,$evidence,$unsafe)){New-Item -ItemType Directory -Path $d|Out-Null}
  Set-FixtureAcl $runtime $true $false
  Set-FixtureAcl $evidence $true $true
  Set-FixtureAcl $unsafe $true $true
  # FILE_DELETE_CHILD is deliberately granted on this negative-control parent.
  $a=New-Object System.Security.AccessControl.DirectorySecurity
  $a.SetSecurityDescriptorSddlForm('O:BAG:BAD:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;0x1301ff;;;AU)')
  Set-Acl -LiteralPath $unsafe -AclObject $a
  foreach($d in @($runtime,$evidence,$unsafe)){
    foreach($n in @('append.txt','delete.txt','rename.txt')){
      $p=Join-Path $d $n
      [IO.File]::WriteAllText($p,'fixture only')
      Set-FixtureAcl $p $false ($d -eq $evidence)
    }
  }
  $rootInfo=[V382R5Win32Audit.Native]::Inspect($root)
  $ancestors=@()
  $p=Split-Path -Parent $root
  while($p){$ancestors+= [V382R5Win32Audit.Native]::Inspect($p);$next=Split-Path -Parent $p;if($next -eq $p){break};$p=$next}
  Test-Operation 'protected_append' (Join-Path $runtime 'append.txt') 'APPEND' 'DENY'
  Test-Operation 'protected_delete' (Join-Path $runtime 'delete.txt') 'DELETE' 'DENY'
  Test-Operation 'protected_rename' (Join-Path $runtime 'rename.txt') 'RENAME' 'DENY'
  Test-Operation 'protected_create' (Join-Path $runtime 'new.txt') 'CREATE' 'DENY'
  Test-Operation 'evidence_append' (Join-Path $evidence 'append.txt') 'APPEND' 'ALLOW'
  Test-Operation 'evidence_delete' (Join-Path $evidence 'delete.txt') 'DELETE' 'ALLOW'
  Test-Operation 'evidence_create' (Join-Path $evidence 'new.txt') 'CREATE' 'ALLOW'
  Test-Operation 'unsafe_parent_protected_append' (Join-Path $unsafe 'append.txt') 'APPEND' 'DENY'
  Test-Operation 'unsafe_parent_protected_delete' (Join-Path $unsafe 'delete.txt') 'DELETE' 'ALLOW'
  Test-Operation 'unsafe_parent_protected_rename' (Join-Path $unsafe 'rename.txt') 'RENAME' 'ALLOW'
  $pass=@($results|Where-Object {$_.pass}).Count
  $summary=[ordered]@{schema='V382R5_FIXTURE_ISOLATION/1';githubSha=$env:GITHUB_SHA;runId=$env:GITHUB_RUN_ID;token=[V382R5Win32Audit.Native]::TokenEvidence;root=$rootInfo;ancestors=$ancestors;tests=@($results.ToArray());pass=$pass;total=$results.Count;productionAclChanges=0;calendarRuns=0;nativeEngineRuns=0;soakRuns=0;scope='Disposable fixture ACLs only. Filtered same-account token, not a separate user. Ancestors observed, not protected. No production admission.'}
  $summary|ConvertTo-Json -Depth 24|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'summary.json') -Encoding UTF8
  $exitCode=if($pass -eq 10 -and $results.Count -eq 10){0}else{10}
}catch{
  $_.Exception.ToString()|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'fatal.txt') -Encoding UTF8
  Write-Host $_.Exception.ToString()
}finally{
  try{[V382R5Win32Audit.Native]::Close()}catch{}
  $cleanup='NOT_CREATED'
  if($root){
    try{if((Split-Path -Parent $root) -ne $env:RUNNER_TEMP -or (Split-Path -Leaf $root) -notmatch '^V382R5-fixture-[0-9a-f]{32}$'){throw 'cleanup guard'};Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction Stop;$cleanup=if(Test-Path -LiteralPath $root){'FAILED'}else{'PASS'}}catch{$cleanup='FAILED';$exitCode=91}
  }
  $cleanup|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'cleanup.txt') -Encoding ASCII
  $results.ToArray()|ConvertTo-Json -Depth 24|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'operations.json') -Encoding UTF8
  $lines=@(Get-ChildItem -LiteralPath $EvidenceRoot -File|Sort-Object Name|ForEach-Object {"$((Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant())  $($_.Name)"})
  $lines|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'SHA256SUMS.txt') -Encoding ASCII
}
exit $exitCode
