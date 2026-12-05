#define _WIN32_WINNT 0x0601
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <wchar.h>
#include <stdlib.h>
_Static_assert(ERROR_NOT_ENOUGH_QUOTA == 1816, "Win32 ERROR_NOT_ENOUGH_QUOTA must equal 1816");
static int fail(const char *tag, DWORD e) {
    printf("FAIL %s win32_error=%lu\n", tag, (unsigned long)e);
    return 2;
}
static BOOL spawn_suspended(DWORD sleep_ms, PROCESS_INFORMATION *pi) {
    wchar_t exe[MAX_PATH], cmd[MAX_PATH + 80];
    STARTUPINFOW si;
    DWORD n = GetModuleFileNameW(NULL, exe, MAX_PATH);
    if (n == 0 || n >= MAX_PATH) return FALSE;
    if (swprintf(cmd, sizeof(cmd)/sizeof(cmd[0]), L"\"%ls\" --child %lu",
                 exe, (unsigned long)sleep_ms) < 0) return FALSE;
    ZeroMemory(&si, sizeof(si)); si.cb = sizeof(si);
    ZeroMemory(pi, sizeof(*pi));
    return CreateProcessW(exe, cmd, NULL, NULL, FALSE,
        CREATE_SUSPENDED | CREATE_NO_WINDOW | BELOW_NORMAL_PRIORITY_CLASS,
        NULL, NULL, &si, pi);
}
static BOOL resume_child(PROCESS_INFORMATION *pi) {
    DWORD previous = ResumeThread(pi->hThread);
    if (previous == (DWORD)-1) return FALSE;
    CloseHandle(pi->hThread); pi->hThread = NULL;
    return TRUE;
}
static ULONGLONG filetime_value(FILETIME f) {
    ULARGE_INTEGER u; u.LowPart=f.dwLowDateTime; u.HighPart=f.dwHighDateTime; return u.QuadPart;
}
static BOOL configure_job(HANDLE job, BOOL full_limits) {
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION x;
    ZeroMemory(&x,sizeof(x));
    x.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE |
        JOB_OBJECT_LIMIT_ACTIVE_PROCESS;
    x.BasicLimitInformation.ActiveProcessLimit = 1;
    if (full_limits) {
        x.BasicLimitInformation.LimitFlags |= JOB_OBJECT_LIMIT_PROCESS_TIME |
            JOB_OBJECT_LIMIT_PROCESS_MEMORY | JOB_OBJECT_LIMIT_JOB_MEMORY;
        x.BasicLimitInformation.PerProcessUserTimeLimit.QuadPart = 170LL * 10000000LL;
        x.ProcessMemoryLimit = (SIZE_T)(1024ULL*1024ULL*1024ULL);
        x.JobMemoryLimit = (SIZE_T)(1024ULL*1024ULL*1024ULL);
    }
    return SetInformationJobObject(job, JobObjectExtendedLimitInformation, &x, sizeof(x));
}
int wmain(int argc, wchar_t **argv) {
    if (argc == 3 && wcscmp(argv[1], L"--child") == 0) {
        DWORD ms = (DWORD)wcstoul(argv[2], NULL, 10);
        Sleep(ms); return 0;
    }
    SetErrorMode(SEM_FAILCRITICALERRORS | SEM_NOGPFAULTERRORBOX);
    HANDLE job = CreateJobObjectW(NULL, NULL);
    if (!job) return fail("CreateJobObject", GetLastError());
    if (!configure_job(job, TRUE)) { DWORD e=GetLastError(); CloseHandle(job); return fail("SetExtendedLimits",e); }
    JOBOBJECT_CPU_RATE_CONTROL_INFORMATION cpu;
    ZeroMemory(&cpu,sizeof(cpu));
    cpu.ControlFlags = JOB_OBJECT_CPU_RATE_CONTROL_ENABLE | JOB_OBJECT_CPU_RATE_CONTROL_HARD_CAP;
    cpu.CpuRate = 500;
    if (!SetInformationJobObject(job, JobObjectCpuRateControlInformation, &cpu, sizeof(cpu))) {
        DWORD e=GetLastError(); CloseHandle(job); return fail("SetCpuRate500",e);
    }
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION xq;
    ZeroMemory(&xq,sizeof(xq));
    if (!QueryInformationJobObject(job, JobObjectExtendedLimitInformation, &xq, sizeof(xq), NULL)) {
        DWORD e=GetLastError(); CloseHandle(job); return fail("QueryExtendedLimits",e);
    }
    DWORD need = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE | JOB_OBJECT_LIMIT_ACTIVE_PROCESS |
        JOB_OBJECT_LIMIT_PROCESS_TIME | JOB_OBJECT_LIMIT_PROCESS_MEMORY | JOB_OBJECT_LIMIT_JOB_MEMORY;
    if ((xq.BasicLimitInformation.LimitFlags & need) != need ||
        xq.BasicLimitInformation.ActiveProcessLimit != 1 ||
        xq.BasicLimitInformation.PerProcessUserTimeLimit.QuadPart != 170LL*10000000LL ||
        xq.ProcessMemoryLimit != (SIZE_T)(1024ULL*1024ULL*1024ULL) ||
        xq.JobMemoryLimit != (SIZE_T)(1024ULL*1024ULL*1024ULL)) {
        CloseHandle(job); return fail("ExtendedLimitReadbackMismatch",0);
    }
    JOBOBJECT_CPU_RATE_CONTROL_INFORMATION cq;
    ZeroMemory(&cq,sizeof(cq));
    if (!QueryInformationJobObject(job, JobObjectCpuRateControlInformation, &cq, sizeof(cq), NULL)) {
        DWORD e=GetLastError(); CloseHandle(job); return fail("QueryCpuRate",e);
    }
    if ((cq.ControlFlags & (JOB_OBJECT_CPU_RATE_CONTROL_ENABLE|JOB_OBJECT_CPU_RATE_CONTROL_HARD_CAP)) !=
        (JOB_OBJECT_CPU_RATE_CONTROL_ENABLE|JOB_OBJECT_CPU_RATE_CONTROL_HARD_CAP) || cq.CpuRate != 500) {
        CloseHandle(job); return fail("CpuRateReadbackMismatch",0);
    }
    PROCESS_INFORMATION first;
    if (!spawn_suspended(5000,&first)) { DWORD e=GetLastError(); CloseHandle(job); return fail("CreateFirstChild",e); }
    if (!AssignProcessToJobObject(job,first.hProcess)) {
        DWORD e=GetLastError(); TerminateProcess(first.hProcess,90); CloseHandle(first.hThread); CloseHandle(first.hProcess); CloseHandle(job); return fail("AssignFirstChild",e);
    }
    DWORD priority=GetPriorityClass(first.hProcess);
    FILETIME ct,et,kt,ut;
    if (!GetProcessTimes(first.hProcess,&ct,&et,&kt,&ut)) {
        DWORD e=GetLastError(); TerminateJobObject(job,91); CloseHandle(first.hThread); CloseHandle(first.hProcess); CloseHandle(job); return fail("GetProcessTimes",e);
    }
    if (priority != BELOW_NORMAL_PRIORITY_CLASS) {
        TerminateJobObject(job,92); CloseHandle(first.hThread); CloseHandle(first.hProcess); CloseHandle(job); return fail("PriorityReadback",priority);
    }
    if (!resume_child(&first)) {
        DWORD e=GetLastError(); TerminateJobObject(job,93); CloseHandle(first.hThread); CloseHandle(first.hProcess); CloseHandle(job); return fail("ResumeFirstChild",e);
    }
    JOBOBJECT_BASIC_ACCOUNTING_INFORMATION aq;
    ZeroMemory(&aq,sizeof(aq));
    if (!QueryInformationJobObject(job,JobObjectBasicAccountingInformation,&aq,sizeof(aq),NULL) || aq.ActiveProcesses != 1) {
        DWORD e=GetLastError(); TerminateJobObject(job,94); CloseHandle(first.hProcess); CloseHandle(job); return fail("ActiveProcessReadback",e);
    }
    PROCESS_INFORMATION second;
    if (!spawn_suspended(5000,&second)) {
        DWORD e=GetLastError(); TerminateJobObject(job,95); CloseHandle(first.hProcess); CloseHandle(job); return fail("CreateSecondChild",e);
    }
    BOOL second_assigned=AssignProcessToJobObject(job,second.hProcess);
    DWORD second_error=second_assigned ? 0 : GetLastError();
    if (second_assigned) {
        TerminateProcess(second.hProcess,96); WaitForSingleObject(second.hProcess,3000);
        CloseHandle(second.hThread); CloseHandle(second.hProcess); TerminateJobObject(job,97); CloseHandle(first.hProcess); CloseHandle(job);
        return fail("ActiveProcessLimitDidNotRejectSecond",0);
    }
    if (second_error != ERROR_NOT_ENOUGH_QUOTA) {
        TerminateProcess(second.hProcess,98); WaitForSingleObject(second.hProcess,3000);
        CloseHandle(second.hThread); CloseHandle(second.hProcess); TerminateJobObject(job,99); CloseHandle(first.hProcess); CloseHandle(job);
        return fail("UnexpectedActiveProcessLimitError",second_error);
    }
    /* Windows rejects the assignment but does not promise to kill this suspended,
       unassigned process. The supervisor must terminate it explicitly. */
    BOOL second_terminated=TerminateProcess(second.hProcess,98);
    DWORD second_wait=WaitForSingleObject(second.hProcess,3000);
    DWORD second_exit=STILL_ACTIVE;
    BOOL second_exit_read=GetExitCodeProcess(second.hProcess,&second_exit);
    CloseHandle(second.hThread); CloseHandle(second.hProcess);
    if (!second_terminated || second_wait != WAIT_OBJECT_0 || !second_exit_read || second_exit != 98) {
        TerminateJobObject(job,99); CloseHandle(first.hProcess); CloseHandle(job);
        return fail("SupervisorDidNotTerminateRejectedChild",second_error);
    }
    DWORD first_wait=WaitForSingleObject(first.hProcess,10000), first_exit=STILL_ACTIVE;
    GetExitCodeProcess(first.hProcess,&first_exit);
    CloseHandle(first.hProcess);
    if (first_wait != WAIT_OBJECT_0 || first_exit != 0) { TerminateJobObject(job,100); CloseHandle(job); return fail("FirstChildExit",first_exit); }
    CloseHandle(job);
    HANDLE job2=CreateJobObjectW(NULL,NULL);
    if (!job2) return fail("CreateKillOnCloseJob",GetLastError());
    if (!configure_job(job2,FALSE)) { DWORD e=GetLastError(); CloseHandle(job2); return fail("ConfigureKillOnClose",e); }
    PROCESS_INFORMATION doomed;
    if (!spawn_suspended(30000,&doomed)) { DWORD e=GetLastError(); CloseHandle(job2); return fail("CreateKillOnCloseChild",e); }
    if (!AssignProcessToJobObject(job2,doomed.hProcess) || !resume_child(&doomed)) {
        DWORD e=GetLastError(); TerminateProcess(doomed.hProcess,101); CloseHandle(doomed.hThread); CloseHandle(doomed.hProcess); CloseHandle(job2); return fail("AssignOrResumeKillOnCloseChild",e);
    }
    CloseHandle(job2);
    DWORD kill_wait=WaitForSingleObject(doomed.hProcess,5000), kill_exit=STILL_ACTIVE;
    GetExitCodeProcess(doomed.hProcess,&kill_exit);
    if (kill_wait != WAIT_OBJECT_0 || kill_exit == STILL_ACTIVE) {
        TerminateProcess(doomed.hProcess,102); WaitForSingleObject(doomed.hProcess,3000); CloseHandle(doomed.hProcess); return fail("KILL_ON_JOB_CLOSE_NOT_OBSERVED",kill_exit);
    }
    CloseHandle(doomed.hProcess);
    printf("{\"status\":\"PASS_WINDOWS_JOB_OBJECT_PREFLIGHT_NO_F\",\"cpu_rate_readback\":500,\"cpu_cap_measured\":false,\"active_process_limit\":1,\"process_memory_limit_bytes\":1073741824,\"job_memory_limit_bytes\":1073741824,\"per_process_user_time_limit_seconds\":170,\"below_normal_priority\":true,\"second_assignment_rejected\":true,\"second_assignment_error\":%lu,\"second_process_terminated_by_supervisor\":%s,\"second_process_exit_code\":%lu,\"kill_on_job_close\":true,\"first_child_pid\":%lu,\"first_child_creation_filetime\":%llu,\"F_calls\":0}\n",
        (unsigned long)second_error,second_terminated ? "true" : "false",(unsigned long)second_exit,
        (unsigned long)first.dwProcessId,(unsigned long long)filetime_value(ct));
    return 0;
}
