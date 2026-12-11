#!/usr/bin/env python3
"""Apply the guarded V450 outer process-list diagnostic patch; never execute it."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

OLD_SHA256 = "cecc07b08ca6c87ac15c93c2e27951420c8133ab923af8f886e9a402952ef310"
NEW_SHA256 = "b472ca13642b0ed0bdbfa17dc2702f108798717edb2c960b67773878125c91b4"

OLD_IMAGE = """def image_path(handle):
 k=C.WinDLL('kernel32',use_last_error=True);f=k.QueryFullProcessImageNameW;f.restype=w.B;f.argtypes=[w.H,w.D,C.c_wchar_p,C.POINTER(w.D)]
 buf=C.create_unicode_buffer(2048);n=w.D(len(buf))
 if not f(handle,0,buf,C.byref(n)):raise C.WinError(C.get_last_error())
 return buf.value
"""
NEW_IMAGE = OLD_IMAGE + """
def process_image(pid):
 k=C.WinDLL('kernel32',use_last_error=True);op=k.OpenProcess;op.restype=w.H;op.argtypes=[w.D,w.B,w.D]
 handle=op(0x1000,0,pid)
 if not handle:return {'pid':pid,'open_error':C.get_last_error()}
 close=k.CloseHandle;close.restype=w.B;close.argtypes=[w.H]
 try:return {'pid':pid,'image':image_path(handle)}
 except Exception as e:return {'pid':pid,'error':type(e).__name__+': '+str(e)}
 finally:close(handle)

def process_inventory(pids):
 return [process_image(pid) for pid in pids]
"""
OLD_SAMPLE = """ def sample():
  data=backend.peek_read(min(4096,131072-len(out)+1));out.extend(data);need(len(out)<=131072,'outer worker receipt pipe cap')
  s=backend.snapshot();a=backend._account();ids=job_ids(backend)['pids']
  if s.root_exited:
   need(a.active==0 and (not ids or set(ids)<={backend.pid,member_pid} if member_pid else set(ids)<={backend.pid}),'outer exited process list')
  else:
   need(backend.pid in ids and len(ids)<=2,'outer process list')
   if member_pid is not None:need(set(ids)<={backend.pid,member_pid},'outer process identity')
  need(len(r['samples'])<14000,'outer sample bound')
  r['samples'].append({'ms':ms(),'pids':ids,'active':a.active,'total':a.total,'root_exited':s.root_exited,'root_exit_code':s.root_exit_code,'pipe_eof':s.pipe_eof})
  return s,a,ids
"""
NEW_SAMPLE = """ def sample():
  data=backend.peek_read(min(4096,131072-len(out)+1));out.extend(data);need(len(out)<=131072,'outer worker receipt pipe cap')
  # Query the Job PID list before the process-handle snapshot. The reverse order
  # can observe root_exited=False, then lose the root PID before QueryInformationJobObject.
  job=job_ids(backend);ids=job['pids'];s=backend.snapshot();a=backend._account()
  def reject(label):
   detail={'reason':label,'job_id_list':job,'pids':ids,'worker_pid':backend.pid,'compiler_pid':member_pid,'active':a.active,'total':a.total,'root_exited':s.root_exited,'root_exit_code':s.root_exit_code,'pipe_eof':s.pipe_eof,'processes':process_inventory(ids),'elapsed_ms':ms()}
   r['process_list_violation']=detail
   write_json(evidence/'outer_process_list_violation.json',detail)
   raise ValueError(label)
  if s.root_exited:
   allowed={backend.pid,member_pid} if member_pid is not None else {backend.pid}
   if a.active!=0 or (ids and not set(ids)<=allowed):reject('outer exited process list')
  else:
   if backend.pid not in ids or len(ids)>2:reject('outer process list')
   if member_pid is not None and not set(ids)<={backend.pid,member_pid}:reject('outer process identity')
  need(len(r['samples'])<14000,'outer sample bound')
  r['samples'].append({'ms':ms(),'assigned':job['assigned'],'listed':job['listed'],'pids':ids,'active':a.active,'total':a.total,'root_exited':s.root_exited,'root_exit_code':s.root_exit_code,'pipe_eof':s.pipe_eof})
  return s,a,ids
"""

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path)
    ap.add_argument("--receipt", type=Path)
    args = ap.parse_args()
    receipt = {
        "status": "FAIL",
        "source": str(args.source),
        "compiler_executed": False,
        "link_executed": False,
        "native_executed": False,
    }
    try:
        original = args.source.read_bytes()
        receipt["source_before_sha256"] = sha(original)
        if sha(original) != OLD_SHA256:
            raise ValueError("outer source base SHA-256 mismatch")
        text = original.decode("utf-8")
        if text.count(OLD_IMAGE) != 1 or text.count(OLD_SAMPLE) != 1:
            raise ValueError("outer source patch markers are not unique")
        patched = text.replace(OLD_IMAGE, NEW_IMAGE).replace(OLD_SAMPLE, NEW_SAMPLE)
        compile(patched, str(args.source), "exec")
        data = patched.encode("utf-8")
        receipt["source_after_sha256"] = sha(data)
        receipt["bytes"] = len(data)
        if sha(data) != NEW_SHA256:
            raise ValueError("outer source patched SHA-256 mismatch")
        tmp = args.source.with_suffix(args.source.suffix + ".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, args.source)
        receipt.update({
            "status": "PATCH_APPLIED_STATIC",
            "syntax_compile": "PASS",
            "source_executed": False,
            "compiler_created": False,
            "compiler_resumed": False,
            "patch": "outer process-list snapshot ordering and fail-closed PID/image diagnostics",
        })
        if args.receipt:
            args.receipt.parent.mkdir(parents=True, exist_ok=True)
            args.receipt.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(receipt, separators=(",", ":")))
        return 0
    except Exception as exc:
        receipt["error"] = type(exc).__name__ + ": " + str(exc)
        if args.receipt:
            args.receipt.parent.mkdir(parents=True, exist_ok=True)
            args.receipt.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(receipt, separators=(",", ":")), file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
