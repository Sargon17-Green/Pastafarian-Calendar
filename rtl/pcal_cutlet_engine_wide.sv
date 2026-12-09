// Wide Cutlet: ukiup gate-offset-ii atorlugit geometry naatsorsorneqassaaq.
// Year engine ataasiinnaq atorneqarpoq; F-imit gate cursor nutaaq aallartinneqanngilaq.
// Ullut signed69, assigiinngissutit signed70, gate offsets 13 bit.
`default_nettype none
module pcal_cutlet_engine_wide(
 input logic clk,reset_n,req_valid,
 output logic req_ready,
 input logic signed [63:0] creation_day,target_day,
 output logic done,error,
 output logic signed [63:0] year_number,
 output logic signed [68:0] opening_day,closing_day,
 output logic [4:0] cut_count,cut_name,
 output logic [12:0] cut_day,
 output logic [220:0] cut_ends_packed,
 output logic [84:0] cut_names_packed
);
 typedef logic [383:0] wide_t;
 typedef enum logic [3:0] {IDLE,Y_REQ,Y_WAIT,LOAD_GATES,S_REQ,S_WAIT,
  C_REQ,C_WAIT,UNRANK,NAME_INIT,NAME_STEP,BUILD,PUBLISH,FINISH} phase_t;
 phase_t phase;
 logic signed [63:0] c,t,year_y,year_oi,year_ci;
 logic signed [68:0] year_op,year_cl,c_wide,t_wide,sauce_t,op,cl;
 logic [7:0] year_gate_count;
 logic [1793:0] year_gate_offsets;
 logic [12:0] gates[0:137];
 logic signed [69:0] c_offset,t_offset,year_span;
 logic yr,yd,ye,sr,sd,cr,cd,ce;
 logic [761:0] bowls;
 logic [17:0] order;
 logic [32767:0] choice_rank,choice_count;
 logic [31:0] seal;
 logic [2:0] bowl;
 integer G,gi,boundary,K,left,k,idx,xx,offset,j,slot,pos,cn,cdays;
 integer unused_bad;
 logic [12:0] offset_value;
 integer parts[0:16],names[0:16],avail[0:16];
 logic hit,nhit;
 wide_t rr,blockv,total,remv;
 logic [220:0] ends_work;
 logic [84:0] names_work;
 assign req_ready=(phase==IDLE);
 assign done=(phase==FINISH);
 assign c_wide={{5{c[63]}},c};
 assign t_wide={{5{t[63]}},t};

 function automatic logic signed [69:0] delta_days(
  input logic signed [68:0] hi,lo);
  delta_days=$signed({hi[68],hi})-$signed({lo[68],lo});
 endfunction

 pcal_year_engine_wide year_unit(.clk(clk),.reset_n(reset_n),
  .req_valid(phase==Y_REQ),.req_ready(yr),
  .creation_day(c),.target_day(t),.done(yd),.error(ye),
  .year_number(year_y),.opening_index(year_oi),.closing_index(year_ci),
  .opening_day(year_op),.closing_day(year_cl),
  .gate_count(year_gate_count),.gate_offsets_packed(year_gate_offsets));
 pcal_sauce_engine_wide sauce(.clk(clk),.reset_n(reset_n),
  .req_valid(phase==S_REQ),.req_ready(sr),
  .calculation_day(c_wide),.target_day(sauce_t),.done(sd),
  .bowls_packed(bowls),.order_packed(order));
 pcal_choice_engine choice(.clk(clk),.reset_n(reset_n),
  .req_valid(phase==C_REQ),.req_ready(cr),
  .bowls_packed(bowls),.order_packed(order),.bowl(bowl),
  .label_z(seal),.choice_count(choice_count),
  .done(cd),.error(ce),.choice_rank(choice_rank));

 function automatic wide_t comb(input integer n,r);
  wide_t v; integer h;
  begin
   v=1;
   if(n<0 || r<0 || r>n || r>17) v=0;
   else for(h=1;h<=17;h=h+1) if(h<=r) v=v*(n-h+1)/h;
   comb=v;
  end
 endfunction
 function automatic wide_t count_parts(input integer l,n,off,input logic already);
  begin
   if(n==0) count_parts=(l==0 && already)?1:0;
   else if(l<n) count_parts=0;
   else if(already) count_parts=comb(l-1,n-1);
   else if(off<=0 || off>=l) count_parts=0;
   else count_parts=comb(l-2,n-2);
  end
 endfunction
 function automatic wide_t permutations(input integer n,kp);
  wide_t v; integer h;
  begin
   v=1;
   if(kp<0 || kp>n || n>17) v=0;
   else for(h=0;h<17;h=h+1) if(h<kp) v=v*(n-h);
   permutations=v;
  end
 endfunction
 task automatic fail;
  begin error<=1;phase<=FINISH;end
 endtask

 always @(posedge clk or negedge reset_n) begin
  if(!reset_n) begin
   phase<=IDLE;error<=0;c<=0;t<=0;sauce_t<=0;op<=0;cl<=0;
   year_number<=0;opening_day<=0;closing_day<=0;
   cut_count<=0;cut_name<=0;cut_day<=0;cut_ends_packed<=0;cut_names_packed<=0;
   G<=0;gi<=0;boundary<=0;K<=0;left<=0;k<=0;idx<=0;xx<=0;pos<=0;cn<=0;cdays<=0;
   choice_count<=0;seal<=0;bowl<=0;
   c_offset<=0;t_offset<=0;year_span<=0;ends_work<=0;names_work<=0;
  end else case(phase)
   IDLE: if(req_valid) begin
    c<=creation_day;t<=target_day;error<=0;sauce_t<=0;op<=0;cl<=0;
    year_number<=0;opening_day<=0;closing_day<=0;
    cut_count<=0;cut_name<=0;cut_day<=0;cut_ends_packed<=0;cut_names_packed<=0;
    G<=0;gi<=0;boundary<=0;K<=0;left<=0;k<=0;idx<=0;xx<=0;pos<=0;cn<=0;cdays<=0;
    choice_count<=0;seal<=0;bowl<=0;
    c_offset<=0;t_offset<=0;year_span<=0;ends_work<=0;names_work<=0;
    phase<=Y_REQ;
   end
   Y_REQ: if(yr) phase<=Y_WAIT;
   Y_WAIT: if(yd) begin
    if(ye || year_oi< -64'sd1400 || year_ci>64'sd1400 ||
       year_gate_count<7 || year_gate_count>138 ||
       (year_ci-year_oi)!=64'(year_gate_count-1) ||
       delta_days(year_cl,year_op)<70'sd252 ||
       delta_days(year_cl,year_op)>70'sd5778 ||
       !(year_op<t_wide && t_wide<=year_cl)) fail();
    else begin
     op<=year_op;cl<=year_cl;
     G<=int'(year_gate_count)-1;gi<=0;boundary<=0;
     c_offset<=delta_days(c_wide,year_op);
     t_offset<=delta_days(t_wide,year_op);
     year_span<=delta_days(year_cl,year_op);
     phase<=LOAD_GATES;
    end
   end
   LOAD_GATES: begin
    offset_value=year_gate_offsets[gi*13+:13];
    unused_bad=0;
    if(offset_value>13'd5778 ||
       (gi==0 && offset_value!=0) ||
       (gi==G && $signed({57'b0,offset_value})!=year_span)) unused_bad=1;
    if(gi>0) begin
     if(offset_value<=gates[gi-1]) unused_bad=1;
    end
    if(unused_bad) fail();
    else begin
     gates[gi]<=offset_value;
     if(gi>0 && gi<G && c_offset==$signed({57'b0,offset_value}))
      boundary<=gi;
     if(gi==G) begin
      unused_bad=0;
      for(j=0;j<138;j=j+1)
       if(j>G && year_gate_offsets[j*13+:13]!=0) unused_bad=1;
      if(unused_bad) fail();
      else begin sauce_t<=year_op+69'sd1;phase<=S_REQ;end
     end else gi<=gi+1;
    end
   end
   S_REQ: if(sr) phase<=S_WAIT;
   S_WAIT: if(sd) begin
    bowl<=2;seal<=20;choice_count<=32768'(((G<17)?G:17)-5);phase<=C_REQ;
   end
   C_REQ: if(choice_count==0) fail(); else if(cr) phase<=C_WAIT;
   C_WAIT: if(cd) begin
    if(ce || choice_rank<1 || choice_rank>choice_count) fail();
    else case(seal)
     20: begin
      K<=5+int'(choice_rank);
      total=count_parts(G,5+int'(choice_rank),boundary,boundary==0);
      choice_count<=32768'(total);seal<=21;phase<=C_REQ;
     end
     21: begin
      rr<=choice_rank[383:0];left<=G;k<=K;idx<=0;xx<=1;
      hit<=boundary==0;phase<=UNRANK;
     end
     22: begin rr<=choice_rank[383:0];phase<=NAME_INIT;end
     default: fail();
    endcase
   end
   UNRANK: begin
    if(k==0) begin
     if(left!=0 || rr!=1 || !hit || idx!=K) fail();
     else begin bowl<=5;seal<=22;choice_count<=32768'(permutations(17,K));phase<=C_REQ;end
    end else if(xx>left-k+1 || idx>=17) fail();
    else begin
     offset=boundary-(G-left+xx);nhit=hit || offset==0;
     blockv=(!hit && offset<0)?384'd0:count_parts(left-xx,k-1,offset,nhit);
     if(rr>blockv) begin rr<=rr-blockv;xx<=xx+1;end
     else begin parts[idx]<=xx;idx<=idx+1;left<=left-xx;k<=k-1;hit<=nhit;xx<=1;end
    end
   end
   NAME_INIT: begin
    for(j=0;j<17;j=j+1) avail[j]=j+1;
    idx<=0;phase<=NAME_STEP;
   end
   NAME_STEP: begin
    if(idx==K) begin
     if(rr!=1) fail();
     else begin idx<=0;pos<=0;cn<=0;cdays<=0;ends_work<=0;names_work<=0;phase<=BUILD;end
    end else begin
     blockv=permutations(16-idx,K-idx-1);
     if(blockv==0) fail();
     else begin
      remv=(rr-1)/blockv;
      if(remv>=17-idx) fail();
      else begin
       slot=int'(remv);rr<=1+(rr-1)%blockv;names[idx]<=avail[slot];
       for(j=0;j<16;j=j+1) if(j>=slot && j<16-idx) avail[j]=avail[j+1];
       idx<=idx+1;
      end
     end
    end
   end
   BUILD: begin
    if(idx==K) begin
     if(pos!=G || cn==0 || cdays<1 || cdays>5778) fail();
     else phase<=PUBLISH;
    end else if(parts[idx]<1 || pos+parts[idx]>G || names[idx]<1 || names[idx]>17) fail();
    else begin
     ends_work[idx*13+:13]<=gates[pos+parts[idx]];
     names_work[idx*5+:5]<=5'(names[idx]);
     if(t_offset>$signed({57'b0,gates[pos]}) &&
        t_offset<=$signed({57'b0,gates[pos+parts[idx]]})) begin
      cn<=names[idx];cdays<=int'(t_offset-$signed({57'b0,gates[pos]}));
     end
     pos<=pos+parts[idx];idx<=idx+1;
    end
   end
   PUBLISH: begin
    year_number<=year_y;opening_day<=op;closing_day<=cl;
    cut_count<=5'(K);cut_name<=5'(cn);cut_day<=13'(cdays);
    cut_ends_packed<=ends_work;cut_names_packed<=names_work;phase<=FINISH;
   end
   FINISH: phase<=IDLE;
   default: fail();
  endcase
 end
endmodule
`default_nettype wire
