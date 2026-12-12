// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ተራ ዘክልኤ ወገን ወምሕባር ምስለ ምርመራ በበክፍል።
#include "sm83_v32_join_kara.hpp"
#include "sm83_v32_join_ntt.hpp"
#include <iostream>
#include <string>

using U = std::uint16_t;
using W = std::uint32_t;
using Q = std::uint64_t;
using Row = std::vector<U>;

static void check(bool ok) {
    if (!ok) throw std::logic_error("E_JOIN");
}

struct Field {
    W p;
    Row f, g;
    U mul(W a, W b) const { return U(a*b%p); }

    Field(W prime, int top) : p(prime), f(top+1, 1), g(top+1, 1) {
        check(p > 5778 && p <= 65521);
        for (W d = 2; d*d <= p; ++d) check(p%d != 0);
        for (int i = 1; i <= top; ++i) f[i] = mul(i, f[i-1]);
        U x = f[top];
        for (W exponent = p-2; exponent; exponent >>= 1) {
            if (exponent&1) g[top] = mul(g[top], x);
            x = mul(x, x);
        }
        for (int i = top; i; --i) g[i-1] = mul(i, g[i]);
        check(g[0] == 1);
    }
};

struct Side {
    int y, cells = 0, read = 0;
    Row values;
    Side(const Field& mod, const std::vector<int>& v, int start, int step, int rows, int s)
        : y(s) {
        check(rows > 0);
        int last = s;
        for (int i = 0; i+1 < rows; ++i) last += v[start+step*i];
        values.reserve(last+1);
        Row c(last+1);
        for (int j = 0; j < rows; ++j) {
            const int t = v[start+step*j];
            const int old = int(values.size());
            values.resize(y+1);
            for (int x = 0; x <= y; ++x)
                c[x] = mod.mul(mod.mul(mod.f[x+t-1], mod.g[x]), mod.g[t-1]);
            U acc = j ? 0 : 1;
            for (int d = 0; d <= y; ++d) {
                if (d < old) {
                    const W a = W(acc)+values[d];
                    acc = U(a >= mod.p ? a-mod.p : a);
                    ++read;
                }
                values[d] = mod.mul(acc, c[y-d]);
                ++cells;
            }
            y += t;
        }
        check(int(values.size()) == last+1 && read == cells-last-1);
        for (int d = 0; d <= last; ++d) values[d] = mod.mul(values[d], mod.g[y-d]);
    }
};

static void emit(std::string& out, Q value, int width) {
    for (int i = 0; i < width; ++i) {
        out.push_back(static_cast<char>(value & 255));
        value >>= 8;
    }
    check(value == 0);
}

static void run(int s, int m, int u, W p) {
    check(0 <= s && s <= 5778 && 2 <= m && m <= 47 && 0 < u && u < m);
    std::vector<int> v(m);
    int top = s;
    for (int& t : v) {
        check(bool(std::cin >> t) && 2 <= t && t <= 123);
        top += --t;
    }
    check(top+m <= 5778);
    Field mod(p, top);
    Side left(mod, v, 0, 1, u, s);
    Side right(mod, v, m-1, -1, m-u, 0);
    check(left.y+right.y == top);
    Row().swap(mod.g);
    const Row& a = left.values;
    const Row& b = right.values;
    const int x = int(a.size()), y = int(b.size()), n = x+y-1;
    check(n <= 5726);
    const Q limit = Q(std::min(x, y))*(p-1)*(p-1);
    // ለምርመራ ባሕቲቱ ክልኤቱ ፍሬያት ይትዐቀቡ በአሐዱ ጊዜ።
    const Row k = join_kara::product(a, b, p);
    const auto c = join_ntt::product(a, b);
    check(int(k.size()) == n && int(c.size()) == n);
    W rk = 0, rn = 0;
    std::string payload;
    payload.reserve(2*(x+y)+6*n);
    for (U t : a) emit(payload, t, 2);
    for (U t : b) emit(payload, t, 2);
    for (int i = 0; i < n; ++i) {
        check(c[i] <= limit && c[i]%p == k[i]);
        rk = (rk+mod.mul(k[i], mod.f[top-i]))%p;
        rn = W((rn+c[i]*mod.f[top-i])%p);
        emit(payload, c[i], 6);
    }
    check(rk == rn);
    std::cout << p << ' ' << u << ' ' << x << ' ' << y << ' ' << left.cells+right.cells
              << ' ' << left.read+right.read << ' ' << join_kara::traffic(x, y)
              << ' ' << join_kara::scratch(x, y) << ' ' << rk << ' ' << rn << '\n';
    std::cout.write(payload.data(), std::streamsize(payload.size()));
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int s, m, u;
    W p;
    while (std::cin >> s) {
        check(bool(std::cin >> m >> u >> p));
        run(s, m, u, p);
    }
    return std::cin.eof() && std::cout ? 0 : 1;
}
