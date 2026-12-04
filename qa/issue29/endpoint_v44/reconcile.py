import sys,json,tempfile,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
V43=ROOT/'qa/issue29/endpoint_v43'
def need(v,m):
    if not v: raise RuntimeError(m)
def main():
    archive=Path(sys.argv[1]).resolve()
    r27runner=Path(sys.argv[2]).resolve()
    r27root=r27runner.parents[1]
    r27_commit=subprocess.check_output(['git','-C',str(r27root),'rev-parse','HEAD'],text=True).strip()
    need(r27_commit=='5c142dcd5f6c1e805ce721dfe370f2b6b9da5ac6','R27 Windows-compat QA commit pin')
    pins={
      'qa/issue29/endpoint_v43/ledger.py':'f85b49a0f5e18e4acdf1aef7106d7d8a083947ac',
      'qa/issue29/endpoint_v43/wire_host.py':'e251ae464282b2d1a41a137e116571fb953a988d',
      'qa/issue29/endpoint_v43/test_ledger.py':'fb77db551040dcc3bc321d6339106bee7502bff4'
    }
    for path,blob in pins.items():
        got=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD:'+path],text=True).strip()
        need(got==blob,'V43 source blob pin '+path)
    sys.path.insert(0,str(V43));sys.path.insert(0,str(r27runner))
    from ledger import Ledger
    from recovery_store import CONTRACT,CrashStore
    with tempfile.TemporaryDirectory() as td:
        t=Path(td);vdb=t/'v43-offline.sqlite';rroot=t/'r27-crashstore'
        v=Ledger(vdb,archive)
        try:
            for i in range(1,5):need(v.admit(i,v.read_evidence(i))=='ACCEPTED','V43 receipt admission')
            vtables={x[0] for x in v.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            vstatus=v.status()
            need(vstatus=={'accepted':4,'halt':None,'annual_credit':0},'V43 state')
            need({'accepted','failure','meta'}<=vtables and not ({'chunks','comparisons','native_receipts'}&vtables),'V43 schema')
            vmeta=dict(v.db.execute('SELECT k,v FROM meta'))
        finally:v.close()
        plan={'contract':CONTRACT,'calculation_day':'-15055671','chunk_days':2,
          'years':[{'year':'5000','first_target_day':'-15055671','last_target_day':'-15055668','boundary_evidence_sha256':'a'*64},
                   {'year':'5001','first_target_day':'-15055667','last_target_day':'-15055664','boundary_evidence_sha256':'b'*64}],
          'engines':[{'id':'synthetic-a','algorithm_id':'synthetic-a','source_sha256':'1'*64,'binary_sha256':'2'*64,'name_map_sha256':'3'*64},
                     {'id':'synthetic-b','algorithm_id':'synthetic-b','source_sha256':'4'*64,'binary_sha256':'5'*64,'name_map_sha256':'6'*64}]}
        with CrashStore(rroot,plan) as r:
            rtables={x[0] for x in r.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            rcounts={k:r.db.execute('SELECT count(*) FROM '+k).fetchone()[0] for k in ('chunks','native_receipts','original_process_chunk_links','comparisons','incident')}
            rmeta=dict(r.db.execute('SELECT key,value FROM meta'))
            need({'chunks','native_receipts','original_process_chunk_links','comparisons','incident','supervised_two_day_pilot_witnesses'}<=rtables,'R27 schema')
            need('accepted' not in rtables and all(v==0 for v in rcounts.values()),'R27 must not ingest V43 focused witnesses')
            need(set(rmeta)=={'plan_sha256'},'R27 plan identity')
        need(vdb.resolve()!=(rroot/'ledger.sqlite').resolve(),'separate databases')
        out={'status':'V43_R27_SEPARATION_RECONCILED_NO_MIGRATION','V43':{'schema':vmeta['schema'],'archive_sha256':vmeta['archive'],'source_commit':vmeta['source'],'binary_sha256':vmeta['binary'],'accepted':4,'annual_credit':0,'tables':sorted(vtables)},
             'R27':{'commit':r27_commit,'contract':CONTRACT,'plan_sha256':rmeta['plan_sha256'],'chunks':0,'native_receipts':0,'original_process_chunk_links':0,'comparisons':0,'incident':0,'tables':sorted(rtables)},
             'decision':'KEEP_SEPARATE; V43 fixed four focused Ada adapter witnesses are not a planned engine-year chunk or a two-engine full-year comparison; do not import into R27 chunks/comparisons or pilot tables.',
             'F_calls':0,'native_soak_dispatch':False,'main_modified':False}
        print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
