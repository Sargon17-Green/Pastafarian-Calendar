`timescale 1ns/1ps
// Independent expected Sauce state: pinned BigInt host oracle core
// e228f43f2d33b9af59c5fb232281ca403455ca5c, exact BigInt distance for signed64 extremes.
module tb_production_sauce;
    logic clk=0; always #5 clk=~clk;
    logic reset_n=1,req_valid=0,req_ready,done;
    logic signed [63:0] calculation_day=0,target_day=0;
    logic [761:0] bowls_packed;
    logic [17:0] order_packed;
    pcal_sauce_engine dut(.*);
    task automatic check_case(input logic signed [63:0] c,t,
        input logic [761:0] expected_bowls,input logic [17:0] expected_order,input integer id);
        integer cycles;
        begin
            @(negedge clk);
            if(!req_ready || done) $fatal(1,"READY id=%0d",id);
            calculation_day=c; target_day=t; req_valid=1;
            @(negedge clk);
            if(req_ready || done) $fatal(1,"BUSY id=%0d",id);
            if(bowls_packed!=='0 || order_packed!=='0) $fatal(1,"STALE_OUTPUT id=%0d",id);
            // Change inputs and keep request asserted while busy.
            calculation_day=~c; target_day=~t;
            cycles=0;
            while(!done && cycles<120) begin
                if(req_ready) $fatal(1,"EARLY_READY id=%0d",id);
                @(negedge clk); cycles=cycles+1;
            end
            req_valid=0;
            if(!done || req_ready || cycles!=106) $fatal(1,"LATENCY id=%0d cycles=%0d",id,cycles);
            if(bowls_packed!==expected_bowls || order_packed!==expected_order)
                $fatal(1,"SAUCE_MISMATCH id=%0d",id);
            @(negedge clk);
            if(done || !req_ready) $fatal(1,"RETURN_IDLE id=%0d",id);
            $display("PRODUCTION_SAUCE_CASE_PASS id=%0d",id);
        end
    endtask
    initial begin
        #1; reset_n=0; repeat(2) @(negedge clk); reset_n=1;
        // Abort in the middle of a transaction; no stale output may escape.
        @(negedge clk); req_valid=1; calculation_day=-64'sd15055671;
        @(negedge clk); req_valid=0; repeat(60) @(negedge clk);
        reset_n=0; @(negedge clk);
        if(!req_ready || done || bowls_packed!=='0 || order_packed!=='0) $fatal(1,"RESET_ABORT");
        reset_n=1;
        check_case(64'hffffffffff1a44c9,64'hffffffffff1a44c9,762'h29d4de504719f5bd7b57dbbc77d5c093a94729840627a75130ebaa8f48f1d8768c0a2837356b32260e8b50e8d1d50c56a3988e44c0a2bf9f975fda42f8a1f32b00b0412de4dfb750317cabf54615cd1b11dc1d27de21712ba0e18521c9a300f,18'he6ac,1);
        check_case(64'hffffffffff1a44c9,64'hffffffffff1a44c8,762'h2e11590782c85356caf3189bb3dd2d3847f8867a9291f891ba04399067187c2e923c7989b785bdcfb0590e29109c8cb9a4392bdc7ea187e0cedc60d52edee23981c92abab69bc21b4f2a3860c7efd8228566f10a10bd8d67bc0a23676034b49,18'h1d316,2);
        check_case(64'hffffffffff1a44c9,64'hffffffffff1a44ca,762'h220da37ab2ca7fb257bed0b62acf7ffaac2e8f46a9aa1be4064fed4683ed5419590289813f83c95827b1b141ce1fb4ec8ccdb26354f2f2a16ea0c48ca8d4ab8b91eb4e07a0a922284570da215b92dd434fd1a6d6a1f8d3fc908fdc2f0e23019,18'h1d2b4,3);
        check_case(64'hffffffffff1a3ff7,64'hffffffffff1a41c0,762'h20bb2a8542b9a2f2632d11574f3607416d8b0eb4899efc2966ca6d88b45e5f7c8298938035b4cd7fe344726bf093aee46dd108f5461159702a9ebb0da9eb1fad24499ce681a5d1f35e83ac64a0518b148d178c95c4b4a14d8173e39c1e00092,18'h1cd51,4);
        check_case(64'hffffffffff1a3b05,64'hffffffffff1a4e8d,762'h2407842b28f6694b54c2fb8bf9e27b38d97dbffb5b713692352c353fd75c489995614b25a356dff29ea1e0db55f63f913de09d298b4d362f15b098830fb9082c607a85633c4f0ab1cbb13b20863d81f391411423e2543f291d51ec58e27a977,18'h22675,5);
        check_case(64'h0000000000000000,64'h0000000000000000,762'h14e7c732ec346dd2e916cd233f29bda1df2bcece80c0b5793aa1cfbe5bf2ef0a8e61750555b3b6afeadeaca487917e441e7c8d7cea4edf61eb893bdfc98bbb344df18d7408dba977a217eebb04e4a132a987dd2ab5fc79c818072ea5b879830,18'h16a5c,6);
        check_case(64'h0000000000000001,64'hffffffffffffffff,762'h3de7eb9ead25b2d105ba68ecefdf2ab80cc0c7a7ec73aaf819123a0ce36c5d6360093adc35dfa3b568d32fdefc1fc120b4df41f195c69d2ba5fb2666ea17378565032b4ed5352db33654efcf4f33c3afcce7a1a639b530f3f64a590ea1fea32,18'hd794,7);
        check_case(64'hffffffffffffffff,64'h0000000000000001,762'h3d0aa6844524d13ee77abb33bb16f6095e9cadf54795cdbbad243af03672dd6dd9f3e5f775e2db91c906b840dd2e846a5c77cecda6f9823de95eda1350e41248d832f54f8c5b37666f540e0ec2a44daf7339c8c1ba17fe7c091f97eab091c88,18'hd99a,8);
        check_case(64'h8000000000000000,64'h7fffffffffffffff,762'h3b40eb353313e2d9dcd55f5136f3ee663b707f0d2b165690c2bcb6895f262123b1bb516bf5ab49cb678725f58584e353a4c6cd9cc58fbcecdcd4c44e6f80a86738aa602721c2b3158124df72d4feb50f0b0b986f5b4b6f34504b6fd38ad0fa3,18'h2c68e,9);
        check_case(64'h7fffffffffffffff,64'h8000000000000000,762'h387ac455fec0ef3c9031c54c465627f94d9660ea7da50c68be88d523f632abcc551debe631a968e4bca41f40808c076f2c2f5ef7debd6d97bbb92fd47d49c6129237f6b7e1330cc686579f220e575707752134ba56c23df67b784bdcb798e6b,18'h13b31,10);
        check_case(64'h8000000000000000,64'h8000000000000000,762'h10b3b06f693c0e6c7a13736f09448fea9d915d1cd55e9d0619b3a0905d9abc60a1b372be162f5f8fd27a043670ed5c02e45e2a8883388bc449ff1cc4cd9bf73aed0f4852ac131f59641c3d34c43cb6726e7d0ad1febe609453cbfa63054de60,18'h3286b,11);
        check_case(64'h7fffffffffffffff,64'h7fffffffffffffff,762'h1dfa59c6d29bdd77330a5735e483f2e97c5e41df5f0d7c3d3b9af7788f88b0deaa81c45cc6857490c8c2c6f3e067df10e5a67d773e81a869a6ea266f9d3e1b4d9b77a127b8481ee6e0556c0feaea689d26300110da2dd375d262c28b3bec86d,18'h1ea62,12);
        $display("PRODUCTION_SAUCE_PASS cases=12 reset_abort=1"); $finish;
    end
    initial begin #20000; $fatal(1,"GLOBAL_TIMEOUT"); end
endmodule
