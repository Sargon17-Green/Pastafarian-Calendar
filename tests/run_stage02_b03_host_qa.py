#!/usr/bin/env python3
"""Run B03 host isolation with a hard wall-clock watchdog and sampled RSS ceiling."""
import argparse
import hashlib
import json
import os
import pathlib
import signal
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
WATCHDOG_SECONDS = 300
RSS_LIMIT_BYTES = 1024 ** 3

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def rss_bytes(pid):
    try:
        for line in pathlib.Path('/proc', str(pid), 'status').read_text().splitlines():
            if line.startswith('VmRSS:'):
                return int(line.split()[1]) * 1024
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        pass
    return None

def kill_group(process):
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('evidence_dir')
    args = parser.parse_args()
    os.chdir(ROOT)
    out = pathlib.Path(args.evidence_dir)
    oracle = out / 'oracle.wasm'
    catalog = out / 'catalog.wasm'
    if not oracle.is_file() or not catalog.is_file():
        raise RuntimeError('compiled oracle/catalog WASM is missing')

    stdout_path = out / 'stdout.jsonl'
    stderr_path = out / 'stderr.txt'
    command = [
        'node', '--max-old-space-size=256',
        'tests/qa_b03_instance_isolation.mjs',
        str(oracle), str(catalog)
    ]
    started = time.monotonic()
    deadline = started + WATCHDOG_SECONDS
    peak = 0
    timed_out = False
    rss_exceeded = False
    with stdout_path.open('w', encoding='utf-8') as stdout, stderr_path.open('w', encoding='utf-8') as stderr:
        process = subprocess.Popen(
            command, stdout=stdout, stderr=stderr,
            start_new_session=True, text=True
        )
        while process.poll() is None:
            current = rss_bytes(process.pid)
            if current is not None:
                peak = max(peak, current)
                if current > RSS_LIMIT_BYTES:
                    rss_exceeded = True
            if rss_exceeded or time.monotonic() > deadline:
                timed_out = not rss_exceeded
                kill_group(process)
                break
            time.sleep(0.05)
        try:
            exit_code = process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            kill_group(process)
            exit_code = process.wait()

    receipt = {
        'project_id': 'PC-BRANCH-WAT-SPANISH',
        'branch': os.environ.get('GITHUB_REF_NAME'),
        'sha': os.environ.get('GITHUB_SHA'),
        'run_id': os.environ.get('GITHUB_RUN_ID'),
        'run_attempt': os.environ.get('GITHUB_RUN_ATTEMPT'),
        'native_runtime': 'Node.js WebAssembly host adapter QA',
        'native_executed': True,
        'exit_code': exit_code,
        'elapsed_seconds': round(time.monotonic() - started, 6),
        'watchdog_seconds': WATCHDOG_SECONDS,
        'rss_limit_bytes': RSS_LIMIT_BYTES,
        'peak_sampled_rss_bytes': peak,
        'node_heap_limit_mib': 256,
        'timed_out': timed_out,
        'rss_limit_exceeded': rss_exceeded,
        'stdout_sha256': sha256(stdout_path),
        'stderr_sha256': sha256(stderr_path),
        'oracle_wasm_sha256': sha256(oracle),
        'catalog_wasm_sha256': sha256(catalog),
    }
    (out / 'execution-receipt.json').write_text(
        json.dumps(receipt, indent=2) + '\n', encoding='utf-8'
    )
    sys.stdout.write(stdout_path.read_text(encoding='utf-8'))
    sys.stderr.write(stderr_path.read_text(encoding='utf-8'))
    print(json.dumps(receipt, separators=(',', ':')))
    if exit_code != 0 or timed_out or rss_exceeded:
        raise RuntimeError('B03 host isolation failed: ' + json.dumps(receipt, separators=(',', ':')))

if __name__ == '__main__':
    main()
