"""Verifieer het vaste historische archief en start de begrensde Node-CLI.
Gebruik: python3 discovery24_node_cli_proef.py ARCHIEF.zip
De procesgrenzen zijn aanvullend, geen bewijs van volledige interne precharge.
"""
import hashlib
import io
import json
import pathlib
import resource
import subprocess
import sys
import zipfile
SHA = "6248274e28c22d33d0d97985ab3444e7c541cb12c1580e7878ab21b39617a636"
BRON = "f7bdac4b655942e05a240c2f3277403f0862e675"
PROJECT = "PC-BRANCH-CLOJURE-DUTCH"
def eis(b, melding):
    if not b:
        raise ValueError(melding)
def archief_invoer(p):
    with p.open("rb") as f:
        raw = f.read(12462)
    eis(len(raw) == 12461 and hashlib.sha256(raw).hexdigest() == SHA, "archiefhash")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        verwacht = {"discovery24_canonical_dp_input.json", "discovery24_canonical_dp_result.json", "discovery24_dp_python_selftest.log"}
        eis(set(z.namelist()) == verwacht and len(z.infolist()) == 3, "archiefleden")
        eis(sum(i.file_size for i in z.infolist()) <= 65536, "uitpakgrens")
        eis(z.testzip() is None, "CRC")
        invoer = z.read("discovery24_canonical_dp_input.json")
        a = json.loads(invoer)
        b = json.loads(z.read("discovery24_canonical_dp_result.json"))
    eis(a["project_id"] == b["project_id"] == PROJECT and a["source_sha"] == b["source_sha"] == BRON, "bron")
    eis(a["profile"] == b["profile"] and a["weaving_rank"] == b["weaving_rank"] == a["production_weaving_rank"] and a["weaving_total"] == b["production_weaving_total"], "archiefgegevens")
    eis(b["status"] == "DP_FEASIBILITY_UNPROVEN" and b["numeric_witness_emitted"] is False and b["stage2_accepted"] is False, "historische status")
    return invoer
def begrens():
    resource.setrlimit(resource.RLIMIT_CPU, (240, 245))
    resource.setrlimit(resource.RLIMIT_FSIZE, (65536, 65536))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
def main():
    eis(len(sys.argv) == 2, "geef exact één ZIP-pad")
    invoer = archief_invoer(pathlib.Path(sys.argv[1]))
    cli = pathlib.Path(__file__).resolve().with_name("discovery24_node_cli_proef.mjs")
    r = subprocess.run(["node", "--max-old-space-size=512", str(cli)], input=invoer,
                       capture_output=True, timeout=250, preexec_fn=begrens, check=False)
    if r.returncode:
        sys.stderr.buffer.write(r.stderr[:4096])
        raise SystemExit(1)
    eis(len(r.stdout) <= 16384 and not r.stderr, "uitvoergrens")
    uit = json.loads(r.stdout)
    eis(uit["status"] == "QA_DEELMETRIEKEN_CLI_PASS" and uit["numeric_witness"] is None and uit["stage2_accepted"] is False, "QA-status")
    uit.update(archief_sha256=SHA, archief_crc="3/3", bron_sha=BRON,
               node_exit=r.returncode, cpu_limiet_s=240, wand_limiet_s=250, v8_heap_limiet_mib=512)
    print(json.dumps(uit, sort_keys=True, separators=(",", ":")))
if __name__ == "__main__":
    main()
