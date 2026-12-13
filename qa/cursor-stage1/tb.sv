`timescale 1ns/1ps
module tb;
  logic clk=0, rst=0, req=0, ready, done, err;
  logic signed [63:0] c,t,y,a,b;
  logic signed [68:0] op,cl;
  logic [7:0] count;
  logic [1793:0] offsets;
  logic signed [68:0] refday[0:264];
  integer i,j,f,moves=0,starts=0;
  integer cc,tt,yy,aa,bb,oo,zz,tmp_day;
  always #5 clk=~clk;
  pcal_year_engine_wide dut(.clk(clk),.reset_n(rst),.req_valid(req),.req_ready(ready),
    .creation_day(c),.target_day(t),.done(done),.error(err),.year_number(y),
    .opening_index(a),.closing_index(b),.opening_day(op),.closing_day(cl),
    .gate_count(count),.gate_offsets_packed(offsets));
  always @(posedge clk) if(rst) begin
    if(dut.cursor.req_valid && dut.cursor.req_ready) moves<=moves+1;
    if(dut.cursor.sauce.req_valid && dut.cursor.sauce.req_ready) starts<=starts+1;
    if(dut.cursor.cursor_index < -64'sd123 || dut.cursor.cursor_index > 64'sd116)
      $fatal(1,"Killeqarfik");
  end
  task automatic check_year(input integer id,x,v,ey,ea,eb,eo,ez,input bit invalid);
    integer cyc,prev_moves,prev_starts,k;
    begin
      @(negedge clk);
      if(ready!==1 || done!==0) $fatal(1,"Suli piareersimanngilaq");
      prev_moves=moves;prev_starts=starts;
      req=1;c=x;t=v;cyc=0;
      @(negedge clk);req=0;
      while(done!==1 && cyc<1500000) begin
        if(ready!==0 || {y,a,b,op,cl,count,offsets}!=='0) $fatal(1,"Sinneruttoqarpoq");
        req=1;c=64'sh7fffffffffffffff;t=64'sh8000000000000000;
        @(negedge clk);cyc=cyc+1;
      end
      req=0;
      if(done!==1 || err!==invalid || ready!==0) $fatal(1,"Inernera %0d",id);
      if(invalid) begin
        if(moves!=prev_moves || starts!=prev_starts || {y,a,b,op,cl,count,offsets}!=='0)
          $fatal(1,"Itigartitsineq");
      end else begin
        if(y!==64'(ey) || a!==64'(ea) || b!==64'(eb) || op!==69'(eo) || cl!==69'(ez)
           || count!==8'(eb-ea+1)) $fatal(1,"Ukioq %0d %0d %0d %0d",id,y,a,b);
        for(k=0;k<138;k=k+1) begin
          if(k<=eb-ea) begin
            if(offsets[13*k+:13]!==13'(refday[ea+k+132]-op)) $fatal(1,"Ullut %0d",k);
          end else if(offsets[13*k+:13]!==13'b0) $fatal(1,"Sinneruttut %0d",k);
        end
        $display("YEAR %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                 id,x,v,y,a,b,op,cl,cyc,moves-prev_moves,starts-prev_starts);
      end
      @(negedge clk);
      if(done!==0 || ready!==1) $fatal(1,"Naammassineq");
    end
  endtask
`ifdef MEMO
  logic mr=0,mq=0,dir=0,mready,md,me;
  logic signed [63:0] mi;
  logic signed [68:0] mv;
  integer launches=0,pos=0;
  pcal_gate_cursor_wide unit1(.clk(clk),.reset_n(mr),.req_valid(mq),.forward(dir),
     .req_ready(mready),.done(md),.error(me),.cursor_index(mi),.cursor_day(mv));
  always @(posedge clk) if(mr && unit1.sauce.req_valid && unit1.sauce.req_ready)
    launches<=launches+1;
  task automatic walk_to(input integer goal,input bit report);
    integer old,cyc,next_i;
    begin
      while(goal!=pos) begin
        @(negedge clk);
        if(mready!==1 || md!==0) $fatal(1,"Ingerlanissaq");
        old=launches;dir=goal>pos;next_i=dir?pos+1:pos-1;mq=1;
        @(negedge clk);mq=0;dir=!dir;cyc=0;
        while(md!==1 && cyc<1000) begin
          if(mready!==0 || mi!==64'(pos) || mv!==refday[pos+132]) $fatal(1,"Utaqqineq");
          mq=1;@(negedge clk);cyc=cyc+1;
        end
        mq=0;
        if(md!==1 || me!==0 || mi!==64'(next_i) || mv!==refday[next_i+132])
          $fatal(1,"G(%0d)=%0d",next_i,mv);
        if(report) $display("GATE %0d %0d %0d",mi,mv,launches-old);
        else if(launches-old!=1) $fatal(1,"Aallaqqinneq");
        pos=next_i;
        @(negedge clk);if(md!==0 || mready!==1) $fatal(1,"Ingerlareerpoq");
      end
    end
  endtask
`endif
  initial begin
    f=$fopen("gates.txt","r");if(!f) $fatal(1,"gates.txt");
    for(i=0;i<265;i=i+1) begin if($fscanf(f,"%d",tmp_day)!=1) $fatal(1,"G"); refday[i]=tmp_day; end
    $fclose(f);
    repeat(3) @(negedge clk);
`ifdef MEMO
    mr=1;walk_to(-132,1);walk_to(132,1);walk_to(-132,1);walk_to(0,1);
    // Naammassereersut eqqaamaneqarunnaassapput. Aallartitaq unitsinneqassaaq.
    mr=0;repeat(2) @(negedge clk);mr=1;walk_to(1,0);
    @(negedge clk);dir=1;mq=1;@(negedge clk);mq=0;
    repeat(20) @(negedge clk);
    if(mready!==0 || md!==0 || mi!==1) $fatal(1,"Unitsitsinissaq");
    mr=0;repeat(2) @(negedge clk);
    if(md!==0 || me!==0 || mready!==0 || mi!==0 || mv!==refday[132] || unit1.known!=='0)
      $fatal(1,"Aallaqqinneq");
    pos=0;mr=1;walk_to(2,0);$display("RESET_DONE 1 1");
`endif
    rst=1;f=$fopen("years.txt","r");if(!f) $fatal(1,"years.txt");
    for(j=1;j<=6;j=j+1) begin
      if($fscanf(f,"%d%d%d%d%d%d%d",cc,tt,yy,aa,bb,oo,zz)!=7) $fatal(1,"Ukioq");
      check_year(j,cc,tt,yy,aa,bb,oo,zz,0);
    end
    $fclose(f);
    check_year(7,-15105672,-14999893,0,0,0,0,0,1);
    check_year(8,-15005671,-15111450,0,0,0,0,0,1);
    $display("QA_DONE 6 2");
    $finish;
  end
endmodule
