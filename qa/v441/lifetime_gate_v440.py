"""Draft independent lifetime-evidence predicate. Does not launch any process."""

class EvidenceError(ValueError):pass

def require(condition,description):
    if not condition:raise EvidenceError(description)

def adjudicate(r):
    """A distinct proposed fixture gate; never replaces strict V435 or permits MSVC."""
    require(r.get('case') in ('normal','stalled_supervisor_with_child'),'fixed fixture scope')
    require(r.get('compiler_executed') is False and r.get('native_calendar_executed') is False,'scope')
    require(r.get('cold') is True and r.get('warmup') is False,'cold run')
    require(r.get('outer_job_kill_on_close') is True and r.get('outer_job_noninheritable') is True,'job flags')
    require(r.get('membership_before_resume') is True and r.get('initial_active')==1 and r.get('initial_total')==1,'creation proof')
    require(r.get('controller_independent') is True,'independent controller')
    require(r.get('outer_registered_handles_after')==0,'controller handle closure')
    require(r.get('outer_count_before')==r.get('outer_count_after') and type(r.get('outer_count_before')) is int,'controller strict count')
    end=r.get('elapsed_ms');settled=r.get('settled_ms')
    require(type(end) in (int,float) and type(settled) in (int,float) and 0<settled<=end<30000,'strict end-to-end deadline')
    require(r.get('active_final')==0 and r.get('pipe_eof') is True and r.get('supervisor_signaled') is True,'OS cleanup evidence')
    require(r.get('supervisor_identity_verified') is True and r.get('child_identity_verified') is True,'process identities')
    ids=r.get('observed_pids');require(isinstance(ids,list) and len(ids)==len(set(ids))==2 and all(type(x) is int and x>0 for x in ids),'exact two observed processes')
    require(r.get('total_final')==2 and r.get('supervisor_pid') in ids and r.get('child_pid') in ids and r['supervisor_pid']!=r['child_pid'],'exact accounting')
    require(r.get('strict_v435_status') in ('FAIL','FIXTURE_PASS_ONLY'),'original verdict preserved')
    if r['case']=='normal':
        require(r.get('termination_requested') is False and r.get('supervisor_exit_code')==0 and r.get('child_exit_verified') is True,'normal return')
    else:
        require(r.get('termination_requested') is True and r.get('supervisor_exit_code')==0xe433,'outer kill')
        cutoff=r.get('termination_request_ms');require(type(cutoff) in (int,float) and 0<cutoff<=28050 and cutoff<=settled,'termination timing')
        require(r.get('child_signaled') is True,'child termination proof')
    return {'status':'LIFETIME_FIXTURE_CANDIDATE_ONLY','strict_v435_status':r['strict_v435_status'],'compiler_authority':False}
