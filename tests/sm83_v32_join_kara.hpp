// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ብዜተ ክልኤ ወገን በKaratsuba ወምርጫ ዘይነእስ ምግዓዝ በበቅርንጫፍ።
#ifndef SM83_V32_JOIN_KARA_HPP
#define SM83_V32_JOIN_KARA_HPP

#include <algorithm>
#include <cstdint>
#include <map>
#include <stdexcept>
#include <utility>
#include <vector>

namespace join_kara {
namespace detail {

using U = std::uint16_t;
using W = std::uint32_t;
using Count = std::uint64_t;

struct Plan {
    Count moves = 0, spare = 0;
    const Plan* lo = nullptr;
    const Plan* hi = nullptr;
    const Plan* mid = nullptr;
};
using Plans = std::map<std::pair<int, int>, Plan>;

inline const Plan& choose(int x, int y, Plans& plans) {
    if (x < y) std::swap(x, y);
    if (y < 1 || x > 5779) throw std::invalid_argument("E_LENGTH");
    const auto key = std::make_pair(x, y);
    const auto found = plans.find(key);
    if (found != plans.end()) return found->second;
    // ለቈጽል ይትነበብ አሐዱ እምy ወኵሉ x በበዙር፡ ይትጻሕፍ n።
    const int n = x+y-1;
    Plan best;
    best.moves = Count(x)*y+y+n;
    if (y > 1) {
        const int h = (x+1)/2;
        const bool three = y > h;
        const int yl = std::min(h, y), yh = three ? y-h : y;
        Plan split;
        split.lo = &choose(h, yl, plans);
        split.hi = &choose(x-h, yh, plans);
        split.mid = three ? split.lo : nullptr;
        const int lengths = (h+yl-1)+(x-h+yh-1)+(three ? 2*h-1 : 0);
        // ንባበ ነፍስ ወከፍ ፍሬ ዘልደት አሐተ ጊዜ ባሕቲታ ለውሑድ ዋጋ።
        split.moves = split.lo->moves+split.hi->moves+lengths+n;
        split.spare = lengths+std::max(split.lo->spare, split.hi->spare);
        if (three) {
            split.moves += split.mid->moves+x+y+2*h;
            split.spare += 2*h;
        }
        if (split.moves < best.moves) best = split;
    }
    return plans.emplace(key, best).first->second;
}

inline U add(U a, U b, W p) {
    const W t = W(a)+b;
    return U(t >= p ? t-p : t);
}

inline U sub(U a, U b, W p) {
    return U(a >= b ? W(a)-b : W(a)+p-b);
}

inline void multiply(const Plan& plan, const U* a, int x, const U* b, int y,
                     W p, U* out, U* temp) {
    if (x < y) {
        std::swap(x, y);
        std::swap(a, b);
    }
    const int n = x+y-1;
    if (!plan.lo) {
        std::fill_n(out, n, U(0));
        for (int j = 0; j < y; ++j) {
            const W t = b[j];
            for (int i = 0; i < x; ++i)
                out[i+j] = U((t*a[i]+out[i+j]) % p);
        }
        return;
    }
    const int h = (x+1)/2;
    const int yl = std::min(h, y), yh = plan.mid ? y-h : y;
    const int nl = h+yl-1, nh = x-h+yh-1;
    U* lo = temp;
    U* hi = lo+nl;
    U* next = hi+nh;
    if (!plan.mid) {
        // አሐዱ ወገን ይትከፈል ወካልእ ይተርፍ በምልኡ።
        multiply(*plan.lo, a, h, b, y, p, lo, next);
        multiply(*plan.hi, a+h, x-h, b, y, p, hi, next);
        for (int i = 0; i < n; ++i)
            out[i] = add(i < nl ? lo[i] : 0, i >= h ? hi[i-h] : 0, p);
        return;
    }
    // ኵሉ ልደት ይሳተፍ ዝክረ ጊዜ ዘተርፈ ድኅረ ሠለስቱ ፍሬያት ወክልኤ ድምር።
    U* mid = next;
    U* sa = mid+nl;
    U* sb = sa+h;
    next = sb+h;
    for (int i = 0; i < h; ++i) {
        sa[i] = i+h < x ? add(a[i], a[i+h], p) : a[i];
        sb[i] = i+h < y ? add(b[i], b[i+h], p) : b[i];
    }
    multiply(*plan.lo, a, h, b, h, p, lo, next);
    multiply(*plan.hi, a+h, x-h, b+h, y-h, p, hi, next);
    multiply(*plan.mid, sa, h, sb, h, p, mid, next);
    for (int i = 0; i < n; ++i) {
        U t = i < nl ? lo[i] : 0;
        if (i >= 2*h) t = add(t, hi[i-2*h], p);
        const int j = i-h;
        if (j >= 0 && j < nl) {
            const U cross = sub(sub(mid[j], lo[j], p), j < nh ? hi[j] : 0, p);
            t = add(t, cross, p);
        }
        out[i] = t;
    }
}
}  // detail

// መጠን በቃለ 16 ቢት። ለዝክር ወስክ ክልኤ ምእትው ወአሐደ ውጽአት።
inline std::uint64_t traffic(int x, int y) {
    detail::Plans plans;
    return detail::choose(x, y, plans).moves;
}

inline std::uint64_t scratch(int x, int y) {
    detail::Plans plans;
    return detail::choose(x, y, plans).spare;
}

inline std::vector<std::uint16_t> product(const std::vector<std::uint16_t>& a,
                                          const std::vector<std::uint16_t>& b,
                                          std::uint32_t p) {
    if (p <= 5778 || p > 65521) throw std::invalid_argument("E_MODULUS");
    if (a.empty() || b.empty() || a.size() > 5779 || b.size() > 5779)
        throw std::invalid_argument("E_LENGTH");
    if (*std::max_element(a.begin(), a.end()) >= p || *std::max_element(b.begin(), b.end()) >= p)
        throw std::invalid_argument("E_RANGE");
    detail::Plans plans;
    const int x = int(a.size()), y = int(b.size());
    const detail::Plan& plan = detail::choose(x, y, plans);
    std::vector<detail::U> out(x+y-1), temp(plan.spare);
    detail::multiply(plan, a.data(), x, b.data(), y, p, out.data(), temp.data());
    return out;
}
}  // join_kara
#endif
