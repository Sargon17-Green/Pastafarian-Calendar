// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ሕብረ ሠለስቱ ወአርባዕቱ መስመራት ምስለ ምክፋለ ንባበ c(k,x)።
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using U = std::uint16_t;
using W = std::uint32_t;
static void guard(bool x) {
    if (!x) throw std::logic_error("E_SHARE");
}

struct Table {
    int p, e;
    W q = 1;
    std::vector<U> f, g, val, power;

    U times(U a, U b) const { return U(W(a)*b % q); }

    Table(int prime, int exponent, int n)
        : p(prime), e(exponent), f(n+1), g(n+1), val(n+1) {
        guard(p >= 2 && p <= 65535 && 1 <= e && e <= 15);
        for (int i = 2; i*i <= p; ++i) guard(p%i != 0);
        for (int i = 0; i < e; ++i) {
            power.push_back(U(q));
            q *= p;
            guard(q <= 65535);
        }
        f[0] = 1;
        for (int i = 1; i <= n; ++i) {
            int a = i;
            val[i] = val[i-1];
            while (!(a%p)) { a /= p; ++val[i]; }
            f[i] = times(f[i-1], U(a));
        }
        std::int64_t a = f[n], b = q, u = 1, w = 0;
        while (b) {
            const auto k = a/b;
            a -= k*b; u -= k*w;
            std::swap(a, b); std::swap(u, w);
        }
        guard(a == 1);
        g[n] = U((u%q+q)%q);
        for (int i = n; i; --i) {
            int t = i;
            while (!(t%p)) t /= p;
            g[i-1] = times(g[i], U(t));
        }
        guard(g[0] == 1);
    }

    U c(int k, int x) const {
        const int z = int(val[x+k])-val[k]-val[x];
        guard(z >= 0);
        if (z >= e) return 0;
        return times(times(f[x+k], g[k]), times(g[x], power[z]));
    }
};

struct Delay {
    // ትራፈ ዘእምላዕል ይትዐቀብ እስከ x ዘመስመር ዘይትሎ።
    std::vector<U> ring;
    int head = 0, tail = 0, used = 0;
    void put(U c) {
        guard(used < int(ring.size()));
        ring[tail] = c;
        if (++tail == int(ring.size())) tail = 0;
        ++used;
    }
    U get() {
        guard(used > 0);
        const U c = ring[head];
        if (++head == int(ring.size())) head = 0;
        --used;
        return c;
    }
};

struct Counts {
    int cells = 0, first = 0, reuse = 0, zero = 0, empty = 0, unit = 0;
    int mul = 0, pairs = 0, add = 0, fill = 0, reads = 0, writes = 0;
    int peakC = 0, slots = 0, peakLive = 0, peakTogether = 0;
};

static void solve(int s, int m, int rev, int p, int e, int block) {
    guard(0 <= s && s <= 5778 && 0 <= m && m <= 47 && (rev == 0 || rev == 1));
    guard(block == 3 || block == 4);
    std::vector<int> k(m), y(m+1);
    for (int& t : k) {
        guard(bool(std::cin >> t) && 2 <= t && t <= 123);
        t -= 2;
    }
    if (rev) std::reverse(k.begin(), k.end());
    const int h = rev ? s : 0;
    y[0] = rev ? 0 : s;
    for (int j = 0; j < m; ++j) y[j+1] = y[j]+k[j]+1;
    guard(y[m]+h+m <= 5778);
    Table mod(p, e, y[m]+h);
    Counts stat;
    std::vector<U> R(y[m]+1);
    for (int d = 0; d <= y[m]; ++d) R[d] = mod.c(h, y[m]-d);
    stat.fill = y[m]+1;
    std::vector<U> carry;
    int label = -1, ready = m;
    for (int r = m-1; r >= 0; r -= block) {
        const int l = std::max(0, r-block+1);
        guard(ready == r+1);
        std::vector<U> coeff[4];
        U acc[4] = {};
        int source[4], dest[4], next[4], owner[4];
        Delay queue[4];
        int allocated = 0, active = 0, live = 0;
        if (k[r] != label) carry.clear();
        for (int j = r; j >= l; --j) {
            const int i = j-l;
            next[i] = y[j];
            source[i] = dest[i] = -1;
            owner[i] = i;
            for (int t = j+1; t <= r; ++t) if (k[t] == k[j]) {
                source[i] = t-l;
                dest[t-l] = i;
                owner[i] = owner[t-l];
                int len = std::min(y[j]+1, y[t]-y[j]+1);
                queue[i].ring.resize(len);
                allocated += len;
                break;
            }
            if (source[i] < 0) {
                if (j == r && label == k[j]) {
                    coeff[i].swap(carry);
                } else {
                    coeff[i].resize(y[j]+1);
                    for (int x = 0; x <= y[j]; ++x) coeff[i][x] = mod.c(k[j], x);
                    stat.fill += y[j]+1;
                }
                guard(int(coeff[i].size()) >= y[j]+1);
                active += int(coeff[i].size());
            }
        }
        stat.peakC = std::max(stat.peakC, active);
        stat.slots = std::max(stat.slots, allocated);
        stat.peakTogether = std::max(stat.peakTogether, active+allocated);
        for (int d = y[r]; d >= 0; --d) {
            for (int j = r; j >= l && y[j] >= d; --j) {
                const int i = j-l, x = y[j]-d;
                guard(next[i] == d && (j == r || next[i+1] == d-1));
                --next[i];
                U c;
                if (source[i] < 0) {
                    c = coeff[i][x];
                    ++stat.first;
                } else {
                    c = queue[i].get();
                    --live; ++stat.reuse;
                }
                if (dest[i] >= 0 && x <= y[l+dest[i]]) {
                    queue[dest[i]].put(c);
                    stat.peakLive = std::max(stat.peakLive, ++live);
                }
                ++stat.cells;
                if (!c) {
                    ++stat.zero;
                    continue;
                }
                stat.reads += j == r;
                const U old = j == r ? R[d] : acc[i+1];
                if (!old) { ++stat.empty; continue; }
                U term;
                if (c == 1 || old == 1) {
                    ++stat.unit;
                    term = c == 1 ? old : c;
                } else {
                    ++stat.mul;
                    stat.pairs += (1+(c>255))*(1+(old>255));
                    term = mod.times(c, old);
                }
                if (term) {
                    ++stat.add;
                    const W sum = W(acc[i])+term;
                    acc[i] = U(sum >= mod.q ? sum-mod.q : sum);
                }
            }
            if (d <= y[l]) { R[d] = acc[0]; ++stat.writes; }
        }
        for (int i = 0; i <= r-l; ++i) guard(next[i] == -1 && queue[i].used == 0);
        guard(live == 0);
        label = k[l];
        carry.swap(coeff[owner[0]]);
        ready = l;
    }
    guard(ready == 0 && stat.first+stat.reuse == stat.cells);
    std::cout << R[0] << ' ' << stat.cells << ' ' << stat.first << ' ' << stat.reuse
              << ' ' << stat.zero << ' ' << stat.empty << ' ' << stat.unit << ' ' << stat.mul
              << ' ' << stat.pairs << ' ' << stat.add << ' ' << stat.fill << ' ' << stat.reads
              << ' ' << stat.writes << ' ' << stat.peakC << ' ' << stat.slots << ' '
              << stat.peakLive << ' ' << stat.peakTogether << '\n';
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int s, m, rev, p, e, block;
    while (std::cin >> s) {
        guard(bool(std::cin >> m >> rev >> p >> e >> block));
        solve(s, m, rev, p, e, block);
    }
    return std::cin.eof() && std::cout ? 0 : 1;
}
