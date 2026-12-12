// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ስሌተ አሐዱ ድምር በክፍለ አርባዕቱ ዘእንበለ ጽሕፈተ ክፍላተ ብዜት።
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using U = std::uint16_t;
using W = std::uint32_t;
using D = std::uint64_t;
using Row = std::vector<U>;

static void require(bool ok) {
    if (!ok) throw std::logic_error("E_DOT");
}

static W digits(W a) { return (a>255)+((a&255)!=0); }

struct Field {
    int top;
    W p, reciprocal;
    Row f, g;
    std::vector<W> nz, pairs;
    W reduce(W a) const {
        const W t=a-W((D(a)*reciprocal)>>32)*p;
        return t>=p ? t-p : t;
    }
    Field(int n, W prime): top(n), p(prime), reciprocal(W((D(1)<<32)/p)),
                           f(n+1,1), g(n+1,1), nz(n+2), pairs(n+2) {
        for (int i=1; i<=n; ++i) f[i]=U(reduce(W(f[i-1])*i));
        W inv=1, a=f[n];
        for (W k=p-2; k; k>>=1) {
            if (k&1) inv=reduce(inv*a);
            a=reduce(a*a);
        }
        g[n]=U(inv);
        for (int i=n; i; --i) g[i-1]=U(reduce(W(g[i])*i));
        for (int i=0; i<=n; ++i) {
            require(W(f[i])*g[i]%p==1);
            nz[i+1]=nz[i]+(f[i]>1);
            pairs[i+1]=pairs[i]+(f[i]>1 ? digits(f[i]):0);
        }
    }
};

// እምሠንጠረዥ ዘfactorial በድምረ ዘቀደመ ቈጽር ጽምዳት ለኵሉ መፍለጢያ።
struct Price {
    W nonzero=0, normP=0, normQ=0, innerP=0, innerQ=0;
    void add(const Field& mod, int i, int other, W v, W inverse, W value) {
        nonzero+=value!=0;
        if (v>1 && inverse>1) {
            ++normP;
            normQ+=digits(v)*digits(inverse);
        }
        if (value>1) {
            int hi=mod.top-i+1;
            innerP+=mod.nz[hi]-mod.nz[hi-other];
            innerQ+=digits(value)*(mod.pairs[hi]-mod.pairs[hi-other]);
        }
    }
    void print() const {
        std::cout << ' ' << nonzero << ' ' << normP << ' ' << normQ << ' ' << innerP << ' ' << innerQ;
    }
};

static Row side(const Field& mod, const std::vector<int>& v, int s, int rows, bool profile) {
    Row prev;
    for (int j=0; j<rows; ++j) {
        const int k=v[j]-1, old=int(prev.size()), end=s+v[j];
        prev.resize(s+1);
        W acc=j==0;
        for (int d=0; d<=s; ++d) {
            if (d<old) {
                acc+=prev[d];
                if (acc>=mod.p) acc-=mod.p;
            }
            const int x=s-d;
            const W c=mod.reduce(mod.reduce(W(mod.f[x+k])*mod.g[k])*mod.g[x]);
            prev[d]=U(mod.reduce(acc*c));
        }
        if (profile || j+1==rows) {
            const int other=mod.top-end-v[j+1]+1;
            require(other>0);
            Price stats;
            for (int d=0; d<=s; ++d) {
                W inv=mod.g[end-d], val=mod.reduce(prev[d]*inv);
                if (profile) stats.add(mod,d,other,prev[d],inv,val);
                else prev[d]=U(val);
            }
            if (profile) stats.print();
        }
        s=end;
    }
    return prev;
}

struct Counts {
    W products=0, pairs=0, adds=0;
    W next(const Field& mod, W s, W a, W b) {
        const bool pay=a>1 && b>1;
        products+=pay;
        pairs+=pay*digits(a)*digits(b);
        adds+=(s!=0 && a!=0 && b!=0);
        // 65520² + 65520 < 2^32።
        return mod.reduce(s+a*b);
    }
    void print() const { std::cout << ' ' << products << ' ' << pairs << ' ' << adds; }
};

template<int B>
static void group(const Field& mod, const Row& inner, const Row& outer, int base,
                  Counts& in, Counts& out, W& total, W& iv, W& fv) {
    std::array<U,B> sums{}, window{};
    for (int j=0; j<B; ++j) window[j]=mod.f[mod.top-base-j];
    fv+=B;
    const int x=int(inner.size());
    for (int d=0; d<x; ++d) {
        W value=inner[d];
        ++iv;
        for (int j=0; j<B; ++j) sums[j]=U(in.next(mod,sums[j],value,window[j]));
        if (d+1<x) {
            for (int j=1; j<B; ++j) window[j-1]=window[j];
            window[B-1]=mod.f[mod.top-base-d-B];
            ++fv;
        }
    }
    for (int j=0; j<B; ++j) total=out.next(mod,total,sums[j],outer[base+j]);
}

static void dot(const Field& mod, const Row& inner, const Row& outer) {
    Counts in, out;
    W total=0, iv=0, fv=0;
    const int y=int(outer.size());
    require(int(inner.size())+y-2<=mod.top);
    for (int b=0; b<y; b+=4) {
        switch (y-b) {
            case 1: group<1>(mod,inner,outer,b,in,out,total,iv,fv); break;
            case 2: group<2>(mod,inner,outer,b,in,out,total,iv,fv); break;
            case 3: group<3>(mod,inner,outer,b,in,out,total,iv,fv); break;
            default: group<4>(mod,inner,outer,b,in,out,total,iv,fv);
        }
    }
    std::cout << ' ' << inner.size() << ' ' << y << ' ' << total << ' ' << iv << ' ' << fv;
    in.print();
    out.print();
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int s,m,u,rev;
    W p;
    while (std::cin>>s) {
        require(bool(std::cin>>m>>p>>u>>rev) && s>=0 && s<=5778 && m>=2 && m<=47);
        require(0<=u && u<m && (rev==0 || rev==1) && p>5778 && p<=65521);
        for (W i=2; i*i<=p; ++i) require(p%i);
        int top=s;
        std::vector<int> v(m);
        for (int& t:v) {
            require(bool(std::cin>>t) && t>=2 && t<=123);
            top+=--t;
        }
        require(top+m<=5778);
        const Field mod(top,p);
        std::cout << p << ' ' << u << ' ' << rev;
        Row a=side(mod,v,s,u ? u:m-1,!u);
        std::reverse(v.begin(),v.end());
        Row b=side(mod,v,0,u ? m-u:m-1,!u);
        if (u) dot(mod,rev ? b:a,rev ? a:b);
        std::cout << '\n';
    }
    return std::cin.eof() && std::cout ? 0:1;
}
