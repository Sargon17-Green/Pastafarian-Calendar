// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ክልኤቱ ድምር በአሐዱ ዙር። ምርመራ በኃይለ p ወበተረፈ n!።
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using U = std::uint16_t;
using W = std::uint32_t;

static void require(bool ok) {
    if (!ok) throw std::logic_error("E_PAIR");
}

struct Factorial {
    int p, e;
    W q = 1;
    std::vector<U> f, g, v, power;
    U mul(U a, U b) const { return U(W(a)*b % q); }
    int strip(int n) const {
        while (n % p == 0) n /= p;
        return n;
    }

    Factorial(int base, int depth, int n)
        : p(base), e(depth), f(n+1), g(n+1), v(n+1) {
        require(2 <= p && p <= 65535 && 1 <= e && e <= 15);
        for (int i = 2; i*i <= p; ++i) require(p % i != 0);
        for (int i = 0; i < e; ++i) {
            power.push_back(U(q));
            q *= p;
            require(q <= 65535);
        }
        f[0] = 1;
        for (int i = 1; i <= n; ++i) {
            int a = i;
            v[i] = v[i-1];
            while (a % p == 0) { a /= p; ++v[i]; }
            f[i] = mul(f[i-1], U(a));
        }
        // g[n] = f[n]^(φ(q)−1)።
        U x = f[n], z = 1;
        for (W h = q-q/p-1; h; h >>= 1) {
            if (h & 1) z = mul(z, x);
            x = mul(x, x);
        }
        g[n] = z;
        for (int i = n; i; --i) g[i-1] = mul(g[i], U(strip(i)));
        require(g[0] == 1);
    }

    U binom(int x, int k) const {
        int t = int(v[x+k])-v[x]-v[k];
        require(t >= 0);
        return t >= e ? 0 : mul(mul(f[x+k], g[k]), mul(g[x], power[t]));
    }
};

struct Totals {
    int reads = 0, writes = 0, fill = 0, cells = 0, zeros = 0;
    int empty = 0, unit = 0, products = 0, pairs = 0, adds = 0;

    void step(const Factorial& f, U c, U r, U& acc) {
        ++cells;
        if (!c) { ++zeros; return; }
        if (!r) { ++empty; return; }
        if (r == 1 || c == 1) ++unit;
        else {
            ++products;
            pairs += (1+(c >= 256))*(1+(r >= 256));
        }
        const U a = f.mul(c, r);
        if (a) {
            const W t = W(acc) + a;
            acc = U(t >= f.q ? t-f.q : t);
            ++adds;
        }
    }
};

static void solve(int s, int m, int rev, int p, int e) {
    require(0 <= s && s <= 5778 && 0 < m && m <= 47 && (rev == 0 || rev == 1));
    std::vector<int> k(m), y(m+1);
    for (auto& a : k) {
        require(bool(std::cin >> a) && 2 <= a && a <= 123);
        a -= 2;
    }
    if (rev) std::reverse(k.begin(), k.end());
    y[0] = rev ? 0 : s;
    for (int i = 0; i < m; ++i) y[i+1] = y[i]+k[i]+1;
    const int h = rev ? s : 0;
    require(y[m]+h+m <= 5778);
    Factorial f(p, e, y[m]+h);
    Totals a;
    std::vector<U> R(y[m]+1), C[2];
    for (int d = 0; d <= y[m]; ++d) R[d] = f.binom(y[m]-d, h);
    a.fill = y[m]+1;
    int last = -1, slot = 0;
    auto lookup = [&](int j) {
        if (k[j] != last) {
            slot ^= 1;
            C[slot].resize(y[j]+1);
            for (int x = 0; x <= y[j]; ++x) C[slot][x] = f.binom(x, k[j]);
            a.fill += y[j]+1;
            last = k[j];
        }
        require(int(C[slot].size()) > y[j]);
        return slot;
    };
    for (int j = m-1; j >= 0; j -= 2) {
        const int first = lookup(j);
        const int second = j ? lookup(j-1) : first;
        U u = 0, w = 0;
        for (int d = y[j]; d >= 0; --d) {
            const U c = C[first][y[j]-d];
            a.reads += c != 0;
            a.step(f, c, c ? R[d] : 0, u);
            if (!j) { R[d] = u; ++a.writes; }
            else if (d <= y[j-1]) {
                a.step(f, C[second][y[j-1]-d], u, w);
                R[d] = w;
                ++a.writes;
            }
        }
    }
    std::cout << R[0] << ' ' << a.cells << ' ' << a.zeros << ' ' << a.empty << ' '
              << a.unit << ' ' << a.products << ' ' << a.pairs << ' ' << a.adds
              << ' ' << a.fill << ' ' << a.reads << ' ' << a.writes << '\n';
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int s, m, rev, p, e;
    while (std::cin >> s) {
        require(bool(std::cin >> m >> rev >> p >> e));
        solve(s, m, rev, p, e);
    }
    return std::cin.eof() && std::cout ? 0 : 1;
}
