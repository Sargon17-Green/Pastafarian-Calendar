`timescale 1ns/1ps
module tb_pcal_weave_lex_engine;
 localparam logic [63:0] BASE_ADDR=64'h0000000000100000;
 logic clk,reset_n;
 logic [5:0] month_count;
 logic [328:0] month_lengths_packed;
 logic root_req_valid,root_req_ready,root_done,root_error;
 logic [32767:0] root_value,record_value;
 logic record_valid,record_ready;
 logic [5:0] record_row;
 logic [12:0] record_index;
 logic store_start_valid,store_start_ready,table_valid,store_error;
 logic mem_write_valid,mem_write_ready,mem_read_valid,mem_read_ready;
 logic [63:0] mem_write_addr,mem_read_addr;
 logic [32767:0] mem_write_data,mem_response_data;
 logic mem_response_valid,mem_response_ready,mem_response_error;
 logic lex_req_valid,lex_req_ready,lex_done,lex_error;
 logic [32767:0] lex_rank;
 logic [12:0] target_position;
 logic lex_lookup_valid,lex_lookup_ready,lex_result_valid,lex_result_ready,lex_result_error;
 logic [5:0] lex_lookup_row,lex_month_ordinal;
 logic [12:0] lex_lookup_index,lex_day_in_month;
 logic [32767:0] lex_result_data;
 logic [32767:0] memory [0:20];
 logic inject_error;
 integer write_count,read_count,write_idx,read_idx;
 integer r,pos,j,cycles,expected_day;
 logic [47:0] expected_word;
 logic [3:0] expected_month;

 pcal_h_root_engine h_root(
  .clk(clk),.reset_n(reset_n),.req_valid(root_req_valid),
  .req_ready(root_req_ready),.month_count(month_count),
  .month_lengths_packed(month_lengths_packed),
  .done(root_done),.error(root_error),.root(root_value),
  .record_valid(record_valid),.record_ready(record_ready),
  .record_row(record_row),.record_index(record_index),
  .record_value(record_value)
 );

 pcal_h_table_store h_store(
  .clk(clk),.reset_n(reset_n),
  .start_valid(store_start_valid),.start_ready(store_start_ready),
  .month_count(month_count),.month_lengths_packed(month_lengths_packed),
  .base_addr(BASE_ADDR),
  .record_valid(record_valid),.record_ready(record_ready),
  .record_row(record_row),.record_index(record_index),
  .record_value(record_value),
  .build_done(root_done),.build_error(root_error),.build_root(root_value),
  .table_valid(table_valid),.error(store_error),
  .mem_write_valid(mem_write_valid),.mem_write_ready(mem_write_ready),
  .mem_write_addr(mem_write_addr),.mem_write_data(mem_write_data),
  .lookup_valid(lex_lookup_valid),.lookup_ready(lex_lookup_ready),
  .lookup_row(lex_lookup_row),.lookup_index(lex_lookup_index),
  .mem_read_valid(mem_read_valid),.mem_read_ready(mem_read_ready),
  .mem_read_addr(mem_read_addr),
  .mem_response_valid(mem_response_valid),.mem_response_ready(mem_response_ready),
  .mem_response_data(mem_response_data),.mem_response_error(mem_response_error),
  .result_valid(lex_result_valid),.result_ready(lex_result_ready),
  .result_data(lex_result_data),.result_error(lex_result_error)
 );

 pcal_weave_lex_engine lex(
  .clk(clk),.reset_n(reset_n),.req_valid(lex_req_valid),.req_ready(lex_req_ready),
  .month_count(month_count),.month_lengths_packed(month_lengths_packed),
  .root_value(root_value),.rank_value_in(lex_rank),.target_position(target_position),
  .done(lex_done),.error(lex_error),
  .month_ordinal(lex_month_ordinal),.day_in_month(lex_day_in_month),
  .lookup_valid(lex_lookup_valid),.lookup_ready(lex_lookup_ready),
  .lookup_row(lex_lookup_row),.lookup_index(lex_lookup_index),
  .result_valid(lex_result_valid),.result_ready(lex_result_ready),
  .result_data(lex_result_data),.result_error(lex_result_error)
 );

 always #5 clk=~clk;

 assign mem_write_ready=1'b1;
 assign mem_read_ready=1'b1;

 always @(posedge clk or negedge reset_n) begin
  if(!reset_n) begin
   mem_response_valid<=0;mem_response_error<=0;
   write_count<=0;read_count<=0;
  end else begin
   if(mem_response_valid && mem_response_ready) mem_response_valid<=0;
   if(mem_write_valid && mem_write_ready) begin
    write_idx=(mem_write_addr-BASE_ADDR)>>12;
    if(write_idx<0 || write_idx>20) $fatal(1,"H_STORE_WRITE_ADDRESS");
    memory[write_idx]<=mem_write_data;
    write_count<=write_count+1;
   end
   if(mem_read_valid && mem_read_ready) begin
    read_idx=(mem_read_addr-BASE_ADDR)>>12;
    if(read_idx<0 || read_idx>20) $fatal(1,"H_STORE_READ_ADDRESS");
    mem_response_data<=memory[read_idx];
    mem_response_error<=inject_error;
    inject_error<=0;
    mem_response_valid<=1;
    read_count<=read_count+1;
   end
  end
 end

 task automatic run_case(input integer rank_number,input logic [47:0] word_value);
  begin
   expected_word=word_value;
   for(pos=1;pos<=12;pos=pos+1) begin
    target_position=pos;
    lex_rank=rank_number;
    @(negedge clk);
    while(!lex_req_ready) @(negedge clk);
    lex_req_valid=1;
    @(negedge clk);
    lex_req_valid=0;
    cycles=0;
    while(!lex_done && !lex_error && cycles<20000) begin
     @(posedge clk);#1;cycles=cycles+1;
    end
    if(lex_error) $fatal(1,"LEX_ERROR rank=%0d position=%0d",rank_number,pos);
    if(!lex_done) $fatal(1,"LEX_TIMEOUT rank=%0d position=%0d",rank_number,pos);
    expected_month=expected_word[(12-pos)*4+:4];
    expected_day=0;
    for(j=1;j<=pos;j=j+1)
     if(expected_word[(12-j)*4+:4]==expected_month) expected_day=expected_day+1;
    if(lex_month_ordinal!==expected_month || lex_day_in_month!==expected_day)
     $fatal(1,"LEX_MISMATCH rank=%0d position=%0d got=(%0d,%0d) expected=(%0d,%0d)",
       rank_number,pos,lex_month_ordinal,lex_day_in_month,expected_month,expected_day);
    @(posedge clk);#1;
   end
  end
 endtask

 initial begin
  clk=0;reset_n=0;month_count=3;month_lengths_packed='0;
  month_lengths_packed[6:0]=7'd4;
  month_lengths_packed[13:7]=7'd4;
  month_lengths_packed[20:14]=7'd4;
  root_req_valid=0;store_start_valid=0;
  lex_req_valid=0;lex_rank='0;target_position=0;
  inject_error=0;mem_response_valid=0;mem_response_error=0;
  mem_response_data='0;write_count=0;read_count=0;
  repeat(3) @(posedge clk);
  #1 reset_n=1;
  @(negedge clk);
  while(!root_req_ready || !store_start_ready) @(negedge clk);
  root_req_valid=1;store_start_valid=1;
  @(negedge clk);
  root_req_valid=0;store_start_valid=0;

  cycles=0;
  while(!table_valid && !root_error && !store_error && cycles<10000) begin
   @(posedge clk);#1;cycles=cycles+1;
  end
  if(root_error || store_error || !table_valid) $fatal(1,"SMALL_H_TABLE_BUILD_FAILED");
  if(root_value[31:0]!=1301 || root_value[32767:32]!='0)
   $fatal(1,"SMALL_H_ROOT_MISMATCH");
  if(write_count!=21) $fatal(1,"SMALL_H_TABLE_WRITE_COUNT");

  run_case(1,48'h111122223333);
  run_case(2,48'h111122232333);
  run_case(653,48'h121232311233);
  run_case(1301,48'h123332211123);
  $display("WEAVE_LEX_SMALL_48_CASES_PASS ranks=4 positions=48 reads=%0d",read_count);

  inject_error=1;
  target_position=2;lex_rank=1;
  @(negedge clk);
  while(!lex_req_ready) @(negedge clk);
  lex_req_valid=1;
  @(negedge clk);
  lex_req_valid=0;
  cycles=0;
  while(!lex_error && !lex_done && cycles<20000) begin
   @(posedge clk);#1;cycles=cycles+1;
  end
  if(!lex_error || lex_done) $fatal(1,"LEX_MEMORY_ERROR_NOT_PROPAGATED");
  $display("WEAVE_LEX_ERROR_PROPAGATION_PASS");
  $display("WEAVE_LEX_SMALL_FINAL_PASS records=21 rank_root=1301 cases=48 error=1");
  $finish;
 end
endmodule
