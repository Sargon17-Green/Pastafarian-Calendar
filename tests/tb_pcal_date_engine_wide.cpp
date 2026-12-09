#include "Vpcal_date_engine_wide.h"
#include "verilated.h"
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

static constexpr std::uint64_t kBaseAddress=0x00100000ULL;
static constexpr unsigned kWordsPerRecord=1024;
static constexpr unsigned kRecordBytes=4096;
static constexpr unsigned kMaxRecords=137660;
static constexpr std::uint64_t kCycleCap=1500000;
static void require(bool condition,const std::string& message) {
    if(!condition) throw std::runtime_error(message);
}
struct Vector { std::int64_t c,t; int year,cut,cutday,month,monthday; };
// Najoqqutassaq AC.1: 56bc4173aae4975ded019ef5ab5a36249f1424df.
static constexpr Vector vectors[] = {
    {-15055671,-15055671,5000,10,503,20,56},
    {-15055671,-15055672,5000,10,502,32,21},
    {-15055671,-15055670,5000,14,1,29,38},
    {-15055671,-15056171,5000,10,3,1,29},
    {-15055671,-15055171,5000,14,500,18,76},
    {-15055671,-15061671,4999,5,158,43,3},
    {-15055671,-15049671,5001,12,95,5,81},
    {-15056905,-15056448,5000,9,167,10,65},
    {-15054437,-15053449,5000,14,10,1,45},
    {-15058171,-15053171,5002,5,288,29,13},
    // Ukiup killingi: oracle e228f43f2d33b9af59c5fb232281ca403455ca5c.
    {-15055671,-15057703,4999,15,433,32,121},
    {-15055671,-15057702,5000,15,1,18,1},
    {-15055671,-15053459,5000,13,218,26,105},
    {-15055671,-15053458,5001,9,1,41,1}
};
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


static void step(Vpcal_date_engine_wide& dut,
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
        require(mem.response_record < mem.records, "EXTERNAL_READ_RECORD_OUT_OF_RANGE");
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
        require(mem.records != 0 && mem.words.size() == mem.records * kWordsPerRecord,
                "MEMORY_WAS_NOT_ALLOCATED_BEFORE_FIRST_WRITE");
        const std::uint64_t address = static_cast<std::uint64_t>(dut.mem_write_addr);
        require(address >= mem.base, "WRITE_ADDRESS_BELOW_BASE");
        const std::uint64_t delta = address - mem.base;
        require((delta % kRecordBytes) == 0, "WRITE_ADDRESS_IS_NOT_RECORD_ALIGNED");
        const std::size_t record = static_cast<std::size_t>(delta / kRecordBytes);
        require(record == mem.writes, "H record writes are not contiguous/in order");
        require(record < mem.records, "TOO_MANY_H_RECORD_WRITES");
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
        require(address >= mem.base, "READ_ADDRESS_BELOW_BASE");
        const std::uint64_t delta = address - mem.base;
        require((delta % kRecordBytes) == 0, "READ_ADDRESS_IS_NOT_RECORD_ALIGNED");
        const std::size_t record = static_cast<std::size_t>(delta / kRecordBytes);
        require(record < mem.writes, "READ_ADDRESS_OUTSIDE_WRITTEN_H_TABLE");
        require(!mem.response_pending, "EXTERNAL_MEMORY_RECEIVED_OVERLAPPING_READ");
        mem.response_record = record;
        mem.response_error = mem.inject_next_error;
        mem.inject_next_error = false;
        mem.read_holding = false;
        ++mem.reads;
        read_fire = true;
    } else if (mem.read_holding && !dut.mem_flush) {
        require(false, "STALLED_READ_VANISHED_WITHOUT_RESET");
    }

    if (response_fire) {
        require(mem.response_pending, "UNSOLICITED_MEMORY_RESPONSE_ACCEPTED");
        mem.response_pending = false;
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


static void clean(Vpcal_date_engine_wide& dut,ExternalMemory& mem,std::uint64_t& cycle) {
    dut.req_valid=0; dut.reset_n=0;
    step(dut,mem,cycle);
    require(dut.mem_flush && !dut.date_valid && !dut.done && !dut.error,
            "RESET_OUTPUT");
    require(!mem.response_pending,"RESET_PENDING");
    dut.reset_n=1; step(dut,mem,cycle);
    require(dut.req_ready && !dut.mem_flush && !dut.date_valid,"RESET_READY");
}
static void request(Vpcal_date_engine_wide& dut,ExternalMemory& mem,
                    std::uint64_t& cycle,std::int64_t c,std::int64_t t,
                    std::uint64_t addr) {
    require(dut.req_ready,"REQUEST_READY");
    dut.creation_day=static_cast<std::uint64_t>(c);
    dut.target_day=static_cast<std::uint64_t>(t);
    dut.base_addr=addr; dut.req_valid=1;
    step(dut,mem,cycle); dut.req_valid=0;
}
static void zero_fields(const Vpcal_date_engine_wide& d) {
    require(d.year_number==0 && d.cutlet_canonical_index==0 &&
        d.day_in_cutlet==0 && d.month_canonical_index==0 && d.day_in_month==0,
        "INVALID_FIELDS");
}
int main(int argc,char** argv) {
    Verilated::commandArgs(argc,argv);
    try {
        require(argc==3,"ARGUMENTS");
        const unsigned id=static_cast<unsigned>(std::stoul(argv[1]));
        const std::string mode=argv[2];
        require(id>=1 && id<=14 && (mode=="normal" || (id<=10 && (mode=="error" || mode=="flush"))),"MODE");
        const auto v=vectors[id-1];
        Vpcal_date_engine_wide dut;
        ExternalMemory mem;
        mem.records=kMaxRecords;
        mem.words.resize(mem.records*kWordsPerRecord);
        std::uint64_t cycle=0;
        dut.clk=0;dut.reset_n=0;dut.req_valid=0;
        dut.creation_day=0;dut.target_day=0;dut.base_addr=mem.base;
        dut.mem_write_ready=0;dut.mem_read_ready=0;dut.mem_response_valid=0;dut.mem_response_error=0;
        for(unsigned i=0;i<kWordsPerRecord;++i) dut.mem_response_data[i]=0;
        clean(dut,mem,cycle);
        request(dut,mem,cycle,v.c,v.t,mem.base+1);
        require(dut.error && !dut.date_valid && !dut.done && !dut.req_ready,"ALIGNMENT_REJECT");
        zero_fields(dut);
        clean(dut,mem,cycle);
        request(dut,mem,cycle,v.c+1000000,v.t,mem.base);
        for(unsigned i=0;i<10000 && !dut.error;++i) {
            require(!dut.date_valid && !dut.done,"BOUND_VALID");
            step(dut,mem,cycle);
        }
        require(dut.error && mem.writes==0 && mem.reads==0,"BOUND_REJECT");
        zero_fields(dut);
        clean(dut,mem,cycle);
        request(dut,mem,cycle,v.c,v.t+1000000,mem.base);
        for(unsigned i=0;i<10000 && !dut.error;++i) {
            require(!dut.date_valid && !dut.done,"TARGET_BOUND_VALID");
            step(dut,mem,cycle);
        }
        require(dut.error && mem.writes==0 && mem.reads==0,"TARGET_BOUND_REJECT");
        zero_fields(dut);
        clean(dut,mem,cycle);
        request(dut,mem,cycle,v.c,v.t,0xfffffffffffff000ULL);
        for(unsigned i=0;i<kCycleCap && !dut.error;++i) {
            require(!dut.date_valid && !dut.done,"ADDRESS_OVERFLOW_VALID");
            step(dut,mem,cycle);
        }
        require(dut.error && mem.writes==0 && mem.reads==0,"ADDRESS_OVERFLOW_REJECT");
        zero_fields(dut);
        clean(dut,mem,cycle);
        request(dut,mem,cycle,v.c,v.t,mem.base);
        require(!dut.req_ready,"BUSY_READY");
        clean(dut,mem,cycle);
        std::cout<<"DATE_ENGINE_CONTROLS_PASS alignment=1 bounds=1 target_bounds=1 address_overflow=1 reset=1"<<std::endl;
        request(dut,mem,cycle,v.c,v.t,mem.base);
        // Paasissutissat isertitat allanngortinneqarput request tiguneqareermat.
        dut.creation_day=0;dut.target_day=0;dut.base_addr=mem.base+4096;
        dut.req_valid=1;
        mem.inject_next_error=(mode=="error");
        mem.block_response=(mode=="flush");
        const auto start=cycle;
        while(!dut.done && !dut.error && !(mode=="flush" && mem.response_pending)) {
            require(!dut.req_ready && !dut.date_valid,"BUSY_PROTOCOL");
            zero_fields(dut);
            require(cycle-start<kCycleCap,"CYCLE_CAP");
            step(dut,mem,cycle);
        }
        dut.req_valid=0;
        const bool first_day = id==12 || id==14;
        require(mem.writes>0 && (first_day ? mem.reads==0 : mem.reads>0),"MISSING_NATIVE_TABLE_LINK");
        if(mode=="flush") {
            require(!dut.done && !dut.error && !dut.date_valid && mem.response_pending,"FLUSH_PRECONDITION");
            clean(dut,mem,cycle);
            require(!mem.response_pending,"FLUSH_DISCARD");
            zero_fields(dut);
        } else if(mode=="error") {
            require(dut.error && !dut.done && !dut.date_valid && !dut.req_ready,"MEMORY_ERROR_REJECT");
            zero_fields(dut);
            step(dut,mem,cycle);
            require(dut.error && !dut.date_valid,"ERROR_STICKY");
            clean(dut,mem,cycle);
        } else {
            require(dut.done && dut.date_valid && !dut.error,"DATE_VALID");
            require(static_cast<std::int64_t>(dut.year_number)==v.year &&
                dut.cutlet_canonical_index==v.cut && dut.day_in_cutlet==v.cutday &&
                dut.month_canonical_index==v.month && dut.day_in_month==v.monthday,"TUPLE_MISMATCH");
            if(id==1) require(mem.writes==101594,"FOUNDATION_RECORD_COUNT");
            if(id>=11) {
                static constexpr unsigned records[]={71836,101594,101594,129785};
                require(mem.writes==records[id-11],"BOUNDARY_RECORD_COUNT");
            }
            require(!mem.response_pending && !mem.write_holding && !mem.read_holding,"OUTSTANDING_MEMORY");
            std::cout<<"DATE_ENGINE_TUPLE_PASS case="<<id<<" year="<<v.year<<" cut="<<v.cut
                <<" cutday="<<v.cutday<<" month="<<v.month<<" monthday="<<v.monthday<<std::endl;
            step(dut,mem,cycle);
            require(!dut.done && !dut.date_valid && dut.req_ready,"DONE_PULSE");
        }
        std::cout<<"DATE_ENGINE_FINAL_PASS case="<<id<<" mode="<<mode<<" writes="<<mem.writes
            <<" reads="<<mem.reads<<" write_stalls="<<mem.write_stalls
            <<" read_stalls="<<mem.read_stalls<<" cycles="<<cycle-start<<std::endl;
        dut.final(); return 0;
    } catch(const std::exception& e) {
        std::cerr<<"DATE_ENGINE_FAIL "<<e.what()<<std::endl; return 1;
    }
}
