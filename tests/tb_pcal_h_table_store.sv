`timescale 1ns/1ps
module tb_pcal_h_table_store;
 logic clk=0;always #5 clk=~clk;
 logic reset_n,start_valid,start_ready;
 logic [5:0] month_count;
 logic [328:0] month_lengths_packed;
 logic [63:0] base_addr;
 logic record_valid,record_ready;
 logic [5:0] record_row;
 logic [12:0] record_index;
 logic [32767:0] record_value,build_root;
 logic build_done,build_error,table_valid,error;
 logic mem_write_valid,mem_write_ready;
 logic [63:0] mem_write_addr;
 logic [32767:0] mem_write_data;
 logic lookup_valid,lookup_ready;
 logic [5:0] lookup_row;
 logic [12:0] lookup_index;
 logic mem_read_valid,mem_read_ready;
 logic [63:0] mem_read_addr;
 logic mem_response_valid,mem_response_ready,mem_response_error;
 logic [32767:0] mem_response_data;
 logic result_valid,result_ready,result_error;
 logic [32767:0] result_data;
 logic [32767:0] mem[0:10];
 integer writes,reads,i,k;
 pcal_h_table_store dut(.*);
 task tick; begin @(posedge clk); #1; @(negedge clk); end endtask
 task reset; begin
  reset_n=0;start_valid=0;record_valid=0;build_done=0;build_error=0;lookup_valid=0;
  mem_write_ready=0;mem_read_ready=0;mem_response_valid=0;mem_response_error=0;result_ready=0;
  month_count=2;month_lengths_packed=0;month_lengths_packed[6:0]=4;month_lengths_packed[13:7]=4;
  base_addr=64'h1000;record_row=0;record_index=0;record_value=0;build_root=0;lookup_row=0;lookup_index=0;mem_response_data=0;
  writes=0;reads=0;tick();reset_n=1;tick();
  if(table_valid||error||!start_ready||mem_write_valid||mem_read_valid||result_valid) $fatal(1,"reset");
 end endtask
 task start; begin
  if(!start_ready) $fatal(1,"start not ready");start_valid=1;tick();start_valid=0;
  repeat(3) tick();
 end endtask
 function automatic [32767:0] value_for(input integer ix);
  begin value_for=0;value_for[31:0]=ix+1;value_for[32767:32736]=32'hfedc0000+ix;end
 endfunction
 task send(input integer row_i,input integer idx,input integer seq);
  begin
   record_row=row_i;record_index=idx;record_value=value_for(seq);record_valid=1;mem_write_ready=0;
   repeat(2) begin #1;if(!mem_write_valid||record_ready||mem_write_addr!==64'h1000+4096*seq||mem_write_data!==value_for(seq)||table_valid) $fatal(1,"held write");tick();end
   mem_write_ready=1;#1;
   if(!record_ready||!mem_write_valid||mem_write_addr!==64'h1000+4096*seq||mem_write_data!==value_for(seq)) $fatal(1,"write");
   mem[seq]=mem_write_data;writes=writes+1;tick();record_valid=0;mem_write_ready=0;
  end
 endtask
 task fill; begin
  for(i=0;i<7;i=i+1)send(2,i,i);
  for(i=0;i<4;i=i+1)send(1,i,i+7);
 end endtask
 task finish_build(input logic wrong);
  begin build_root=wrong ? 32768'd1 : value_for(10);build_done=1;tick();build_done=0;end
 endtask
 task lookup(input integer row_i,input integer idx,input integer seq,input logic fault);
  begin
   if(!lookup_ready) $fatal(1,"lookup not ready");
   lookup_row=row_i;lookup_index=idx;lookup_valid=1;tick();lookup_valid=0;
   lookup_row=0;lookup_index=8191;
   repeat(2)begin if(!mem_read_valid||mem_read_addr!==64'h1000+4096*seq) $fatal(1,"read address hold");tick();end
   mem_read_ready=1;tick();mem_read_ready=0;reads=reads+1;
   if(!mem_response_ready||result_valid) $fatal(1,"read wait");tick();
   mem_response_data=mem[seq];mem_response_error=fault;mem_response_valid=1;tick();mem_response_valid=0;
   mem_response_data='1;mem_response_error=0;
   repeat(2)begin if(!result_valid||result_error!==fault||result_data!==(fault?32768'd0:value_for(seq))) $fatal(1,"result hold");tick();end
   result_ready=1;tick();result_ready=0;if(result_valid||!table_valid) $fatal(1,"result release");
  end
 endtask
 task reject(input integer code);
  begin if(!error||table_valid||mem_write_valid||mem_read_valid||lookup_ready) $fatal(1,"reject %0d",code);
   $display("H_STORE_REJECT_PASS code=%0d",code);end
 endtask
 initial begin
  reset();start();
  // Change captured configuration while busy.
  month_count=47;month_lengths_packed='1;base_addr='1;fill();
  if(writes!=11||table_valid) $fatal(1,"premature valid");
  finish_build(0);if(!table_valid||error) $fatal(1,"complete");
  lookup(2,0,0,0);lookup(2,6,6,0);lookup(1,0,7,0);lookup(1,3,10,0);lookup(1,1,8,1);
  lookup_row=1;lookup_index=4;lookup_valid=1;tick();lookup_valid=0;
  if(!result_valid||!result_error||result_data!=0||mem_read_valid) $fatal(1,"bad lookup");
  result_ready=1;tick();result_ready=0;
  $display("H_STORE_POSITIVE_PASS writes=%0d reads=%0d invalid_lookup=1",writes,reads);
  reset();month_count=0;start();reject(1);
  reset();month_lengths_packed[6:0]=3;start();reject(2);
  reset();base_addr=64'hffffffffffff5001;start();reject(3);
  reset();start();record_valid=1;record_row=1;record_index=0;record_value=1;tick();reject(4);
  reset();start();build_done=1;tick();reject(5);
  reset();start();fill();finish_build(1);reject(6);
  reset();start();build_error=1;tick();reject(7);
  reset();start();fill();record_row=1;record_index=3;record_valid=1;record_value=1;tick();reject(8);
  reset();start();send(2,0,0);reset();if(table_valid) $fatal(1,"partial reset");
  start();fill();finish_build(0);lookup_row=2;lookup_index=0;lookup_valid=1;tick();lookup_valid=0;mem_read_ready=1;tick();reset();
  $display("H_STORE_FINAL_PASS positive=1 negative=8 reset_abort=2");$finish;
 end
 initial begin #100000;$fatal(1,"watchdog");end
endmodule
