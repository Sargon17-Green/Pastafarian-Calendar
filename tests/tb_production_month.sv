`timescale 1ns/1ps
// Expected vectors: independently rehashed accepted QA archive 15425478596,
// SHA256 be0d3124985d0b448c6f0232fa5401392d98ec06bf999541eb8dbe9330f8cdfb,
// geometry-runtime.log NATIVE_TUPLE_GEOMETRY; month vectors from pinned geometry bench blob 5c0cd3ff59e658285164fc243f47ec92270870eb.
module tb_production_month;
 logic clk=0;always #5 clk=~clk;
 logic reset_n=0,req_valid=0,req_ready,done,error;
 logic signed [63:0] c,t,op,cl;
 logic signed [31:0] y;
 logic [4:0] k,n;
 logic [12:0] d;
 logic [220:0] ends;
 logic [84:0] names;
 logic [5:0] m;
 logic [328:0] lengths;
 logic [281:0] months;
 pcal_month_engine dut(.clk(clk),.reset_n(reset_n),.req_valid(req_valid),.req_ready(req_ready),
 .creation_day(c),.target_day(t),.done(done),.error(error),.year_number(y),
 .opening_day(op),.closing_day(cl),.cut_count(k),.cut_name(n),.cut_day(d),
 .cut_ends_packed(ends),.cut_names_packed(names),.month_count(m),.month_lengths_packed(lengths),.month_names_packed(months));
 task automatic start(input logic signed [63:0] cc,tt);
 begin
  @(negedge clk);if(!req_ready || done) $fatal(1,"not ready");
  c=cc;t=tt;req_valid=1;
  @(negedge clk);req_valid=0;
  if(done || {y,op,cl,k,n,d,ends,names,m,lengths,months}!==0) $fatal(1,"stale output");
 end
 endtask
 task automatic await_result;
 integer cycles;
 begin
  cycles=0;
  while(!done && cycles<4000000) begin @(negedge clk);cycles=cycles+1;end
  if(!done) $fatal(1,"cycle cap");
 end
 endtask
 task automatic check_case(input integer id,cc,tt,ey,eo,ec,ek,en,ed,
 input logic [220:0] ee,input logic [84:0] em,input integer mc,input logic [328:0] el,input logic [281:0] mn);
 begin
  start(cc,tt);
  // Attempt a conflicting request while busy: the captured inputs must win.
  c=0;t=0;req_valid=1;
  @(negedge clk);req_valid=0;
  await_result();
  if(error!==0 || y!==ey || op!==64'(eo) || cl!==64'(ec) ||
     k!==5'(ek) || n!==5'(en) || d!==13'(ed) || ends!==ee || names!==em || m!==6'(mc) || lengths!==el || months!==mn)
     $fatal(1,"month geometry mismatch id=%0d y=%0d op=%0d cl=%0d k=%0d n=%0d d=%0d ends=%h names=%h",id,y,op,cl,k,n,d,ends,names);
  $display("PRODUCTION_MONTH_CASE_PASS id=%0d",id);
  @(negedge clk);
 end
 endtask
 task automatic reject_case(input integer id,input logic signed [63:0] cc,tt);
 begin
  start(cc,tt);await_result();
  if(error!==1 || {y,op,cl,k,n,d,ends,names,m,lengths,months}!==0) $fatal(1,"invalid accepted id=%0d",id);
  $display("PRODUCTION_MONTH_CASE_PASS id=%0d",id);
  @(negedge clk);
 end
 endtask
 initial begin
  c=0;t=0;repeat(2) @(negedge clk);reset_n=1;
  check_case(1,-15055671,-15055671,5000,-15057703,-15053459,6,10,503,221'h2128fba63d9fc0bf22f7,85'h1a872a2f,45,329'h69f58a69951629e56d4777a6587bb7d7cf3d44fdf9ea7baf073c3e70d1698bc75e5ce8eadbdf673,282'h1a08d5a27c7108b4b3de16145792c29d823acca1bb839890599d0a53506a98725392);
  check_case(2,-15055671,-15055672,5000,-15057703,-15053459,6,10,502,221'h2128fba63d9fc0bf22f7,85'h1a872a2f,45,329'h69f58a69951629e56d4777a6587bb7d7cf3d44fdf9ea7baf073c3e70d1698bc75e5ce8eadbdf673,282'h1a08d5a27c7108b4b3de16145792c29d823acca1bb839890599d0a53506a98725392);
  check_case(3,-15055671,-15055670,5000,-15057703,-15053459,6,14,1,221'h2128fba63d9fc0bf22f7,85'h1a872a2f,45,329'h69f58a69951629e56d4777a6587bb7d7cf3d44fdf9ea7baf073c3e70d1698bc75e5ce8eadbdf673,282'h1a08d5a27c7108b4b3de16145792c29d823acca1bb839890599d0a53506a98725392);
  check_case(4,-15055671,-15056171,5000,-15057703,-15053459,6,10,3,221'h2128fba63d9fc0bf22f7,85'h1a872a2f,45,329'h69f58a69951629e56d4777a6587bb7d7cf3d44fdf9ea7baf073c3e70d1698bc75e5ce8eadbdf673,282'h1a08d5a27c7108b4b3de16145792c29d823acca1bb839890599d0a53506a98725392);
  check_case(5,-15055671,-15055171,5000,-15057703,-15053459,6,14,500,221'h2128fba63d9fc0bf22f7,85'h1a872a2f,45,329'h69f58a69951629e56d4777a6587bb7d7cf3d44fdf9ea7baf073c3e70d1698bc75e5ce8eadbdf673,282'h1a08d5a27c7108b4b3de16145792c29d823acca1bb839890599d0a53506a98725392);
  check_case(6,-15055671,-15061671,4999,-15061829,-15057703,8,5,158,221'h80f39b55e68c539394fca182ea,85'h7b5c14c225,34,329'h3cf7f7dfc76f7efc79ebefd7af3e3b7bf7efd7af5efdf9f7e3c7bf1ebdfb,282'h82b0eab568649d9523b072ca88944e05ab9e40f08da0420c7dd);
  check_case(7,-15055671,-15049671,5001,-15053459,-15047892,8,12,95,221'hadfcb7a275030736adc9212680,85'h845cc5a0c9,46,329'h3dfbf7db97af7ebdfbe5efd7bf1ebd78f1eba7bf7efdf9f3e3b7bebe3b7bf7e3df6f5efdf7f3e7c7b,282'hb4950654e9d17de3d2ae81d69255cd819b9d86c226603bdc28111b09a2d340c8a3169);
  check_case(8,-15056905,-15056448,5000,-15058136,-15054508,7,9,167,221'h38b15f49a13d517c49501b1,85'h116e48e01,38,329'h2d759733b42cfe7a19f5ba860f4378f1d3a2fdaebb77c269c596eebce9ccf78f6ec,282'h3c16ad89735e84c4116c770ea440dfa132144959ae0a39cb65daac296);
  check_case(9,-15054437,-15053449,5000,-15055326,-15051795,6,14,10,221'h1b96b295509d2cce2332,85'h10d73c26,43,329'h938f6dae24d9efeefc597dd4ab451c771cbdefc89dea5adef0076a97da562ef8b28d9519979,282'h228ce9203c14c91ef72d295b84092a0b9cc65151786c61a0ea2055909a975bacd);
  check_case(10,-15058171,-15053171,5002,-15053677,-15049766,7,5,288,221'h3d1d8989e33ad12e08600da,85'h3921544a7,44,329'hf1ea2eecf8af77dfdf920e503656915954ef64fa278f2bdf28773c6f81d84f0a748c66d3e68d0,282'hbe2a478c969c2015cea0362e9e46502e515e32b12a4cd0a05ac29d3ed7d4552466);
  check_case(11,-15055671,-15057703,4999,-15061829,-15057703,8,15,433,221'h80f39b55e68c539394fca182ea,85'h7b5c14c225,34,329'h3cf7f7dfc76f7efc79ebefd7af3e3b7bf7efd7af5efdf9f7e3c7bf1ebdfb,282'h82b0eab568649d9523b072ca88944e05ab9e40f08da0420c7dd);
  check_case(12,-15055671,-15057702,5000,-15057703,-15053459,6,15,1,221'h2128fba63d9fc0bf22f7,85'h1a872a2f,45,329'h69f58a69951629e56d4777a6587bb7d7cf3d44fdf9ea7baf073c3e70d1698bc75e5ce8eadbdf673,282'h1a08d5a27c7108b4b3de16145792c29d823acca1bb839890599d0a53506a98725392);
  check_case(13,-15055671,-15053459,5000,-15057703,-15053459,6,13,218,221'h2128fba63d9fc0bf22f7,85'h1a872a2f,45,329'h69f58a69951629e56d4777a6587bb7d7cf3d44fdf9ea7baf073c3e70d1698bc75e5ce8eadbdf673,282'h1a08d5a27c7108b4b3de16145792c29d823acca1bb839890599d0a53506a98725392);
  check_case(14,-15055671,-15053458,5001,-15053459,-15047892,8,9,1,221'hadfcb7a275030736adc9212680,85'h845cc5a0c9,46,329'h3dfbf7db97af7ebdfbe5efd7bf1ebd78f1eba7bf7efdf9f3e3b7bebe3b7bf7e3df6f5efdf7f3e7c7b,282'hb4950654e9d17de3d2ae81d69255cd819b9d86c226603bdc28111b09a2d340c8a3169);
  check_case(15,-15105671,-15105671,5000,-15107347,-15101857,7,15,63,221'h55ca714ef16042298c9a31e,85'h18e383d6a,47,329'h1d79eaf3eb476e58b9f7edc387af3ebdfad3ef9f8ef9387ac7c79f8f1e7c79e9cbdfbe5efdfaf3ebcfa,282'h19188ce216757b538a63519549e12697af3e071969fb92428b0416b2ea1872825436cc);
  check_case(16,-15005671,-15005671,5000,-15011119,-15005659,9,13,708,221'h155494242add02be744520b08e6134,85'hd7915012dc8,45,329'h76e9dfdfaf3e3dfaf3efdfbf7e3c7ae7e7d7bf1e7dfbf7efdfbf7efcfbf5e7bfae9efdf8efefd79,282'haa679ae62b74c6d038979111a4c80a805c2e56544960c63e286fb6a16c36355f1e4);
  check_case(17,-15058171,-15045671,5003,-15049766,-15045219,7,16,1565,221'h470e2e89e23a911c459a1c3,85'h2209704d1,46,329'h3aecf567079ddd765adb6f0ecefbf275cfe2365b94e6d9cba2ce2df7a0e8cd2b7f3a1b3935bdd936d,282'h518bd74e416e42d9519a22c784876869e2697037eb05548f8eab069cd6ce5a064c282);
  check_case(18,-15053171,-15065671,4996,-15070673,-15064992,9,16,171,221'h163196fc175d90c724899de0338148,85'h1021d8e88de2,47,329'h1e7d7bedebdf9e9ebd79f5d7c7bf1ebd77ebbfc79f7ebdfbf7efd7af7e3978f3efd78edefcfbf3efcfa,282'h7462865609a6d90118879a82aac53ae8cd52c2efa107d29ca71654f65b7425d3326103);
  reject_case(19,-64'sd15105672,-64'sd15055671);
  reject_case(20,-64'sd15055671,-64'sd15005670);
  start(-15055671,-15055671);repeat(20) @(negedge clk);
  reset_n=0;repeat(2) @(negedge clk);
  if(done || !req_ready || {y,op,cl,k,n,d,ends,names,m,lengths,months}!==0) $fatal(1,"reset abort");
  reset_n=1;
  check_case(21,-15055671,-15055671,5000,-15057703,-15053459,6,10,503,221'h2128fba63d9fc0bf22f7,85'h1a872a2f,45,329'h69f58a69951629e56d4777a6587bb7d7cf3d44fdf9ea7baf073c3e70d1698bc75e5ce8eadbdf673,282'h1a08d5a27c7108b4b3de16145792c29d823acca1bb839890599d0a53506a98725392);
  $display("PRODUCTION_MONTH_PASS cases=21 reset_abort=1");
  $finish;
 end
endmodule
