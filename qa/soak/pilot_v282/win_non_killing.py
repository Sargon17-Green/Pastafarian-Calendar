"""Windows suspended launch with non-killing slow classification. One owned process.
Native dispatch remains disabled. Owner crash is a genuine interruption (kill-on-close),
not slow cancellation. A detached durable owner and verified adoption are separate gates.
"""
import ctypes as c
from ctypes import wintypes as w
import hashlib, json, msvcrt, os, subprocess, time, math, shutil
from year_validator import robust_slow_threshold
from pathlib import Path
if os.name != "nt": raise OSError("Windows required")
k=c.WinDLL("kernel32",use_last_error=True)
H=w.HANDLE; D=w.DWORD; S=c.c_size_t; P=c.c_void_p; B=w.BOOL
def bind(name,restype,*args):
    f=getattr(k,name);f.restype=restype;f.argtypes=args;return f
close=bind("CloseHandle",B,H)
create_job=bind("CreateJobObjectW",H,P,w.LPCWSTR)
set_job=bind("SetInformationJobObject",B,H,c.c_int,P,D)
query_job=bind("QueryInformationJobObject",B,H,c.c_int,P,D,P)
assign=bind("AssignProcessToJobObject",B,H,H)
terminate_job=bind("TerminateJobObject",B,H,w.UINT)
terminate_process=bind("TerminateProcess",B,H,w.UINT)
wait=bind("WaitForSingleObject",D,H,D)
exit_code=bind("GetExitCodeProcess",B,H,c.POINTER(D))
resume=bind("ResumeThread",D,H)
get_times=bind("GetProcessTimes",B,H,P,P,P,P)
init_attrs=bind("InitializeProcThreadAttributeList",B,P,D,D,c.POINTER(S))
update_attrs=bind("UpdateProcThreadAttribute",B,P,D,S,P,S,P,P)
delete_attrs=bind("DeleteProcThreadAttributeList",None,P)
class Basic(c.Structure):
    _fields_=[("per_process_time",c.c_longlong),("per_job_time",c.c_longlong),
              ("flags",D),("min_ws",S),("max_ws",S),("active_limit",D),
              ("affinity",S),("priority",D),("schedule",D)]
class IO(c.Structure):
    _fields_=[(n,c.c_ulonglong) for n in ("read_ops","write_ops","other_ops","read_bytes","write_bytes","other_bytes")]
class Extended(c.Structure):
    _fields_=[("basic",Basic),("io",IO),("process_memory",S),("job_memory",S),("peak_process_memory",S),("peak_job_memory",S)]
class Rate(c.Structure):
    _fields_=[("flags",D),("rate",D)]
class Startup(c.Structure):
    _fields_=[("cb",D),("reserved",w.LPWSTR),("desktop",w.LPWSTR),("title",w.LPWSTR),
        ("x",D),("y",D),("xsize",D),("ysize",D),("xchars",D),("ychars",D),("fill",D),("flags",D),
        ("show",w.WORD),("reserved2len",w.WORD),("reserved2",P),("stdin",H),("stdout",H),("stderr",H)]
class StartupEx(c.Structure):
    _fields_=[("startup",Startup),("attrs",P)]
class Proc(c.Structure):
    _fields_=[("process",H),("thread",H),("pid",D),("tid",D)]
create_process=bind("CreateProcessW",B,w.LPCWSTR,w.LPWSTR,P,P,B,D,P,w.LPCWSTR,P,c.POINTER(Proc))
def check(ok,what):
    if not ok: raise OSError(c.get_last_error(),what)
def stamp(process):
    times=[w.FILETIME() for _ in range(4)]
    check(get_times(process,*[c.byref(x) for x in times]),"GetProcessTimes")
    return (times[0].dwHighDateTime<<32)|times[0].dwLowDateTime
def digest(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(65536),b""):h.update(b)
    return h.hexdigest()
def write_json(path,report):
    with Path(path).open("x",encoding="utf-8",newline="\n") as f:
        json.dump(report,f,sort_keys=True,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())

def run_observed(argv,work,stdin,*,completed_durations=(),cpu_rate=500,memory_bytes=1024**3,output_bytes=1024**2):
    """Launch ONE process tree. Preserve stdout/stderr, receipt even on failure.
    Hard CPU quota and commit-memory caps; polling output cap is NOT hard disk quota.
    No job inheritance breakaway flag. No arbitrary resume of crashed attempt.
    """
    work=Path(work).resolve(strict=True);exe=Path(argv[0]).resolve(strict=True)
    history=list(completed_durations)
    if any(type(x) not in (int,float) or not math.isfinite(x) or x<0 for x in history):raise ValueError('invalid completed comparable duration')
    threshold=robust_slow_threshold(history[-40:])
    # Before launch, require current RAM and disk (not historical receipts).
    class Mem(c.Structure):
        _fields_=[('length',D),('load',D)]+[(x,c.c_ulonglong) for x in ('total','avail','page_total','page_avail','virt_total','virt_avail','extended')]
    m=Mem();m.length=c.sizeof(m)
    check(bind('GlobalMemoryStatusEx',B,c.POINTER(Mem))(c.byref(m)),'GlobalMemoryStatusEx')
    if m.avail<2*1024**3 or shutil.disk_usage(work).free<10*1024**3:raise RuntimeError('RESOURCE_ADMISSION_BLOCKED')
    if not (work.is_dir() and exe.is_file() and type(stdin) is bytes and len(stdin)<=65536
        and 1<=cpu_rate<=500 and 64*1024**2<=memory_bytes<=1024**3
        and 1024<=output_bytes<=1024**2):
        raise ValueError("outside bounded process contract")
    if any((work/x).exists() for x in ("stdin.bin","stdout.bin","stderr.bin","process.json","identity.json","slow.json")):
        raise FileExistsError("attempt evidence already exists")
    with (work/"stdin.bin").open("xb") as f:f.write(stdin);f.flush();os.fsync(f.fileno())
    report={"schema":"SOAK_V282_WINDOWS_PROCESS/1","argv":list(argv),"exe_sha256_before":digest(exe),
      "stdin_sha256":hashlib.sha256(stdin).hexdigest(),"pid":None,"creation_filetime":None,
      "job_assigned_before_resume":False,"cpu_rate":cpu_rate,"memory_bytes":memory_bytes,
      "wall_limit_seconds":None,"slow_threshold_seconds":threshold,"comparable_history_count":len(history[-40:]),"slow_in_flight":False,"killed_for_slowness":False,"output_poll_limit_bytes":output_bytes,"exit_code":None,
      "available_ram_at_launch_bytes":m.avail,"free_disk_at_launch_bytes":shutil.disk_usage(work).free,
      "status":"PROCESS_ERROR","native_admission":False}
    job=None;pi=Proc();attr=None;attr_ready=False;assigned=False;resumed=False;start=time.monotonic()
    try:
        with (work/"stdin.bin").open("rb") as fi,(work/"stdout.bin").open("xb") as fo,(work/"stderr.bin").open("xb") as fe:
            handles=[msvcrt.get_osfhandle(f.fileno()) for f in (fi,fo,fe)]
            job=create_job(None,None);check(job,"CreateJobObject")
            limits=Extended();limits.basic.flags=0x2000|0x100|0x200|0x8 # kill-on-close, process+job memory, active count
            limits.basic.active_limit=1;limits.process_memory=memory_bytes;limits.job_memory=memory_bytes
            check(set_job(job,9,c.byref(limits),c.sizeof(limits)),"Set extended limits")
            rate=Rate(5,cpu_rate);check(set_job(job,15,c.byref(rate),c.sizeof(rate)),"Set CPU hard cap")
            observed=Extended();rr=Rate()
            check(query_job(job,9,c.byref(observed),c.sizeof(observed),None),"Query limits")
            check(query_job(job,15,c.byref(rr),c.sizeof(rr),None),"Query CPU cap")
            if (observed.basic.flags&limits.basic.flags!=limits.basic.flags or observed.basic.active_limit!=1
                or observed.process_memory!=memory_bytes or observed.job_memory!=memory_bytes
                or rr.flags!=5 or rr.rate!=cpu_rate):raise RuntimeError("job readback mismatch")
            report["job_readback"]={"flags":observed.basic.flags,"active_limit":observed.basic.active_limit,
              "process_commit_cap":observed.process_memory,"job_commit_cap":observed.job_memory,"cpu_rate":rr.rate}
            n=S();init_attrs(None,1,0,c.byref(n))
            if not n.value:raise RuntimeError("attribute size query failed")
            buf=c.create_string_buffer(n.value);attr=c.cast(buf,P)
            check(init_attrs(attr,1,0,c.byref(n)),"Initialize attribute list");attr_ready=True
            arr=(H*3)(*handles)
            for x in handles:os.set_handle_inheritable(x,True)
            try:
                check(update_attrs(attr,0,0x00020002,c.byref(arr),c.sizeof(arr),None,None),"Handle allowlist")
                si=StartupEx();si.startup.cb=c.sizeof(si);si.startup.flags=0x100
                si.startup.stdin,si.startup.stdout,si.startup.stderr=handles;si.attrs=attr
                cmd=c.create_unicode_buffer(subprocess.list2cmdline([str(exe),*argv[1:]]))
                # Suspended + EXTENDED_STARTUPINFO_PRESENT + CREATE_NO_WINDOW + BELOW_NORMAL_PRIORITY_CLASS
                check(create_process(str(exe),cmd,None,None,True,0x4|0x80000|0x08000000|0x4000,None,str(work),c.byref(si),c.byref(pi)),"CreateProcess suspended")
            finally:
                for x in handles:os.set_handle_inheritable(x,False)
            report["pid"]=pi.pid;report["creation_filetime"]=stamp(pi.process)
            check(assign(job,pi.process),"Assign suspended process to job");assigned=True
            report["job_assigned_before_resume"]=True
            # Persist identity while still suspended. No restart after uncertain owner failure.
            write_json(work/"identity.json",{"schema":"SOAK_V282_SUSPENDED_IDENTITY/1","pid":pi.pid,"creation_filetime":report["creation_filetime"],"exe_sha256":report["exe_sha256_before"],"stdin_sha256":report["stdin_sha256"],"argv":report["argv"],"job_readback":report["job_readback"],"native_admission":False})
            if resume(pi.thread)!=1:raise RuntimeError("unexpected suspended thread count")
            resumed=True
            while True:
                state=wait(pi.process,50)
                if state not in (0,258):raise OSError(c.get_last_error(),"WaitForSingleObject")
                size=sum((work/x).stat().st_size for x in ("stdout.bin","stderr.bin"))
                if size>output_bytes:
                    report["status"]="OUTPUT_LIMIT";break
                if state==0:
                    v=D();check(exit_code(pi.process,c.byref(v)),"GetExitCodeProcess")
                    report["exit_code"]=v.value;report["status"]="EXITED" if v.value==0 else "NONZERO_EXIT";break
                if shutil.disk_usage(work).free<10*1024**3:
                    report["status"]="DISK_RESOURCE_LIMIT";break
                elapsed=time.monotonic()-start
                if not report["slow_in_flight"] and elapsed>=threshold:
                    report["slow_in_flight"]=True
                    write_json(work/"slow.json",{"status":"SLOW_IN_FLIGHT","pid":pi.pid,"creation_filetime":report["creation_filetime"],"elapsed_seconds":elapsed,"threshold_seconds":threshold,"new_processes":0,"killed_for_slowness":False})
                    # Intentional: no terminate, restart or wall-time exit here.
            if report["status"] in ("OUTPUT_LIMIT","DISK_RESOURCE_LIMIT"):
                check(terminate_job(job,124),"TerminateJobObject")
                if wait(pi.process,5000)!=0:raise RuntimeError("termination not confirmed")
                v=D();check(exit_code(pi.process,c.byref(v)),"Get watchdog exit code");report["exit_code"]=v.value
            final=Extended();check(query_job(job,9,c.byref(final),c.sizeof(final),None),"Query final limits")
            report["peak_job_commit_bytes"]=final.peak_job_memory
            report["peak_process_commit_bytes"]=final.peak_process_memory
    except BaseException as e:
        report["status"]="PROCESS_ERROR";report["error"]=type(e).__name__+": "+str(e)
    finally:
        if pi.process:
            if wait(pi.process,0)!=0:
                if assigned and job:terminate_job(job,125)
                else:terminate_process(pi.process,125)
                report["cleanup_exit_confirmed"]=wait(pi.process,5000)==0
            else:report["cleanup_exit_confirmed"]=True
        if attr_ready:delete_attrs(attr)
        if pi.thread:close(pi.thread)
        if pi.process:close(pi.process)
        if job:close(job)
        report["resumed"]=resumed;report["elapsed_seconds"]=time.monotonic()-start
        for n in ("stdout","stderr"):
            f=work/(n+".bin")
            if f.exists():
                report[n+"_bytes"]=f.stat().st_size
                # Do not hash unbounded output after a breach; preserve bytes for inspection.
                report[n+"_sha256"]=digest(f) if f.stat().st_size<=output_bytes else None
        report["exe_sha256_after"]=digest(exe)
        if report["exe_sha256_after"]!=report["exe_sha256_before"]:report["status"]="EXECUTABLE_CHANGED"
        write_json(work/"process.json",report)
    return report
