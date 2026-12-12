// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ክልኤ ስሌት ለc፡ በሠንጠረዥ ወበበመስመር።
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using U = std::uint16_t;
using W = std::uint32_t;
using Row = std::vector<U>;

static void check(bool ok) {
    if (!ok) throw std::logic_error("E_INVERSE");
}

struct Work {
    int pairs = 0, reductions = 0, bytes = 0;
    U multiply(U a, U b, W q) {
        if (a <= 1 || b <= 1) return U(W(a)*b);
        pairs += (1+(a > 255))*(1+(b > 255));
        const W t = W(a)*b;
        reductions += t >= q;
        return U(t % q);
    }
};

struct Basis {
    const int p, e;
    int b = 0, divisions = 0;
    W q = 1;
    Work setup;
    Row inv, f, g, val, power;

    Basis(int prime, int exponent, int top, int last) : p(prime), e(exponent) {
        check(p >= 2 && p <= 65535 && e >= 1 && e <= 15 && 0 <= last && last <= top);
        for (int i = 2; i*i <= p; ++i) check(p%i != 0);
        for (int i = 0; i < e; ++i) {
            q *= p;
            check(q <= 65535);
        }
        b = q <= 256 ? 1 : 2;
        if (p > 5778) {
            check(e == 1 && last < p);
            inv.resize(last+1);
            if (last) inv[1] = 1;
            setup.bytes = b*last;
            for (int x = 2; x <= last; ++x) {
                const int r = p%x;
                check(r > 0 && r < x);
                ++divisions;
                setup.bytes += b;
                inv[x] = U(p-setup.multiply(U(p/x), inv[r], q));
                check(W(inv[x])*x % q == 1);
            }
            return;
        }
        // ለኃይለ p ዘንኡስ፡ አውጽእ p ቅድመ ምግልባጥ።
        f.resize(top+1); g.resize(top+1); val.resize(top+1); power.resize(e);
        setup.bytes = (2*b+2)*(top+1)+b*e;
        f[0] = power[0] = 1;
        for (int i = 1; i < e; ++i) power[i] = setup.multiply(power[i-1], U(p), q);
        for (int i = 1; i <= top; ++i) {
            int u = i;
            val[i] = val[i-1];
            while (u%p == 0) { u /= p; ++val[i]; }
            f[i] = setup.multiply(f[i-1], U(u%q), q);
        }
        U base = f[top], z = 1;
        for (W a = q-q/p-1; a; a >>= 1) {
            if (a&1) z = setup.multiply(z, base, q);
            if (a > 1) base = setup.multiply(base, base, q);
        }
        g[top] = z;
        for (int i = top; i > 0; --i) {
            int u = i;
            while (u%p == 0) u /= p;
            g[i-1] = setup.multiply(g[i], U(u%q), q);
        }
        check(g[0] == 1);
    }

    U advance(U last, int k, int x, Work& cost) const {
        if (!x || !k) return 1;
        if (p > 5778) {
            check(x < int(inv.size()));
            cost.bytes += b;
            U t = cost.multiply(last, U(x+k), q);
            return cost.multiply(t, inv[x], q);
        }
        cost.bytes += 6;
        const int z = int(val[x+k])-val[x]-val[k];
        check(z >= 0);
        if (z >= e) return 0;
        cost.bytes += b*(3+(z != 0));
        U t = cost.multiply(f[x+k], g[k], q);
        t = cost.multiply(t, g[x], q);
        return z ? cost.multiply(t, power[z], q) : t;
    }
};

struct Result {
    int residue = 0, cells = 0, zero = 0, empty = 0, unit = 0, products = 0;
    int adds = 0, reads = 0, writes = 0, fill = 0, peak = 0, wrap = 0;
    Work coeff, terms;
    auto core() const {
        return std::array<int, 12>{residue, cells, zero, empty, unit, products, terms.pairs,
                                   adds, reads, writes, terms.reductions, wrap};
    }
};

template<bool table>
static Result solve(const Basis& mod, const std::vector<int>& k, const std::vector<int>& y,
                    int h, int width) {
    Result a;
    const int m = int(k.size());
    Row R(y[m]+1);
    U value = 1;
    for (int x = 0; x <= y[m]; ++x) {
        value = mod.advance(value, h, x, a.coeff);
        R[y[m]-x] = value;
    }
    a.fill = y[m]+1;
    int ready = m, label = -1;
    Row carry;
    for (int r = m-1; r >= 0; r -= width) {
        const int l = std::max(0, r-width+1);
        check(ready == r+1);
        Row bank[4];
        int next[4] = {}, owner[4] = {}, live = 0;
        U acc[4] = {}, current[4] = {};
        if (label != k[r]) Row().swap(carry);
        for (int j = r; j >= l; --j) {
            const int i = j-l;
            next[i] = y[j];
            if constexpr (table) {
                owner[i] = i;
                for (int t = j+1; t <= r; ++t) if (k[t] == k[j]) {
                    owner[i] = owner[t-l];
                    break;
                }
                if (owner[i] != i) continue;
                if (j == r && label == k[j]) bank[i].swap(carry);
                else {
                    bank[i].resize(y[j]+1);
                    U c = 1;
                    for (int x = 0; x <= y[j]; ++x) {
                        c = mod.advance(c, k[j], x, a.coeff);
                        bank[i][x] = c;
                    }
                    a.fill += y[j]+1;
                }
                check(int(bank[i].size()) > y[j]);
                live += int(bank[i].size());
            }
        }
        a.peak = std::max(a.peak, live);
        for (int d = y[r]; d >= 0; --d) {
            for (int j = r; j >= l && y[j] >= d; --j) {
                const int i = j-l, x = y[j]-d;
                check(next[i] == d && (j == r || next[i+1] == d-1));
                --next[i];
                U c;
                if constexpr (table) c = bank[owner[i]][x];
                else c = current[i] = mod.advance(current[i], k[j], x, a.coeff);
                ++a.cells;
                if (!c) { ++a.zero; continue; }
                a.reads += j == r;
                U old = j == r ? R[d] : acc[i+1];
                if (!old) { ++a.empty; continue; }
                if (old == 1 || c == 1) ++a.unit;
                else ++a.products;
                U term = a.terms.multiply(c, old, mod.q);
                if (term) {
                    ++a.adds;
                    const W sum = W(acc[i])+term;
                    a.wrap += sum >= mod.q;
                    acc[i] = U(sum >= mod.q ? sum-mod.q : sum);
                }
            }
            if (d <= y[l]) { R[d] = acc[0]; ++a.writes; }
        }
        for (int i = 0; i <= r-l; ++i) check(next[i] == -1);
        if constexpr (table) {
            label = k[l];
            carry.swap(bank[owner[0]]);
        }
        ready = l;
    }
    check(ready == 0);
    a.residue = R[0];
    return a;
}

static void measure(int s, int m, int rev, int p, int e, int block) {
    check(s >= 0 && s <= 5778 && m >= 0 && m <= 47 && (rev == 0 || rev == 1));
    check(block == 3 || block == 4);
    std::vector<int> k(m), y(m+1);
    for (int& n : k) {
        check(bool(std::cin >> n) && n >= 2 && n <= 123);
        n -= 2;
    }
    if (rev) std::reverse(k.begin(), k.end());
    const int h = rev ? s : 0;
    y[0] = rev ? 0 : s;
    int last = 0;
    for (int j = 0; j < m; ++j) {
        if (k[j]) last = y[j];
        y[j+1] = y[j]+k[j]+1;
    }
    if (h) last = y[m];
    check(y[m]+h+m <= 5778);
    Basis mod(p, e, y[m]+h, last);
    const Result a = solve<true>(mod, k, y, h, block);
    const Result b = solve<false>(mod, k, y, h, block);
    check(a.core() == b.core() && b.fill == y[m]+1 && !b.peak);
    std::cout << a.residue << ' ' << b.residue << ' ' << a.cells << ' ' << a.zero << ' '
              << a.empty << ' ' << a.unit << ' ' << a.products << ' ' << a.terms.pairs << ' '
              << a.adds << ' ' << a.reads << ' ' << a.writes << ' ' << (p > 5778 ? last : 0)
              << ' ' << a.terms.reductions << ' ' << a.wrap << ' ' << mod.divisions << ' '
              << a.fill << ' ' << a.peak;
    for (const Work& w : {mod.setup, a.coeff, b.coeff})
        std::cout << ' ' << w.pairs << ' ' << w.reductions << ' ' << w.bytes;
    std::cout << '\n';
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int s, m, rev, p, e, block;
    while (std::cin >> s) {
        check(bool(std::cin >> m >> rev >> p >> e >> block));
        measure(s, m, rev, p, e, block);
    }
    return std::cin.eof() && std::cout ? 0 : 1;
}
