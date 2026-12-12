// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ምሕባረ ክልኤ ወገን በሠለስቱ ቀዳምያን ረዳእት።
#ifndef SM83_V32_JOIN_NTT_HPP
#define SM83_V32_JOIN_NTT_HPP

#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <vector>

namespace join_ntt {
namespace detail {

using U = std::uint16_t;
using W = std::uint32_t;
using Long = std::uint64_t;
constexpr unsigned part = 2048;
constexpr unsigned length = 3*part;
constexpr unsigned limit = 5726;
using Bank = std::array<U, length>;
static_assert(12289ULL*18433*61441 > ((limit+1)/2)*65520ULL*65520);

constexpr bool prime(W p) {
    for (W d = 2; d*d <= p; ++d) if (p%d == 0) return false;
    return p >= 2;
}

template<W P, W Root>
struct Field {
    static constexpr U mul(W a, W b) { return U((a*b)%P); }
    static constexpr U add(W a, W b) { return U(a+b >= P ? a+b-P : a+b); }
    static constexpr U sub(W a, W b) { return U(a >= b ? a-b : a+P-b); }
    static constexpr U power(W a, W e) {
        U z = 1;
        for (; e; e >>= 1) {
            if (e & 1) z = mul(z, a);
            a = mul(a, a);
        }
        return z;
    }
    static_assert(P <= 65535 && prime(P) && (P-1)%length == 0);
    static_assert(power(Root, length) == 1 && power(Root, length/2) != 1 &&
                  power(Root, length/3) != 1);

    // ቅድመ ለውጠ 2 በDIF፡ ድኅረ ምምላሰ 2 በDIT።
    template<bool Undo>
    static void triple(Bank& data) {
        constexpr U w = Undo ? power(Root, P-2) : Root;
        constexpr U w2 = mul(w, w);
        constexpr U cube = power(w, part);
        constexpr U scale = power(length, P-2);
        U t = 1, v = 1;
        for (unsigned i = 0; i < part; ++i) {
            U x = data[i], y = data[i+part], z = data[i+2*part];
            if constexpr (Undo) { y = mul(y, t); z = mul(z, v); }
            // cube²+cube+1=0።
            U m = mul(sub(y, z), cube);
            U a = add(x, add(y, z)), b = add(sub(x, z), m), c = sub(sub(x, y), m);
            if constexpr (Undo) {
                a = mul(a, scale); b = mul(b, scale); c = mul(c, scale);
            } else {
                b = mul(b, t); c = mul(c, v);
            }
            data[i] = a; data[i+part] = b; data[i+2*part] = c;
            if (i+1 < part) { t = mul(t, w); v = mul(v, w2); }
        }
    }

    // ለኵሉ ክፍል ዘርዝመቱ D ይበቅዕ አሐዱ ሥር በበj።
    template<unsigned D, bool Undo>
    static void pairs(Bank& data) {
        constexpr U step = power(Root, Undo ? length-length/D : length/D);
        U w = 1;
        for (unsigned j = 0; j < D/2; ++j) {
            for (unsigned i = j; i < length; i += D) {
                U x = data[i], y = data[i+D/2];
                if constexpr (Undo) y = mul(y, w);
                data[i] = add(x, y);
                U z = sub(x, y);
                data[i+D/2] = Undo ? z : mul(z, w);
            }
            if (j+1 < D/2) w = mul(w, step);
        }
        if constexpr (Undo && D < part) pairs<2*D, true>(data);
        if constexpr (!Undo && D > 2) pairs<D/2, false>(data);
    }

    static void forward(const std::vector<U>& input, Bank& data) {
        std::size_t i = 0;
        for (U x : input) data[i++] = U(x%P);
        std::fill(data.begin()+i, data.end(), U(0));
        triple<false>(data);
        pairs<part, false>(data);
    }

    template<Long M>
    static void combine(const std::vector<U>& a, const std::vector<U>& b,
                        std::vector<Long>& out, Bank& f, Bank& g) {
        forward(a, f);
        forward(b, g);
        for (unsigned i = 0; i < length; ++i) f[i] = mul(f[i], g[i]);
        pairs<2, true>(f);
        triple<true>(f);
        for (std::size_t i = out.size(); i < length; ++i)
            if (f[i] != 0) throw std::logic_error("E_NTT_TAIL");
        // ምምላሰ ምሉእ ድምር በCRT እስከ M·P።
        constexpr U inv = power(M%P, P-2);
        static_assert(mul(M%P, inv) == 1);
        for (std::size_t i = 0; i < out.size(); ++i) {
            if constexpr (M == 1) out[i] = f[i];
            else out[i] += M*mul(sub(f[i], W(out[i]%P)), inv);
        }
    }
};
} // detail

inline std::vector<std::uint64_t> product(const std::vector<std::uint16_t>& a,
                                           const std::vector<std::uint16_t>& b) {
    using namespace detail;
    if (a.empty() || b.empty() || a.size() > limit || b.size() > limit ||
        a.size()+b.size()-1 > limit || *std::max_element(a.begin(), a.end()) > 65520 ||
        *std::max_element(b.begin(), b.end()) > 65520)
        throw std::invalid_argument("E_NTT_INPUT");
    std::vector<Long> out(a.size()+b.size()-1);
    Bank f, g;
    Field<12289, 2>::combine<1>(a, b, out, f, g);
    Field<18433, 10>::combine<12289>(a, b, out, f, g);
    Field<61441, 6>::combine<12289ULL*18433>(a, b, out, f, g);
    return out;
}
} // join_ntt
#endif
