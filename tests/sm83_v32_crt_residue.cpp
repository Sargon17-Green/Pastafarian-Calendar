// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ትራፈ ቍጽር N በአሐዱ p^e። ለምርመራ ባሕቲቱ።
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

using Word = std::uint16_t;
using Wide = std::uint32_t;
static void check(bool ok) {
    if (!ok) throw std::runtime_error("E_CRT");
}

struct Ring {
    int p, e;
    Wide q = 1;
    std::vector<Word> unit, inv, power;
    std::vector<std::uint8_t> exponent;
    int advances = 0, restores = 0;

    Word mul(Word a, Word b) const { return Word((Wide(a) * b) % q); }

    Word inverse(Word x) const {
        std::int64_t r = q, t = 0, a = x, b = 1;
        while (a) {
            const auto k = r / a;
            r -= k*a; t -= k*b;
            std::swap(a, r); std::swap(b, t);
        }
        check(r == 1);
        return Word((t % q + q) % q);
    }

    Ring(int prime, int degree, int top) : p(prime), e(degree),
        unit(top+1), inv(top+1), exponent(top+1) {
        check(p >= 2 && p <= 65535 && e >= 1 && e <= 15);
        for (int i = 2; i*i <= p; ++i) check(p % i != 0);
        for (int i = 0; i < e; ++i) {
            power.push_back(Word(q));
            q *= p;
            check(q <= 65535);
        }
        // አሐዱ ምምላስ ለኵሉ ዘኢይክፈል በp።
        inv[0] = 1;
        for (int i = 1; i <= top; ++i) {
            int a = i;
            while (a % p == 0) { a /= p; ++exponent[i]; }
            unit[i] = Word(a % q);
            inv[i] = mul(inv[i-1], unit[i]);
        }
        Word carry = inverse(inv[top]);
        for (int i = top; i > 0; --i) {
            inv[i] = mul(carry, inv[i-1]);
            carry = mul(carry, unit[i]);
        }
        check(carry == 1);
    }

    // C(x+k,k) እምx=0 እስከ x=end፡ በA[end-x]። ዕቀብ በበይኑ ኃይለ p ወዘተርፈ።
    void binom(int k, int end, std::vector<Word>& A) {
        check(end >= 0 && k >= 0 && std::size_t(end+k) < unit.size());
        int v = 0;
        Word u = 1;
        A[end] = 1;
        if (!k) { std::fill_n(A.begin(), end+1, Word(1)); return; }
        advances += end;
        for (int x = 1; x <= end; ++x) {
            v += int(exponent[x+k]) - int(exponent[x]);
            check(v >= 0);
            u = mul(mul(u, unit[x+k]), inv[x]);
            const Word c = v >= e ? 0 : (v == 0 ? u : mul(u, power[v]));
            restores += v > 0 && v < e;
            A[end-x] = c;
        }
    }
};

static int bytes(Word n) { return n > 255 ? 2 : 1; }

static void run(const std::string& line) {
    std::istringstream in(line);
    int s, m, rev, p, e;
    check(bool(in >> s >> m >> rev >> p >> e));
    check(s >= 0 && s <= 5778 && m >= 0 && m <= 47 && (rev == 0 || rev == 1));
    std::vector<int> v(m), y(m+1);
    int total = s;
    for (int& a : v) {
        check(bool(in >> a) && a >= 2 && a <= 123);
        total += a--;
    }
    std::string extra;
    check(!(in >> extra) && total <= 5778);
    if (rev) std::reverse(v.begin(), v.end());
    y[0] = rev ? 0 : s;
    for (int j = 0; j < m; ++j) y[j+1] = y[j] + v[j];
    Ring ring(p, e, total-m);
    std::vector<Word> R(y[m]+1), C(y[m]+1);
    ring.binom(rev ? s : 0, y[m], R);
    int cells = 0, zeros = 0, empty = 0, annihilated = 0, pairs = 0;
    int unit = 0, products = 0, nonzero = 0, rows = 0;
    int interior = 0, valid = 0, old_k = -1;
    // በዘይንእስ j ተመለስ። ለk ዘተደግመ ይበቅዕ አሐዱ ሠንጠረዥ።
    for (int j = m-1; j >= 0; --j) {
        const int k = v[j]-1;
        if (old_k != k) {
            ring.binom(k, y[j], C);
            old_k = k; valid = y[j]; ++rows;
        }
        Word acc = 0;
        for (int d = y[j]; d >= 0; --d) {
            // በዝ መካን R[d] ውእቱ R_(j+1)(d) ቅድመ ጽሕፈት።
            const Word c = C[valid-y[j]+d];
            ++cells;
            if (c == 0) {
                ++zeros;
            } else {
                interior += j > 0 && j < m-1 && d > 0 && d < y[j];
                const Word r = R[d];
                if (r == 0) {
                    ++empty;
                } else {
                    Word z;
                    if (c == 1 || r == 1) {
                        ++unit;
                        z = c == 1 ? r : c;
                    } else {
                        ++products;
                        pairs += bytes(c) * bytes(r);
                        z = ring.mul(c, r);
                    }
                    if (!z) ++annihilated;
                    else {
                        ++nonzero;
                        const Wide a = Wide(acc) + z;
                        acc = Word(a >= ring.q ? a - ring.q : a);
                    }
                }
            }
            R[d] = acc;
        }
    }
    check(cells == zeros+empty+products+unit && nonzero+annihilated == products+unit);
    std::cout << R[0] << ' ' << cells << ' ' << zeros << ' ' << empty << ' '
              << annihilated << ' ' << unit << ' ' << products << ' ' << pairs << ' '
              << nonzero << ' ' << interior << ' ' << rows << ' ' << ring.advances
              << ' ' << ring.restores << '\n';
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    try {
        std::string line;
        while (std::getline(std::cin, line)) run(line);
        return std::cin.bad() || !std::cout ? 2 : 0;
    } catch (const std::exception& ex) {
        std::cerr << ex.what() << '\n';
        return 1;
    }
}
