#include "Vpcal_month_h_table_pipeline_wide.h"
#include "verilated.h"

#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

static constexpr std::uint64_t kBaseAddress = 0x00100000ULL;
static constexpr unsigned kWordsPerRecord = 1024;
static constexpr unsigned kRecordBytes = 4096;

static const std::array<unsigned, 45> kFoundationLengths = {{
    115,108,119,109,106,81,115,114,117,120,98,52,81,97,121,
    97,115,96,107,61,106,115,119,39,84,103,115,107,55,119,
    97,50,122,110,81,54,101,83,88,40,25,77,98,122,105
}};

static void require(bool condition, const std::string& message) {
    if (!condition) {
        throw std::runtime_error(message);
    }
}

static void tick(Vpcal_month_h_table_pipeline_wide& dut) {
    dut.clk = 0;
    dut.eval();
    dut.clk = 1;
    dut.eval();
    dut.clk = 0;
    dut.eval();
}

template <typename Wide>
static std::int64_t signed69(const Wide& words) {
    const std::uint64_t low = static_cast<std::uint64_t>(words[0]) |
                              (static_cast<std::uint64_t>(words[1]) << 32U);
    return static_cast<std::int64_t>(low);
}

template <typename Wide>
static unsigned packed_bits(const Wide& words, unsigned bit, unsigned width) {
    const unsigned word = bit / 32U;
    const unsigned shift = bit % 32U;
    std::uint64_t value = static_cast<std::uint64_t>(words[word]) >> shift;
    if (shift + width > 32U) {
        value |= static_cast<std::uint64_t>(words[word + 1U]) << (32U - shift);
    }
    return static_cast<unsigned>(value & ((std::uint64_t{1} << width) - 1U));
}

struct ExternalMemory {
    std::uint64_t base = kBaseAddress;
    std::size_t records = 0;
    std::vector<unsigned> lengths;
    std::vector<std::uint32_t> words;
    std::size_t writes = 0;
    std::size_t reads = 0;
    std::size_t write_stalls = 0;
    std::size_t read_stalls = 0;
    bool write_holding = false;
    std::uint64_t held_write_addr = 0;
    std::array<std::uint32_t, kWordsPerRecord> held_write_data = {};
    bool read_holding = false;
    std::uint64_t held_read_addr = 0;
    bool response_pending = false;
    std::size_t response_record = 0;
    bool response_error = false;
    bool inject_next_error = false;
    bool block_response = false;
};

static void check_geometry(Vpcal_month_h_table_pipeline_wide& dut, ExternalMemory& mem) {
    require(dut.month_count == 45, "MONTH_COUNT_MISMATCH");
    require(static_cast<std::int64_t>(dut.year_number) == 5000, "YEAR_MISMATCH");
    require(signed69(dut.opening_day) == -15057703LL,
            "OPENING_DAY_MISMATCH");
    require(signed69(dut.closing_day) == -15053459LL,
            "CLOSING_DAY_MISMATCH");
    require(static_cast<unsigned>(dut.cut_name) == 10U, "CUTLET_NAME_INDEX_MISMATCH");
    require(static_cast<unsigned>(dut.cut_day) == 503U, "CUTLET_DAY_MISMATCH");

    unsigned total_days = 0;
    std::size_t records = 0;
    mem.lengths.clear();
    for (unsigned i = 0; i < 45; ++i) {
        const unsigned length = packed_bits(dut.month_lengths_packed, i * 7U, 7U);
        require(length == kFoundationLengths[i],
                "MONTH_LENGTH_MISMATCH_AT_" + std::to_string(i + 1U));
        mem.lengths.push_back(length);
        total_days += length;
        const unsigned cap = total_days - (i + 1U);
        records += static_cast<std::size_t>(cap) + 1U;
    }
    require(total_days == 4244U, "YEAR_LENGTH_MISMATCH");
    require(records == 101594U, "H_RECORD_COUNT_MISMATCH");

    std::array<bool, 48> seen = {};
    for (unsigned i = 0; i < 45; ++i) {
        const unsigned name = packed_bits(dut.month_names_packed, i * 6U, 6U);
        require(name >= 1U && name <= 47U, "MONTH_NAME_INDEX_RANGE");
        require(!seen[name], "MONTH_NAME_DUPLICATE");
        seen[name] = true;
    }

    mem.records = records;
    mem.words.resize(records * kWordsPerRecord);
    std::cout << "MONTH_GEOMETRY_PASS year=5000 months=45 days=4244 "
              << "cutlet_index=10 day_in_cutlet=503 records=" << records << std::endl;
}

static std::size_t record_index_for(const ExternalMemory& mem,
                                    unsigned row, unsigned index) {
    require(row >= 1U && row <= mem.lengths.size(), "RECORD_ROW_RANGE");
    std::vector<unsigned> caps(mem.lengths.size());
    unsigned days = 0;
    for (std::size_t i = 0; i < mem.lengths.size(); ++i) {
        days += mem.lengths[i];
        caps[i] = days - static_cast<unsigned>(i + 1U);
    }
    require(index <= caps[row - 1U], "RECORD_INDEX_RANGE");
    std::size_t offset = 0;
    for (std::size_t j = mem.lengths.size(); j > row; --j) {
        offset += static_cast<std::size_t>(caps[j - 1U]) + 1U;
    }
    return offset + index;
}

static void step(Vpcal_month_h_table_pipeline_wide& dut,
                 ExternalMemory& mem,
                 std::uint64_t& cycle) {
    dut.clk = 0;
    dut.mem_write_ready = ((cycle % 7U) != 2U && (cycle % 11U) != 5U) ? 1U : 0U;
    dut.mem_read_ready = ((cycle % 5U) != 1U) ? 1U : 0U;
    dut.eval();

    if (dut.mem_flush) {
        mem.response_pending = false;
        mem.write_holding = false;
        mem.read_holding = false;
        dut.mem_response_valid = 0;
        dut.mem_response_error = 0;
        for (unsigned i = 0; i < kWordsPerRecord; ++i) dut.mem_response_data[i] = 0;
    } else if (mem.response_pending && !mem.block_response) {
        require(mem.response_record < mem.records, "EXTERNAL_READ_RANGE");
        dut.mem_response_valid = 1;
        dut.mem_response_error = mem.response_error ? 1U : 0U;
        for (unsigned i = 0; i < kWordsPerRecord; ++i) {
            dut.mem_response_data[i] = mem.response_error
                ? 0U : mem.words[mem.response_record * kWordsPerRecord + i];
        }
    } else {
        dut.mem_response_valid = 0;
        dut.mem_response_error = 0;
    }
    dut.eval();

    const bool write_valid = dut.mem_write_valid != 0;
    const bool write_ready = dut.mem_write_ready != 0;
    if (mem.write_holding && !dut.mem_flush) {
        require(write_valid, "WRITE_VALID_DROPPED");
        require(static_cast<std::uint64_t>(dut.mem_write_addr) == mem.held_write_addr,
                "WRITE_ADDR_CHANGED");
        for (unsigned i = 0; i < kWordsPerRecord; ++i) {
            require(dut.mem_write_data[i] == mem.held_write_data[i],
                    "WRITE_DATA_CHANGED");
        }
    }
    if (write_valid && !write_ready) {
        if (!mem.write_holding) {
            mem.held_write_addr = static_cast<std::uint64_t>(dut.mem_write_addr);
            for (unsigned i = 0; i < kWordsPerRecord; ++i)
                mem.held_write_data[i] = dut.mem_write_data[i];
            mem.write_holding = true;
        }
        ++mem.write_stalls;
    } else if (write_valid && write_ready) {
        require(mem.records != 0 && mem.words.size() == mem.records * kWordsPerRecord,
                "MEMORY_NOT_ALLOCATED");
        const std::uint64_t address = static_cast<std::uint64_t>(dut.mem_write_addr);
        require(address >= mem.base, "WRITE_ADDR_BELOW_BASE");
        const std::uint64_t delta = address - mem.base;
        require((delta % kRecordBytes) == 0, "WRITE_ADDR_ALIGNMENT");
        const std::size_t record = static_cast<std::size_t>(delta / kRecordBytes);
        require(record == mem.writes, "H_WRITE_ORDER");
        require(record < mem.records, "H_WRITE_OVERFLOW");
        for (unsigned i = 0; i < kWordsPerRecord; ++i)
            mem.words[record * kWordsPerRecord + i] = dut.mem_write_data[i];
        ++mem.writes;
        mem.write_holding = false;
    } else if (mem.write_holding && !dut.mem_flush) {
        require(false, "WRITE_STALL_LOST");
    }

    const bool response_fire = dut.mem_response_valid && dut.mem_response_ready;
    const bool read_valid = dut.mem_read_valid != 0;
    const bool read_ready = dut.mem_read_ready != 0;
    bool read_fire = false;
    if (mem.read_holding && !dut.mem_flush) {
        require(read_valid, "READ_VALID_DROPPED");
        require(static_cast<std::uint64_t>(dut.mem_read_addr) == mem.held_read_addr,
                "READ_ADDR_CHANGED");
    }
    if (read_valid && !read_ready) {
        if (!mem.read_holding) {
            mem.held_read_addr = static_cast<std::uint64_t>(dut.mem_read_addr);
            mem.read_holding = true;
        }
        ++mem.read_stalls;
    } else if (read_valid && read_ready) {
        const std::uint64_t address = static_cast<std::uint64_t>(dut.mem_read_addr);
        require(address >= mem.base, "READ_ADDR_BELOW_BASE");
        const std::uint64_t delta = address - mem.base;
        require((delta % kRecordBytes) == 0, "READ_ADDR_ALIGNMENT");
        const std::size_t record = static_cast<std::size_t>(delta / kRecordBytes);
        require(record < mem.records, "READ_ADDR_RANGE");
        require(!mem.response_pending, "READ_OVERLAP");
        mem.response_record = record;
        mem.response_error = mem.inject_next_error;
        mem.inject_next_error = false;
        mem.read_holding = false;
        ++mem.reads;
        read_fire = true;
    } else if (mem.read_holding && !dut.mem_flush) {
        require(false, "READ_STALL_LOST");
    }

    if (response_fire) {
        require(mem.response_pending, "RESPONSE_UNSOLICITED");
        mem.response_pending = false;
    }
    if (read_fire) {
        require(!mem.response_pending, "READ_WHILE_RESPONSE_PENDING");
        mem.response_pending = true;
    }

    dut.clk = 1;
    dut.eval();
    dut.clk = 0;
    dut.eval();
    ++cycle;
}

static void write_root_big_endian(const Vpcal_month_h_table_pipeline_wide& dut,
                                  const std::string& path) {
    std::ofstream output(path.c_str(), std::ios::binary);
    require(output.good(), "ROOT_FILE_OPEN_FAIL");
    for (unsigned byte = 0; byte < kRecordBytes; ++byte) {
        const unsigned bit = 32768U - 8U * (byte + 1U);
        const unsigned word = bit / 32U;
        const unsigned shift = bit % 32U;
        const unsigned char value =
            static_cast<unsigned char>((dut.table_root[word] >> shift) & 0xffU);
        output.put(static_cast<char>(value));
    }
    output.close();
    require(output.good(), "ROOT_FILE_WRITE_FAIL");
}

static void run_lookup(Vpcal_month_h_table_pipeline_wide& dut,
                       ExternalMemory& mem,
                       std::uint64_t& cycle,
                       unsigned row, unsigned index,
                       bool inject_error, bool expect_error,
                       bool expect_root, bool expect_one) {
    require(dut.table_valid && dut.lookup_ready, "TABLE_NOT_READY_LOOKUP");
    const std::size_t expected_record = expect_error ? 0U : record_index_for(mem, row, index);
    const std::size_t reads_before = mem.reads;
    mem.inject_next_error = inject_error;
    dut.lookup_row = row;
    dut.lookup_index = index;
    dut.lookup_valid = 1;
    dut.result_ready = 0;
    step(dut, mem, cycle);
    dut.lookup_valid = 0;

    bool complete = false;
    for (unsigned wait = 0; wait < 200U; ++wait) {
        step(dut, mem, cycle);
        if (dut.result_valid) {
            require(static_cast<bool>(dut.result_error) == expect_error,
                    "LOOKUP_ERROR_FLAG");
            if (expect_error) {
                for (unsigned i = 0; i < kWordsPerRecord; ++i)
                    require(dut.result_data[i] == 0U, "LOOKUP_ERROR_DATA_LEAK");
            } else {
                require(mem.reads == reads_before + 1U, "LOOKUP_READ_COUNT");
                for (unsigned i = 0; i < kWordsPerRecord; ++i) {
                    require(dut.result_data[i] ==
                                mem.words[expected_record * kWordsPerRecord + i],
                            "LOOKUP_DATA_MISMATCH");
                }
                if (expect_root) {
                    for (unsigned i = 0; i < kWordsPerRecord; ++i)
                        require(dut.result_data[i] == dut.table_root[i],
                                "ROOT_LOOKUP_MISMATCH");
                }
                if (expect_one) {
                    require(dut.result_data[0] == 1U, "BASE_ROW_VALUE");
                    for (unsigned i = 1; i < kWordsPerRecord; ++i)
                        require(dut.result_data[i] == 0U, "BASE_ROW_HIGH_BITS");
                }
            }
            if (expect_error && !inject_error)
                require(mem.reads == reads_before, "INVALID_LOOKUP_READ");
            if (inject_error)
                require(mem.reads == reads_before + 1U, "MEMORY_ERROR_NOT_READ");
            dut.result_ready = 1;
            step(dut, mem, cycle);
            dut.result_ready = 0;
            complete = true;
            break;
        }
    }
    require(complete, "LOOKUP_TIMEOUT");
}

static void run_reset_flush(Vpcal_month_h_table_pipeline_wide& dut,
                            ExternalMemory& mem,
                            std::uint64_t& cycle) {
    require(dut.table_valid && dut.lookup_ready, "TABLE_NOT_READY_RESET");
    mem.block_response = true;
    dut.lookup_row = 45;
    dut.lookup_index = 0;
    dut.lookup_valid = 1;
    dut.result_ready = 0;
    step(dut, mem, cycle);
    dut.lookup_valid = 0;

    const std::size_t before = mem.reads;
    for (unsigned wait = 0; wait < 100U && mem.reads == before; ++wait)
        step(dut, mem, cycle);
    require(mem.reads == before + 1U && mem.response_pending,
            "RESET_TEST_NO_PENDING_READ");

    dut.reset_n = 0;
    step(dut, mem, cycle);
    require(dut.mem_flush, "MEM_FLUSH_NOT_ASSERTED");
    require(!mem.response_pending, "PENDING_RESPONSE_NOT_DISCARDED");
    require(!dut.table_valid && !dut.result_valid && !dut.mem_read_valid,
            "RESET_STATE_NOT_CLEARED");
    dut.reset_n = 1;
    mem.block_response = false;
    step(dut, mem, cycle);
    require(!dut.mem_flush && dut.req_ready, "PIPELINE_NOT_IDLE_AFTER_RESET");
    std::cout << "H_TABLE_PIPELINE_RESET_FLUSH_PASS outstanding_read=1 discarded=1" << std::endl;
}

static void run(const std::string& root_path) {
    Vpcal_month_h_table_pipeline_wide dut;
    ExternalMemory mem;
    dut.clk = 0;
    dut.reset_n = 0;
    dut.req_valid = 0;
    dut.creation_day = static_cast<std::uint64_t>(-15055671LL);
    dut.target_day = static_cast<std::uint64_t>(-15055671LL);
    dut.base_addr = mem.base;
    dut.mem_write_ready = 0;
    dut.lookup_valid = 0;
    dut.lookup_row = 0;
    dut.lookup_index = 0;
    dut.mem_read_ready = 0;
    dut.mem_response_valid = 0;
    dut.mem_response_error = 0;
    dut.result_ready = 0;
    for (unsigned i = 0; i < kWordsPerRecord; ++i) dut.mem_response_data[i] = 0;
    dut.eval();
    tick(dut);
    tick(dut);
    dut.reset_n = 1;
    dut.eval();

    require(dut.req_ready, "PIPELINE_NOT_READY_AFTER_RESET");
    dut.req_valid = 1;
    tick(dut);
    dut.req_valid = 0;

    std::uint64_t cycle = 0;
    bool geometry_checked = false;
    bool saw_done = false;
    while (!dut.table_valid) {
        step(dut, mem, cycle);
        if (!geometry_checked && dut.month_count != 0) {
            check_geometry(dut, mem);
            geometry_checked = true;
        }
        if (dut.done) saw_done = true;
        require(!dut.error, "MONTH_H_ROOT_ERROR");
        require(cycle <= 650000U, "MONTH_H_ROOT_CYCLE_CAP");
    }
    require(geometry_checked, "MONTH_GEOMETRY_NOT_PUBLISHED");
    require(saw_done && dut.done, "TABLE_VALID_DONE_MISMATCH");
    require(mem.records == 101594U && mem.writes == mem.records,
            "H_RECORD_WRITE_COUNT");
    require(!mem.write_holding && !mem.response_pending,
            "PIPELINE_MEMORY_PENDING");
    for (unsigned i = 0; i < kWordsPerRecord; ++i) {
        require(dut.table_root[i] ==
                    mem.words[(mem.records - 1U) * kWordsPerRecord + i],
                "STORED_ROOT_MISMATCH");
    }
    write_root_big_endian(dut, root_path);
    std::cout << "H_TABLE_PIPELINE_BUILD_PASS records=" << mem.records
              << " bytes=" << (mem.records * kRecordBytes)
              << " writes=" << mem.writes
              << " write_stalls=" << mem.write_stalls << std::endl;

    run_lookup(dut, mem, cycle, 45, 0, false, false, false, true);
    run_lookup(dut, mem, cycle, 1, 114, false, false, true, false);
    run_lookup(dut, mem, cycle, 24, 0, false, false, false, false);
    run_lookup(dut, mem, cycle, 45, 0, true, true, false, false);
    run_lookup(dut, mem, cycle, 0, 0, false, true, false, false);
    run_lookup(dut, mem, cycle, 46, 0, false, true, false, false);
    run_lookup(dut, mem, cycle, 1, 115, false, true, false, false);
    require(mem.reads == 4U, "EXTERNAL_LOOKUP_COUNT");
    std::cout << "H_TABLE_PIPELINE_LOOKUP_PASS reads=4 invalid=3 memory_error=1" << std::endl;

    run_reset_flush(dut, mem, cycle);
    std::cout << "MONTH_H_TABLE_PIPELINE_FINAL_PASS months=45 days=4244 "
              << "records=101594 writes=101594 reads=4 invalid=3 reset_flush=1 "
              << "write_stalls=" << mem.write_stalls
              << " read_stalls=" << mem.read_stalls << std::endl;
    dut.final();
}

int main(int argc, char** argv) {
    Verilated::commandArgs(argc, argv);
    std::string root_path;
    for (int i = 1; i < argc; ++i) {
        const std::string arg(argv[i]);
        if (arg.compare(0, 6, "+root=") == 0) root_path = arg.substr(6);
    }
    try {
        require(!root_path.empty(), "MISSING_ROOT_PATH");
        run(root_path);
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "MONTH_H_TABLE_PIPELINE_FAIL " << error.what() << std::endl;
        return 1;
    }
}
