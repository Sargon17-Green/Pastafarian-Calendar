`timescale 1ns/1ps
// Pinned expected G(i) from exact independent host oracle e228f43f2d33b9af59c5fb232281ca403455ca5c.
// Test-only constants; no fixture inputs to the DUT.
module tb_production_gate;
    logic clk=0,reset_n=0,req_valid=0,req_ready,done,error;
    logic signed [31:0] gate_index=0;
    logic signed [63:0] gate_day;
    integer cases=0,cycles;
    always #5 clk=~clk;
    pcal_gate_engine dut(.*);
    task automatic verify(input integer ix,expected,input bit bad);
        begin
            @(negedge clk);
            if(!req_ready || done) $fatal(1,"NOT_READY");
            gate_index=ix; req_valid=1;
            @(negedge clk); req_valid=0; gate_index=32'sd1401;
            cycles=0;
            while(!done && cycles<400000) begin
                if(req_ready || gate_day!==64'sd0) $fatal(1,"STALE_OR_BUSY");
                // Inject a competing request during a genuine busy cycle.
                req_valid=(cycles==0);
                @(negedge clk); cycles=cycles+1;
            end
            req_valid=0;
            if(!done || error!==bad || gate_day!==64'(expected))
                $fatal(1,"GATE_MISMATCH ix=%0d got=%0d err=%0b expected=%0d bad=%0b",ix,gate_day,error,expected,bad);
            cases=cases+1;
            $display("PRODUCTION_GATE_CASE_PASS id=%0d",cases);
            @(negedge clk);
            if(!req_ready || done) $fatal(1,"DONE_STUCK");
        end
    endtask
    initial begin
        repeat(2) @(negedge clk); reset_n=1;
        verify(-12,-15061829,0);
        verify(12,-15049049,0);
        verify(-11,-15061083,0);
        verify(-10,-15060537,0);
        verify(-9,-15060486,0);
        verify(-8,-15059998,0);
        verify(-7,-15059584,0);
        verify(-6,-15059026,0);
        verify(-5,-15058136,0);
        verify(-4,-15057703,0);
        verify(-3,-15056944,0);
        verify(-2,-15056615,0);
        verify(-1,-15056174,0);
        verify(0,-15055671,0);
        verify(1,-15055326,0);
        verify(2,-15054508,0);
        verify(3,-15053677,0);
        verify(4,-15053459,0);
        verify(5,-15052605,0);
        verify(6,-15052469,0);
        verify(7,-15051795,0);
        verify(8,-15051146,0);
        verify(9,-15050529,0);
        verify(10,-15049766,0);
        verify(11,-15049315,0);
        verify(-1401,0,1);
        verify(1401,0,1);
        verify(32'sh80000000,0,1);
        verify(32'sh7fffffff,0,1);
        @(negedge clk); gate_index=20; req_valid=1;
        @(negedge clk); req_valid=0;
        repeat(20) @(negedge clk);
        if(req_ready || done) $fatal(1,"ABORT_NOT_BUSY");
        reset_n=0;
        repeat(2) @(negedge clk);
        if(!req_ready || done || gate_day!==64'sd0 || error) $fatal(1,"RESET_FAILED");
        reset_n=1;
        verify(0,-15055671,0);
        verify(-2,-15056615,0);
        if(cases!=31) $fatal(1,"CASE_COUNT");
        $display("PRODUCTION_GATE_PASS cases=31 reset_abort=1");
        $finish;
    end
endmodule
