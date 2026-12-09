// Ukiup geometry, Wide Cutlet, Sauce aamma Choice atorlugit qaammatit geometry-at naatsorsorneqassaaq.
module pcal_month_engine_wide(
 input logic clk,reset_n,req_valid,
 output logic req_ready,
 input logic signed [63:0] creation_day,target_day,
 output logic done,error,
 output logic signed [63:0] year_number,
 output logic signed [68:0] opening_day,closing_day,
 output logic [4:0] cut_count,cut_name,
 output logic [12:0] cut_day,
 output logic [220:0] cut_ends_packed,
 output logic [84:0] cut_names_packed,
 output logic [5:0] month_count,
 output logic [328:0] month_lengths_packed,
 output logic [281:0] month_names_packed
);
 typedef logic [383:0] wide_t;
 localparam wide_t DP_LIMIT=384'd1<<325;
 typedef enum logic [4:0] {IDLE,G_REQ,G_WAIT,S_REQ,S_WAIT,C_REQ,C_WAIT,
 DP_BASE,DP_ROW,UNRANK,NAME_INIT,NAME_STEP,PUBLISH,FINISH} phase_t;
 phase_t phase;
 logic signed [63:0] c,t,y,gy;
 logic signed [68:0] op,cl,go,gcl,c_wide,t_wide,sauce_t;
 logic gr,gd,ge,sr,sd,cr,cd,ce;
 logic [4:0] gk,gn,ck,cn;
 logic [12:0] gday,cday;
 logic [220:0] ge_p,ce_p;
 logic [84:0] gn_p,cn_p;
 logic [761:0] bowls;
 logic [17:0] order;
 logic [32767:0] choice_rank,choice_count;
 logic [2:0] bowl;
 logic [31:0] seal;
 wide_t dp[0:47][0:5778];
 wide_t windowv,rr,blockv,remv;
 logic [384:0] next_window;
 integer L,lo,hi,m,k,n,left,idx,xx,j,slot;
 integer avail[0:46];
 logic [328:0] lengths_work;
 logic [281:0] names_work;
 assign req_ready=phase==IDLE;
 assign done=phase==FINISH;
 assign c_wide={{5{c[63]}},c};
 assign t_wide={{5{t[63]}},t};
 assign sauce_t=op+69'sd1;
 pcal_cutlet_engine_wide geometry(.clk(clk),.reset_n(reset_n),.req_valid(phase==G_REQ),
 .req_ready(gr),.creation_day(c),.target_day(t),.done(gd),.error(ge),
 .year_number(gy),.opening_day(go),.closing_day(gcl),.cut_count(gk),.cut_name(gn),
 .cut_day(gday),.cut_ends_packed(ge_p),.cut_names_packed(gn_p));
 pcal_sauce_engine_wide sauce(.clk(clk),.reset_n(reset_n),.req_valid(phase==S_REQ),
 .req_ready(sr),.calculation_day(c_wide),.target_day(sauce_t),.done(sd),
 .bowls_packed(bowls),.order_packed(order));
 pcal_choice_engine choice(.clk(clk),.reset_n(reset_n),.req_valid(phase==C_REQ),
 .req_ready(cr),.bowls_packed(bowls),.order_packed(order),.bowl(bowl),
 .label_z(seal),.choice_count(choice_count),.done(cd),.error(ce),.choice_rank(choice_rank));
 function automatic logic signed [69:0] delta_days(
  input logic signed [68:0] hi,lo);
  delta_days=$signed({hi[68],hi})-$signed({lo[68],lo});
 endfunction
 function automatic wide_t permutations(input integer a,b);
  wide_t v; integer h;
  begin
   v=1;
   if(a<0 || a>47 || b<0 || b>a) v=0;
   else for(h=0;h<47;h=h+1) if(h<b) v=v*(a-h);
   permutations=v;
  end
 endfunction
 task automatic fail;
  begin error<=1;phase<=FINISH;end
 endtask
 always @(posedge clk or negedge reset_n) begin
  if(!reset_n) begin
   phase<=IDLE;error<=0;year_number<=0;opening_day<=0;closing_day<=0;
   cut_count<=0;cut_name<=0;cut_day<=0;cut_ends_packed<=0;cut_names_packed<=0;
   month_count<=0;month_lengths_packed<=0;month_names_packed<=0;
  end else case(phase)
   IDLE: if(req_valid) begin
    c<=creation_day;t<=target_day;error<=0;year_number<=0;opening_day<=0;closing_day<=0;
    cut_count<=0;cut_name<=0;cut_day<=0;cut_ends_packed<=0;cut_names_packed<=0;
    month_count<=0;month_lengths_packed<=0;month_names_packed<=0;
    lengths_work<=0;names_work<=0;phase<=G_REQ;
   end
   G_REQ: if(gr) phase<=G_WAIT;
   G_WAIT: if(gd) begin
    if(ge || !(go<t_wide && t_wide<=gcl) || delta_days(gcl,go)<70'sd4 || delta_days(gcl,go)>70'sd5778) fail();
    else begin
     L<=int'(delta_days(gcl,go));op<=go;cl<=gcl;y<=gy;ck<=gk;cn<=gn;cday<=gday;ce_p<=ge_p;cn_p<=gn_p;
     phase<=S_REQ;
    end
   end
   S_REQ: if(sr) phase<=S_WAIT;
   S_WAIT: if(sd) begin
    lo=(L+122)/123;hi=L/4;if(hi>47)hi=47;
    if(lo<1 || lo>hi) fail();
    else begin bowl<=3;seal<=30;choice_count<=32768'(hi-lo+1);phase<=C_REQ;end
   end
   C_REQ: if(choice_count==0) fail();else if(cr) phase<=C_WAIT;
   C_WAIT: if(cd) begin
    if(ce || choice_rank<1 || choice_rank>choice_count) fail();
    else case(seal)
     30: begin m<=lo-1+int'(choice_rank);n<=0;phase<=DP_BASE;end
     31: begin rr<=choice_rank[383:0];left<=L;k<=m;idx<=0;xx<=4;phase<=UNRANK;end
     33: begin rr<=choice_rank[383:0];phase<=NAME_INIT;end
     default: fail();
    endcase
   end
   DP_BASE: begin
    dp[0][n]<=(n==0)?384'd1:384'd0;
    if(n==L) begin k<=1;n<=0;windowv<=0;phase<=DP_ROW;end
    else n<=n+1;
   end
   DP_ROW: begin
    next_window={1'b0,windowv};
    if(n>=4) next_window=next_window+{1'b0,dp[k-1][n-4]};
    if(n>=124) next_window=next_window-{1'b0,dp[k-1][n-124]};
    if(next_window>{1'b0,DP_LIMIT}) fail();
    else begin
     dp[k][n]<=next_window[383:0];
     if(n==L) begin
      if(k==m) begin bowl<=3;seal<=31;choice_count<=32768'(next_window);phase<=C_REQ;end
      else begin k<=k+1;n<=0;windowv<=0;end
     end else begin n<=n+1;windowv<=next_window[383:0];end
    end
   end
   UNRANK: begin
    if(k==0) begin
     if(left!=0 || rr!=1 || idx!=m) fail();
     else begin bowl<=5;seal<=33;choice_count<=32768'(permutations(47,m));phase<=C_REQ;end
    end else if(xx>123 || xx>left || idx>=47) fail();
    else begin
     blockv=dp[k-1][left-xx];
     if(rr>blockv) begin rr<=rr-blockv;xx<=xx+1;end
     else begin lengths_work[idx*7+:7]<=7'(xx);idx<=idx+1;left<=left-xx;k<=k-1;xx<=4;end
    end
   end
   NAME_INIT: begin
    // NAME_STEP tulliani init-ineq atorneqassaaq; Verilator-ip ilusaa tapersersorpaa.
    for(j=0;j<47;j=j+1) avail[j]=j+1;
    idx<=0;phase<=NAME_STEP;
   end
   NAME_STEP: begin
    if(idx==m) begin if(rr!=1) fail();else phase<=PUBLISH;end
    else begin
     blockv=permutations(46-idx,m-idx-1);
     if(blockv==0) fail();
     else begin
      remv=(rr-1)/blockv;
      if(remv>=47-idx) fail();
      else begin
       slot=int'(remv);rr<=1+(rr-1)%blockv;names_work[idx*6+:6]<=6'(avail[slot]);
       // Slot-it qummut nuunneqartillugit slot-imi qaffasinnerusumiittoq overwrite sioqqullugu atuarneqarpoq.
       for(j=0;j<46;j=j+1) if(j>=slot && j<46-idx) avail[j]=avail[j+1];
       idx<=idx+1;
      end
     end
    end
   end
   PUBLISH: begin
    year_number<=y;opening_day<=op;closing_day<=cl;
    cut_count<=ck;cut_name<=cn;cut_day<=cday;cut_ends_packed<=ce_p;cut_names_packed<=cn_p;
    month_count<=6'(m);month_lengths_packed<=lengths_work;month_names_packed<=names_work;
    phase<=FINISH;
   end
   FINISH: phase<=IDLE;
   default: fail();
  endcase
 end
endmodule
