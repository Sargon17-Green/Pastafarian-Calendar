`default_nettype none
module pcal_h_table_address #(
    parameter integer MAX_MONTHS = 47,
    parameter integer MAX_DAYS = 5778
) (
    input  logic         clk,
    input  logic         reset_n,
    input  logic         req_valid,
    output logic         req_ready,
    input  logic [5:0]   month_count,
    input  logic [328:0] month_lengths_packed,
    input  logic [5:0]   lookup_row,
    input  logic [12:0]  copies,
    input  logic [63:0]  base_addr,
    output logic         done,
    output logic         error,
    output logic [63:0]  record_index,
    output logic [63:0]  record_count,
    output logic [63:0]  table_bytes,
    output logic [63:0]  byte_address
);
    // Production binary H records are exactly 4096 bytes (32768 bits).
    // Rows are laid out in H-engine emission order: month_count down to 1,
    // with each row's copy index ascending from zero.
    // This is a binary memory layout: one 32768-bit record per 4096-byte slot.
    // QA text dumps use 8193-byte hex lines; those file offsets are not production addresses.
    //
    // For row s, cap[s] = sum(length[1..s]) - s and row_count[s]=cap[s]+1.
    // The zero-based table record index for (s,copies) is:
    //   copies + sum(row_count[j], j=s+1..month_count).
    //
    // Under MAX_MONTHS=47, MAX_DAYS=5778, lengths 4..123, the exact maximum
    // record count is 137660 (attained by [123 x 46, 120]).
    // Binary storage at this bound is 563855360 bytes (537.734375 MiB).
    localparam logic [63:0] RECORD_BYTES = 64'd4096;
    localparam logic [63:0] MAX_RECORDS  = 64'd137660;
    localparam logic [63:0] MAX_DAYS64   = MAX_DAYS;

    typedef enum logic [1:0] {IDLE, SCAN, RESP} state_t;
    state_t state;

    logic [5:0]   m_hold;
    logic [5:0]   row_hold;
    logic [5:0]   j;
    logic [12:0]  copies_hold;
    logic [328:0] lengths_hold;
    logic [63:0]  base_hold;

    logic [63:0] total;
    logic [63:0] records;
    logic [63:0] row_offset;
    logic [63:0] target_cap;

    assign req_ready = (state == IDLE);
    assign done = (state == RESP);

    always_ff @(posedge clk or negedge reset_n) begin : p_address
        logic [6:0]  len_v;
        logic [63:0] total_v;
        logic [63:0] cap_v;
        logic [63:0] records_v;
        logic [63:0] row_offset_v;
        logic [63:0] target_cap_v;
        logic [63:0] record_index_v;
        logic [63:0] byte_offset_v;
        logic [63:0] table_bytes_v;

        if (!reset_n) begin
            state              <= IDLE;
            m_hold             <= '0;
            row_hold           <= '0;
            j                   <= '0;
            copies_hold        <= '0;
            lengths_hold       <= '0;
            base_hold          <= '0;
            total              <= '0;
            records            <= '0;
            row_offset         <= '0;
            target_cap         <= '0;
            error              <= 1'b0;
            record_index       <= '0;
            record_count       <= '0;
            table_bytes        <= '0;
            byte_address       <= '0;
        end else begin
            if (state == RESP) begin
                state <= IDLE;
            end else if (state == IDLE) begin
                if (req_valid) begin
                    error        <= 1'b0;
                    record_index <= '0;
                    record_count <= '0;
                    table_bytes  <= '0;
                    byte_address <= '0;

                    if ((month_count == 0) ||
                        (month_count > MAX_MONTHS) ||
                        (lookup_row == 0) ||
                        (lookup_row > month_count)) begin
                        error <= 1'b1;
                        state <= RESP;
                    end else begin
                        m_hold       <= month_count;
                        row_hold     <= lookup_row;
                        copies_hold  <= copies;
                        lengths_hold <= month_lengths_packed;
                        base_hold    <= base_addr;
                        j            <= 6'd1;
                        total        <= '0;
                        records      <= '0;
                        row_offset   <= '0;
                        target_cap   <= '0;
                        state        <= SCAN;
                    end
                end
            end else if (state == SCAN) begin
                len_v = lengths_hold[(j - 1'b1) * 7 +: 7];

                if ((len_v < 7'd4) || (len_v > 7'd123)) begin
                    error <= 1'b1;
                    state <= RESP;
                end else begin
                    total_v = total + len_v;

                    if (total_v > MAX_DAYS64) begin
                        error <= 1'b1;
                        state <= RESP;
                    end else begin
                        cap_v = total_v - j;
                        records_v = records + cap_v + 64'd1;
                        row_offset_v = row_offset;
                        target_cap_v = target_cap;

                        if (j > row_hold) begin
                            row_offset_v = row_offset + cap_v + 64'd1;
                        end
                        if (j == row_hold) begin
                            target_cap_v = cap_v;
                        end

                        if (records_v > MAX_RECORDS) begin
                            error <= 1'b1;
                            state <= RESP;
                        end else if (j == m_hold) begin
                            if (copies_hold > target_cap_v) begin
                                error <= 1'b1;
                                state <= RESP;
                            end else begin
                                record_index_v = row_offset_v + copies_hold;
                                byte_offset_v = record_index_v << 12;
                                table_bytes_v = records_v << 12;

                                // Reserve the entire table interval, not only the selected record.
                                if ((record_index_v >= records_v) ||
                                    (table_bytes_v == 0) ||
                                    (base_hold > (64'hffff_ffff_ffff_ffff -
                                                  (table_bytes_v - 64'd1)))) begin
                                    error <= 1'b1;
                                    state <= RESP;
                                end else begin
                                    record_index <= record_index_v;
                                    record_count <= records_v;
                                    table_bytes  <= table_bytes_v;
                                    byte_address <= base_hold + byte_offset_v;
                                    error        <= 1'b0;
                                    state        <= RESP;
                                end
                            end
                        end else begin
                            total      <= total_v;
                            records    <= records_v;
                            row_offset <= row_offset_v;
                            target_cap <= target_cap_v;
                            j          <= j + 1'b1;
                        end
                    end
                end
            end
        end
    end
endmodule
`default_nettype wire
