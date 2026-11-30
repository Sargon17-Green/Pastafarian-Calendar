"""Independent arbitrary-precision regression for Discovery04; no imports from Fortran or other branches."""
import subprocess
import sys

M = 2**127 - 1
def save(x):
    return (x - 1) % M + 1

def simultaneous(i, row):
    w,b,s,m,r = row
    return tuple(map(save, (w*w+3*b+i, b*b+5*s+w, s*s+7*m+b,
                            m*m+11*r+s, r*r+13*w+m)))

def sequential(i, row):
    w,b,s,m,r = row
    w = save(w*w+3*b+i)
    b = save(b*b+5*s+w)
    s = save(s*s+7*m+b)
    m = save(m*m+11*r+s)
    r = save(r*r+13*w+m)
    return w,b,s,m,r

def require(condition, message):
    if not condition:
        raise SystemExit(message)

def main():
    require(len(sys.argv)==2, "usage: oracle.py NATIVE_EXE")
    row = (17,29,43,71,101)
    cases = []
    for i in range(2,47):
        cases.append((i,row))
        row = simultaneous(i,row)
    cases.append(cases[0]) # repeat after last row: isolation / reproducibility
    require(simultaneous(*cases[0])==(378,1073,2375,6195,10493), "canonical first row")
    require(sequential(*cases[0])==(378,1434,3780,9932,25047), "legacy first row")
    require([save(x) for x in (M,2*M,3*M,M+1)]==[M,M,M,1], "SAVE boundary")
    input_text = "".join(" ".join(map(str,(i,*r)))+"\n" for i,r in cases)
    run = subprocess.run([sys.argv[1]],input=input_text,text=True,capture_output=True,timeout=25)
    from pathlib import Path
    Path("evidence/native.stdout").write_text(run.stdout)
    Path("evidence/native.stderr").write_text(run.stderr)
    Path("evidence/native-exit.txt").write_text(str(run.returncode)+"\n")
    require(run.returncode==0 and not run.stderr, "native process failure")
    observed = [tuple(map(int,line.split())) for line in run.stdout.splitlines()]
    require(len(observed)==46,"row count")
    red=fields=0
    for k,((i,r),actual) in enumerate(zip(cases,observed)):
        expected=simultaneous(i,r)
        raw=sequential(i,r)
        require(actual==(i,*raw),f"legacy mismatch at {k}")
        require(all(1<=x<=M for x in actual[1:]),f"range {k}")
        if k<45:
            count=sum(a!=b for a,b in zip(actual[1:],expected))
            require(count==4 and actual[1]==expected[0],f"divergence {k}")
            red+=bool(count)
            fields+=count
        print(i,*r,*actual[1:],*expected,sep="|")
    require(observed[0]==observed[-1],"repeat mismatch")
    require((red,fields)==(45,180),"census")
    print("STAGE08_NATIVE_RAW=46/46; EXPECTED_RED=45/45; DIVERGENT_FIELDS=180/225; REPEAT=1/1")
    print("STAGE08_DISCOVERY04_OBSERVATION_PASS_NOT_PATCH")
if __name__=="__main__":
    main()
