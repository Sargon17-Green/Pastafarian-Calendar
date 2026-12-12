// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// አግዕዝ ሚዛነ ኀበ ክፍላት። መልስ አሐደ ቍጽረ በትራፈ p።
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using U=std::uint16_t;
using W=std::uint32_t;
using D=std::uint64_t;
using Row=std::vector<U>;

static void check(bool ok) {
    if (!ok) throw std::runtime_error("E_TX");
}

struct Field {
    W p, reciprocal;
    Row f, g;
    W reduce(W v) const {
        const W r=v-W((D(v)*reciprocal)>>32)*p;
        return r>=p ? r-p : r;
    }
    Field(W prime,int n): p(prime),reciprocal(W((D(1)<<32)/p)),f(n+1,1),g(n+1,1) {
        for (int i=1;i<=n;++i) f[i]=U(reduce(W(f[i-1])*i));
        W r=1,t=f.back();
        for (W e=p-2;e;e>>=1) {
            if (e&1) r=reduce(r*t);
            t=reduce(t*t);
        }
        g[n]=U(r);
        for (int i=n;i>0;--i) g[i-1]=U(reduce(W(g[i])*i));
        check(g[0]==1);
    }

    // በበመስመር አብዝኅ ድምረ ዘቀደመ በC። ፍልጥ በfactorial ለድኅራዊ ባሕቲቱ።
    Row side(int s,const std::vector<int>& v,int count) const {
        Row row;
        for (int j=0;j<count;++j) {
            const int old=int(row.size()), k=v[j]-1;
            row.resize(s+1);
            W acc=(j==0);
            for (int d=0;d<=s;++d) {
                if (d<old) {
                    acc+=row[d];
                    if (acc>=p) acc-=p;
                }
                const W c=reduce(reduce(W(f[s-d+k])*g[k])*g[s-d]);
                row[d]=U(reduce(c*acc));
            }
            s+=v[j];
        }
        for (int d=0;d<int(row.size());++d) row[d]=U(reduce(W(row[d])*g[s-d]));
        return row;
    }
};

struct Sum {
    const Field& field;
    int cutoff;
    Row pool;
    W P=0,Q=0,A=0,reads=0,writes=0,peak=0,leaves=0,terms=0,diffs=0;
    Sum(const Field& mod,int k,int n): field(mod),cutoff(k),pool(4*n+64) {}
    static W digits(W v) {return W(v>=256)+W((v&255)!=0);}
    W add(W a,W b) {
        A+=(a!=0 && b!=0);
        W v=a+b;
        return v>=field.p ? v-field.p : v;
    }
    W next(W s,W a,W b) {
        const bool pay=a>1 && b>1;
        P+=pay;
        Q+=pay*digits(a)*digits(b);
        A+=(s!=0 && a!=0 && b!=0);
        return field.reduce(s+a*b);
    }
    void take(int end) {
        check(end>=0 && std::size_t(end)<=pool.size());
        peak=std::max(peak,W(end));
    }
    void difference(U* dst,const U* a,const U* b,int n) {
        reads+=2*n;
        writes+=n;
        diffs+=n;
        for (int i=0;i<n;++i) {
            A+=(a[i]!=0 && b[i]!=0);
            dst[i]=U(a[i]+(a[i]<b[i] ? field.p : 0)-b[i]);
        }
    }
    void merge(U* dst,const U* a,int x,int h) {
        reads+=x;
        writes+=h;
        int i=0;
        for (;i<x-h;++i) dst[i]=U(add(a[i],a[h+i]));
        for (;i<h;++i) dst[i]=a[i];
    }

    // እስከ አርባዕቱ ድምራት በአሐዱ ንባብ ዘውስጥ።
    template<int B>
    W block(const U* a,int x,const U* b,const U* w,W total) {
        std::array<U,B> sums{},win{};
        for(int j=0;j<B;++j) win[j]=w[j];
        reads+=B;
        for(int i=0;i<x;++i) {
            const W ai=a[i];
            ++reads;
            for (int j=0;j<B;++j) sums[j]=U(next(sums[j],ai,win[j]));
            if (i+1<x) {
                for(int j=1;j<B;++j) win[j-1]=win[j];
                win[B-1]=w[i+B];
                ++reads;
            }
        }
        for(int j=0;j<B;++j) total=next(total,sums[j],b[j]);
        reads+=B;
        return total;
    }

    W eval(const U* a,int x,const U* b,int y,const U* w,int pos) {
        if (x<y) return eval(b,y,a,x,w,pos);
        if (y<=cutoff) {
            take(pos+2*std::min(y,4));
            ++leaves;
            terms+=x*y;
            W total=0;
            for(int j=0;j<y;j+=4) {
                switch(y-j) {
                    case 1: total=block<1>(a,x,b+j,w+j,total); break;
                    case 2: total=block<2>(a,x,b+j,w+j,total); break;
                    case 3: total=block<3>(a,x,b+j,w+j,total); break;
                    default: total=block<4>(a,x,b+j,w+j,total);
                }
            }
            return total;
        }
        const int h=(x+1)/2;
        if (y<=h) {
            const W low=eval(a,h,b,y,w,pos);
            return add(low,eval(a+h,x-h,b,y,w+h,pos));
        }
        // አሐዱ መካን ለሠለስቱ ልደት በተራ። ሚዛን ዘማእከል ኢይትጸሐፍ።
        const int n=2*h-1,m=x+y-2*h-1;
        check(m>=1 && h+n<=x+y-1);
        take(pos+2*h);
        U* buf=pool.data()+pos;
        difference(buf,w,w+h,n);
        const W low=eval(a,h,b,h,buf,pos+n);
        difference(buf,w+2*h,w+h,m);
        const W high=eval(a+h,x-h,b+h,y-h,buf,pos+m);
        const W both=add(low,high);
        merge(buf,a,x,h);
        merge(buf+h,b,y,h);
        return add(both,eval(buf,h,buf+h,h,w+h,pos+2*h));
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int s,m,u,k;
    W p;
    while (std::cin>>s) {
        check(bool(std::cin>>m>>p>>u>>k) && s>=0 && s<=5778 && m>=2 && m<=47);
        check(p>5778 && p<=65521 && u>=1 && u<m && k>=1 && k<=5778);
        for(W d=2;d*d<=p;++d) check(p%d);
        int top=s;
        std::vector<int> v(m);
        for (int& t:v) {
            check(bool(std::cin>>t) && t>=2 && t<=123);
            top+=--t;
        }
        check(top+m<=5778);
        Field mod(p,top);
        const Row a=mod.side(s,v,u);
        std::reverse(v.begin(),v.end());
        const Row b=mod.side(0,v,m-u);
        const int x=int(a.size()),y=int(b.size());
        check(x+y-2<=top);
        std::reverse(mod.f.begin(),mod.f.end());
        Sum z(mod,k,x+y);
        W result=z.eval(a.data(),x,b.data(),y,mod.f.data(),0);
        std::cout<<p<<' '<<u<<' '<<k<<' '<<x<<' '<<y<<' '<<result
            <<' '<<z.P<<' '<<z.Q<<' '<<z.A<<' '<<z.reads<<' '<<z.writes
            <<' '<<z.peak<<' '<<z.leaves<<' '<<z.terms<<' '<<z.diffs<<'\n';
    }
    return std::cin.eof() && std::cout ? 0:1;
}
