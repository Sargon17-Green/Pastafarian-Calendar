"""Pure exact command construction; no child invocation under the incident hold."""
from pathlib import Path
import hashlib,json
C="-15055671";FIRST=-15057702;LAST=-15053459
BOUNDARY="ad64cc51522d7f19cb8a238e2a6a418e75203c6cbfe017c394f623edeb882e78"
STOP_NEW_NATIVE_SOAK_DISPATCH=True
def require_native_admission():
    # Intentionally no flag, environment variable, or CLI override.
    raise PermissionError("Issue 29 hold: native dispatch disabled pending reviewed admission")
def commands(t,python,java,adapter,sources,jar,pywork,ktwork):
    if type(t) is not int or not FIRST<=t<=LAST:raise ValueError("outside exact pilot")
    paths=[Path(x) for x in (python,java,adapter,sources,jar,pywork,ktwork)]
    if any(not x.is_absolute() for x in paths):raise ValueError("absolute staging paths required")
    py,jv,ad,src,j,pw,kw=map(str,paths)
    if pw==kw:raise ValueError("distinct evidence directories")
    pyargv=[py,"-I","-B",ad,"--sources-root",src,"--calculation-day",C,
        "--first-target-day",str(t),"--last-target-day",str(t),
        "--boundary-evidence-sha256",BOUNDARY,"--raw-out",str(Path(pw)/"native-raw.jsonl"),
        "--normalized-out",str(Path(pw)/"native-normalized.jsonl"),"--receipt-out",str(Path(pw)/"transport-receipt.json")]
    ktargv=[jv,"-Xmx512m","-XX:MaxDirectMemorySize=128m","-XX:MaxMetaspaceSize=192m",
        "-XX:ReservedCodeCacheSize=64m","-XX:ActiveProcessorCount=2","-cp",j,
        "pastafari.Post55ProductionDateBridge"]
    return {"REF-41":{"argv":pyargv,"stdin":b"","required_environment":{"PASTAFARI_SOAK_RESOURCE_ADMITTED":"1"}},
        "PROD-KT-CY":{"argv":ktargv,"stdin":f"{C}\t{t}\n".encode("ascii"),
        "raw_windows_crlf_policy":"preserve original bytes; comparator framing adaptation not implemented"}}
