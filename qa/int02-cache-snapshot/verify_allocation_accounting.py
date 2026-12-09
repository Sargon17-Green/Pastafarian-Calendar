#!/usr/bin/env python3
"""静态核对大整数节点分配/释放计数及有限探针合同。"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
BIG = (ROOT / "big_integer.cob").read_text(encoding="utf-8")
RANK = (ROOT / "calendar_weaving_rank.cob").read_text(encoding="utf-8")
PROBE = (ROOT / "allocation_probe.cob").read_text(encoding="utf-8")
SUPPORT = (ROOT / "allocation_probe_support.c").read_text(encoding="utf-8")
WORKFLOW = (ROOT.parents[1] / ".github" / "workflows" / "int02-cache-snapshot-compile-only.yml").read_text(encoding="utf-8")

big_lines = BIG.splitlines()
alloc_sites = [(i, line) for i, line in enumerate(big_lines) if re.match(r"\s*ALLOCATE\s+", line, re.I)]
free_sites = [(i, line) for i, line in enumerate(big_lines) if re.match(r"\s*FREE\s+", line, re.I)]
assert len(alloc_sites) == 7, f"分配点数量改变：{len(alloc_sites)}"
assert sum("ARENA-NODE" in line.upper() for _, line in alloc_sites) == 1
assert sum("NODE-N" in line.upper() for _, line in alloc_sites) == 6
for i, line in alloc_sites:
    following = "\n".join(big_lines[i + 1:i + 5])
    assert re.search(r"ADD\s+1\s+TO\s+BI-LIVE-ALLOCATIONS", following, re.I), line
    assert re.search(r"PERFORM\s+UPDATE-PEAK", following, re.I), line
    if "ARENA-NODE" in line.upper():
        assert re.search(r"ADD\s+1\s+TO\s+BI-LIVE-ALLOCATIONS\s+BI-ARENA-COUNT", following, re.I)

assert len(free_sites) == 12, f"释放点数量改变：{len(free_sites)}"
for i, line in free_sites:
    following = "\n".join(big_lines[i + 1:i + 4])
    assert re.search(r"SUBTRACT\s+1\s+FROM\s+BI-LIVE-ALLOCATIONS", following, re.I), line
    if "ARENA-PTR" in line.upper():
        if not re.search(r"SUBTRACT\s+1\s+FROM\s+BI-LIVE-ALLOCATIONS\s+BI-ARENA-COUNT", following, re.I):
            paragraph_start = max(
                j for j in range(i)
                if re.fullmatch(r"[A-Z0-9-]+\\.", big_lines[j].strip(), re.I)
            )
            paragraph_name = big_lines[paragraph_start].strip().upper()
            assert paragraph_name == "FREE-ARENA.", line
            paragraph_text = "\n".join(big_lines[paragraph_start:])
            assert re.search(r"MOVE\s+0\s+TO\s+BI-ARENA-COUNT", paragraph_text, re.I), line

for op in ("HEAP-LIVE", "HEAP-PEAK", "HEAP-PEAK-RESET", "HEAP-CHUNK-LIVE", "HEAP-ARENA-LIVE", "HEAP-ARENA-HEAD"):
    assert f'WHEN "{op}"' in BIG, f"缺少计数操作：{op}"
assert re.search(r'WHEN "HEAP-PEAK-RESET"\s+MOVE BI-LIVE-ALLOCATIONS TO BI-PEAK-ALLOCATIONS', BIG)
assert re.search(r'WHEN "HEAP-CHUNK-LIVE"\s+COMPUTE LK-TEXT-LEN = BI-LIVE-ALLOCATIONS - BI-ARENA-COUNT', BIG)
head_start = BIG.index('WHEN "HEAP-ARENA-HEAD"')
head_end = BIG.find("WHEN ", head_start + 5)
head_block = BIG[head_start: head_end if head_end >= 0 else len(BIG)]
assert "BI-ARENA-HEAD" in head_block and "LK-REM-HEAD" in head_block
run_commands = []
inside_run_block = False
run_indent = 0
for line in WORKFLOW.splitlines():
    if not inside_run_block:
        match = re.match(r"^(\\s*)run:\\s*\\|\\s*$", line)
        if match:
            inside_run_block = True
            run_indent = len(match.group(1))
        continue
    if not line.strip():
        continue
    indent = len(line) - len(line.lstrip())
    if indent <= run_indent:
        inside_run_block = False
        continue
    command = line.strip()
    if not command.startswith("#"):
        run_commands.append(command)
probe_commands = [line for line in run_commands if "build/int02-allocation-probe" in line]
assert len(probe_commands) == 2, probe_commands
assert probe_commands[0].startswith("/usr/bin/prlimit ") and " -o build/int02-allocation-probe " in probe_commands[0]
assert probe_commands[1] == "test -s build/int02-allocation-probe"

rank_guard = RANK.index("ri-chunks > 1074")
scope_begin = RANK.index('move "SCOPE-BEGIN" to svc-op')
input_copy = RANK.index("address of lk-rank-in")
assert rank_guard < scope_begin < input_copy, "1075 块检查必须早于作用域创建和输入复制"
assert "cache-count(cache-flat-index) > 1074" in RANK
assert "svc-len > 1074" in RANK
ops = {x.upper() for x in re.findall(r'move\s+"([A-Z0-9-]+)"\s+to\s+svc-op', RANK, re.I)}
assert "DIV" not in ops and "MOD-EUCLID" not in ops, f"遍历路径出现未计入的通用除法操作：{ops}"

for count in ("1", "13", "1074", "1075"):
    assert re.search(rf"MOVE\s+{count}\s+TO\s+PROBE-COUNT", PROBE, re.I), f"探针缺少 {count} 块用例"
for token in ("HEAP-PEAK-RESET", "HEAP-LIVE", "HEAP-PEAK", "HEAP-CHUNK-LIVE", "HEAP-ARENA-LIVE", "HEAP-ARENA-HEAD", "CALENDAR-WEAVING-RANK", "qa_malloc_usable_size", "qa_proc_memory"):
    assert token in PROBE, f"探针缺少观测点：{token}"
for token in ("malloc_usable_size", "/proc/self/status", "VmPeak:", "VmHWM:"):
    assert token in SUPPORT, f"C 辅助程序缺少测量项：{token}"
assert "verify_mixed_vector_dominance.py" in WORKFLOW
assert "verify_allocation_accounting.py" in WORKFLOW
assert "allocation_probe.cob" in WORKFLOW
assert not re.search(r"^\s*(?:\./)?build/int02-allocation-probe(?:\s|$)", WORKFLOW, re.M), "仅编译工作流不得执行探针"

print("通过：7 个分配点、12 个释放点的计数覆盖；1075 块前置拒绝顺序；1/13/1074/1075 探针合同；仅编译工作流。")
