// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ቍጽረ ጽምዳት ዘbyte ለምሥራዐ f ወg ወc ለp>5778።
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using W = std::uint32_t;
using Total = std::uint64_t;
static void require(bool test) {
    if (!test) throw std::logic_error("E_FACT");
}
static W width(W x) { return x <= 1 ? 0 : (x > 255 ? 2 : 1); }
static W inverse(W a, W p) {
    W z = 1;
    for (W n = p-2; n; n >>= 1) {
        if (n & 1) z = (z*a)%p;
        a = (a*a)%p;
    }
    return z;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    W p, top, rows;
    while (std::cin >> p) {
        require(bool(std::cin >> top >> rows) && p > 5778 && p <= 65535);
        require(top <= 5778 && rows <= 48);
        std::vector<W> f(top+1, 1), g(top+1, 1);
        Total base = 0, first = 0, second = 0, count = 0;
        for (W i = 1; i <= top; ++i) {
            base += width(f[i-1])*width(i);
            f[i] = (f[i-1]*i)%p;
        }
        g[top] = inverse(f[top], p);
        for (W i = top; i; --i) {
            base += width(g[i])*width(i);
            g[i-1] = (g[i]*i)%p;
        }
        require(g[0] == 1);
        for (W j = 0; j < rows; ++j) {
            W k, y;
            require(bool(std::cin >> k >> y) && k <= top && y <= top-k);
            W last = 1;
            for (W x = 1; x <= y; ++x) {
                const W a = f[x+k], b = g[k], d = g[x];
                const W ab = (a*b)%p;
                first += width(a)*width(b);
                second += width(ab)*width(d);
                const W c = (ab*d)%p;
                require((last*(x+k))%p == (c*x)%p && c);
                last = c;
                ++count;
            }
        }
        std::cout << p << ' ' << base << ' ' << first << ' ' << second << ' ' << count << '\n';
    }
    return std::cin.eof() && std::cout ? 0 : 1;
}
