// Production Stage-1 subpipeline: actual c,t month geometry -> H root -> record store.
// This is not the complete P(c,t) converter. It deliberately exposes the
// external record-level memory interface; it is not a physical memory controller.
// The memory adapter must store 4096-byte binary records and discard every
// outstanding read/response whenever mem_flush is asserted by reset.
\`default_nettype none
module pcal_month_h_table_pipeline(
 input logic clk,reset_n,req_valid,
 output logic req_ready,
 input logic signed [63:0] creation_day,target_day,
 input logic [63:0] base_addr,
 output logic done,error,
 output logic signed [31:0] year_number,
 output logic signed [63:0] opening_day,closing_day,
 output logic [4:0] cut_count,cut_name,
 output logic [12:0] cut_day,
 output logic [220:0] cut_ends_packed,
 output logic [84:0] cut_names_packed,
 output logic [5:0] month_count,
 output logic [328:0] month_lengths_packed,
 output logic [281:0] month_names_packed,
 output logic table_valid,
 output logic [32767:0] table_root,
 output logic mem_flush,
 output logic mem_write_valid,
 input logic mem_write_ready,
 output logic [63:0] mem_write_addr,
 output logic [32767:0] mem_write_data,
 input logic lookup_valid,
 output logic lookup_ready,
 input logic [5:0] lookup_row,
 input logic [12:0] lookup_index,
 output logic mem_read_valid,
 input logic mem_read_ready,
 output logic [63:0] mem_read_addr,
 input logic mem_response_valid,
 output logic mem_response_ready,
 input logic [32767:0] mem_response_data,
 input logic mem_response_error,
 output logic result_valid,
 input logic result_ready,
 output logic [32767:0] result_data,
 output logic result_error
);
 typedef enum logic [2:0] {
  IDLE,MONTH_START,MONTH_WAIT,BUILD_START,BUILD_WAIT,DONE,FAILED
 } state_t;
 state_t state;
 logic signed [63:0] creation_hold,target_hold;
 logic [63:0] base_hold;

 logic month_req_ready,month_req_valid,month_done,month_error;
 logic root_req_ready,root_req_valid,root_done,root_error;
 logic [32767:0] root_value;
 logic root_record_valid,root_record_ready;
 logic [5:0] root_record_row;
 logic [12:0] root_record_index;
 logic [32767:0] root_record_value;

 logic store_start_ready,store_start_valid,store_table_valid,store_error;
 logic store_record_ready,store_lookup_valid,store_lookup_ready;

 assign req_ready=(state==IDLE) && month_req_ready &&
                  root_req_ready && store_start_ready;
 assign done=(state==DONE);
 assign error=(state==FAILED);
 assign table_valid=store_table_valid && (state==IDLE || state==DONE);
 assign table_root=table_valid ? root_value : '0;
 assign mem_flush=!reset_n;

 assign month_req_valid=(state==MONTH_START) && month_req_ready;
 assign root_req_valid=(state==BUILD_START) && root_req_ready && store_start_ready;
 assign store_start_valid=(state==BUILD_START) && root_req_ready && store_start_ready;
 assign store_lookup_valid=lookup_valid && table_valid;
 assign lookup_ready=table_valid && store_lookup_ready;

 pcal_month_engine month_unit(
  .clk(clk),.reset_n(reset_n),.req_valid(month_req_valid),
  .req_ready(month_req_ready),.creation_day(creation_hold),.target_day(target_hold),
  .done(month_done),.error(month_error),
  .year_number(year_number),.opening_day(opening_day),.closing_day(closing_day),
  .cut_count(cut_count),.cut_name(cut_name),.cut_day(cut_day),
  .cut_ends_packed(cut_ends_packed),.cut_names_packed(cut_names_packed),
  .month_count(month_count),.month_lengths_packed(month_lengths_packed),
  .month_names_packed(month_names_packed)
 );

 pcal_h_root_engine h_root(
  .clk(clk),.reset_n(reset_n),.req_valid(root_req_valid),
  .req_ready(root_req_ready),.month_count(month_count),
  .month_lengths_packed(month_lengths_packed),
  .done(root_done),.error(root_error),.root(root_value),
  .record_valid(root_record_valid),.record_ready(root_record_ready),
  .record_row(root_record_row),.record_index(root_record_index),
  .record_value(root_record_value)
 );

 pcal_h_table_store h_store(
  .clk(clk),.reset_n(reset_n),
  .start_valid(store_start_valid),.start_ready(store_start_ready),
  .month_count(month_count),.month_lengths_packed(month_lengths_packed),
  .base_addr(base_hold),
  .record_valid(root_record_valid),.record_ready(root_record_ready),
  .record_row(root_record_row),.record_index(root_record_index),
  .record_value(root_record_value),
  .build_done(root_done),.build_error(root_error),.build_root(root_value),
  .table_valid(store_table_valid),.error(store_error),
  .mem_write_valid(mem_write_valid),.mem_write_ready(mem_write_ready),
  .mem_write_addr(mem_write_addr),.mem_write_data(mem_write_data),
  .lookup_valid(store_lookup_valid),.lookup_ready(store_lookup_ready),
  .lookup_row(lookup_row),.lookup_index(lookup_index),
  .mem_read_valid(mem_read_valid),.mem_read_ready(mem_read_ready),
  .mem_read_addr(mem_read_addr),
  .mem_response_valid(mem_response_valid),.mem_response_ready(mem_response_ready),
  .mem_response_data(mem_response_data),.mem_response_error(mem_response_error),
  .result_valid(result_valid),.result_ready(result_ready),
  .result_data(result_data),.result_error(result_error)
 );

 always_ff @(posedge clk or negedge reset_n) begin
  if(!reset_n) begin
   state<=IDLE;creation_hold<=0;target_hold<=0;base_hold<=0;
  end else case(state)
   IDLE: if(req_valid && req_ready) begin
    creation_hold<=creation_day;target_hold<=target_day;base_hold<=base_addr;
    state<=MONTH_START;
   end
   MONTH_START: if(month_req_ready) state<=MONTH_WAIT;
   MONTH_WAIT: if(month_done) begin
    if(month_error) state<=FAILED;
    else state<=BUILD_START;
   end
   BUILD_START: if(root_req_ready && store_start_ready) state<=BUILD_WAIT;
   BUILD_WAIT: begin
    if(root_error || store_error) state<=FAILED;
    else if(store_table_valid) state<=DONE;
   end
   DONE: state<=IDLE;
   FAILED: state<=FAILED;
   default: state<=FAILED;
  endcase
 end
endmodule
\`default_nettype wire
