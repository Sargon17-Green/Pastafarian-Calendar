#!/usr/bin/env python3
"""اختبارات الاحتفاظ وشواهد الطفرات. لا تعديل للمصدر ولا قبول للمرحلة."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import stage23_new_source_replay as qa
import stage23_guarded_checks as guarded
import stage23_retained_recheck as keep
import stage23_design_witnesses as design

HERE = Path(__file__).resolve().parent
E = qa.E
PIN = '7535df63ab7ef42049618ef1135667da1ef3bd17a5691764fc53097c45f6f4bc'
KEEP = '8fd48e9c270a65059f3ea47ab9f5261bd27e6448c86e313b299aaa1d905adadd'
REPLAY = '1891764e27fc6c310343394f12049acb7afdfafa57f655fb2ea1de7d1473f723'
WITNESSES = '145e2f9ab9683ef6273475558dcf937131b032f777c01115ea4231c9275a216e'
CHEAP = ('old_epoch','old_direction')


def check_identity():
    env = os.environ
    assert env['GITHUB_RUN_ATTEMPT']=='1' and env['GITHUB_REF']=='refs/heads/FALSE+العربية'
    assert env['GITHUB_EVENT_NAME']=='push'
    assert subprocess.check_output(['git','rev-parse','HEAD','HEAD^{tree}']).decode().splitlines()==[qa.LOCK,qa.TREE]
    assert (E/'runtime_observed.txt').read_text().strip()==env['RUNTIME_PIN']==qa.RT
    assert qa.sha(Path('upstream/false_int').read_bytes())==qa.BINARY
    assert qa.LOCK==env['SOURCE_PIN']==design.PIN==keep.LOCK
    assert qa.LIMIT==2**31 and qa.TIMEOUT==600
    return dict(project_id='PC-BRANCH-FALSE-ARABIC',source_pin=qa.LOCK,source_tree=qa.TREE,runtime_pin=qa.RT,
                runtime_sha256=qa.BINARY,workflow_head=env['GITHUB_SHA'],run_id=env['GITHUB_RUN_ID'],
                attempt=env['GITHUB_RUN_ATTEMPT'],preparation_sha256=PIN,witness_sha256=WITNESSES,
                control_artifact=16552631160,replay_artifact=16622667807,
                double_full_executed=False,stage_acceptance=False,production_promotion=False)


def prepare(out,prior):
    # يُولّد الضابط للمطابقة مع الأثر المقبول، ولا يُنفّذ ثانية.
    subprocess.run([sys.executable,'-B',str(HERE/'stage23_design_witnesses.py'),'.',str(out)],
                   timeout=75,check=True)
    subprocess.run([sys.executable,'-B',str(HERE/'stage23_design_programs.py'),'.',
                    str(out/'witnesses.json'),str(out/'programs')],timeout=45,check=True)
    assert qa.sha((out/'programs/preparation.json').read_bytes())==PIN
    assert qa.sha((out/'witnesses.json').read_bytes())==WITNESSES
    raw=(prior/'receipt.json').read_bytes()
    assert qa.sha(raw)==REPLAY
    replay=json.loads(raw)
    assert replay['runtime_sha256']==qa.BINARY and replay['source_pin']==qa.LOCK
    assert replay['run_id']=='48988150782' and replay['attempt']=='1' and replay['passed']
    assert replay['workflow_head']=='3f2271143a67f42d028f8e0999828f047950bf4c'
    probe=qa.cheap_measurements((prior/'probe/stdout.txt').read_bytes())
    assert probe['heap_samples']==replay['probe']['heap_samples']
    assert probe['interleaving_heap_expected']==replay['results'][0]['heap_cells']==73235522
    original=(prior/'1/program.false').read_bytes()
    expected=(prior/'prepared_expected.json').read_bytes()
    program,block=keep.build(original,expected)
    assert qa.sha(program)==KEEP
    assert block.count(b'S23_KEEP_')==192
    controls=keep.controls(block,json.loads(expected))
    assert controls==dict(positive=1,cell_mutants=136,overlap_mutants=6,register_mutants=13)
    (out/'retained.false').write_bytes(program)
    (out/'retained_block.false').write_bytes(block)
    (out/'original.false').write_bytes(original)
    (out/'expected.json').write_bytes(expected)
    (out/'interleaving_receipt.json').write_bytes(raw)
    (out/'probe.stdout').write_bytes((prior/'probe/stdout.txt').read_bytes())
    qa.dump(out/'controls.json',controls)
    guarded.guard.prepare(out/'guarded',prior)
    assert qa.sha((out/'guarded/receipt.json').read_bytes())==guarded.GUARD_PIN


def expected(entry,path):
    return (1,entry['stdout_expected'].encode(),os.fsencode(path)+entry['stderr_after_program_path'].encode())


def main():
    if not __debug__:
        raise RuntimeError('يلزم تفعيل التأكيدات')
    info=check_identity()
    task=os.environ['CASE_NAME']
    assert task in ('gate','retained','guarded',*design.MUTANTS[2:])
    report=dict(info,case=task,results=[],passed=False)
    qa.dump(E/'receipt.json',report)
    if task=='gate':
        source=E/'prepared'
        prepare(source,Path('prior'))
    else:
        gate=json.loads(Path('gate/receipt.json').read_bytes())
        assert all(gate[k]==v for k,v in info.items())
        assert gate['case']=='gate' and gate['passed'] and [r['label'] for r in gate['results']]==list(CHEAP)
        assert all(r['passed'] and r['exit_code']==1 for r in gate['results'])
        source=Path('gate/prepared')
        shutil.copyfile(source/'programs/preparation.json',E/'preparation.json')
    raw=(source/'programs/preparation.json').read_bytes()
    assert qa.sha(raw)==PIN and qa.sha((source/'witnesses.json').read_bytes())==WITNESSES
    cases=json.loads(raw)['cases']
    if task=='guarded':
        guarded.run(report,source)
        return
    for name in CHEAP if task=='gate' else [task]:
        if name=='retained':
            data=(source/'retained.false').read_bytes()
            assert qa.sha(data)==KEEP
            original=(source/'original.false').read_bytes()
            assert data==keep.build(original,(source/'expected.json').read_bytes())[0]
            assert qa.sha((source/'interleaving_receipt.json').read_bytes())==REPLAY
            delta=qa.cheap_measurements((source/'probe.stdout').read_bytes())['delta']
            def target(path):
                return qa.expected_streams('interleaving',path,original,delta)
            report.update(retained_rechecks=192,final_stack_guard=True,cheap_delta=delta)
        else:
            data=(source/'programs'/(name+'.false')).read_bytes()
            item=cases[name]
            assert qa.sha(data)==item['program_sha256']
            def target(path):
                return expected(item,path)
        rec,_=qa.process(name,data,target,timeout=30 if name in CHEAP else 600)
        report['results'].append(rec)
        qa.dump(E/'receipt.json',report)
    report['passed']=True
    qa.dump(E/'receipt.json',report)


if __name__=='__main__':
    main()
