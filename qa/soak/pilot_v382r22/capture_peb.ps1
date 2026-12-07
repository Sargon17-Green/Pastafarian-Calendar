param(
    [Parameter(Mandatory=$true)]
    [string]$OutDir
)
$ErrorActionPreference = 'Stop'
if (-not [Environment]::Is64BitOperatingSystem -or -not [Environment]::Is64BitProcess) {
    throw 'R22 requires a native x64 PowerShell process on x64 Windows'
}
$os = Get-CimInstance Win32_OperatingSystem
$cv = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
if ($os.BuildNumber -ne '26100' -or $cv.UBR -ne 33828) {
    throw "OS build/UBR drift: $($os.BuildNumber).$($cv.UBR)"
}
$schemaPath = Join-Path (Join-Path $env:SystemRoot 'System32') 'apisetschema.dll'
$schemaHash = (Get-FileHash -LiteralPath $schemaPath -Algorithm SHA256).Hash.ToLowerInvariant()
if ($schemaHash -cne 'e4e111f07f5f2fb357ef9dba5acc17872a58161876b24c3548aa30de3082c8fd') {
    throw "on-disk apisetschema.dll drift: $schemaHash"
}
Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;

public static class V382R22Native
{
    [StructLayout(LayoutKind.Sequential)]
    public struct PROCESS_BASIC_INFORMATION
    {
        public int ExitStatus;
        public IntPtr PebBaseAddress;
        public UIntPtr AffinityMask;
        public int BasePriority;
        public UIntPtr UniqueProcessId;
        public UIntPtr InheritedFromUniqueProcessId;
    }

    // x64 PEB prefix through ApiSetMap, matching the pinned PHNT layout.
    [StructLayout(LayoutKind.Sequential)]
    public struct PEB_PREFIX
    {
        public byte InheritedAddressSpace;
        public byte ReadImageFileExecOptions;
        public byte BeingDebugged;
        public byte BitField;
        public IntPtr Mutant;
        public IntPtr ImageBaseAddress;
        public IntPtr Ldr;
        public IntPtr ProcessParameters;
        public IntPtr SubSystemData;
        public IntPtr ProcessHeap;
        public IntPtr FastPebLock;
        public IntPtr AtlThunkSListPtr;
        public IntPtr IFEOKey;
        public uint CrossProcessFlags;
        public IntPtr KernelCallbackTable;
        public uint SystemReserved;
        public uint AtlThunkSListPtr32;
        public IntPtr ApiSetMap;
    }

    [DllImport("ntdll.dll")]
    public static extern int NtQueryInformationProcess(
        IntPtr ProcessHandle,
        int ProcessInformationClass,
        out PROCESS_BASIC_INFORMATION ProcessInformation,
        int ProcessInformationLength,
        out int ReturnLength);

    [DllImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    public static extern bool ReadProcessMemory(
        IntPtr hProcess,
        IntPtr lpBaseAddress,
        [Out] byte[] lpBuffer,
        UIntPtr nSize,
        out UIntPtr lpNumberOfBytesRead);

    [DllImport("kernel32.dll")]
    public static extern IntPtr GetCurrentProcess();

    public static int ApiSetMapOffset()
    {
        return Marshal.OffsetOf(typeof(PEB_PREFIX), "ApiSetMap").ToInt32();
    }

    public static int PebBaseAddressOffset()
    {
        return Marshal.OffsetOf(typeof(PROCESS_BASIC_INFORMATION), "PebBaseAddress").ToInt32();
    }

    public static int ProcessBasicInformationSize()
    {
        return Marshal.SizeOf(typeof(PROCESS_BASIC_INFORMATION));
    }

    public static byte[] Read(IntPtr address, int length)
    {
        if (length <= 0 || length > 16 * 1024 * 1024)
            throw new ArgumentOutOfRangeException("length");
        byte[] buffer = new byte[length];
        UIntPtr bytesRead;
        bool ok = ReadProcessMemory(
            GetCurrentProcess(),
            address,
            buffer,
            new UIntPtr((uint)length),
            out bytesRead);
        if (!ok)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        if (bytesRead.ToUInt64() != (ulong)length)
            throw new Exception("ReadProcessMemory short read");
        return buffer;
    }
}
'@
$pebApiSetOffset = [V382R22Native]::ApiSetMapOffset()
if ($pebApiSetOffset -ne 0x68) {
    throw ('PEB.ApiSetMap offset mismatch: 0x{0:X}' -f $pebApiSetOffset)
}
$pbi = New-Object 'V382R22Native+PROCESS_BASIC_INFORMATION'
$returnLength = 0
$pbiSize = [V382R22Native]::ProcessBasicInformationSize()
$pbiPebOffset = [V382R22Native]::PebBaseAddressOffset()
if ($pbiPebOffset -ne 8 -or $pbiSize -ne 48) {
    throw "PROCESS_BASIC_INFORMATION layout mismatch: offset=$pbiPebOffset size=$pbiSize"
}
$ntStatus = [V382R22Native]::NtQueryInformationProcess(
    [V382R22Native]::GetCurrentProcess(),
    0,
    [ref]$pbi,
    $pbiSize,
    [ref]$returnLength)
if ($ntStatus -ne 0) {
    throw ('NtQueryInformationProcess failed: NTSTATUS 0x{0:X8}' -f ([uint32]$ntStatus))
}
if ($returnLength -lt $pbiSize -or $pbi.PebBaseAddress -eq [IntPtr]::Zero) {
    throw 'PROCESS_BASIC_INFORMATION did not return a valid PEB pointer'
}
$pointerBytes = [V382R22Native]::Read([IntPtr]::Add($pbi.PebBaseAddress, $pebApiSetOffset), 8)
$mapAddress = [BitConverter]::ToInt64($pointerBytes, 0)
if ($mapAddress -le 0 -or ($mapAddress % 8) -ne 0) {
    throw ('Invalid PEB.ApiSetMap pointer: 0x{0:X}' -f $mapAddress)
}
$mapPointer = [IntPtr]::new($mapAddress)
$header = [V382R22Native]::Read($mapPointer, 28)
$version = [BitConverter]::ToUInt32($header, 0)
$size = [BitConverter]::ToUInt32($header, 4)
$flags = [BitConverter]::ToUInt32($header, 8)
$count = [BitConverter]::ToUInt32($header, 12)
$entryOffset = [BitConverter]::ToUInt32($header, 16)
$hashOffset = [BitConverter]::ToUInt32($header, 20)
$hashFactor = [BitConverter]::ToUInt32($header, 24)
if ($version -ne 6) { throw "Active PEB API-set version is $version, expected v6" }
if ($size -lt 28 -or $size -gt 16MB) { throw "Active PEB API-set size outside cap: $size" }
if ($count -lt 1 -or $count -gt 4096) { throw "Active PEB API-set count outside cap: $count" }
if ($entryOffset -lt 28 -or $entryOffset -ge $size -or $hashOffset -lt 28 -or $hashOffset -ge $size) {
    throw 'Active PEB API-set offsets outside captured range'
}
$raw = [V382R22Native]::Read($mapPointer, [int]$size)
for ($i = 0; $i -lt 28; $i++) {
    if ($header[$i] -ne $raw[$i]) { throw 'Active PEB API-set header changed between reads' }
}
$resolvedOut = [IO.Path]::GetFullPath($OutDir)
New-Item -ItemType Directory -Force -Path $resolvedOut | Out-Null
$binPath = Join-Path $resolvedOut 'active-peb-namespace.bin'
[IO.File]::WriteAllBytes($binPath, $raw)
$binHash = (Get-FileHash -LiteralPath $binPath -Algorithm SHA256).Hash.ToLowerInvariant()
$process = Get-Process -Id $PID
$meta = [ordered]@{
    schema = 'V382R22_ACTIVE_PEB_API_SET_CAPTURE/1'
    captureMethod = 'NtQueryInformationProcess(ProcessBasicInformation) + ReadProcessMemory(current process only)'
    processId = $PID
    processName = $process.ProcessName
    architecture = 'x64'
    osVersion = $os.Version
    build = [int]$os.BuildNumber
    ubr = [int]$cv.UBR
    pebBaseAddress = ('0x{0:X}' -f $pbi.PebBaseAddress.ToInt64())
    pebApiSetMapOffset = ('0x{0:X}' -f $pebApiSetOffset)
    apiSetMapAddress = ('0x{0:X}' -f $mapAddress)
    apiSetSchemaVersion = $version
    apiSetSchemaSize = $size
    apiSetSchemaFlags = $flags
    apiSetSchemaCount = $count
    entryOffset = $entryOffset
    hashOffset = $hashOffset
    hashFactor = $hashFactor
    bytesRead = $raw.Length
    activeNamespaceSha256 = $binHash
    onDiskApiSetSchemaDllSha256 = $schemaHash
    readOnly = $true
    processMemoryWrites = 0
    targetExecutions = 0
    nativeDateCalls = 0
    loaderResolutionCalls = 0
}
$metaPath = Join-Path $resolvedOut 'active-peb-capture.json'
$meta | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $metaPath -Encoding utf8
Write-Output "ACTIVE_PEB_CAPTURE_OK version=$version count=$count bytes=$size sha256=$binHash"
