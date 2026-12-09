`timescale 1ns/1ps
module tb_weave_rank_wide;
 logic clk,reset_n,req_valid,req_ready,done,error;
 logic signed [63:0] calculation_day; logic signed [68:0] first_day;
 logic [32767:0] choice_count,rank;
 string root_path,rank_path;
 integer fd,got,outfd,i,cycles,root_bits,rank_bits;
 logic [7:0] root_byte;

 pcal_weave_rank_engine_wide dut(
  .clk(clk),.reset_n(reset_n),.req_valid(req_valid),.req_ready(req_ready),
  .calculation_day(calculation_day),.first_day(first_day),
  .choice_count(choice_count),.done(done),.error(error),.rank(rank)
 );

 always #5 clk=~clk;

 initial begin
  clk=0;reset_n=0;req_valid=0;calculation_day=0;first_day=0;
  choice_count='0;root_path="";rank_path="";
  if(!$value$plusargs("root=%s",root_path)) $fatal(1,"MISSING_ROOT_PATH");
  if(!$value$plusargs("rankout=%s",rank_path)) $fatal(1,"MISSING_RANK_PATH");
  repeat(3) @(posedge clk);
  #1 reset_n=1;
  fd=$fopen(root_path,"rb");
  if(fd==0) $fatal(1,"ROOT_OPEN_FAILED");
  choice_count='0;
  for(i=0;i<4096;i=i+1) begin
   got=$fread(root_byte,fd);
   if(got!=1) $fatal(1,"ROOT_READ_SHORT");
   choice_count[32767-(i*8)-:8]=root_byte;
  end
  got=$fread(root_byte,fd);
  $fclose(fd);
  if(got!=0) $fatal(1,"ROOT_READ_LONG");
  root_bits=0;
  for(i=32767;i>=0;i=i-1) if(choice_count[i] && root_bits==0) root_bits=i+1;
  if(root_bits!=22470) $fatal(1,"ROOT_BIT_LENGTH");
  if(choice_count=='0) $fatal(1,"ROOT_ZERO");

  calculation_day=-64'sd15055671;
  first_day=-69'sd15057702;
  @(negedge clk);
  while(!req_ready) @(negedge clk);
  req_valid=1;
  @(negedge clk);
  req_valid=0;

  cycles=0;
  while(!done && !error && cycles<100000) begin
   @(posedge clk);#1;cycles=cycles+1;
  end
  if(error) $fatal(1,"WEAVE_RANK_ENGINE_ERROR");
  if(!done) $fatal(1,"WEAVE_RANK_ENGINE_TIMEOUT");
  if(rank=='0 || rank>choice_count) $fatal(1,"WEAVE_RANK_DOMAIN");
  rank_bits=0;
  for(i=32767;i>=0;i=i-1) if(rank[i] && rank_bits==0) rank_bits=i+1;
  if(rank_bits!=22469) $fatal(1,"WEAVE_RANK_BIT_LENGTH");

  outfd=$fopen(rank_path,"wb");
  if(outfd==0) $fatal(1,"RANK_OUTPUT_OPEN_FAILED");
  for(i=0;i<4096;i=i+1) $fwrite(outfd,"%c",rank[32767-(i*8)-:8]);
  $fclose(outfd);
  $display("WEAVE_RANK_WIDE_FOUNDATION_PASS bits=%0d cycles=%0d",rank_bits,cycles);
  $finish;
 end
endmodule
