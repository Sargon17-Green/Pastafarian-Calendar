// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ፍትነተ Zech በክፍል፤ ዋጋ ዘግብር አኮ ልክዐ ጊዜ SM83።
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using U=uint32_t; using W=uint64_t; using V=std::vector<uint16_t>;
constexpr U TOP=5778,CRT=7974,LIMIT=98134,RESERVE=4096;
struct Root {U g; W trial, powers, mul;};
U powm(U a,U e,U p,W& mul){U r=1;while(e){if(e&1){r=W(r)*a%p;++mul;}a=W(a)*a%p;++mul;e>>=1;}return r;}
Root root(U p){U n=p-1,m=n;std::vector<U> fs;Root r{};for(U q=2;q*q<=m;++q){++r.trial;if(m%q==0){fs.push_back(q);while(m%q==0){m/=q;++r.trial;}}}if(m>1)fs.push_back(m);for(U g=2;g<p;++g){bool ok=true;for(U q:fs){++r.powers;if(powm(g,n/q,p,r.mul)==1){ok=false;break;}}if(ok){r.g=g;return r;}}assert(false);return r;}
struct Cost {W mul=0, init=0, writes=0, reads=0, batches=0, peak=0;};
V build(U p,U g,U width,bool half,Cost& c){U n=p-1,h=n/2;V z(h,n);c.init+=h;for(U lo=1;lo<p;lo+=width){U hi=std::min(p,lo+width);V d(hi-lo,n);c.init+=d.size();++c.batches;c.peak=std::max(c.peak,W(2)*(h+d.size())+CRT);U x=1;for(U i=0;i<h;++i){U a=x+1;assert(a<p);if(a>=lo&&a<hi){assert(d[a-lo]==n);d[a-lo]=i;++c.writes;}x=W(x)*g%p;}assert(x==n);x=1;auto visit=[&](U a,U e){if(a>=lo&&a<hi){++c.reads;U i=d[a-lo];if(i!=n){assert(z[i]==n);z[i]=e;++c.writes;}}};for(U e=0;e<(half?h:n);++e){visit(x,e);if(half)visit(p-x,e+h);x=W(x)*g%p;}assert(x==(half?n:1));c.mul+=h+(half?h:n);}return z;}
V factorial(U p,U g,Cost& c){U n=p-1,h=n/2;V f(TOP+1,n);f[0]=0;c.init+=f.size();c.peak=std::max(c.peak,W(n)+2*f.size()+CRT);U x=1;auto put=[&](U a,U e){if(a<=TOP){assert(f[a]==n);f[a]=e;++c.writes;}};for(U e=0;e<h;++e){put(x,e);put(p-x,e+h);x=W(x)*g%p;}assert(x==n);c.mul+=h;for(U i=1;i<=TOP;++i){assert(f[i]<n);f[i]=(U(f[i-1])+f[i])%n;c.reads+=2;++c.writes;}return f;}
int main(){std::vector<bool> prime(65536,true);prime[0]=prime[1]=false;for(U i=2;i*i<prime.size();++i)if(prime[i])for(U j=i*i;j<prime.size();j+=i)prime[j]=false;std::cout<<"p g mode width batches entries rootTrial rootPowers rootMul scanMul init writes reads peakBytes\n";for(U p=5779;p<=65535;++p)if(prime[p]){Root r=root(p);U g=r.g,n=p-1,h=n/2;V log(p,n),seq(n);U x=1;for(U e=0;e<n;++e){assert(log[x]==n);log[x]=e;seq[e]=x;x=W(x)*g%p;}assert(x==1&&seq[h]==n);V ref(h);for(U d=0;d<h;++d){ref[d]=log[seq[d]+1];assert(ref[d]<n);}U adaptive=std::min(n,(LIMIT-CRT-n-RESERVE)/2);assert(adaptive>0);for(U mode=0;mode<3;++mode){U w=mode==2?adaptive:8192;Cost c;V z=build(p,g,w,mode!=0,c);assert(z==ref&&c.writes==2*h&&c.reads==n);V f=factorial(p,g,c);U a=1;for(U i=1;i<=TOP;++i){a=W(a)*i%p;assert(seq[f[i]]==a);}assert(c.peak<=LIMIT&&(mode!=2||c.peak+RESERVE<=LIMIT));std::cout<<p<<' '<<g<<' '<<mode<<' '<<w<<' '<<c.batches<<' '<<h<<' '<<r.trial<<' '<<r.powers<<' '<<r.mul<<' '<<c.mul<<' '<<c.init<<' '<<c.writes<<' '<<c.reads<<' '<<c.peak<<'\n';}}}
