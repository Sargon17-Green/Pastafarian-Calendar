param(
  [Parameter(Mandatory=$true)][string]$MappingFile,
  [Parameter(Mandatory=$true)][string]$OutputDirectory
)
$ErrorActionPreference='Stop'
New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null

$mappingHash=(Get-FileHash -LiteralPath $MappingFile -Algorithm SHA256).Hash.ToLowerInvariant()
$mapping=@(Get-Content -LiteralPath $MappingFile -Raw -Encoding UTF8 | ConvertFrom-Json)
$contracts=@($mapping | ForEach-Object { [string]$_.contract })
if($contracts.Count -ne 43){throw "Expected exactly 43 source contracts, found $($contracts.Count)"}
if(@($contracts | Sort-Object -Unique).Count -ne 43){throw 'Duplicate source contract names'}

$nativeSource=@'
using System;
using System.Text;
using System.Runtime.InteropServices;
public static class ApiSetProbeNative {
  [DllImport("kernel32.dll", EntryPoint="LoadLibraryExW", CharSet=CharSet.Unicode, SetLastError=true)]
  public static extern IntPtr LoadLibraryExW(string name, IntPtr file, UInt32 flags);
  [DllImport("kernel32.dll", EntryPoint="GetProcAddress", CharSet=CharSet.Ansi, ExactSpelling=true, SetLastError=true)]
  public static extern IntPtr GetProcAddress(IntPtr module, string name);
  [DllImport("kernel32.dll", EntryPoint="GetModuleFileNameW", CharSet=CharSet.Unicode, SetLastError=true)]
  public static extern uint GetModuleFileNameW(IntPtr module, StringBuilder path, uint size);
  [DllImport("kernel32.dll", EntryPoint="FreeLibrary", SetLastError=true)]
  [return: MarshalAs(UnmanagedType.Bool)]
  public static extern bool FreeLibrary(IntPtr module);
  [UnmanagedFunctionPointer(CallingConvention.Winapi, CharSet=CharSet.Ansi)]
  [return: MarshalAs(UnmanagedType.Bool)]
  public delegate bool IsApiSetImplementedDelegate([MarshalAs(UnmanagedType.LPStr)] string contractName);
  [UnmanagedFunctionPointer(CallingConvention.Winapi, CharSet=CharSet.Ansi)]
  public delegate int GetApiSetModuleBaseNameDelegate(
    [MarshalAs(UnmanagedType.LPStr)] string contractName,
    UInt32 bufferLength,
    [MarshalAs(UnmanagedType.LPWStr)] StringBuilder moduleBaseName,
    out UInt32 actualNameLength);
  public sealed class BaseNameResult {
    public int HResult;
    public string Host;
    public UInt32 ActualNameLength;
  }
  public static bool InvokeIsApiSetImplemented(IntPtr functionPointer, string contractName) {
    var call=(IsApiSetImplementedDelegate)Marshal.GetDelegateForFunctionPointer(functionPointer, typeof(IsApiSetImplementedDelegate));
    return call(contractName);
  }
  public static BaseNameResult InvokeGetApiSetModuleBaseName(IntPtr functionPointer, string contractName) {
    var call=(GetApiSetModuleBaseNameDelegate)Marshal.GetDelegateForFunctionPointer(functionPointer, typeof(GetApiSetModuleBaseNameDelegate));
    var buffer=new StringBuilder(260);
    UInt32 actual=0;
    int hr=call(contractName, (UInt32)buffer.Capacity, buffer, out actual);
    return new BaseNameResult { HResult=hr, Host=buffer.ToString(), ActualNameLength=actual };
  }
}
'@
Add-Type -TypeDefinition $nativeSource -Language CSharp

function Get-LoadedModuleEvidence([IntPtr]$Module) {
  if($Module -eq [IntPtr]::Zero){return $null}
  $sb=New-Object System.Text.StringBuilder 32768
  $n=[ApiSetProbeNative]::GetModuleFileNameW($Module,$sb,[uint32]$sb.Capacity)
  if($n -eq 0){return [ordered]@{path=$null;sha256=$null;getModuleFileNameWin32Error=[Runtime.InteropServices.Marshal]::GetLastWin32Error()}}
  $path=$sb.ToString()
  $hash=$null
  if(Test-Path -LiteralPath $path -PathType Leaf){$hash=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()}
  return [ordered]@{path=$path;sha256=$hash}
}

$os=Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
$osInfo=[ordered]@{
  productName=[string]$os.ProductName
  displayVersion=[string]$os.DisplayVersion
  build=[string]$os.CurrentBuildNumber
  ubr=[int]$os.UBR
  processArchitecture=$env:PROCESSOR_ARCHITECTURE
  processBits=([IntPtr]::Size*8)
}
$receipt=[ordered]@{
  schema='V382R22_LIVE_APISET_QUERY/1'
  status='NOT_ACCEPTED'
  source=[ordered]@{
    staticArtifactId=16094536537
    staticArtifactSha256='3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820'
    mappingFileSha256=$mappingHash
    sourceContractCount=$contracts.Count
  }
  operatingSystem=$osInfo
  bootstrap=[ordered]@{
    contract='api-ms-win-core-apiquery-l2-1-0'
    moduleLoaded=$false
    module=$null
    exportResolved=$false
    optionalQueryContractImplemented=$null
  }
  getApiSetModuleBaseName=[ordered]@{
    contract='api-ms-win-core-apiquery-l2-1-1'
    moduleLoaded=$false
    module=$null
    exportResolved=$false
  }
  queryCount=0
  queries=@()
  counts=[ordered]@{sOk=0;failed=0;implementedTrue=0;implementedFalse=0}
  targetModulesLoaded=@()
  targetExecutions=0
  nativeDateCalls=0
  wholeYearCredit=0
  independentEngineCredit=0
  historicalRevocationVerified=$false
  trustAdmitted=$false
  systemImagesQualified=$false
  admittedEngines=0
  STOP_NEW_NATIVE_SOAK_DISPATCH=$true
}
$hBootstrap=[IntPtr]::Zero
$hQuery=[IntPtr]::Zero
try {
  $hBootstrap=[ApiSetProbeNative]::LoadLibraryExW('api-ms-win-core-apiquery-l2-1-0.dll',[IntPtr]::Zero,[uint32]0x00000800)
  if($hBootstrap -eq [IntPtr]::Zero){
    $receipt.status='BLOCKED_BOOTSTRAP_QUERY_MODULE_UNAVAILABLE'
    $receipt.bootstrap.win32Error=[Runtime.InteropServices.Marshal]::GetLastWin32Error()
  } else {
    $receipt.bootstrap.moduleLoaded=$true
    $receipt.bootstrap.module=Get-LoadedModuleEvidence $hBootstrap
    $pIs=[ApiSetProbeNative]::GetProcAddress($hBootstrap,'IsApiSetImplemented')
    if($pIs -eq [IntPtr]::Zero){
      $receipt.status='BLOCKED_BOOTSTRAP_QUERY_EXPORT_MISSING'
      $receipt.bootstrap.getProcAddressWin32Error=[Runtime.InteropServices.Marshal]::GetLastWin32Error()
    } else {
      $receipt.bootstrap.exportResolved=$true
      $optionalAvailable=$false
      try {$optionalAvailable=[ApiSetProbeNative]::InvokeIsApiSetImplemented($pIs,'api-ms-win-core-apiquery-l2-1-1')}
      catch {$receipt.bootstrap.optionalQueryException=$_.Exception.ToString()}
      $receipt.bootstrap.optionalQueryContractImplemented=$optionalAvailable
      if(-not $optionalAvailable){
        $receipt.status='BLOCKED_OPTIONAL_QUERY_API_NOT_IMPLEMENTED'
      } else {
        $hQuery=[ApiSetProbeNative]::LoadLibraryExW('api-ms-win-core-apiquery-l2-1-1.dll',[IntPtr]::Zero,[uint32]0x00000800)
        if($hQuery -eq [IntPtr]::Zero){
          $receipt.status='BLOCKED_OPTIONAL_QUERY_MODULE_LOAD_FAILED'
          $receipt.getApiSetModuleBaseName.win32Error=[Runtime.InteropServices.Marshal]::GetLastWin32Error()
        } else {
          $receipt.getApiSetModuleBaseName.moduleLoaded=$true
          $receipt.getApiSetModuleBaseName.module=Get-LoadedModuleEvidence $hQuery
          $pGet=[ApiSetProbeNative]::GetProcAddress($hQuery,'GetApiSetModuleBaseName')
          if($pGet -eq [IntPtr]::Zero){
            $receipt.status='BLOCKED_QUERY_EXPORT_MISSING'
            $receipt.getApiSetModuleBaseName.getProcAddressWin32Error=[Runtime.InteropServices.Marshal]::GetLastWin32Error()
          } else {
            $receipt.getApiSetModuleBaseName.exportResolved=$true
            $results=New-Object System.Collections.Generic.List[object]
            foreach($original in $contracts){
              $queryName=[regex]::Replace($original,'(?i)\.dll$','')
              $isPresent=$null
              $isPresentError=$null
              try {$isPresent=[bool][ApiSetProbeNative]::InvokeIsApiSetImplemented($pIs,$queryName)}
              catch {$isPresentError=$_.Exception.ToString()}
              $buffer=New-Object System.Text.StringBuilder 260
              [uint32]$actualLength=0
              $hr=$null
              $hrHex=$null
              $hostName=''
              $callError=$null
              try {
                $queryResult=[ApiSetProbeNative]::InvokeGetApiSetModuleBaseName($pGet,$queryName)
                $hr=[int]$queryResult.HResult
                $actualLength=[uint32]$queryResult.ActualNameLength
                $hrBits=([int64]$hr -band 4294967295L)
                $hrHex=('0x{0:X8}' -f $hrBits)
                $hostName=[string]$queryResult.Host
              } catch {$callError=$_.Exception.ToString()}
              $succeeded=($null -ne $hr -and $hr -eq 0)
              if($succeeded){$receipt.counts.sOk++}else{$receipt.counts.failed++}
              if($isPresent -eq $true){$receipt.counts.implementedTrue++}
              if($isPresent -eq $false){$receipt.counts.implementedFalse++}
              $sourceItem=$mapping | Where-Object { [string]$_.contract -eq $original } | Select-Object -First 1
              $staticStatus=[string]$sourceItem.status
              $staticAllHosts=@($sourceItem.values | ForEach-Object { [string]$_.host } | Where-Object { $_ })
              $staticDefaultHosts=@($sourceItem.values | Where-Object { [string]$_.alias -eq '' } | ForEach-Object { [string]$_.host } | Where-Object { $_ })
              $staticDefaultMatch=$null
              if($staticStatus -eq 'EXACT_NAMESPACE_ENTRY' -and $succeeded -and $staticDefaultHosts.Count -gt 0){
                $staticDefaultMatch=($staticDefaultHosts -contains $hostName)
              }
              $queryStatus='CALL_EXCEPTION'
              if($succeeded){$queryStatus='S_OK'}elseif($null -ne $hr){$queryStatus='FAILED_HRESULT'}
              $results.Add([ordered]@{
                sourceContract=$original
                queryContract=$queryName
                staticNamespaceStatus=$staticStatus
                staticDefaultHosts=$staticDefaultHosts
                staticAllHosts=$staticAllHosts
                staticDefaultHostMatch=$staticDefaultMatch
                isApiSetImplemented=$isPresent
                isApiSetImplementedError=$isPresentError
                hresult=$hrHex
                hresultSigned=$hr
                status=$queryStatus
                hostModuleBaseName=$hostName
                actualNameLengthIncludingNull=$actualLength
                callError=$callError
              })
            }
            $receipt.queries=$results.ToArray()
            $receipt.queryCount=$results.Count
            $probeOriginal=$contracts[0]
            $probeName=[regex]::Replace($probeOriginal,'(?i)\.dll
          }
        }
      }
    }
  }
} catch {
  $receipt.status='NOT_ACCEPTED'
  $receipt.failure=$_.Exception.ToString()
} finally {
  if($hQuery -ne [IntPtr]::Zero){[void][ApiSetProbeNative]::FreeLibrary($hQuery)}
  if($hBootstrap -ne [IntPtr]::Zero){[void][ApiSetProbeNative]::FreeLibrary($hBootstrap)}
}
if($receipt.status -eq 'ACTIVE_SCHEMA_QUERY_CAPTURED_NOT_ADMITTED' -and $receipt.queryCount -ne 43){throw 'Incomplete active-schema query count'}
$outPath=Join-Path $OutputDirectory 'live-api-set-query.json'
$json=ConvertTo-Json -InputObject $receipt -Depth 16
[System.IO.File]::WriteAllText($outPath,$json,[System.Text.UTF8Encoding]::new($false))
Write-Host ("V382R22_STATUS={0}" -f $receipt.status)
Write-Host ("V382R22_QUERY_COUNT={0}" -f $receipt.queryCount)
Write-Host ("V382R22_HRESULT_S_OK={0}" -f $receipt.counts.sOk)
Write-Host ("V382R22_HRESULT_FAILED={0}" -f $receipt.counts.failed)
Write-Host ("V382R22_OUTPUT={0}" -f $outPath)
if($receipt.status -eq 'NOT_ACCEPTED'){exit 1}
,'')
            $receipt.suffixFormProbe=[ordered]@{sourceContract=$probeOriginal;queryContractWithDll=$probeOriginal;queryContractWithoutDll=$probeName}
            try {
              $probe=[ApiSetProbeNative]::InvokeGetApiSetModuleBaseName($pGet,$probeOriginal)
              $probeHr=[int]$probe.HResult
              $probeBits=([int64]$probeHr -band 4294967295L)
              $receipt.suffixFormProbe.withDllHresult=('0x{0:X8}' -f $probeBits)
              $receipt.suffixFormProbe.withDllHost=[string]$probe.Host
              $receipt.suffixFormProbe.withDllActualLength=[uint32]$probe.ActualNameLength
            } catch {$receipt.suffixFormProbe.withDllException=$_.Exception.ToString()}
            $receipt.queryInputMode='suffix-free'
            $receipt.loadSearchPolicy='LOAD_LIBRARY_SEARCH_SYSTEM32 (0x00000800)'
            $receipt.status='ACTIVE_SCHEMA_QUERY_CAPTURED_NOT_ADMITTED'
          }
        }
      }
    }
  }
} catch {
  $receipt.status='NOT_ACCEPTED'
  $receipt.failure=$_.Exception.ToString()
} finally {
  if($hQuery -ne [IntPtr]::Zero){[void][ApiSetProbeNative]::FreeLibrary($hQuery)}
  if($hBootstrap -ne [IntPtr]::Zero){[void][ApiSetProbeNative]::FreeLibrary($hBootstrap)}
}
if($receipt.status -eq 'ACTIVE_SCHEMA_QUERY_CAPTURED_NOT_ADMITTED' -and $receipt.queryCount -ne 43){throw 'Incomplete active-schema query count'}
$outPath=Join-Path $OutputDirectory 'live-api-set-query.json'
$json=ConvertTo-Json -InputObject $receipt -Depth 16
[System.IO.File]::WriteAllText($outPath,$json,[System.Text.UTF8Encoding]::new($false))
Write-Host ("V382R22_STATUS={0}" -f $receipt.status)
Write-Host ("V382R22_QUERY_COUNT={0}" -f $receipt.queryCount)
Write-Host ("V382R22_HRESULT_S_OK={0}" -f $receipt.counts.sOk)
Write-Host ("V382R22_HRESULT_FAILED={0}" -f $receipt.counts.failed)
Write-Host ("V382R22_OUTPUT={0}" -f $outPath)
if($receipt.status -eq 'NOT_ACCEPTED'){exit 1}
