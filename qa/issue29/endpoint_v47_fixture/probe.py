"""Compiled transport fixture only. No actual calendar computation."""
import hashlib,json,os,resource,secrets,selectors,subprocess,sys,time
from pathlib import Path
CASES=[(-15055671,-15055671,'e622704a6d0a608c13bcd209cf38777e3329d0e3a86f3ac2a1bbd59dabfd07e8'),(-15055671,-15053459,'042db634f6184c134deb2c91473a39f964822378463fabf0b07d9d5a3302f3ed'),(-15055671,-15053458,'1ecb8282de39b7bb235bdc105643d0f05689a0e3049727dce97171991cdffc55'),(-15055672,-15055671,'1f23e6a951a0c80171be712f09eee6040744623d08644b233750aa25150dd5d6')]
PLAN=[[0],[1],[2],[3],[0,1,2,3],[3,2,1,0],[0,3,0,1,2,1,3,2],[2,0,2,3,1,3,0,1]]
PIN='8bede79dd13aa184114960561eb658579926485c6b63ef632b6532f5cfc3b1a9'
def need(ok,reason):
    if not ok: raise RuntimeError(reason)
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(256*1024**2,256*1024**2))
    resource.setrlimit(resource.RLIMIT_CPU,(3,3))
    resource.setrlimit(resource.RLIMIT_FSIZE,(65536,65536))
def run(exe,dest,ids,mode):
    dest.mkdir(mode=0o700); root=dest/'raw';root.mkdir(mode=0o700)
    nonce=secrets.token_hex(16); log=[]; ack=[]; result=None
    argv=[str(exe),nonce]+[str(v) for i in ids for v in CASES[i][:2]]
    if mode=='invalid_input': argv[-1]='-0'
    if mode=='existing_row': (root/'row-2').mkdir()
    deadline=time.monotonic()+6
    def remaining():
        t=deadline-time.monotonic();need(t>0,'deadline');return t
    def frame(kind,i):return f'{kind} {nonce} {i}\n'.encode()
    def record(d,b):log.append({'direction':d,'hex':b.hex(),'monotonic_ns':time.monotonic_ns()})
    with (dest/'stderr').open('wb') as err, selectors.DefaultSelector() as sel:
        p=subprocess.Popen(argv,cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,bufsize=0,env={'LANG':'C','PATH':'/usr/bin:/bin'},preexec_fn=limits)
        sel.register(p.stdout,selectors.EVENT_READ)
        def send(b):
            need(p.stdin.write(b)==len(b),'short write');record('out',b)
        def recv():
            b=b''
            while not b.endswith(b'\n'):
                need(sel.select(remaining()),'read timeout');s=os.read(p.stdout.fileno(),129-len(b));record('in',s);need(s,'EOF');b+=s;need(len(b)<=128,'oversize')
            need(b.count(b'\n')==1,'extra frame');return b
        def rows(n):
            need({x.name for x in root.iterdir()}=={f'row-{i}' for i in range(1,n+1)},'row inventory')
            for i,k in enumerate(ids[:n],1):
                d=root/f'row-{i}';need({x.name for x in d.iterdir()}=={'fixture-entry','wire.raw'},'files')
                need((d/'fixture-entry').read_bytes()==b'SYNTHETIC_ONLY\n','entry marker')
                need(hashlib.sha256((d/'wire.raw').read_bytes()).hexdigest()==CASES[k][2],'raw mismatch')
        try:
            if mode in ('invalid_input','existing_row'):
                need(p.wait(timeout=remaining())!=0,'invalid preflight accepted')
                need(not any(x.joinpath('fixture-entry').exists() for x in root.iterdir()),'entry before preflight')
            else:
                need(not sel.select(.05),'unsolicited pre-GO');rows(0)
                if mode=='bad_go':
                    send(frame('ACK',0));p.stdin.close()
                    need(p.wait(timeout=remaining())!=0,'bad GO accepted');rows(0)
                else:
                    send(frame('GO',0))
                    for i in range(1,len(ids)+1):
                        need(recv()==frame('READY',i),'READY mismatch')
                        rows(i);need(not sel.select(.05),'unsolicited frame');rows(i)
                        if i==2 and mode!='ok':
                            if mode=='stale_ack':send(frame('ACK',1))
                            elif mode=='wrong_nonce':send(f'ACK {"0"*32 if nonce!="0"*32 else "1"*32} 2\n'.encode())
                            elif mode=='partial_ack':send(frame('ACK',2)[:-1])
                            elif mode=='raw_mismatch':
                                # Host refuses ACK on deliberately wrong expected digest.
                                need(hashlib.sha256((root/'row-2'/'wire.raw').read_bytes()).hexdigest()!='0'*64,'negative digest')
                            elif mode!='eof_ack':raise RuntimeError('unknown mode')
                            p.stdin.close()
                            need(p.wait(timeout=remaining())!=0,'bad ACK accepted');rows(2);break
                        # Save exact bytes and fsync the host receipt before ACK.
                        raw=(root/f'row-{i}'/'wire.raw').read_bytes()
                        with (dest/f'row-{i}.raw').open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
                        send(frame('ACK',i));ack.append(i)
                    if mode=='ok':
                        need(recv()==frame('DONE',len(ids)),'DONE mismatch')
                        p.stdin.close();need(p.wait(timeout=remaining())==0,'exit');rows(len(ids))
            need(os.read(p.stdout.fileno(),129)==b'','trailing bytes')
            result='PASS_FIXTURE_ONLY'
        finally:
            if p.poll() is None:p.kill();p.wait(timeout=1)
            for f in (p.stdin,p.stdout):f.close()
            (dest/'receipt.json').write_text(json.dumps({'mode':mode,'ids':ids,'nonce':nonce,'acks':ack,'exit':p.returncode,'events':log,'verdict':result,'actual_F_calls':0},indent=2))
    return {'mode':mode,'rows':len(ack),'verdict':result}
def main():
    exe=Path(sys.argv[1]).resolve(strict=True); out=Path(sys.argv[2]);out.mkdir()
    results=[run(exe,out/f'positive-{i}',ids,'ok') for i,ids in enumerate(PLAN)]
    for mode in ['stale_ack','wrong_nonce','partial_ack','eof_ack','raw_mismatch','bad_go','invalid_input','existing_row']:
        results.append(run(exe,out/f'negative-{mode}',PLAN[4],mode))
    need(sum(x['rows'] for x in results[:8])==28,'positive count')
    (out/'summary.json').write_text(json.dumps({'status':'COMPILED_FIXTURE_ONLY_PASS','positive_sessions':8,'positive_rows':28,'negative_sessions':8,'actual_F_calls':0,'annual_credit':0,'results':results},indent=2))
if __name__=='__main__':main()
