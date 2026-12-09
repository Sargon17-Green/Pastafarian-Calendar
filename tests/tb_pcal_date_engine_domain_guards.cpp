#include "Vpcal_date_engine.h"
#include "verilated.h"
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>

static constexpr std::int64_t kFoundation = -15055671;
static constexpr std::uint64_t kBaseAddress = 0x00100000ULL;
static constexpr unsigned kResponseWords = 1024;

static void require(bool condition, const std::string& message) {
    if (!condition) throw std::runtime_error(message);
}

struct Counts {
    unsigned writes = 0;
    unsigned reads = 0;
};

struct GuardCase {
    const char* name;
    std::int64_t creation;
    std::int64_t target;
};

static void step(Vpcal_date_engine& dut, Counts& counts) {
    dut.clk = 0;
    dut.eval();

    if (dut.mem_write_valid && dut.mem_write_ready) ++counts.writes;
    if (dut.mem_read_valid && dut.mem_read_ready) ++counts.reads;

    dut.clk = 1;
    dut.eval();
    dut.clk = 0;
    dut.eval();
}

static void set_idle_memory(Vpcal_date_engine& dut) {
    dut.mem_write_ready = 1;
    dut.mem_read_ready = 1;
    dut.mem_response_valid = 0;
    dut.mem_response_error = 0;
    for (unsigned i = 0; i < kResponseWords; ++i) {
        dut.mem_response_data[i] = 0;
    }
}

static void reset(Vpcal_date_engine& dut, Counts& counts) {
    dut.req_valid = 0;
    dut.reset_n = 0;
    step(dut, counts);
    require(dut.mem_flush && !dut.error && !dut.done && !dut.date_valid,
            "RESET_STATE");
    dut.reset_n = 1;
    step(dut, counts);
    require(dut.req_ready && !dut.mem_flush && !dut.error && !dut.date_valid,
            "RESET_READY");
}

static void run_case(Vpcal_date_engine& dut, const GuardCase& test) {
    Counts counts;
    set_idle_memory(dut);
    reset(dut, counts);

    require(dut.req_ready, "REQUEST_READY");
    dut.creation_day = static_cast<std::uint64_t>(test.creation);
    dut.target_day = static_cast<std::uint64_t>(test.target);
    dut.base_addr = kBaseAddress;
    dut.req_valid = 1;
    step(dut, counts);
    dut.req_valid = 0;

    for (unsigned cycle = 0; cycle < 1000 && !dut.error; ++cycle) {
        step(dut, counts);
    }

    require(dut.error, "DOMAIN_LIMIT_NOT_REJECTED");
    require(!dut.done && !dut.date_valid && !dut.req_ready,
            "DOMAIN_REJECTION_PROTOCOL");
    require(counts.writes == 0 && counts.reads == 0 &&
            !dut.mem_write_valid && !dut.mem_read_valid,
            "DOMAIN_REJECTION_MEMORY_SIDE_EFFECT");
    require(dut.year_number == 0 && dut.cutlet_canonical_index == 0 &&
            dut.day_in_cutlet == 0 && dut.month_canonical_index == 0 &&
            dut.day_in_month == 0, "DOMAIN_REJECTION_OUTPUT_FIELDS");

    std::cout << "P_CALENDAR_DOMAIN_GUARD_PASS case=" << test.name
              << " c=" << test.creation << " t=" << test.target
              << " writes=0 reads=0" << std::endl;
}

int main(int argc, char** argv) {
    Verilated::commandArgs(argc, argv);
    try {
        Vpcal_date_engine dut;
        set_idle_memory(dut);

        const GuardCase cases[] = {
            {"creation_below", kFoundation - 50001, kFoundation},
            {"creation_above", kFoundation + 50001, kFoundation},
            {"target_below", kFoundation, kFoundation - 50001},
            {"target_above", kFoundation, kFoundation + 50001}
        };

        for (const auto& test : cases) run_case(dut, test);

        std::cout << "P_CALENDAR_DOMAIN_GUARDS_PASS cases=4" << std::endl;
        dut.final();
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "P_CALENDAR_DOMAIN_GUARDS_FAIL " << error.what() << std::endl;
        return 1;
    }
}
