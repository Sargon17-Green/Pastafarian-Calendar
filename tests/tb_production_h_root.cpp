#include "Vpcal_h_root_engine.h"
#include "verilated.h"

#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

struct ExpectedRecord {
    unsigned row;
    unsigned index;
    std::uint64_t value;
};

static const std::array<ExpectedRecord, 62> kExpected = {{
    {1, 0, 1ULL},
    {1, 1, 1ULL},
    {1, 2, 1ULL},
    {1, 3, 1ULL},
    {2, 0, 1ULL},
    {2, 1, 1ULL},
    {2, 2, 1ULL},
    {2, 3, 1ULL},
    {2, 4, 1ULL},
    {2, 5, 1ULL},
    {2, 6, 1ULL},
    {1, 0, 1ULL},
    {1, 1, 4ULL},
    {1, 2, 10ULL},
    {1, 3, 20ULL},
    {3, 0, 1ULL},
    {3, 1, 1ULL},
    {3, 2, 1ULL},
    {3, 3, 1ULL},
    {3, 4, 1ULL},
    {3, 5, 1ULL},
    {3, 6, 1ULL},
    {3, 7, 1ULL},
    {3, 8, 1ULL},
    {3, 9, 1ULL},
    {2, 0, 1ULL},
    {2, 1, 4ULL},
    {2, 2, 10ULL},
    {2, 3, 20ULL},
    {2, 4, 35ULL},
    {2, 5, 56ULL},
    {2, 6, 84ULL},
    {1, 0, 20ULL},
    {1, 1, 125ULL},
    {1, 2, 461ULL},
    {1, 3, 1301ULL},
    {3, 0, 1ULL},
    {3, 1, 1ULL},
    {3, 2, 1ULL},
    {3, 3, 1ULL},
    {3, 4, 1ULL},
    {3, 5, 1ULL},
    {3, 6, 1ULL},
    {3, 7, 1ULL},
    {3, 8, 1ULL},
    {3, 9, 1ULL},
    {3, 10, 1ULL},
    {3, 11, 1ULL},
    {3, 12, 1ULL},
    {2, 0, 1ULL},
    {2, 1, 6ULL},
    {2, 2, 21ULL},
    {2, 3, 56ULL},
    {2, 4, 126ULL},
    {2, 5, 252ULL},
    {2, 6, 462ULL},
    {2, 7, 792ULL},
    {1, 0, 56ULL},
    {1, 1, 434ULL},
    {1, 2, 1946ULL},
    {1, 3, 6566ULL},
    {1, 4, 18446ULL}
}};

static const std::array<unsigned, 46> kLargeLengths = {{
    123, 120, 121, 121, 119, 123, 123, 122, 118, 123, 120, 123,
    123, 118, 120, 117, 123, 118, 120, 121, 121, 123, 123, 123,
    123, 116, 122, 120, 120, 122, 122, 120, 123, 122, 123, 114,
    123, 123, 122, 123, 122, 114, 118, 123, 123, 123
}};

static void require(bool condition, const std::string& message) {
    if (!condition) {
        throw std::runtime_error(message);
    }
}

static void tick(Vpcal_h_root_engine& dut) {
    dut.clk = 0;
    dut.eval();
    dut.clk = 1;
    dut.eval();
    dut.clk = 0;
    dut.eval();
}

template <typename Wide>
static bool wide_is_zero(const Wide& value) {
    for (unsigned i = 0; i < 1024; ++i) {
        if (value[i] != 0) {
            return false;
        }
    }
    return true;
}

template <typename Wide>
static bool wide_equals_u64(const Wide& value, std::uint64_t expected) {
    if (value[0] != static_cast<std::uint32_t>(expected & 0xffffffffULL) ||
        value[1] != static_cast<std::uint32_t>(expected >> 32)) {
        return false;
    }
    for (unsigned i = 2; i < 1024; ++i) {
        if (value[i] != 0) {
            return false;
        }
    }
    return true;
}

static void set_lengths(Vpcal_h_root_engine& dut,
                        const std::vector<unsigned>& lengths) {
    require(lengths.size() <= 47, "too many month lengths");
    for (unsigned i = 0; i < 11; ++i) {
        dut.month_lengths_packed[i] = 0;
    }
    for (std::size_t i = 0; i < lengths.size(); ++i) {
        require(lengths[i] <= 127, "month length does not fit seven bits");
        const unsigned bit = static_cast<unsigned>(i) * 7U;
        const unsigned word = bit / 32U;
        const unsigned shift = bit % 32U;
        const std::uint64_t value = lengths[i];
        dut.month_lengths_packed[word] |=
            static_cast<std::uint32_t>(value << shift);
        if (shift > 25U) {
            dut.month_lengths_packed[word + 1U] |=
                static_cast<std::uint32_t>(value >> (32U - shift));
        }
    }
}

static void start(Vpcal_h_root_engine& dut, unsigned count,
                  const std::vector<unsigned>& lengths) {
    unsigned wait_cycles = 0;
    while (!dut.req_ready) {
        tick(dut);
        require(++wait_cycles <= 4, "DUT did not return to ready");
    }
    dut.month_count = static_cast<std::uint8_t>(count);
    set_lengths(dut, lengths);
    dut.req_valid = 1;
    tick(dut);
    dut.req_valid = 0;
    require(wide_is_zero(dut.root), "stale root after request capture");
    require(!dut.record_valid, "stale record after request capture");
}

static void check_small(Vpcal_h_root_engine& dut, unsigned count,
                        const std::vector<unsigned>& lengths,
                        unsigned first, unsigned expected_records,
                        std::uint64_t expected_root) {
    start(dut, count, lengths);

    // A conflicting request while busy must not replace captured geometry.
    dut.month_count = 0;
    set_lengths(dut, std::vector<unsigned>());
    dut.req_valid = 1;

    unsigned matched = 0;
    unsigned cycles = 0;
    while (true) {
        if (dut.record_valid) {
            require(matched < expected_records, "extra H record");
            const ExpectedRecord& expected = kExpected[first + matched];
            require(static_cast<unsigned>(dut.record_row) == expected.row,
                    "H record row mismatch");
            require(static_cast<unsigned>(dut.record_index) == expected.index,
                    "H record index mismatch");
            require(wide_equals_u64(dut.record_value, expected.value),
                    "H record value mismatch");
            ++matched;
        }
        if (dut.done) {
            break;
        }
        tick(dut);
        dut.req_valid = 0;
        require(++cycles <= 150000, "small H cycle cap");
    }

    require(dut.error == 0, "small H request rejected");
    require(wide_equals_u64(dut.root, expected_root), "small H root mismatch");
    require(matched == expected_records, "small H record count mismatch");
    std::cout << "PRODUCTION_H_SMALL_PASS first=" << first
              << " records=" << matched << std::endl;
    tick(dut);
}

static void check_small_backpressure(Vpcal_h_root_engine& dut) {
    start(dut, 3, {4, 4, 4});

    unsigned matched = 0;
    unsigned cycles = 0;
    unsigned stall_cycles = 0;
    bool holding = false;
    unsigned held_row = 0;
    unsigned held_index = 0;
    std::array<std::uint32_t, 1024> held_value = {};

    while (true) {
        const bool ready = ((cycles % 7U) != 2U) && ((cycles % 11U) != 5U);
        dut.record_ready = ready ? 1 : 0;

        if (holding) {
            require(dut.record_valid, "record_valid dropped during backpressure");
            require(static_cast<unsigned>(dut.record_row) == held_row,
                    "record row changed while stalled");
            require(static_cast<unsigned>(dut.record_index) == held_index,
                    "record index changed while stalled");
            for (unsigned i = 0; i < 1024; ++i) {
                require(dut.record_value[i] == held_value[i],
                        "record data changed while stalled");
            }
        }

        if (dut.record_valid) {
            if (ready) {
                require(matched < 21, "backpressure test emitted an extra record");
                const ExpectedRecord& expected = kExpected[15 + matched];
                require(static_cast<unsigned>(dut.record_row) == expected.row,
                        "backpressure row mismatch");
                require(static_cast<unsigned>(dut.record_index) == expected.index,
                        "backpressure index mismatch");
                require(wide_equals_u64(dut.record_value, expected.value),
                        "backpressure value mismatch");
                ++matched;
                holding = false;
            } else {
                if (!holding) {
                    held_row = static_cast<unsigned>(dut.record_row);
                    held_index = static_cast<unsigned>(dut.record_index);
                    for (unsigned i = 0; i < 1024; ++i) {
                        held_value[i] = dut.record_value[i];
                    }
                    holding = true;
                }
                ++stall_cycles;
                require(!dut.done, "done asserted before stalled final record was accepted");
            }
        }

        if (dut.done) {
            break;
        }
        tick(dut);
        require(++cycles <= 150000, "H backpressure cycle cap");
    }

    require(!holding, "final record remained held after done");
    require(dut.error == 0, "backpressure H request rejected");
    require(wide_equals_u64(dut.root, 1301ULL), "backpressure root mismatch");
    require(matched == 21, "backpressure record count mismatch");
    require(stall_cycles > 0, "backpressure pattern did not stall the producer");

    dut.record_ready = 1;
    std::cout << "PRODUCTION_H_BACKPRESSURE_PASS records=" << matched
              << " stalls=" << stall_cycles << " cycles=" << cycles << std::endl;
    tick(dut);
}

static void reject(Vpcal_h_root_engine& dut, unsigned count,
                   const std::vector<unsigned>& lengths) {
    start(dut, count, lengths);
    unsigned cycles = 0;
    while (!dut.done) {
        require(!dut.record_valid, "invalid geometry emitted an H record");
        tick(dut);
        require(++cycles <= 50, "invalid H request timeout");
    }
    require(dut.error == 1, "invalid H geometry was accepted");
    require(wide_is_zero(dut.root), "invalid H geometry exposed a root");
    require(!dut.record_valid, "invalid H geometry exposed a record");
    std::cout << "PRODUCTION_H_REJECT_PASS count=" << count << std::endl;
    tick(dut);
}

static void run_small(Vpcal_h_root_engine& dut) {
    check_small(dut, 1, {4}, 0, 4, 1ULL);
    check_small(dut, 2, {4, 4}, 4, 11, 20ULL);
    check_small(dut, 3, {4, 4, 4}, 15, 21, 1301ULL);
    check_small(dut, 3, {5, 4, 6}, 36, 26, 18446ULL);
    check_small_backpressure(dut);

    reject(dut, 0, {});
    reject(dut, 48, {});
    reject(dut, 1, {3});
    reject(dut, 1, {124});

    start(dut, 3, {4, 4, 4});
    for (unsigned i = 0; i < 8; ++i) {
        tick(dut);
    }
    dut.reset_n = 0;
    dut.eval();
    tick(dut);
    tick(dut);
    require(!dut.done && dut.req_ready && wide_is_zero(dut.root) &&
                !dut.record_valid,
            "reset abort did not clear H state");
    dut.reset_n = 1;
    dut.eval();

    check_small(dut, 1, {4}, 0, 4, 1ULL);
    std::cout << "PRODUCTION_H_SMALL_FINAL_PASS positive=5 negative=4 reset_abort=1 backpressure=1"
              << std::endl;
}

static void write_root_big_endian(const Vpcal_h_root_engine& dut,
                                  const std::string& path) {
    std::ofstream output(path.c_str(), std::ios::binary);
    require(output.good(), "cannot open large-root output file");
    for (unsigned byte = 0; byte < 4096; ++byte) {
        const unsigned bit = 32768U - 8U * (byte + 1U);
        const unsigned word = bit / 32U;
        const unsigned shift = bit % 32U;
        const unsigned char value =
            static_cast<unsigned char>((dut.root[word] >> shift) & 0xffU);
        output.put(static_cast<char>(value));
    }
    output.close();
    require(output.good(), "failed writing large-root output file");
}

static void run_large(Vpcal_h_root_engine& dut, const std::string& root_path) {
    require(!root_path.empty(), "large mode requires +root=<path>");
    const std::vector<unsigned> lengths(kLargeLengths.begin(),
                                        kLargeLengths.end());
    start(dut, 46, lengths);

    unsigned cycles = 0;
    unsigned records = 0;
    while (true) {
        if (dut.record_valid) {
            ++records;
        }
        if (dut.done) {
            break;
        }
        tick(dut);
        require(++cycles <= 150000, "large H cycle cap");
    }

    require(dut.error == 0, "large H request rejected");
    require(!wide_is_zero(dut.root), "large H root is zero");
    require(records == 129785, "large H record count mismatch");
    write_root_big_endian(dut, root_path);
    std::cout << "PRODUCTION_H_LARGE_PASS records=" << records
              << " cycles=" << cycles << std::endl;
}

int main(int argc, char** argv) {
    Verilated::commandArgs(argc, argv);
    bool large = false;
    std::string root_path;
    for (int i = 1; i < argc; ++i) {
        const std::string arg(argv[i]);
        if (arg == "+large") {
            large = true;
        } else if (arg.compare(0, 6, "+root=") == 0) {
            root_path = arg.substr(6);
        }
    }

    try {
        Vpcal_h_root_engine dut;
        dut.clk = 0;
        dut.reset_n = 0;
        dut.req_valid = 0;
        dut.record_ready = 1;
        dut.month_count = 0;
        for (unsigned i = 0; i < 11; ++i) {
            dut.month_lengths_packed[i] = 0;
        }
        dut.eval();
        tick(dut);
        tick(dut);
        dut.reset_n = 1;
        dut.eval();

        if (large) {
            run_large(dut, root_path);
        } else {
            run_small(dut);
        }
        dut.final();
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "PRODUCTION_H_FAIL " << error.what() << std::endl;
        return 1;
    }
}
