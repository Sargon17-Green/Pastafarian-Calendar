#include "Vpcal_date_engine_wide.h"
#include "verilated.h"
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

static constexpr std::uint64_t kBase1 = 0x00100000ULL;
static constexpr std::uint64_t kBase2 = 0x40000000ULL;
static constexpr unsigned kWordsPerRecord = 1024;
static constexpr unsigned kRecordBytes = 4096;
static constexpr std::size_t kMaxRecords = 137660;
static constexpr std::uint64_t kCycleCap = 1500000;

static void require(bool condition, const std::string& message) {
    if (!condition) throw std::runtime_error(message);
}

struct Vector {
    std::int64_t c;
    std::int64_t t;
    int year;
    int cut;
    int cutday;
    int month;
    int monthday;
    std::size_t records;
};

// Oracle-p naatsorsorpai; taakku AC.1 imaluunniit #11–14-mi atorneqanngillat.
static constexpr Vector vectors[] = {
    {-15047671, -15052471, 4999, 5, 134, 10, 67, 77160},
    {-15048671, -15042671, 5002, 13, 207, 6, 17, 66495}
};

struct ExternalMemory {
    std::uint64_t base = kBase1;
    std::size_t records = kMaxRecords;
    std::vector<std::uint32_t> words;
    std::size_t writes = 0;
    std::size_t reads = 0;
    std::size_t responses = 0;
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
    unsigned epoch = 1;
    unsigned response_epoch = 0;
    unsigned flush_count = 0;
    std::uint64_t first_write_addr = 0;
    std::uint64_t last_write_addr = 0;
    std::uint64_t first_read_addr = 0;
    std::uint64_t last_read_addr = 0;
};

static void step(Vpcal_date_engine_wide& dut,
                 ExternalMemory& mem,
                 std::uint64_t& cycle) {
    dut.clk = 0;
    dut.mem_write_ready = ((cycle % 7U) != 2U && (cycle % 11U) != 5U) ? 1U : 0U;
    dut.mem_read_ready = ((cycle % 5U) != 1U) ? 1U : 0U;
    dut.eval();

    if (dut.mem_flush) {
        require(cycle == 0, "UNEXPECTED_RESET_BETWEEN_TRANSACTIONS");
        ++mem.flush_count;
        mem.response_pending = false;
        mem.write_holding = false;
        mem.read_holding = false;
        dut.mem_response_valid = 0;
        dut.mem_response_error = 0;
        for (unsigned i = 0; i < kWordsPerRecord; ++i) dut.mem_response_data[i] = 0;
    } else if (mem.response_pending) {
        require(mem.response_epoch == mem.epoch, "STALE_RESPONSE_EPOCH");
        require(mem.response_record < mem.writes, "RESPONSE_RECORD_NOT_WRITTEN_IN_CURRENT_EPOCH");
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
        require(write_valid, "MEM_WRITE_VALID_DROPPED_UNDER_BACKPRESSURE");
        require(static_cast<std::uint64_t>(dut.mem_write_addr) == mem.held_write_addr,
                "MEM_WRITE_ADDR_CHANGED_UNDER_BACKPRESSURE");
        for (unsigned i = 0; i < kWordsPerRecord; ++i) {
            require(dut.mem_write_data[i] == mem.held_write_data[i],
                    "MEM_WRITE_DATA_CHANGED_UNDER_BACKPRESSURE");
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
        require(mem.words.size() == mem.records * kWordsPerRecord,
                "MEMORY_WAS_NOT_ALLOCATED_BEFORE_FIRST_WRITE");
        const std::uint64_t address = static_cast<std::uint64_t>(dut.mem_write_addr);
        require(address >= mem.base, "WRITE_ADDRESS_BELOW_CURRENT_BASE");
        const std::uint64_t delta = address - mem.base;
        require((delta % kRecordBytes) == 0, "WRITE_ADDRESS_IS_NOT_RECORD_ALIGNED");
        const std::size_t record = static_cast<std::size_t>(delta / kRecordBytes);
        require(record == mem.writes, "H_RECORD_WRITES_NOT_CONTIGUOUS_FROM_CURRENT_BASE");
        require(record < mem.records, "TOO_MANY_H_RECORD_WRITES");
        if (mem.writes == 0) mem.first_write_addr = address;
        mem.last_write_addr = address;
        for (unsigned i = 0; i < kWordsPerRecord; ++i)
            mem.words[record * kWordsPerRecord + i] = dut.mem_write_data[i];
        ++mem.writes;
        mem.write_holding = false;
    } else if (mem.write_holding && !dut.mem_flush) {
        require(false, "STALLED_WRITE_VANISHED_WITHOUT_RESET");
    }

    const bool response_fire = dut.mem_response_valid && dut.mem_response_ready;
    const bool read_valid = dut.mem_read_valid != 0;
    const bool read_ready = dut.mem_read_ready != 0;
    bool read_fire = false;
    if (mem.read_holding && !dut.mem_flush) {
        require(read_valid, "MEM_READ_VALID_DROPPED_UNDER_BACKPRESSURE");
        require(static_cast<std::uint64_t>(dut.mem_read_addr) == mem.held_read_addr,
                "MEM_READ_ADDR_CHANGED_UNDER_BACKPRESSURE");
    }
    if (read_valid && !read_ready) {
        if (!mem.read_holding) {
            mem.held_read_addr = static_cast<std::uint64_t>(dut.mem_read_addr);
            mem.read_holding = true;
        }
        ++mem.read_stalls;
    } else if (read_valid && read_ready) {
        const std::uint64_t address = static_cast<std::uint64_t>(dut.mem_read_addr);
        require(address >= mem.base, "READ_ADDRESS_BELOW_CURRENT_BASE");
        const std::uint64_t delta = address - mem.base;
        require((delta % kRecordBytes) == 0, "READ_ADDRESS_IS_NOT_RECORD_ALIGNED");
        const std::size_t record = static_cast<std::size_t>(delta / kRecordBytes);
        require(record < mem.writes, "READ_ADDRESS_REFERENCES_STALE_OR_UNWRITTEN_TABLE");
        require(!mem.response_pending, "EXTERNAL_MEMORY_RECEIVED_OVERLAPPING_READ");
        if (mem.reads == 0) mem.first_read_addr = address;
        mem.last_read_addr = address;
        mem.response_record = record;
        mem.response_error = false;
        mem.response_epoch = mem.epoch;
        mem.read_holding = false;
        ++mem.reads;
        read_fire = true;
    } else if (mem.read_holding && !dut.mem_flush) {
        require(false, "STALLED_READ_VANISHED_WITHOUT_RESET");
    }

    if (response_fire) {
        require(mem.response_pending, "UNSOLICITED_MEMORY_RESPONSE_ACCEPTED");
        require(mem.response_epoch == mem.epoch, "STALE_RESPONSE_ACCEPTED");
        mem.response_pending = false;
        ++mem.responses;
    }
    if (read_fire) {
        require(!mem.response_pending, "READ_ACCEPTED_WHILE_RESPONSE_PENDING");
        mem.response_pending = true;
    }

    dut.clk = 1;
    dut.eval();
    dut.clk = 0;
    dut.eval();
    ++cycle;
}

static void zero_fields(const Vpcal_date_engine_wide& dut) {
    require(dut.year_number == 0 && dut.cutlet_canonical_index == 0 &&
            dut.day_in_cutlet == 0 && dut.month_canonical_index == 0 &&
            dut.day_in_month == 0, "STALE_OUTPUT_FIELDS_DURING_NEW_TRANSACTION");
}

static void reset_memory_epoch(ExternalMemory& mem, std::uint64_t new_base) {
    require(!mem.response_pending && !mem.write_holding && !mem.read_holding,
            "PREVIOUS_EPOCH_HAS_OUTSTANDING_MEMORY_ACTIVITY");
    require(mem.responses == mem.reads, "PREVIOUS_EPOCH_RESPONSE_COUNT_MISMATCH");
    ++mem.epoch;
    mem.base = new_base;
    mem.writes = 0;
    mem.reads = 0;
    mem.responses = 0;
    mem.write_stalls = 0;
    mem.read_stalls = 0;
    mem.response_record = 0;
    mem.response_error = false;
    mem.response_epoch = 0;
    mem.first_write_addr = 0;
    mem.last_write_addr = 0;
    mem.first_read_addr = 0;
    mem.last_read_addr = 0;
}

static void run_transaction(Vpcal_date_engine_wide& dut,
                            ExternalMemory& mem,
                            std::uint64_t& cycle,
                            unsigned id,
                            const Vector& v,
                            std::uint64_t base) {
    require(dut.req_ready, "REQUEST_NOT_READY_WITHOUT_RESET");
    require(mem.base == base, "MEMORY_BASE_NOT_UPDATED_FOR_TRANSACTION");
    dut.creation_day = static_cast<std::uint64_t>(v.c);
    dut.target_day = static_cast<std::uint64_t>(v.t);
    dut.base_addr = base;
    dut.req_valid = 1;
    step(dut, mem, cycle);
    dut.req_valid = 0;
    require(!dut.req_ready && !dut.done && !dut.date_valid && !dut.error,
            "REQUEST_ACCEPTANCE_STATE");
    zero_fields(dut);

    // Tiguneqareersup kingorna input-it allanngortinneqarput; DUT-ip tigusat kisiisa atussavai.
    dut.creation_day = 0;
    dut.target_day = 0;
    dut.base_addr = base + kRecordBytes;
    dut.req_valid = 1;
    const std::uint64_t start = cycle;
    while (!dut.done && !dut.error) {
        require(!dut.req_ready && !dut.date_valid, "BUSY_PROTOCOL");
        zero_fields(dut);
        require(cycle - start < kCycleCap, "TRANSACTION_CYCLE_CAP");
        step(dut, mem, cycle);
    }
    dut.req_valid = 0;

    require(dut.done && dut.date_valid && !dut.error, "DATE_ENGINE_DID_NOT_COMPLETE");
    require(static_cast<std::int64_t>(dut.year_number) == v.year &&
            dut.cutlet_canonical_index == static_cast<unsigned>(v.cut) &&
            dut.day_in_cutlet == static_cast<unsigned>(v.cutday) &&
            dut.month_canonical_index == static_cast<unsigned>(v.month) &&
            dut.day_in_month == static_cast<unsigned>(v.monthday),
            "ORACLE_FIVE_FIELD_MISMATCH");
    require(mem.writes == v.records, "H_TABLE_RECORD_COUNT_MISMATCH");
    require(mem.reads > 0 && mem.responses == mem.reads && !mem.response_pending,
            "H_TABLE_READ_RESPONSE_CHAIN_MISMATCH");
    require(mem.write_stalls > 0, "WRITE_BACKPRESSURE_NOT_EXERCISED");
    require(!mem.write_holding && !mem.read_holding, "OUTSTANDING_MEMORY_HANDSHAKE");
    require(mem.first_write_addr == base &&
            mem.last_write_addr == base + (v.records - 1) * kRecordBytes,
            "H_TABLE_DID_NOT_USE_NEW_BASE_CONTIGUOUSLY");
    require(mem.first_read_addr >= base &&
            mem.last_read_addr < base + v.records * kRecordBytes,
            "H_TABLE_READ_OUTSIDE_CURRENT_BASE_WINDOW");

    std::cout << "DATE_ENGINE_SEQUENCE_TRANSACTION_PASS id=" << id
              << " epoch=" << mem.epoch
              << " base=" << base
              << " year=" << v.year
              << " cut=" << v.cut
              << " cutday=" << v.cutday
              << " month=" << v.month
              << " monthday=" << v.monthday
              << " writes=" << mem.writes
              << " reads=" << mem.reads
              << " responses=" << mem.responses
              << " write_stalls=" << mem.write_stalls
              << " read_stalls=" << mem.read_stalls
              << " cycles=" << (cycle - start) << std::endl;

    step(dut, mem, cycle);
    require(!dut.done && !dut.date_valid && !dut.error && dut.req_ready,
            "DONE_PULSE_OR_READY_RECOVERY");
}

int main(int argc, char** argv) {
    Verilated::commandArgs(argc, argv);
    try {
        Vpcal_date_engine_wide dut;
        ExternalMemory mem;
        mem.words.resize(mem.records * kWordsPerRecord);
        std::uint64_t cycle = 0;

        dut.clk = 0;
        dut.reset_n = 0;
        dut.req_valid = 0;
        dut.creation_day = 0;
        dut.target_day = 0;
        dut.base_addr = kBase1;
        dut.mem_write_ready = 0;
        dut.mem_read_ready = 0;
        dut.mem_response_valid = 0;
        dut.mem_response_error = 0;
        for (unsigned i = 0; i < kWordsPerRecord; ++i) dut.mem_response_data[i] = 0;
        step(dut, mem, cycle);
        dut.reset_n = 1;
        step(dut, mem, cycle);
        require(dut.req_ready && !dut.mem_flush, "INITIAL_RESET_RELEASE");

        require(kBase2 > kBase1 + vectors[0].records * kRecordBytes,
                "MEMORY_BASE_WINDOWS_OVERLAP");
        run_transaction(dut, mem, cycle, 1, vectors[0], kBase1);
        reset_memory_epoch(mem, kBase2);
        require(dut.req_ready && !dut.mem_flush, "SECOND_REQUEST_MUST_NOT_REQUIRE_RESET");
        run_transaction(dut, mem, cycle, 2, vectors[1], kBase2);

        require(mem.flush_count == 1, "RESET_WAS_ASSERTED_MORE_THAN_ONCE");
        require(mem.epoch == 2 && mem.responses == mem.reads && !mem.response_pending,
                "FINAL_MEMORY_EPOCH_STATE");
        std::cout << "DATE_ENGINE_SEQUENCE_PASS transactions=2 reset_pulses=1 base_changes=1"
                  << " stale_table=0 stale_response=0 stale_outputs=0" << std::endl;
        dut.final();
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "DATE_ENGINE_SEQUENCE_FAIL " << e.what() << std::endl;
        return 1;
    }
}
