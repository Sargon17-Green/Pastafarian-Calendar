// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// በተራ d↑ ወj↑ ቈጽር ጽምዳተ አኃዝ ዘኢኮኑ ዜሮ ወቀዳሚ ንባበ c(k,x)።
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using W = std::uint32_t;
using U = std::uint16_t;

static void check(bool ok) {
    if (!ok) throw std::logic_error("E_INPUT");
}

struct Field {
    W p;
    std::vector<W> f, g;
    Field(int n, W prime): p(prime), f(n+1, 1), g(n+1, 1) {
        for (int i=1; i<=n; ++i) f[i] = f[i-1]*i%p;
        W x=f[n], t=1;
        for (W m=p-2; m; m/=2) {
            if (m&1) t=t*x%p;
            x=x*x%p;
        }
        check(t*f[n]%p==1);
        g[n]=t;
        for (int i=n; i>0; --i) g[i-1]=g[i]*i%p;
    }
};

struct Row {
    int y, k;
    W acc=0;
    unsigned count=0, pairs=0, adds=0, active=0, fresh=0, links=0;
};

static void side(int s, const std::vector<int>& lengths, const Field& field) {
    const W p=field.p;
    const int n=int(lengths.size())-1;
    std::vector<Row> rows;
    std::array<std::vector<U>, 122> table;
    std::array<std::vector<unsigned char>, 122> seen;
    int y=s;
    for (int j=0; j<n; ++j) {
        int k=lengths[j]-2;
        rows.push_back(Row{y, k});
        auto& c=table[k];
        for (int x=int(c.size()); x<=y; ++x)
            c.push_back(U(field.f[x+k]*field.g[k]%p*field.g[x]%p));
        seen[k].resize(c.size());
        y+=k+1;
    }
    int start=0;
    for (int d=0; d<=rows.back().y; ++d) {
        while (rows[start].y<d) ++start;
        W v=0;
        for (int j=start; j<n; ++j) {
            Row& r=rows[j];
            if (!j) r.acc=1;
            else {
                r.adds+=(r.acc && v);
                r.acc+=v;
                if (r.acc>=p) r.acc-=p;
                r.links+=(d<rows[j-1].y && r.acc);
            }
            const int x=r.y-d;
            const W a=r.acc, c=table[r.k][x];
            if (a>1 && c>1) {
                ++r.count;
                const W ah=a>=256, ch=c>=256;
                r.pairs+=(1+ah)*(1+ch);
                r.active+=((a%256!=0)+ah)*((c%256!=0)+ch);
                auto& hit=seen[r.k][x];
                r.fresh+=!hit;
                hit=1;
            }
            v=a*c%p;
        }
    }
    for (const auto& r: rows) {
        check(r.fresh<=r.count && r.count<=r.active && r.active<=r.pairs && r.adds<=r.links);
        std::cout << ' ' << r.count << ' ' << r.pairs << ' ' << r.adds
                  << ' ' << r.active << ' ' << r.fresh << ' ' << r.links;
    }
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int s, m;
    W p;
    while (std::cin>>s) {
        check(bool(std::cin>>m>>p) && s>=0 && s<=5778 && m>=2 && m<=47 && p>5778 && p<=65521);
        for (W k=2; k*k<=p; ++k) check(p%k);
        int total=s;
        std::vector<int> lengths(m);
        for (int& t: lengths) {
            check(bool(std::cin>>t) && t>=2 && t<=123);
            total+=t;
        }
        check(total<=5778);
        const Field field(total,p);
        std::cout << p;
        side(s,lengths,field);
        std::reverse(lengths.begin(),lengths.end());
        side(0,lengths,field);
        std::cout << '\n';
    }
    return std::cin.eof() && std::cout ? 0:1;
}
