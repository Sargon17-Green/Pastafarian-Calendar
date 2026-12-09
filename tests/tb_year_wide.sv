`timescale 1ns/1ps
module tb_year_wide;
  logic clk=0,reset_n=0,req_valid=0,req_ready,done,error;
  logic signed [63:0] c,t;
  logic signed [68:0] op,cl;
  logic signed [63:0] y,oi,ci;
  integer cases=0;
  always #5 clk=~clk;
  pcal_year_engine_wide dut(.clk(clk),.reset_n(reset_n),.req_valid(req_valid),
    .req_ready(req_ready),.creation_day(c),.target_day(t),.done(done),
    .error(error),.year_number(y),.opening_index(oi),.closing_index(ci),
    .opening_day(op),.closing_day(cl));
  task automatic launch(input logic signed [63:0] cc,tt);
    begin
      @(negedge clk); if(!req_ready || done) $fatal(1,"not ready");
      c=cc;t=tt;req_valid=1;
      @(negedge clk);req_valid=0;
    end
  endtask
  task automatic check_case(input logic signed [63:0] cc,tt,eo,ec,input integer ey,input logic expected_error);
    integer cycles;
    begin
      launch(cc,tt);cycles=0;
      while(!done) begin
        if(req_ready || y!==0 || op!==0 || cl!==0 || oi!==0 || ci!==0) $fatal(1,"premature ready or stale result");
        // Busy-mi qinnuteqaat nutaaq aamma argument-it allanngortinneqartut query tiguneqareersimasoq allanngortissanngilaat.
        c=64'sh7fffffffffffffff;t=64'sh8000000000000000;req_valid=1;
        @(negedge clk);cycles=cycles+1;
        if(cycles>2000000) $fatal(1,"cycle watchdog");
      end
      req_valid=0;
      if(error!==expected_error) $fatal(1,"error mismatch");
      if(expected_error) begin
        if(y!==0 || op!==0 || cl!==0 || oi!==0 || ci!==0) $fatal(1,"stale result");
      end else if(y!==64'(ey) || op!==69'(eo) || cl!==69'(ec) || !(op<tt && tt<=cl && ci-oi>=6))
        $fatal(1,"year mismatch c=%0d t=%0d got %0d %0d %0d",cc,tt,y,op,cl);
      if(cc==-15055671 && ey==5000 && (oi!==-64'sd4 || ci!==64'sd4)) $fatal(1,"index mismatch");
      cases=cases+1;
      $display("WIDE_YEAR_CASE_PASS id=%0d",cases);
      @(negedge clk);
    end
  endtask
  initial begin
    repeat(3) @(negedge clk);reset_n=1;
    check_case(-15055671,-15055671,-15057703,-15053459,5000,0);
    check_case(-15055671,-15055672,-15057703,-15053459,5000,0);
    check_case(-15055671,-15055670,-15057703,-15053459,5000,0);
    check_case(-15055671,-15056171,-15057703,-15053459,5000,0);
    check_case(-15055671,-15055171,-15057703,-15053459,5000,0);
    check_case(-15055671,-15061671,-15061829,-15057703,4999,0);
    check_case(-15055671,-15049671,-15053459,-15047892,5001,0);
    check_case(-15056905,-15056448,-15058136,-15054508,5000,0);
    check_case(-15054437,-15053449,-15055326,-15051795,5000,0);
    check_case(-15058171,-15053171,-15053677,-15049766,5002,0);
    check_case(-15055671,-15057703,-15061829,-15057703,4999,0);
    check_case(-15055671,-15057702,-15057703,-15053459,5000,0);
    check_case(-15055671,-15053459,-15057703,-15053459,5000,0);
    check_case(-15055671,-15053458,-15053459,-15047892,5001,0);
    check_case(-15105671,-15105671,-15107347,-15101857,5000,0);
    check_case(-15005671,-15005671,-15011119,-15005659,5000,0);
    check_case(-15058171,-15045671,-15049766,-15045219,5003,0);
    check_case(-15053171,-15065671,-15070673,-15064992,4996,0);
    // Ukiup killiffii siornatigut uppernarsarneqartut, F±50000 avataani t.
    check_case(-15105671,-15107346,-15107347,-15101857,5000,0);
    check_case(-15005671,-15005659,-15011119,-15005659,5000,0);
    check_case(-15105672,-15055671,0,0,0,1);
    check_case(-15005670,-15055671,0,0,0,1);
    check_case(-15055671,-15111450,0,0,0,1);
    check_case(-15055671,-14999892,0,0,0,1);
    launch(-15055671,-15055671);
    repeat(10) @(negedge clk);
    reset_n=0;repeat(3) @(negedge clk);
    if(done!==0 || error!==0 || req_ready!==0 || y!==0 || op!==0 || cl!==0 || oi!==0 || ci!==0) $fatal(1,"RESET_ASSERTED");
    reset_n=1;
    @(negedge clk);
    if(done!==0 || error!==0 || req_ready!==1 || y!==0 || op!==0 || cl!==0 || oi!==0 || ci!==0) $fatal(1,"RESET_RELEASED");
    check_case(-15055671,-15055671,-15057703,-15053459,5000,0);
    if(cases!=25) $fatal(1,"case count");
    $display("WIDE_YEAR_PASS cases=25 reset_abort=1");
    $finish;
  end
endmodule
