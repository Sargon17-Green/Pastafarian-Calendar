#!/usr/bin/env python3
"""ضوابط اصطناعية لفلتر قراءة العناوين. لا تستعمل المفسر أو برامج المصفوفة."""
from pathlib import Path
import os,json,signal,subprocess,tempfile
import stage23_heap_model as m

TEST=r'''
#include <cassert>
#include <cstdlib>
#include <cstring>
#include <iostream>
using namespace std;
constexpr int cap=512;
int cell[cap], z=320;
#include "stage23_shadow_returns.inc"
int main(int argc,char** argv){
    assert(argc==2);
    int fault=atoi(argv[1]);
    input_end=62; floor_addr=150;
    cell[300]=2; cell[301]=170; cell[302]=180;
    cell[170]=cell[180]=6;
    for(int i=1;i<=6;++i){
        int p=200+i*4;
        cell[170+i]=p;
        cell[180+i]=i;
        cell[p]=cell[p+1]=1;
        cell[p+2]=i;
    }
    switch(fault){
        case 1:valid(62);break;
        case 2:valid(149);break;
        case 3:valid(320);break;
        case 4:valid(-1);break;
        case 5:cell[300]=1;break;
        case 6:cell[170]=5;break;
        case 7:cell[302]=90;break;
        case 8:cell[171]=319;break;
        case 9:cell[205]=0;break;
        case 10:cell[206]=512;break;
        case 11:hidden[206]=1;break;
        case 12:finish(3,319,0);break;
    }
    finish(40,150,300);
    if(fault==13)valid(303);
    if(fault==14)valid(207);
    if(fault==15)valid(150);
    valid(61);
    assert(links[40]==35 && totals[40]==1);
    int found=0;
    for(int p=150;p<z;++p){
        bool live=(p>=300 && p<=302)||(p>=170 && p<=176)||(p>=180 && p<=186)
                  ||(p>=204 && p<=226 && (p-204)%4!=3);
        assert(live==!hidden[p]);
        if(live){valid(p);++found;}
    }
    assert(found==35);
    cout<<found<<endl;
}
'''


def main():
    if not __debug__:
        raise RuntimeError("يلزم تفعيل التأكيدات")
    home=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as temp:
        d=Path(temp)
        (d/'control.cpp').write_text(TEST)
        m.run(['g++','-std=c++17','-O2','-I',str(home),str(d/'control.cpp'),'-o',str(d/'test')],d/'build',30)
        failures=['p<input_end || p>=floor_addr']*4+['cell[p]==2','cell[p]==size','p<input_end || p>=floor_addr',
                  'p<=z-count','digits<=64','cell[p+2+i]<512','!hidden[p]','z==before']+['!hidden[p]']*3
        for i,expected in enumerate(['']+failures):
            a=subprocess.run([str(d/'test'),str(i)],capture_output=True,timeout=5,preexec_fn=m.limits,
                             env={**os.environ,'LC_ALL':'C'})
            if i:
                assert a.returncode==-signal.SIGABRT and not a.stdout and expected.encode() in a.stderr,(i,a)
            else:
                assert a.returncode==0 and a.stdout==b'35\n' and not a.stderr
        print(json.dumps(dict(positive=1,reachable=35,rejected=len(failures),native_interpreter_executed=False)))


if __name__=='__main__':
    main()
