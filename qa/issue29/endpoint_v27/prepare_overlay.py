from pathlib import Path
import difflib,hashlib,json,shutil,subprocess
P=Path(__file__).resolve().parent
ROOT=Path(subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip())
E=P/'evidence'
def need(ok,msg):
    if not ok: raise RuntimeError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
pins={
 'src/normative_oracle.adb':'0be8f8ab4ddef26d34963d5567707a511ebda50b',
 'src/normative_oracle.ads':'c4588566076798dd394feeab580ebc3d38c09744',
 'src/canonical_full_weave_gmp_v164.adb':'947c3325b705d61504f09dc1d46275ed14f52249',
 'src/canonical_full_weave_gmp_v164.ads':'0b68edf7eddbc33869358bcfcc21e32465fc591e',
 'src/canonical_wide_rank_gmp_v164.adb':'52b8814c2ab1924cdebafe893a65d97cd3ccfa61',
 'src/canonical_wide_rank_gmp_v164.ads':'14b94e81534e98cfdb07be3824076bd2085ea',
 'src/month_weaving.ads':'183c0e4d9538ae1defe1b63eb3871ffe7feee991',
 'src/exact_math.ads':'3ab9c5325858e5ef2d7fa59ab6d30d0c1ff523aa',
 'src/exact_math.adb':'4b014d2e6a467ec606493c6c977e8cc184fea40a',
 'pastafari_calendar.gpr':'eb8ac4b64f8f1fddb22087a51c5f4ccd508684d7',
 'qa/issue29/endpoint_v23/endpoint_weave_v16.adb':'4895487903c00e280ea8357e5855c4666ba31013',
 'qa/issue29/endpoint_v23/endpoint_weave_v16.ads':'f990b6d6bbad56a33a4f63a82ccc34e25caa213b'}
# Correct literal spec pin (the Git blob is the authority).
pins['src/canonical_wide_rank_gmp_v164.ads']='14b94e81534e98cfdb07be3824076bd7082385ea'
for f,h in pins.items(): need(blob((ROOT/f).read_bytes())==h,'source pin '+f)
need(sha((ROOT/'qa/issue29/endpoint_v23/endpoint_weave_v16.adb').read_bytes())=='de0d4ebe979cf0a479a090da3569dde208e5e07802b1610a584d661ba49cba4f','candidate SHA')
E.mkdir(exist_ok=False)
o=P/'overlay';o.mkdir()
shutil.copytree(ROOT/'src',o/'src')
(o/'tests').mkdir()
shutil.copy2(ROOT/'tests/stage01_tests.adb',o/'tests/stage01_tests.adb')
shutil.copy2(ROOT/'pastafari_calendar.gpr',o/'pastafari_calendar.gpr')
a=(ROOT/'src/normative_oracle.adb').read_bytes()
s=a.decode('utf-8')
context='with Canonical_Full_Weave_GMP_V164;\n'
extra='with Endpoint_Weave_V16;\nwith Endpoint_Integration_V27;\n'
anchor='   end Choose_Month_Weaving;\n'
oldcall='Weave : constant Natural_Array := Choose_Month_Weaving (Structure_R, Month_Lengths);'
newcall='Weave : constant Natural_Array := Choose_Month_Weaving_D_QA (Structure_R, Month_Lengths);'
newfn='''
   -- Isolated V27 overlay only. Original H function remains intact above.
   function Choose_Month_Weaving_D_QA
     (Structure_R : Sauce_Result; Lengths : Natural_Array) return Natural_Array
   is
      package G renames GNATCOLL.GMP.Integers;
      F : Endpoint_Weave_V16.Family;
   begin
      Stage13_Trace ("month_weave_issue29_gmp_patch_begin");
      Endpoint_Weave_V16.Build
        (F, Endpoint_Weave_V16.Natural_Array (Lengths));
      declare
         Number_Of_Weaves : G.Big_Integer;
         Global_Rank : G.Big_Integer;
         Stream : constant Answer_Stream :=
           Ask_Bowl (Structure_R, 4, Seal_Month_Weaving);
         Result : constant Endpoint_Weave_V16.Natural_Array :=
           Endpoint_Integration_V27.Finish
             (F, Stream.First, Stream.Direction_Step,
              Number_Of_Weaves, Global_Rank);
      begin
         Stage13_Trace ("month_weave_issue29_gmp_patch_done");
         return Natural_Array (Result);
      end;
   end Choose_Month_Weaving_D_QA;
'''
for x in (context,anchor,oldcall): need(s.count(x)==1,'overlay anchor')
t=s.replace(context,context+extra).replace(anchor,anchor+newfn).replace(oldcall,newcall)
need(t.replace(extra,'',1).replace(newfn,'',1).replace(newcall,oldcall,1).encode()==a,'reverse exact')
start=s.index('   function Choose_Month_Weaving\n');end=s.index(anchor,start)+len(anchor)
need(s[start:end] in t,'H function mutated')
(o/'src/normative_oracle.adb').write_bytes(t.encode())
(E/'overlay_normative_oracle.adb').write_bytes(t.encode())
(E/'overlay.diff').write_text(''.join(difflib.unified_diff(s.splitlines(True),t.splitlines(True),fromfile='original/src/normative_oracle.adb',tofile='overlay/src/normative_oracle.adb')))
chain=P/'chain_src';chain.mkdir()
for n in ('endpoint_weave_v16.adb','endpoint_weave_v16.ads'):
    for target in (chain,o/'src'): shutil.copy2(P.parent/'endpoint_v23'/n,target/n)
for n in ('endpoint_integration_v27.adb','endpoint_integration_v27.ads'):
    for target in (chain,o/'src'): shutil.copy2(P/n,target/n)
for n in ('canonical_wide_rank_gmp_v164.adb','canonical_wide_rank_gmp_v164.ads'):
    shutil.copy2(ROOT/'src'/n,chain/n)
shutil.copy2(P/'chain_driver.adb',chain/'chain_driver.adb')
need(not any('normative' in x.name or 'full_weave' in x.name for x in chain.iterdir()),'chain source isolation')
for n in ('canonical_full_weave_gmp_v164.adb','canonical_full_weave_gmp_v164.ads'):
    need((o/'src'/n).read_bytes()==(ROOT/'src'/n).read_bytes(),'H package mutated')
(E/'source_receipt.json').write_text(json.dumps({'pins':pins,'overlay_sha256':sha(t.encode()),'original_sha256':sha(a),'reverse_exact':True,'original_H_function_retained':True,'chain_sources':{x.name:sha(x.read_bytes()) for x in sorted(chain.iterdir())}},indent=2)+'\n')
print('OVERLAY_STATIC_PASS reverse_exact=1 H_retained=1 F=0')
