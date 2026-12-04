"""Strict offline V39 wire/evidence validator. Does not start any process.
Receipts must be created by a trusted supervisor in a fresh exclusive directory.
This validator is not a proof of process identity, resource enforcement or freshness.
"""
import re, hashlib
from dataclasses import dataclass

KEYS=(b'C',b'T',b'YEAR',b'CUTLET_INDEX',b'DAY_IN_CUTLET',b'MONTH_INDEX',b'DAY_IN_MONTH')
DECIMAL=re.compile(rb'(?:0|-?[1-9][0-9]*)\Z')
HEX=re.compile(r'[0-9a-f]{64}\Z')
MAX_BYTES=2*1024*1024
# Offline qualification policy only, not a change to the Ada numeric domain.
MAX_DECIMAL_DIGITS=4096

def sha(raw): return hashlib.sha256(raw).hexdigest()
def require(ok,reason):
    if not ok: raise ValueError(reason)

def decimal(raw):
    require(DECIMAL.fullmatch(raw) is not None,'NONCANONICAL_DECIMAL')
    require(len(raw.lstrip(b'-'))<=MAX_DECIMAL_DIGITS,'DECIMAL_RESOURCE_LIMIT')
    # Chunked conversion avoids Python's decimal-string conversion limit.
    negative=raw.startswith(b'-'); digits=raw[1:] if negative else raw
    v=0
    for i in range(0,len(digits),9):
        chunk=digits[i:i+9]; v=v*10**len(chunk)+int(chunk)
    return -v if negative else v

@dataclass(frozen=True)
class Request:
    request_id: str
    c: int
    t: int
    source_commit: str
    binary_sha256: str
    expected: tuple

def validate(req,receipt,raw,stdout,stderr,cutlets,months,seen):
    require(req.request_id and req.request_id not in seen,'DUPLICATE_REQUEST')
    require(receipt.get('request_id')==req.request_id,'REQUEST_ID')
    require(receipt.get('source_commit')==req.source_commit,'SOURCE_COMMIT')
    require(HEX.fullmatch(req.binary_sha256) is not None and receipt.get('binary_sha256')==req.binary_sha256,'BINARY_HASH')
    require(type(receipt.get('exit')) is int and receipt['exit']==0,'PROCESS_EXIT')
    require(receipt.get('timeout') is False,'TIMEOUT_OR_UNKNOWN')
    require(receipt.get('fresh_exclusive_directory') is True,'DIRECTORY_NOT_FRESH')
    require(stdout==stderr==b'' and receipt.get('stdout_sha256')==sha(stdout) and receipt.get('stderr_sha256')==sha(stderr),'CONSOLE_BYTES')
    require(isinstance(raw,bytes) and 0<len(raw)<=MAX_BYTES,'MISSING_OR_OVERSIZED')
    require(receipt.get('raw_sha256')==sha(raw),'RAW_HASH')
    require(raw.endswith(b'\n') and b'\r' not in raw and b'\x00' not in raw,'FRAMING')
    try: raw.decode('utf-8',errors='strict')
    except UnicodeDecodeError as exc: raise ValueError('UTF8') from exc
    lines=raw[:-1].split(b'\n')
    require(len(lines)==10 and lines[0]==b'V39','SCHEMA_OR_ROW_COUNT')
    vals=[]
    for line,key in zip(lines[1:8],KEYS):
        prefix=key+b'=';require(line.startswith(prefix),'FIELD_ORDER');vals.append(decimal(line[len(prefix):]))
    c,t,y,k,kd,m,md=vals
    require((c,t)==(req.c,req.t),'ORDERED_INPUTS')
    require(1<=k<=17 and 1<=m<=47 and kd>0 and md>0,'FIELD_RANGE')
    require(lines[8]==b'CUTLET='+cutlets[k].encode('utf-8') and lines[9]==b'MONTH='+months[m].encode('utf-8'),'NATIVE_NAMES')
    require(tuple(vals[2:])==req.expected,'REFERENCE_MISMATCH')
    seen.add(req.request_id)
    return tuple(vals)
