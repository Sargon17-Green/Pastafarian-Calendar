#!/usr/bin/env python3
"""Exercise the frozen shell gate up to and including its first Native create."""
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

WORKFLOW = ".github/workflows/befunge-qa31cy-v4-nested-dispatch.yml"
PIN = "b750df519e1de87afd9e98a685c4ad4a0ba2ed75"
IMAGE = "python@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7"

def workflow_block(root):
    raw = (root / WORKFLOW).read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() != PIN:
        raise ValueError("workflow blob mismatch")
    lines = raw.decode().splitlines()
    begin, = [i for i,l in enumerate(lines) if l.strip()=="require_controls_pass() {"]
    end, = [i for i,l in enumerate(lines) if l.strip().startswith('create_job --name "$native"')]
    if begin >= end or any(not line.startswith(" "*10) for line in lines[begin:end+1] if line):
        raise ValueError("unexpected workflow layout")
    return "\n".join(l[10:] for l in lines[begin:end+1])+"\n"

# Record entry into the exact create interface even if the shell aborts later.
# Docker mode uses a real bounded controls process and an inert Native sentinel.
SETUP = r'''set -euo pipefail
shard=probe
create_job() {
  local name="$2"
  echo "$name" >> "$out/create_calls"
  if [ "$mode" = docker ]; then
    if [ "$name" = "$controls" ]; then
      docker create --network=none --cpus=1 --memory=1g --pids-limit=128 --name "$name" "$image" sh -c "$fixture"
    else
      docker create --network=none --cpus=1 --memory=1g --pids-limit=128 --name "$name" "$image" true
    fi
  else
    echo "stand-in-$name"
  fi
}
check_config() {
  if [ "$mode" = docker ]; then
    test "$(docker inspect -f '{{.HostConfig.Memory}} {{.HostConfig.NanoCpus}} {{.HostConfig.PidsLimit}} {{.HostConfig.NetworkMode}}' "$1")" = '1073741824 1000000000 128 none'
  fi
}
if [ "$mode" = local ]; then
  timeout() { sh -c "$fixture"; }
  docker() { printf '%s\n' "$inspect_exit"; }
fi
'''

def probe(root, mode):
    block = workflow_block(root)
    cases = [
        ("exit17_good_marker", "echo CONTROLS_PASS; exit 17",17,False),
        ("wrong_marker", "echo FAIL",0,False),
        ("empty_log", ":",0,False),
        ("trailing_bad_line", "echo CONTROLS_PASS; echo FAIL",0,False),
        ("valid", "echo CONTROLS_PASS",0,True),
    ]
    if mode == "local":
        cases.append(("attach_success_inspect17", "echo CONTROLS_PASS",17,False))
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for i,(label,fixture,expected_exit,allow) in enumerate(cases):
            out=Path(tmp)/str(i)
            out.mkdir()
            controls=f"cy4-controls-{os.getpid()}-{i}"
            native=f"cy4-inert-{os.getpid()}-{i}"
            env=dict(os.environ,mode=mode,image=IMAGE,fixture=fixture,out=str(out),
                     native=native,controls=controls,inspect_exit=str(expected_exit))
            try:
                run=subprocess.run(["bash","-c",SETUP+block],env=env,timeout=45,
                                   capture_output=True,text=True)
                calls=(out/"create_calls").read_text().splitlines()
                marker=(out/"control_order_status.txt").is_file()
                present=None
                if mode=="docker":
                    names=subprocess.check_output(["docker","ps","-a","--format","{{.Names}}"],
                                                  text=True,timeout=10).splitlines()
                    present=native in names
                    if controls not in names or present!=allow:
                        raise ValueError((label,"container presence",present))
                    state=subprocess.check_output(["docker","inspect","-f","{{.State.ExitCode}}",controls],
                                                  text=True,timeout=10).strip()
                    if int(state)!=expected_exit:
                        raise ValueError((label,"actual fixture exit",state))
                if (run.returncode==0)!=allow or calls!=([controls,native] if allow else [controls]) or marker!=allow:
                    raise ValueError((label,run.returncode,calls,marker,run.stderr[-500:]))
                rows.append(dict(fixture=label,shell_exit=run.returncode,controls_exit=expected_exit,
                                 native_create_calls=calls.count(native),order_receipt=marker,
                                 inert_container_present=present))
            finally:
                if mode=="docker":
                    subprocess.run(["docker","rm","-f",controls,native],capture_output=True,timeout=15)
    return dict(workflow_blob=PIN,mode=mode,block_sha256=hashlib.sha256(block.encode()).hexdigest(),
                fixtures=rows,native_executed=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path("."))
    p.add_argument("--mode",choices=("local","docker"),required=True)
    args=p.parse_args()
    print(json.dumps(probe(args.root,args.mode),sort_keys=True,indent=2))
