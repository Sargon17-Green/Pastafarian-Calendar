param([Parameter(Mandatory=$true)][string]$EvidenceRoot)
$ErrorActionPreference='Stop'
$username=$null;$password=$null;$userCreated=$false;$userCleanup='NOT_CREATED';$exitCode=90
$probes=[System.Collections.Generic.List[object]]::new()
$objects=[System.Collections.Generic.List[object]]::new()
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
namespace V382R8Win32Audit {
 public static class Native {
    const uint READ_CONTROL=0x00020000, FILE_READ_ATTRIBUTES=0x00000080;
  const uint SHARE_READ=1, SHARE_WRITE=2, SHARE_DELETE=4, OPEN_EXISTING=3;
  const uint BACKUP_SEMANTICS=0x02000000, OPEN_REPARSE=0x00200000;
  const uint ATTR_DIRECTORY=0x10, ATTR_REPARSE=0x400;
  const uint OWNER_INFO=1, GROUP_INFO=2, DACL_INFO=4;
  const int FILE_ATTRIBUTE_TAG_INFO_CLASS=9, SE_FILE_OBJECT=1;
  const uint TOKEN_QUERY=8, TOKEN_DUPLICATE=2, TOKEN_IMPERSONATE=4;
  static IntPtr accessToken=IntPtr.Zero, restrictedToken=IntPtr.Zero, standardUserToken=IntPtr.Zero;
  public static Dictionary<string,object> TokenEvidence, StandardUserEvidence;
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
  [DllImport("advapi32.dll",CharSet=CharSet.Unicode,SetLastError=true)] static extern bool LogonUserW(string user,string domain,string password,int logonType,int provider,out IntPtr token);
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
  public static void InitializeStandardUser(string username,string password) {
   int[] types={2,4,3}; string[] names={"INTERACTIVE","BATCH","NETWORK"};
   List<string> failures=new List<string>(); IntPtr primary=IntPtr.Zero,duplicate=IntPtr.Zero; int used=0; string usedName=null;
   for(int i=0;i<types.Length;i++){
    if(LogonUserW(username,".",password,types[i],0,out primary)){used=types[i];usedName=names[i];break;}
    failures.Add(names[i]+":"+Marshal.GetLastWin32Error());
   }
   if(primary==IntPtr.Zero)throw new InvalidOperationException("LogonUser failed: "+String.Join(",",failures));
   try {
    if(!DuplicateTokenEx(primary,TOKEN_QUERY|TOKEN_IMPERSONATE|TOKEN_DUPLICATE,IntPtr.Zero,2,2,out duplicate))
     throw new Win32Exception(Marshal.GetLastWin32Error(),"DuplicateTokenEx standard user");
    standardUserToken=duplicate;duplicate=IntPtr.Zero;
   } finally {CloseHandle(primary);if(duplicate!=IntPtr.Zero)CloseHandle(duplicate);}
   bool admin=Member(standardUserToken,"S-1-5-32-544");
   bool auth=Member(standardUserToken,"S-1-5-11");
   bool users=Member(standardUserToken,"S-1-5-32-545");
   Dictionary<string,uint> groups=Groups(standardUserToken);
   WindowsIdentity identity=new WindowsIdentity(standardUserToken);
   string sid;
   try {sid=identity.User.Value;} finally {identity.Dispose();}
   if(admin||!auth||!users)throw new InvalidOperationException("Standard-user token group assertions failed");
   StandardUserEvidence=new Dictionary<string,object>{{"userName",username},{"userSid",sid},{"logonType",usedName},{"logonTypeNumber",used},
    {"administratorsMember",admin},{"authenticatedUsersMember",auth},{"usersGroupMember",users},{"groups",groups},
    {"separateLocalAccount",true},{"passwordRecorded",false}};
  }
  public static Dictionary<string,object> ProbeOpen(string path,uint desiredAccess,bool directory) {
   Dictionary<string,object> result=new Dictionary<string,object>{{"path",path},{"requestedMask","0x"+desiredAccess.ToString("X8")},{"directory",directory}};
   SafeFileHandle h=null;
   try {
    using(WindowsImpersonationContext context=WindowsIdentity.Impersonate(standardUserToken)) {
     h=CreateFileW(ExtendedPath(path),desiredAccess,SHARE_READ|SHARE_WRITE|SHARE_DELETE,IntPtr.Zero,OPEN_EXISTING,
       (directory?BACKUP_SEMANTICS:0)|OPEN_REPARSE,IntPtr.Zero);
     if(h==null||h.IsInvalid) {
      int e=Marshal.GetLastWin32Error();result["status"]=e==5?"DENY":"ERROR";result["win32Error"]=e;
      result["error"]=new Win32Exception(e).Message;
     } else {
      BY_HANDLE_FILE_INFORMATION info;
      if(!GetFileInformationByHandle(h,out info)){int e=Marshal.GetLastWin32Error();result["status"]="ERROR";result["win32Error"]=e;}
      else {bool reparse=(info.FileAttributes&ATTR_REPARSE)!=0;result["status"]=reparse?"REPARSE_POINT_HANDLE_OPENED":"ALLOW";result["isReparsePoint"]=reparse;result["fileAttributes"]=((FileAttributes)info.FileAttributes).ToString();}
     }
    }
   } finally {if(h!=null)h.Dispose();}
   return result;
  }
  public static void Close() { if(standardUserToken!=IntPtr.Zero){CloseHandle(standardUserToken);standardUserToken=IntPtr.Zero;} if(restrictedToken!=IntPtr.Zero){CloseHandle(restrictedToken);restrictedToken=IntPtr.Zero;} if(accessToken!=IntPtr.Zero){CloseHandle(accessToken);accessToken=IntPtr.Zero;} }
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
     Dictionary<string,object> rights=CheckRights(sd,dir,accessToken), restrictedRights=CheckRights(sd,dir,restrictedToken), standardRights=CheckRights(sd,dir,standardUserToken); bool accessOk=true;
     foreach(object v in new List<object>(rights.Values).Concat(restrictedRights.Values).Concat(standardRights.Values)){Dictionary<string,object> one=v as Dictionary<string,object>;if(one!=null&&Convert.ToString(one["status"]).StartsWith("ERROR_",StringComparison.Ordinal))accessOk=false;}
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
     row["currentTokenDaclAccessCheck"]=rights; row["restrictedTokenDaclAccessCheck"]=restrictedRights; row["standardUserDaclAccessCheck"]=standardRights; row["reviewRequired"]=reasons.Count>0; row["reviewReasons"]=reasons;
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
function Get-Sha([string]$Path){(Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()}
function Add-DirectoryChain([string]$Leaf,[string]$StopAt){
  $current=[IO.Path]::GetFullPath($Leaf)
  while($current){
    if(Test-Path -LiteralPath $current -PathType Container){$script:directories.Add($current)}
    if($current.TrimEnd('\') -ieq $StopAt.TrimEnd('\')){break}
    $parent=Split-Path -Parent $current
    if(-not $parent -or $parent -eq $current){break}
    $current=$parent
  }
}
function Probe-Object([string]$Path,[bool]$Directory){
  $info=[V382R8Win32Audit.Native]::Inspect($Path)
  $entry=[ordered]@{path=$Path;kind=if($Directory){'DIRECTORY'}else{'FILE'};inspectStatus=$info.status;accessCheckComplete=$info.accessCheckComplete;securityDescriptorSha256=$info.securityDescriptorSha256;ownerSid=$info.ownerSid;groupSid=$info.groupSid;daclPresent=$info.daclPresent;daclAceCount=$info.daclAceCount;daclProtected=$info.daclProtected;daclAutoInherited=$info.daclAutoInherited;sddlOwnerGroupDacl=$info.sddlOwnerGroupDacl;daclAcesOrdered=$info.daclAcesOrdered;standardUserAccessCheck=$info.standardUserDaclAccessCheck}
  if($info.status -ne 'OK' -or -not $info.accessCheckComplete){$entry['probeStatus']='INSPECT_INCOMPLETE';$objects.Add($entry);return}
  $rights=if($Directory){
    @(
      @{name='FILE_ADD_FILE';mask=[uint32]0x00000002;category='CREATE'},
      @{name='FILE_ADD_SUBDIRECTORY';mask=[uint32]0x00000004;category='CREATE'},
      @{name='FILE_DELETE_CHILD';mask=[uint32]0x00000040;category='DELETE'},
      @{name='WRITE_DAC';mask=[uint32]0x00040000;category='ACL'},
      @{name='WRITE_OWNER';mask=[uint32]0x00080000;category='OWNER'}
    )
  }else{
    @(
      @{name='FILE_WRITE_DATA';mask=[uint32]0x00000002;category='WRITE'},
      @{name='FILE_APPEND_DATA';mask=[uint32]0x00000004;category='WRITE'},
      @{name='DELETE';mask=[uint32]0x00010000;category='DELETE'},
      @{name='WRITE_DAC';mask=[uint32]0x00040000;category='ACL'},
      @{name='WRITE_OWNER';mask=[uint32]0x00080000;category='OWNER'}
    )
  }
  foreach($r in $rights){
    $actual=[V382R8Win32Audit.Native]::ProbeOpen($Path,$r.mask,$Directory)
    $predicted=$info.standardUserDaclAccessCheck[$r.name].status
    $match=if($actual.status -eq 'ALLOW'){$predicted -eq 'ALLOW'}elseif($actual.status -eq 'DENY'){$predicted -eq 'DENY'}else{$null}
    $probes.Add([ordered]@{path=$Path;kind=$entry.kind;right=$r.name;category=$r.category;accessCheck=$predicted;openHandleResult=$actual;predictionMatched=$match})
  }
  $objects.Add($entry)
}
try{
  if($env:OS -ne 'Windows_NT' -or $env:GITHUB_ACTIONS -ne 'true'){throw 'Windows GitHub Actions only'}
  New-Item -ItemType Directory -Force -Path $EvidenceRoot|Out-Null
  Add-Type -TypeDefinition $nativeSource -Language CSharp -ReferencedAssemblies @('System.dll','System.Core.dll','System.Security.dll')
  [V382R8Win32Audit.Native]::Initialize()
  $username='v382r8_'+[Guid]::NewGuid().ToString('N').Substring(0,12)
  $alphabet='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@#$%&*'
  $randomBytes=New-Object byte[] 10;$rng=[Security.Cryptography.RandomNumberGenerator]::Create()
  try{$rng.GetBytes($randomBytes)}finally{$rng.Dispose()}
  $password='Aa1!'+(-join ($randomBytes|ForEach-Object {$alphabet[$_ % $alphabet.Length]}))
  $createOutput=& net.exe user $username $password /add /expires:never
  if($LASTEXITCODE -ne 0){throw "Local standard-user creation failed: $($createOutput -join ' ')"}
  $userCreated=$true
  $usersOutput=& net.exe localgroup Users
  if(-not ($usersOutput -match [regex]::Escape($username))){
    $addOutput=& net.exe localgroup Users $username /add
    if($LASTEXITCODE -ne 0){throw "Adding local user to Users failed: $($addOutput -join ' ')"}
  }
  [V382R8Win32Audit.Native]::InitializeStandardUser($username,$password)
  $password=$null
  $pyExe=(Get-Command python.exe -ErrorAction Stop).Source
  $pyRoot=Split-Path -Parent $pyExe
  $javaHome=$env:JAVA_HOME
  if(-not $javaHome -or -not (Test-Path -LiteralPath $javaHome -PathType Container)){throw 'JAVA_HOME missing'}
  $toolCacheRoot=$env:RUNNER_TOOL_CACHE
  if(-not $toolCacheRoot -or -not (Test-Path -LiteralPath $toolCacheRoot -PathType Container)){throw 'RUNNER_TOOL_CACHE missing'}
  $script:directories=[System.Collections.Generic.List[string]]::new()
  Add-DirectoryChain $pyRoot $toolCacheRoot
  Add-DirectoryChain (Join-Path $javaHome 'bin\server') $toolCacheRoot
  $dirs=@($directories|Sort-Object -Unique)
  $filePaths=@(
    @{name='python.exe';path=$pyExe},
    @{name='python3.dll';path=(Join-Path $pyRoot 'python3.dll')},
    @{name='python312.dll';path=(Join-Path $pyRoot 'python312.dll')},
    @{name='pythonw.exe';path=(Join-Path $pyRoot 'pythonw.exe')},
    @{name='java.exe';path=(Join-Path $javaHome 'bin\java.exe')},
    @{name='javac.exe';path=(Join-Path $javaHome 'bin\javac.exe')},
    @{name='jli.dll';path=(Join-Path $javaHome 'bin\jli.dll')},
    @{name='jvm.dll';path=(Join-Path $javaHome 'bin\server\jvm.dll')},
    @{name='java.dll';path=(Join-Path $javaHome 'bin\java.dll')}
  )
  $fileEvidence=[System.Collections.Generic.List[object]]::new()
  foreach($f in $filePaths){
    if(-not (Test-Path -LiteralPath $f.path -PathType Leaf)){if($f.name -in @('pythonw.exe','java.dll')){continue};throw "Required installed runtime file missing: $($f.path)"}
    $item=Get-Item -LiteralPath $f.path -Force
    if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "Runtime file is reparse point: $($f.path)"}
    $hash=Get-Sha $f.path
    $fileEvidence.Add([ordered]@{name=$f.name;path=$f.path;length=$item.Length;attributes=$item.Attributes.ToString();sha256Before=$hash;fileVersion=[Diagnostics.FileVersionInfo]::GetVersionInfo($f.path).FileVersion})
  }
  foreach($d in $dirs){Probe-Object $d $true}
  foreach($f in $fileEvidence){Probe-Object $f.path $false}
  foreach($f in $fileEvidence){
    $after=Get-Sha $f.path;$f['sha256After']=$after;$f['unchanged']=($after -eq $f.sha256Before)
    if($after -ne $f.sha256Before){throw "Runtime source hash changed during read-only probing: $($f.path)"}
  }
  $allowedWrite=@($probes|Where-Object {$_.category -in @('WRITE','CREATE') -and $_.openHandleResult.status -eq 'ALLOW'})
  $allowedDelete=@($probes|Where-Object {$_.category -eq 'DELETE' -and $_.openHandleResult.status -eq 'ALLOW'})
  $allowedAcl=@($probes|Where-Object {$_.category -in @('ACL','OWNER') -and $_.openHandleResult.status -eq 'ALLOW'})
  $matches=@($probes|Where-Object {$null -ne $_.predictionMatched -and $_.predictionMatched}).Count
  $mismatches=@($probes|Where-Object {$null -ne $_.predictionMatched -and -not $_.predictionMatched}).Count
  $errors=@($probes|Where-Object {$_.openHandleResult.status -eq 'ERROR'}).Count
  $summary=[ordered]@{
    schema='V382R8_INSTALLED_RUNTIME_STANDARD_USER_OPEN_PROBE/1';githubSha=$env:GITHUB_SHA;runId=$env:GITHUB_RUN_ID
    standardUser=[V382R8Win32Audit.Native]::StandardUserEvidence
    pythonRoot=$pyRoot;javaHome=$javaHome;toolCacheRoot=$toolCacheRoot
    directoriesInspected=$dirs.Count;runtimeFilesInspected=$fileEvidence.Count
    openHandleProbes=$probes.Count;predictionMatches=$matches;predictionMismatches=$mismatches;openErrors=$errors
    standardUserWriteOrCreateAllows=$allowedWrite.Count;standardUserDeleteAllows=$allowedDelete.Count;standardUserAclOrOwnerAllows=$allowedAcl.Count
    allowedWriteCreate=$allowedWrite;allowedDelete=$allowedDelete;allowedAclOwner=$allowedAcl
    productionAclChanges=0;productionFileChanges=0;calendarRuns=0;pythonRuntimeExecutions=0;javaRuntimeExecutions=0;calendarNativeEngineRuns=0;soakRuns=0
    scope='Read-only CreateFileW access probes on installed Python/JDK files and their directory ancestors using a distinct local non-admin account. Handles closed immediately; no writes, deletes, renames, ACL changes, or runtime execution.'
  }
  $summary|ConvertTo-Json -Depth 28|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'summary.json') -Encoding UTF8
  $objects|ConvertTo-Json -Depth 28|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'objects.json') -Encoding UTF8
  $probes|ConvertTo-Json -Depth 28|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'open-probes.json') -Encoding UTF8
  $fileEvidence|ConvertTo-Json -Depth 12|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'runtime-file-hashes.json') -Encoding UTF8
  $exitCode=if($objects.Count -gt 0 -and $fileEvidence.Count -ge 7 -and $probes.Count -gt 0 -and $errors -eq 0 -and $mismatches -eq 0 -and @($fileEvidence|Where-Object {-not $_.unchanged}).Count -eq 0){0}else{10}
}catch{
  $_.Exception.ToString()|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'fatal.txt') -Encoding UTF8
  Write-Host $_.Exception.ToString()
}finally{
  try{[V382R8Win32Audit.Native]::Close()}catch{}
  if($userCreated){
    try{& net.exe user $username /delete|Out-Null;if($LASTEXITCODE -ne 0){throw 'net user /delete failed'};$userCleanup='PASS'}catch{$userCleanup='FAILED';$exitCode=93}
  }
  $password=$null
  ([ordered]@{localUserCleanup=$userCleanup;localUserName=$username})|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'cleanup.json') -Encoding UTF8
  $manifest=@(Get-ChildItem -LiteralPath $EvidenceRoot -File|Where-Object {$_.Name -ne 'SHA256SUMS.txt'}|Sort-Object Name|ForEach-Object {"$((Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant())  $($_.Name)"})
  $manifest|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'SHA256SUMS.txt') -Encoding ASCII
  if(Test-Path -LiteralPath (Join-Path $EvidenceRoot 'summary.json')){
    try{Compress-Archive -Path (Join-Path $EvidenceRoot '*') -DestinationPath (Join-Path $EvidenceRoot 'V382R8-evidence.zip') -Force;$z=Get-FileHash -LiteralPath (Join-Path $EvidenceRoot 'V382R8-evidence.zip') -Algorithm SHA256;($z.Hash.ToLowerInvariant()+'  V382R8-evidence.zip')|Set-Content -LiteralPath (Join-Path $EvidenceRoot 'V382R8-evidence.zip.sha256') -Encoding ASCII}catch{$exitCode=92}
  }
}
exit $exitCode
