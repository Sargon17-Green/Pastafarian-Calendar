// نموذج لقراءات الكومة على القفل الجديد. لا يحرّر خلايا في المفسر.
#include <algorithm>
#include <cassert>
#include <climits>
#include <iostream>
#include <vector>
using namespace std;
constexpr int cap=80000000;
int cell[cap], regv[128], top, boundary, base, number;
int &z=regv['z'];
long long reads, old_reads, drops;
unsigned char alive[cap];
vector<int> live;
int checked(long long x) {assert(x>=INT_MIN && x<=INT_MAX);return int(x);}
inline void put(int x){assert(top>=0 && top<cap);cell[top++]=x;}
inline int pop(){assert(top>0);return cell[--top];}
inline void append(){assert(top==z+1);++z;}
inline int get(int x){
    assert(0<=x && x<z);
    ++reads;
    if(x<boundary){assert(alive[x]);++old_reads;}
    return cell[x];
}
// ينفّذ ø بالعمق الفعلي. الخلية المؤقتة فوق الكومة تزحزح عنوان القراءة.
int shifted, shift_site;
inline void load(int line){
    int i=pop(), depth=z-i-1, offset=top-z;
    assert(depth>=0 && offset>=0);
    if(offset){
        assert(offset==1 && (!shift_site || shift_site==line));
        ++shifted;shift_site=line;
        assert(get(i)>0 && get(i+1)>0);
    }
    put(get(top-depth-1));
}
void call(int id);
inline void invoke(){
    int id=pop();
    assert(top==z+1 && id>=0 && id<=40);
    int f=get(id), before=z, parent=regv['k'];
    call(f);
    assert(regv['k']==parent && top==z+1 && z>=before);
    if(id>=1 && id<=4)assert(z==before);
}
// الجذور مأخوذة من سجلات العملية 40 عند كل حد. لا يُعامل عداد أو خانة كمقبض.
vector<int> next_live;
void range_live(int p,int n){
    assert(p>=0 && n>0 && p<=z-n);
    for(int i=p;i<p+n;++i){
        assert(i>=boundary || alive[i]);
        next_live.push_back(i);
    }
}
void big(int p){
    assert(p>=base+22 && p<=z-3);
    int n=cell[p+1];
    assert(cell[p]==1 && n>=1 && n<=15);
    range_live(p,n+2);
    for(int i=0;i<n;++i)assert(cell[p+2+i]>=0 && cell[p+2+i]<512);
    assert(cell[p+1+n]>0);
}
void table(int p,int size,int handles){
    assert(p>=base+22 && p<z && cell[p]==size);
    range_live(p,size+1);
    for(int i=1;i<=handles;++i)big(cell[p+i]);
}
void stage(int line){
    assert(z==top && regv['k']==base);
    range_live(0,base+22);
    if(line<=673)table(regv['y'],5,4);
    if(line>=671 && line<=674){
        int w=regv['w'];table(w,46,0);
        for(int i=1;i<=46;++i)table(cell[w+i],5,5);
    }
    if(line==672)table(regv['v'],7,7);
    if(line==673||line==674)table(regv['u'],46,46);
    if(line==674)table(regv['t'],6,6);
    if(line>=675){
        int p=regv['p'],o=regv['o'];
        if(line==675 || line==679){
            int root=regv[line==675?'s':'r'];
            range_live(root,3);assert(cell[root]==2);
            p=cell[root+1];o=cell[root+2];
        }
        if(line==678)p=regv['n'];
        table(p,6,6);table(o,6,0);
    }
    sort(next_live.begin(),next_live.end());
    next_live.erase(unique(next_live.begin(),next_live.end()),next_live.end());
    for(int i:live)alive[i]=0;
    next_live.swap(live);next_live.clear();
    for(int i:live)alive[i]=1;
    cout<<"S "<<line<<" "<<z<<" "<<z-boundary<<" "<<live.size()<<" "<<reads<<" "<<old_reads<<" "<<drops<<"\n";
    reads=old_reads=drops=0;
    boundary=z;
}
#include "generated.inc"

int main(){
    int n;
    while(cin>>number>>n){
        assert(n>=6 && n<=20);
        for(int i:live)alive[i]=0;
        live.clear();fill(begin(regv),end(regv),0);
        top=boundary=shifted=shift_site=0;
        reads=old_reads=drops=0;
        setup();
        assert(z==41 && top==z);
        for(int i=0,v;i<n;++i){assert(cin>>v);put(v);append();}
        int arg=z;
        put(41);append();put(43+cell[42]);append();
        vector<int> prefix(cell,cell+z);
        base=boundary=z;
        for(int i=0;i<base;++i){alive[i]=1;live.push_back(i);}
        vector<int> old(regv,regv+128);
        cout<<"P "<<number<<" "<<base<<"\n";
        put(arg);put(40);invoke();
        int root=pop();
        assert(top==z && root==z-4 && cell[z-1]==root);
        assert(equal(prefix.begin(),prefix.end(),cell));
        for(int i='a';i<'z';++i)assert(old[i]==regv[i]);
        int p=get(root+1),o=get(root+2);
        vector<int> closure;
        auto add=[&](int a,int count){
            assert(a>=base && a<=z-count);
            for(int j=0;j<count;++j)closure.push_back(a+j);
        };
        add(root,3);add(p,7);add(o,7);
        cout<<"R "<<root<<" "<<p<<" "<<o;
        for(int i=1;i<=6;++i){
            int h=get(p+i),length=get(h+1)+2;
            add(h,length);cout<<" "<<h;
        }
        sort(closure.begin(),closure.end());
        assert(adjacent_find(closure.begin(),closure.end())==closure.end());
        assert(closure.back()==z-2);
        cout<<" "<<closure.size()<<" "<<reads<<" "<<old_reads<<" "<<shifted<<" "<<shift_site<<"\nV";
        for(int i=1;i<=6;++i){
            int h=get(p+i);
            for(int j=0;j<cell[h+1]+2;++j)cout<<" "<<get(h+j);
        }
        for(int i=1;i<=6;++i)cout<<" "<<get(o+i);
        cout<<endl;
    }
}
