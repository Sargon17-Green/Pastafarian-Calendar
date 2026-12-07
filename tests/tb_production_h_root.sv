`timescale 1ns/1ps
// New DUT only; independent small H record fixtures, plus prior pinned year5001 root.
// This is not a rerun of the accepted H11/H45 benches.
module tb_production_h_root;
 logic clk=0;always #5 clk=~clk;
 logic reset_n=0,req_valid=0,req_ready,done,error,rv;
 logic [5:0] m,rs;
 logic [328:0] lengths;
 logic [12:0] ri;
 logic [32767:0] root,value;
 integer erow[0:61],eidx[0:61];
 logic [63:0] evals[0:61];
 integer i,f,cycles,records;
 string outpath;
 pcal_h_root_engine dut(.clk(clk),.reset_n(reset_n),.req_valid(req_valid),.req_ready(req_ready),
 .month_count(m),.month_lengths_packed(lengths),.done(done),.error(error),.root(root),
 .record_valid(rv),.record_row(rs),.record_index(ri),.record_value(value));
 task automatic start(input integer count,input logic [328:0] packed_lengths);
 begin
  @(negedge clk);if(!req_ready || done) $fatal(1,"not ready");
  m=6'(count);lengths=packed_lengths;req_valid=1;
  @(negedge clk);req_valid=0;
  if(root!==0 || rv) $fatal(1,"stale result");
 end
 endtask
 task automatic check_small(input integer count,input logic [328:0] packed_lengths,input integer first,expected_records,input logic [63:0] expected_root);
 integer k,cycles_local;
 begin
  start(count,packed_lengths);k=0;cycles_local=0;
  // Invalid request while busy may not overwrite captured geometry.
  m=0;lengths=0;req_valid=1;
  while(1) begin
   if(rv) begin
    if(k>=expected_records) $fatal(1,"extra record");
    if(rs!==6'(erow[first+k]) || ri!==13'(eidx[first+k]) || value!==32768'(evals[first+k])) $fatal(1,"record mismatch");
    k=k+1;
   end
   if(done) break;
   @(negedge clk);req_valid=0;cycles_local=cycles_local+1;
   if(cycles_local>150000) $fatal(1,"cycle cap");
  end
  req_valid=0;
  if(error!==0 || root!==32768'(expected_root) || k!=expected_records) $fatal(1,"small root mismatch");
  $display("PRODUCTION_H_SMALL_PASS first=%0d records=%0d",first,k);
  @(negedge clk);
 end
 endtask
 task automatic reject(input integer count,input logic [328:0] packed_lengths);
 integer wait_cycles;
 begin
  start(count,packed_lengths);wait_cycles=0;
  while(!done) begin
   if(rv || wait_cycles>50) $fatal(1,"invalid record or timeout");
   @(negedge clk);wait_cycles=wait_cycles+1;
  end
  if(error!==1 || root!==0 || rv) $fatal(1,"invalid accepted");
  $display("PRODUCTION_H_REJECT_PASS count=%0d lengths=%h",count,packed_lengths);
  @(negedge clk);
 end
 endtask
 initial begin
  erow[0]=1;eidx[0]=0;evals[0]=64'd1;
  erow[1]=1;eidx[1]=1;evals[1]=64'd1;
  erow[2]=1;eidx[2]=2;evals[2]=64'd1;
  erow[3]=1;eidx[3]=3;evals[3]=64'd1;
  erow[4]=2;eidx[4]=0;evals[4]=64'd1;
  erow[5]=2;eidx[5]=1;evals[5]=64'd1;
  erow[6]=2;eidx[6]=2;evals[6]=64'd1;
  erow[7]=2;eidx[7]=3;evals[7]=64'd1;
  erow[8]=2;eidx[8]=4;evals[8]=64'd1;
  erow[9]=2;eidx[9]=5;evals[9]=64'd1;
  erow[10]=2;eidx[10]=6;evals[10]=64'd1;
  erow[11]=1;eidx[11]=0;evals[11]=64'd1;
  erow[12]=1;eidx[12]=1;evals[12]=64'd4;
  erow[13]=1;eidx[13]=2;evals[13]=64'd10;
  erow[14]=1;eidx[14]=3;evals[14]=64'd20;
  erow[15]=3;eidx[15]=0;evals[15]=64'd1;
  erow[16]=3;eidx[16]=1;evals[16]=64'd1;
  erow[17]=3;eidx[17]=2;evals[17]=64'd1;
  erow[18]=3;eidx[18]=3;evals[18]=64'd1;
  erow[19]=3;eidx[19]=4;evals[19]=64'd1;
  erow[20]=3;eidx[20]=5;evals[20]=64'd1;
  erow[21]=3;eidx[21]=6;evals[21]=64'd1;
  erow[22]=3;eidx[22]=7;evals[22]=64'd1;
  erow[23]=3;eidx[23]=8;evals[23]=64'd1;
  erow[24]=3;eidx[24]=9;evals[24]=64'd1;
  erow[25]=2;eidx[25]=0;evals[25]=64'd1;
  erow[26]=2;eidx[26]=1;evals[26]=64'd4;
  erow[27]=2;eidx[27]=2;evals[27]=64'd10;
  erow[28]=2;eidx[28]=3;evals[28]=64'd20;
  erow[29]=2;eidx[29]=4;evals[29]=64'd35;
  erow[30]=2;eidx[30]=5;evals[30]=64'd56;
  erow[31]=2;eidx[31]=6;evals[31]=64'd84;
  erow[32]=1;eidx[32]=0;evals[32]=64'd20;
  erow[33]=1;eidx[33]=1;evals[33]=64'd125;
  erow[34]=1;eidx[34]=2;evals[34]=64'd461;
  erow[35]=1;eidx[35]=3;evals[35]=64'd1301;
  erow[36]=3;eidx[36]=0;evals[36]=64'd1;
  erow[37]=3;eidx[37]=1;evals[37]=64'd1;
  erow[38]=3;eidx[38]=2;evals[38]=64'd1;
  erow[39]=3;eidx[39]=3;evals[39]=64'd1;
  erow[40]=3;eidx[40]=4;evals[40]=64'd1;
  erow[41]=3;eidx[41]=5;evals[41]=64'd1;
  erow[42]=3;eidx[42]=6;evals[42]=64'd1;
  erow[43]=3;eidx[43]=7;evals[43]=64'd1;
  erow[44]=3;eidx[44]=8;evals[44]=64'd1;
  erow[45]=3;eidx[45]=9;evals[45]=64'd1;
  erow[46]=3;eidx[46]=10;evals[46]=64'd1;
  erow[47]=3;eidx[47]=11;evals[47]=64'd1;
  erow[48]=3;eidx[48]=12;evals[48]=64'd1;
  erow[49]=2;eidx[49]=0;evals[49]=64'd1;
  erow[50]=2;eidx[50]=1;evals[50]=64'd6;
  erow[51]=2;eidx[51]=2;evals[51]=64'd21;
  erow[52]=2;eidx[52]=3;evals[52]=64'd56;
  erow[53]=2;eidx[53]=4;evals[53]=64'd126;
  erow[54]=2;eidx[54]=5;evals[54]=64'd252;
  erow[55]=2;eidx[55]=6;evals[55]=64'd462;
  erow[56]=2;eidx[56]=7;evals[56]=64'd792;
  erow[57]=1;eidx[57]=0;evals[57]=64'd56;
  erow[58]=1;eidx[58]=1;evals[58]=64'd434;
  erow[59]=1;eidx[59]=2;evals[59]=64'd1946;
  erow[60]=1;eidx[60]=3;evals[60]=64'd6566;
  erow[61]=1;eidx[61]=4;evals[61]=64'd18446;
  m=0;lengths=0;repeat(2) @(negedge clk);reset_n=1;
  if($test$plusargs("large")) begin
   if(!$value$plusargs("root=%s",outpath)) $fatal(1,"root path");
   start(46,329'h3dfbf7db97af7ebdfbe5efd7bf1ebd78f1eba7bf7efdf9f3e3b7bebe3b7bf7e3df6f5efdf7f3e7c7b);
   cycles=0;records=0;
   while(1) begin
    if(rv) records=records+1;
    if(done) break;
    @(negedge clk);cycles=cycles+1;if(cycles>150000) $fatal(1,"cycle cap");
   end
   if(error || root==0 || records!=129785) $fatal(1,"large root/records");
   f=$fopen(outpath,"wb");if(!f) $fatal(1,"output");
   // Keep this as a runtime loop. A constant-bound 4096-iteration for-loop
   // inflated the timed-testbench C++ translation unit to 8.98MB.
   i=4095;
   while(i>=0) begin
    $fwrite(f,"%c",root[i*8+:8]);
    i=i-1;
   end
   $fclose(f);
   $display("PRODUCTION_H_LARGE_PASS records=%0d cycles=%0d",records,cycles);
  end else begin
  check_small(1,329'h4,0,4,64'd1);
  check_small(2,329'h204,4,11,64'd20);
  check_small(3,329'h10204,15,21,64'd1301);
  check_small(3,329'h18205,36,26,64'd18446);
   reject(0,0);reject(48,0);reject(1,329'd3);reject(1,329'd124);
   start(3,329'h10204);repeat(8) @(negedge clk);
   reset_n=0;repeat(2) @(negedge clk);
   if(done || !req_ready || root!==0 || rv) $fatal(1,"reset abort");
   reset_n=1;
   check_small(1,329'd4,0,4,64'd1);
   $display("PRODUCTION_H_SMALL_FINAL_PASS positive=5 negative=4 reset_abort=1");
  end
  $finish;
 end
endmodule
