`timescale 1ns/1ps
`default_nettype none
module tb_pcal_h_table_address;
    logic clk;
    logic reset_n;
    logic req_valid;
    logic req_ready;
    logic [5:0] month_count;
    logic [328:0] month_lengths_packed;
    logic [5:0] lookup_row;
    logic [12:0] copies;
    logic [63:0] base_addr;
    logic done;
    logic error;
    logic [63:0] record_index;
    logic [63:0] record_count;
    logic [63:0] table_bytes;
    logic [63:0] byte_address;

    integer positives;
    integer negatives;
    integer i;
    logic [328:0] max_lengths;
    logic [328:0] overmax_lengths;
    localparam logic [63:0] BASE = 64'h0000_0012_3456_7890;

    always #5 clk = ~clk;

    pcal_h_table_address dut (
        .clk(clk),
        .reset_n(reset_n),
        .req_valid(req_valid),
        .req_ready(req_ready),
        .month_count(month_count),
        .month_lengths_packed(month_lengths_packed),
        .lookup_row(lookup_row),
        .copies(copies),
        .base_addr(base_addr),
        .done(done),
        .error(error),
        .record_index(record_index),
        .record_count(record_count),
        .table_bytes(table_bytes),
        .byte_address(byte_address)
    );

    task automatic check_ok(
        input integer case_id,
        input integer m,
        input integer row_id,
        input integer copy_id,
        input logic [328:0] lens_packed,
        input logic [63:0] base,
        input logic [63:0] expected_index,
        input logic [63:0] expected_records,
        input logic [63:0] expected_bytes,
        input logic [63:0] expected_address,
        input logic mutate_while_busy
    );
        integer cycles;
        begin
            @(negedge clk);
            while (!req_ready) @(negedge clk);
            month_count = m;
            lookup_row = row_id;
            copies = copy_id;
            month_lengths_packed = lens_packed;
            base_addr = base;
            req_valid = 1'b1;
            @(negedge clk);
            req_valid = 1'b0;

            if (mutate_while_busy) begin
                month_count = 0;
                lookup_row = 0;
                copies = 0;
                month_lengths_packed = '0;
                base_addr = 0;
            end

            cycles = 0;
            while (!done && cycles < 60) begin
                @(negedge clk);
                cycles = cycles + 1;
            end
            if (!done) $fatal(1, "case %0d timeout", case_id);
            if (error !== 1'b0) $fatal(1, "case %0d unexpected error", case_id);
            if (req_ready !== 1'b0) $fatal(1, "case %0d req_ready during done", case_id);
            if (record_index !== expected_index)
                $fatal(1, "case %0d record_index got %0d expected %0d",
                       case_id, record_index, expected_index);
            if (record_count !== expected_records)
                $fatal(1, "case %0d record_count got %0d expected %0d",
                       case_id, record_count, expected_records);
            if (table_bytes !== expected_bytes)
                $fatal(1, "case %0d table_bytes got %0d expected %0d",
                       case_id, table_bytes, expected_bytes);
            if (byte_address !== expected_address)
                $fatal(1, "case %0d byte_address got %h expected %h",
                       case_id, byte_address, expected_address);
            positives = positives + 1;
            $display("H_TABLE_ADDRESS_PASS case=%0d records=%0d index=%0d address=%h",
                     case_id, record_count, record_index, byte_address);

            @(negedge clk);
            if (done !== 1'b0 || req_ready !== 1'b1)
                $fatal(1, "case %0d did not return to IDLE", case_id);
        end
    endtask

    task automatic check_bad(
        input integer case_id,
        input integer m,
        input integer row_id,
        input integer copy_id,
        input logic [328:0] lens_packed,
        input logic [63:0] base
    );
        integer cycles;
        begin
            @(negedge clk);
            while (!req_ready) @(negedge clk);
            month_count = m;
            lookup_row = row_id;
            copies = copy_id;
            month_lengths_packed = lens_packed;
            base_addr = base;
            req_valid = 1'b1;
            @(negedge clk);
            req_valid = 1'b0;

            cycles = 0;
            while (!done && cycles < 60) begin
                @(negedge clk);
                cycles = cycles + 1;
            end
            if (!done) $fatal(1, "negative case %0d timeout", case_id);
            if (error !== 1'b1) $fatal(1, "negative case %0d was not rejected", case_id);
            if (record_index !== 0 || record_count !== 0 ||
                table_bytes !== 0 || byte_address !== 0)
                $fatal(1, "negative case %0d leaked an address", case_id);
            negatives = negatives + 1;
            $display("H_TABLE_ADDRESS_REJECT_PASS case=%0d", case_id);

            @(negedge clk);
            if (done !== 1'b0 || req_ready !== 1'b1)
                $fatal(1, "negative case %0d did not return to IDLE", case_id);
        end
    endtask

    initial begin
        clk = 1'b0;
        reset_n = 1'b0;
        req_valid = 1'b0;
        month_count = 0;
        month_lengths_packed = '0;
        lookup_row = 0;
        copies = 0;
        base_addr = 0;
        positives = 0;
        negatives = 0;
        max_lengths = '0;
        overmax_lengths = '0;

        for (i = 0; i < 46; i = i + 1) begin
            max_lengths[i*7 +: 7] = 7'd123;
        end
        max_lengths[46*7 +: 7] = 7'd120;
        for (i = 0; i < 47; i = i + 1) begin
            overmax_lengths[i*7 +: 7] = 7'd123;
        end

        repeat (2) @(negedge clk);
        reset_n = 1'b1;

        check_ok(1, 1, 1, 0, 329'h4, BASE,
                 64'd0, 64'd4, 64'd16384, BASE, 1'b0);
        check_ok(2, 2, 1, 3, 329'h204, BASE,
                 64'd10, 64'd11, 64'd45056, 64'h0000_0012_3457_1890, 1'b0);
        check_ok(3, 3, 1, 3, 329'h10204, BASE,
                 64'd20, 64'd21, 64'd86016, 64'h0000_0012_3457_b890, 1'b0);
        check_ok(4, 3, 1, 4, 329'h18205, BASE,
                 64'd25, 64'd26, 64'd106496, 64'h0000_0012_3458_0890, 1'b0);
        check_ok(5, 3, 2, 7, 329'h18205, BASE,
                 64'd20, 64'd26, 64'd106496, 64'h0000_0012_3457_b890, 1'b0);
        check_ok(6, 3, 3, 12, 329'h18205, BASE,
                 64'd12, 64'd26, 64'd106496, 64'h0000_0012_3457_3890, 1'b0);

        check_ok(7, 46, 1, 122,
                 329'h3dfbf7db97af7ebdfbe5efd7bf1ebd78f1eba7bf7efdf9f3e3b7bebe3b7bf7e3df6f5efdf7f3e7c7b,
                 BASE, 64'd129784, 64'd129785, 64'd531599360,
                 64'h0000_0012_5405_f890, 1'b0);
        check_ok(8, 46, 23, 0,
                 329'h3dfbf7db97af7ebdfbe5efd7bf1ebd78f1eba7bf7efdf9f3e3b7bebe3b7bf7e3df6f5efdf7f3e7c7b,
                 BASE, 64'd96628, 64'd129785, 64'd531599360,
                 64'h0000_0012_4bed_b890, 1'b1);

        check_ok(9, 47, 1, 122, max_lengths, BASE,
                 64'd137659, 64'd137660, 64'd563855360,
                 64'h0000_0012_55f2_2890, 1'b0);
        check_ok(10, 47, 24, 0, max_lengths, BASE,
                 64'd101036, 64'd137660, 64'd563855360,
                 64'h0000_0012_4d01_3890, 1'b0);
        check_ok(11, 47, 47, 119, max_lengths, BASE,
                 64'd119, 64'd137660, 64'd563855360,
                 64'h0000_0012_345d_e890, 1'b0);

        check_ok(12, 1, 1, 3, 329'h4,
                 64'hffff_ffff_ffff_c000,
                 64'd3, 64'd4, 64'd16384,
                 64'hffff_ffff_ffff_f000, 1'b0);
        check_ok(14, 47, 47, 5731, max_lengths, BASE,
                 64'd5731, 64'd137660, 64'd563855360,
                 64'h0000_0012_35bc_a890, 1'b0);

        check_bad(1, 0, 1, 0, '0, BASE);
        check_bad(2, 48, 1, 0, '0, BASE);
        check_bad(3, 1, 0, 0, 329'h4, BASE);
        check_bad(4, 1, 2, 0, 329'h4, BASE);
        check_bad(5, 1, 1, 0, 329'h3, BASE);
        check_bad(6, 1, 1, 0, 329'h7c, BASE);
        check_bad(7, 47, 1, 0, overmax_lengths, BASE);
        check_bad(8, 1, 1, 4, 329'h4, BASE);
        check_bad(9, 1, 1, 3, 329'h4, 64'hffff_ffff_ffff_c001);

        // Abort a long scan with asynchronous reset; no partial address may survive.
        @(negedge clk);
        while (!req_ready) @(negedge clk);
        month_count = 47;
        lookup_row = 24;
        copies = 0;
        month_lengths_packed = max_lengths;
        base_addr = BASE;
        req_valid = 1'b1;
        @(negedge clk);
        req_valid = 1'b0;
        @(negedge clk);
        reset_n = 1'b0;
        repeat (2) @(negedge clk);
        if (req_ready !== 1'b1 || done !== 1'b0 || error !== 1'b0 ||
            record_index !== 0 || record_count !== 0 ||
            table_bytes !== 0 || byte_address !== 0)
            $fatal(1, "reset abort did not clear H-table address state");
        reset_n = 1'b1;

        check_ok(13, 1, 1, 0, 329'h4, BASE,
                 64'd0, 64'd4, 64'd16384, BASE, 1'b0);

        if (positives != 14 || negatives != 9)
            $fatal(1, "case count mismatch positives=%0d negatives=%0d",
                   positives, negatives);
        $display("H_TABLE_ADDRESS_FINAL_PASS positive=14 negative=9 reset_abort=1 busy_capture=1");
        $finish;
    end
endmodule
`default_nettype wire
