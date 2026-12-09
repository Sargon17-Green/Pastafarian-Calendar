`timescale 1ns/1ps
module tb_gate_cursor_wide;
 logic clk=0,reset_n=0,req_valid=0,forward=0,req_ready,done,error;
 logic signed [63:0] cursor_index;
 logic signed [68:0] cursor_day;
 integer cases=0,cycles,i;
 logic signed [68:0] expected[0:24];
 always #5 clk=~clk;
 pcal_gate_cursor_wide dut(.*);
 task automatic move(input bit dir,input integer ix);
  logic signed [63:0] prev_index;
  logic signed [68:0] prev_day;
  begin
   @(negedge clk);
   if(!req_ready || done) $fatal(1,"NOT_READY");
   prev_index=cursor_index;prev_day=cursor_day;
   forward=dir;req_valid=1;
   @(negedge clk);req_valid=0;forward=!dir;cycles=0;
   while(!done && cycles<1000) begin
    if(req_ready || cursor_index!==prev_index || cursor_day!==prev_day) $fatal(1,"BUSY_STATE");
    req_valid=(cycles==0);
    @(negedge clk);cycles=cycles+1;
   end
   req_valid=0;
   if(!done || error || cursor_index!==64'(ix) || cursor_day!==expected[ix+12]) $fatal(1,"CURSOR_MISMATCH index=%0d day=%0d",cursor_index,cursor_day);
   cases=cases+1;
   $display("WIDE_GATE_CURSOR_CASE_PASS id=%0d",cases);
   @(negedge clk);
   if(done || !req_ready) $fatal(1,"DONE_PULSE");
  end
 endtask
 initial begin
  expected[0]=-15061829;expected[1]=-15061083;expected[2]=-15060537;
  expected[3]=-15060486;expected[4]=-15059998;expected[5]=-15059584;
  expected[6]=-15059026;expected[7]=-15058136;expected[8]=-15057703;
  expected[9]=-15056944;expected[10]=-15056615;expected[11]=-15056174;
  expected[12]=-15055671;expected[13]=-15055326;expected[14]=-15054508;
  expected[15]=-15053677;expected[16]=-15053459;expected[17]=-15052605;
  expected[18]=-15052469;expected[19]=-15051795;expected[20]=-15051146;
  expected[21]=-15050529;expected[22]=-15049766;expected[23]=-15049315;
  expected[24]=-15049049;
  repeat(2) @(negedge clk);reset_n=1;
  for(i=-1;i>=-12;i=i-1) move(0,i);
  for(i=-11;i<=12;i=i+1) move(1,i);
  for(i=11;i>=0;i=i-1) move(0,i);
  @(negedge clk);forward=1;req_valid=1;
  @(negedge clk);req_valid=0;
  repeat(20) @(negedge clk);
  if(req_ready || done) $fatal(1,"ABORT_NOT_BUSY");
  reset_n=0;repeat(2) @(negedge clk);
  if(done || error || cursor_index!==64'sd0 || cursor_day!==expected[12]) $fatal(1,"RESET_FAILED");
  reset_n=1;move(1,1);move(0,0);
  if(cases!=50) $fatal(1,"COUNT");
  $display("WIDE_GATE_CURSOR_PASS cases=50 reset_abort=1");
  $finish;
 end
endmodule
