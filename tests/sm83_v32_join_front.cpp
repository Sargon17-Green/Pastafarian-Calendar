// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ለበበp አሐተ ጊዜ ቈጽር ክልኤ ወገን እስከ ድኅራዊ መፍለጢያ።
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using U = std::uint16_t;
using W = std::uint32_t;
static void check(bool ok) {
    if (!ok) throw std::logic_error("E_FRONT");
}

static void profile(int s, const std::vector<int>& v, W p, const std::vector<U>& inv) {
    std::vector<U> prev, c;
    int y = s;
    for (int j = 0; j+1 < int(v.size()); ++j) {
        const int k = v[j]-1;
        const int old = int(prev.size());
        prev.resize(y+1);
        c.resize(y+1);
        c[0] = 1;
        for (int x = 1; x <= y; ++x)
            c[x] = U((W(c[x-1])*(x+k)%p)*inv[x]%p);
        int products = 0, pairs = 0, adds = 0;
        W acc = j ? 0 : 1;
        for (int d = 0; d <= y; ++d) {
            if (d < old) {
                adds += acc != 0 && prev[d] != 0;
                acc += prev[d];
                if (acc >= p) acc -= p;
            }
            const U factor = c[y-d];
            if (acc > 1 && factor > 1) {
                ++products;
                pairs += (1+(acc > 255))*(1+(factor > 255));
            }
            prev[d] = U(acc*factor%p);
        }
        std::cout << ' ' << products << ' ' << pairs << ' ' << adds;
        y += v[j];
    }
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int s, m;
    W p;
    while (std::cin >> s) {
        check(bool(std::cin >> m >> p) && s >= 0 && s <= 5778 && m >= 2 && m <= 47);
        check(p > 5778 && p <= 65521);
        for (W d = 2; d*d <= p; ++d) check(p%d != 0);
        std::vector<int> v(m);
        int top = s;
        for (int& x : v) {
            check(bool(std::cin >> x) && x >= 2 && x <= 123);
            top += --x;
        }
        check(top+m <= 5778);
        std::vector<U> inv(top+1, 1);
        for (W i = 2; i <= W(top); ++i) inv[i] = U(p-(p/i)*inv[p%i]%p);
        std::cout << p;
        profile(s, v, p, inv);
        std::reverse(v.begin(), v.end());
        profile(0, v, p, inv);
        std::cout << '\n';
    }
    return std::cin.eof() && std::cout ? 0 : 1;
}
