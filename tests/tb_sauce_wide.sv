`timescale 1ns/1ps
// 69-bit Sauce: BigInt atorlugu naatsorsorneqarsimasut.
module tb_sauce_wide;
    logic clk=0; always #5 clk=~clk;
    logic reset_n=1,req_valid=0,req_ready,done;
    logic signed [68:0] calculation_day=0,target_day=0;
    logic [761:0] bowls_packed;
    logic [17:0] order_packed;
    pcal_sauce_engine_wide dut(.*);
    task automatic check_case(input logic signed [68:0] c,t,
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
            $display("WIDE_SAUCE_CASE_PASS id=%0d",id);
        end
    endtask
    initial begin
        #1; reset_n=0; repeat(2) @(negedge clk); reset_n=1;
        // Abort in the middle of a transaction; no stale output may escape.
        @(negedge clk); req_valid=1; calculation_day=-69'sd15055671;
        @(negedge clk); req_valid=0; repeat(60) @(negedge clk);
        reset_n=0; @(negedge clk);
        if(!req_ready || done || bowls_packed!=='0 || order_packed!=='0) $fatal(1,"RESET_ABORT");
        reset_n=1;
        check_case(69'h1fffffffffff1a44c9,69'h1f7fffffffffffffff,762'h42264b0f44802e7906aae2d7a2e84e80869b1e691a635bbd5a3d02c67812c448203de47f46e7d71a110c71ada0c400ad1f4d86c7e7f3418761f76dc9a0698a719199d4369395a5172ff85ebb443ce0bd9e31b6be1985ca720b6c122471313b,18'h338a9,1);
        check_case(69'h1fffffffffff1a44c9,69'h8000000000000000,762'h10a6e828ef83da8c83bf8e3cffd24112aec0fed3ad3564ca12bbab96fb8398ebcb06137efcfb01a78f490f05b8a1c36cac389ec7357c91b7fa098df409cf64453948787852e4238e18c590c49e19a800235cf7cd19c9885d6c9c2b4b733cee4,18'h22675,2);
        check_case(69'h1fffffffffff1a44c9,69'h1f7fffffffffffe96e,762'h392f7bc1a123fcc042c5343b406af77c60926a0dcd37dea2d86160393233422acc11d1b4dba5587f908e44c07f3c690d38920a2bb26ec2c63822e5f9e7dea237a9998c8225ec6c5c3523ff2fbbc81e7a1c6d9b06d239fb9455ce82abbbe1136,18'h22c6b,3);
        check_case(69'h1fffffffffff1a44c9,69'h8000000000001692,762'h2d158a7b24b779ea1330eea490778cf458947c00bdc8ad3a4223e6c0930d4d9dcd480a28c240a290417ca17b6560cdc21ebe386720198c2d463ff2489eb2597da7673d4e246fe7429057472cf89b2e53cf4d3480f67a0e946070f8a0c75d760,18'h2645d,4);
        check_case(69'h1f8000000000000000,69'h1f7fffffffffffe96e,762'h54713540f265429cbf003d16a03b7de9dfe143a07cb7a333d2cdf7751bf7a3cf416a3d11917baf3523a2cf632a841a0ad5489e7b1604dbf20380a3f896b136b5c9d9bf02911736809ae7a303c52503333f6b164a7781116eb0fb8780b29f56,18'h1cab1,5);
        check_case(69'h7fffffffffffffff,69'h8000000000001692,762'h3f2f9020da28b6b6d4ed9a2a4a73818cc4196956395a7c0a5be8532b1b91c39bcd418d56bb7a94b6ce7c99349a164e6b1c46efc66e2935fb72cb5b44c095b8d432b641c6e77a173107069666ebc612c200de5f90a815bebd8ef829b506c27de,18'h13d61,6);
        check_case(69'h1f8000000000000000,69'h8000000000001692,762'h366d62bac00c766b68b1cb7daa2f05d0cdb1276a839804944dc7dcdabe5de2dfec504f86da18d9d735dbfa9b76316c269391ef8c2c35bf043176c737c113384eb11b6145908ad37e3a785bca8791984a2d58ab860018b3fc85a8455fd99962f,18'he6ac,7);
        check_case(69'h7fffffffffffffff,69'h1f7fffffffffffe96e,762'h26d9ce8a3cf15fadc738b62d8e3f65aac52ad97f07fdbe92de9e3fe38ecd78c1aac2d467cdf4315fb7dbfe9adebf49350ebb002f2689f4328438ddc361feceaefd5c90e25335f63d80e52ae155f7f75f58476c27338771ed5e24cab3cda3965,18'h3346c,8);
        check_case(69'h100000000000000000,69'hfffffffffffffffff,762'h12e0116894d68b154c689bd8c71362d1e2c4b8d8f552f2d9ee516d5ef98a21d104ca2e93d40ab1df4127e62b584087534e8d6cb166192128b5dd8c7386b907cb6fc18190458c54aec1e197bc72eba18772398e9598fa0842710eb9583b6d4bc,18'hd99a,9);
        check_case(69'hfffffffffffffffff,69'h100000000000000000,762'h13599b3673864329770e2f8d9019c23fd42884eae9f86d833e1ebd1ce4c7de09d55afb486e412d9965070341bf9e03b72f5a1d3b4b3bb4c2418b96fdf6e344dbc28633d5a1bbfd4a6cd8534fa8d100e3ceb328593f611e5085c4578083906d2,18'hbcac,10);
        check_case(69'h100000000000000000,69'h100000000000000000,762'h959d560aa3b2c2805407bebd2cdc67fc9d9eb2b939c713f8211dc1ef02c051bbd2c5223209b3297b0a3ff29685e8cc235998287b8d6eca2b33b4a0bf98201cca5f05a6104ca3668baad4c50ba2f506052f583d93fe5a8c353d9c7c00a4a6ba,18'h33951,11);
        check_case(69'hfffffffffffffffff,69'hfffffffffffffffff,762'had767b13993f4b71cee7e8e92ebc6d8c477bb100da250ce1aedac5155028339868856ceb31f518a70d2f68699c2bc83213e0f681be5a4aca7b037cb7e0971cb6d95dc47a8014f84efb57d773df94361ba39c94cf7ae746ad78b4ffdac7dcf4,18'hc573,12);
        check_case(69'h1483da147b7cd844c9,69'hb7c25eb848327bb37,762'h2ad7ca20899fc32a57abb0b47966d5c2708643b391de2ee063a613c46415db02bf827c701dcff13874fbbb983629c1884ef75ac4e450a3d136697e987c31bd1a7ccc840acae24ca3fb0b978f8d26f5f39214ac639d7262ebfbe532ead41599c,18'hccab,13);
        check_case(69'hb7c25eb848327bb37,69'h1483da147b7cd844c9,762'h7a06694ea82673fb976e18db279f8a6ffc0c32b86f9605f89f260e3b0658ec211a3a64be11261462023f3070458b2a8a4ae07c4339d4e78cb35ef3a43f1e8c4d78f450a5c03dcac547bb1405a7615866a998b3b150f5bf6a889f996b6e004,18'h232ae,14);
        check_case(69'h100000000000000000,69'h0,762'h207b1f9ec5766105ec45d00d03c09c558279334923c486127529c7a6b66d10ef3fdb8b6e29455dd3f8adb3fd21d9fa6d36f976d5979d95b3a0b771b4922c23b9e4b6808ea1032be1dee9a301ff51b6b23b119f17025ea67a5048069750c25c0,18'h2278d,15);
        check_case(69'h0,69'hfffffffffffffffff,762'h12b14b3b56ba1333e9d8dfb1619c74e758e8333176fbe462820f46df9b09f8a56e7bf0bcae3319781dee77f561c509ed7db9c0d7596408f082136720611aa01ce6de12c9a423ad049c20bfc14adcbb8d930314ed3b1bf9a4a33ed90f77582a1,18'h118ee,16);
        check_case(69'h8000000000000000,69'h8000000000000000,762'h2fdddbcdfec1ed80bb882c2910eb288187fa7caf76f5a1e8657b4da1734f8a88df5a138f5c3dad6bce15ee34bb518bac1b6a892016b9cf8e0442eb6010fb16fef7fc68579921f802e5e148f7782bd95d9b027147cd4cf4edb3b19d97036097,18'h22d4b,17);
        check_case(69'h1f7fffffffffffffff,69'h1f7fffffffffffffff,762'h22f4c9f6a6a1a01b2942cd347d86b9420135854f031f78213cf5feeb340a640216b7775aeb972d47df9d1b12377c0e89f86be59019c6d82835d15894d6410fc3d6a98b7d74960df4053d32c780ef787d0679aa7b4834919b6215115ded0b5e9,18'h298d6,18);
        $display("WIDE_SAUCE_PASS cases=18 reset_abort=1"); $finish;
    end
    initial begin #30000; $fatal(1,"GLOBAL_TIMEOUT"); end
endmodule
