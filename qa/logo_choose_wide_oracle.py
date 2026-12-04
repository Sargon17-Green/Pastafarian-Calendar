#!/usr/bin/env python3
"""Independent oracle and Native fixture generator for QA-only CHOOSE.WIDE."""
import argparse
from pathlib import Path

M = sum(d*10000**i for i,d in enumerate([5727,8410,7158,7303,3168,2317,469,8346,1411,170]))

def initial(b,n,f,t):
    k=1
    while b**k<n:
        k+=1
    return b**k, 1+sum(((f-1+j*t)%b)*b**j for j in range(k))

def oracle(b,n,f,t,literal):
    s,w=initial(b,n,f,t)
    if literal:
        while w>(s//n)*n:
            w=1+(w-1+t)%s
    else:
        end=(s//n)*n
        if w>end:
            distance=(s-w+1) if t==1 else (w-end)
            w=1+(w-1+t*distance)%s
    assert 1<=w<=(s//n)*n
    return 1+(w-1)%n

def fold_model(b,n,f,t):
    weight,w=1,1
    while True:
        w+=(f-1)*weight
        weight*=b
        if weight>=n:
            limit=weight-weight%n
            return 1+(w-1)%n if w<=limit else (1 if t==1 else n)
        f+=t
        if f<1: f=b
        if f>b: f=1

def bi(x):
    if x==0: return '[0 [0]]'
    d=[]
    sign=1 if x>0 else -1
    x=abs(x)
    while x:
        x,r=divmod(x,10000)
        d.append(str(r))
    return '['+str(sign)+' ['+' '.join(d)+']]'

def cases():
    for b in range(2,6):
        for n in range(1,b**3+1):
            for f in range(1,b+1):
                for t in (-1,1):
                    yield b,n,f,t,True
    for p in (1,2,3):
        s=M**p
        for n in (s//2+1,s-1,s,s+1):
            for f in (1,2,M-1,M):
                for t in (-1,1):
                    yield M,n,f,t,False

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    lines=['load "src/exact_integer.logo','load "src/stage02_context.logo',
           'load "qa/logo_choose_wide_candidate.logo',
           'make "CWCOUNT 0','to qa.cw.check :got :expected',
           '  if not equalp :got :expected [print (list "CW_FAIL :CWCOUNT :got :expected) bye]',
           '  make "CWCOUNT (:CWCOUNT + 1)','end']
    counts=[0,0]
    for b,n,f,t,small in cases():
        want=oracle(b,n,f,t,small)
        assert fold_model(b,n,f,t)==want
        counts[0 if small else 1]+=1
        stream='['+bi(f)+' '+str(t)+']'
        call=('qa.cw.choose '+stream+' '+bi(n)+' '+bi(b)) if small else ('monster.stage02.choose.wide '+stream+' '+bi(n))
        lines.append('qa.cw.check ('+call+') '+bi(want))
    bad=[
        ('"bad',bi(3),bi(2)),('[]',bi(3),bi(2)),
        ('['+bi(1)+']',bi(3),bi(2)),
        ('['+bi(1)+' 1 0]',bi(3),bi(2)),
        ('['+bi(0)+' 1]',bi(3),bi(2)),
        ('['+bi(3)+' 1]',bi(3),bi(2)),
        ('[[1 [1 0]] 1]',bi(3),bi(2)),
        ('['+bi(1)+' 0]',bi(3),bi(2)),
        ('['+bi(1)+' 2]',bi(3),bi(2)),
        ('['+bi(1)+' "bad]',bi(3),bi(2)),
        ('['+bi(1)+' 1]',bi(0),bi(2)),
        ('['+bi(1)+' 1]',bi(-1),bi(2)),
        ('['+bi(1)+' 1]','[1 [1 0]]',bi(2)),
        ('['+bi(1)+' 1]',bi(3),bi(1)),
    ]
    for stream,n,b in bad:
        lines.append('qa.cw.check (qa.cw.choose '+stream+' '+n+' '+b+') []')
    assert counts==[1956,96] and len(bad)==14
    lines.extend(['print (list "CW_NATIVE_CHECKS :CWCOUNT)','print "CW_NATIVE_PASS','bye'])
    args.output.write_text('\n'.join(lines)+'\n',encoding='ascii')
    print('CW_HOST_SMALL 1956')
    print('CW_HOST_ANALYTIC 96')
    print('CW_NATIVE_EXPECTED 2066')
    print('CW_HOST_PASS')

if __name__=='__main__':
    main()
