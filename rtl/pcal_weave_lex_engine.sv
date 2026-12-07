// Production lexicographic unrank stage.
// Consumes the native H table through its record lookup interface. No oracle,
// fixture, host arithmetic, or test-only module is imported by this DUT.
`default_nettype none
module pcal_weave_lex_engine(
 input logic clk,reset_n,req_valid,
 output logic req_ready,
 input logic [5:0] month_count,
 input logic [328:0] month_lengths_packed,
 input logic [32767:0] root_value,rank_value_in,
 input logic [12:0] target_position,
 output logic done,error,
 output logic [5:0] month_ordinal,
 output logic [12:0] day_in_month,
 output logic lookup_valid,
 input logic lookup_ready,
 output logic [5:0] lookup_row,
 output logic [12:0] lookup_index,
 input logic result_valid,
 output logic result_ready,
 input logic [32767:0] result_data,
 input logic result_error
);
 localparam integer WIDTH=32768;
 localparam integer CWIDTH=896;
 localparam integer CWORDS=CWIDTH/32;
 localparam integer DAYS=5778;
 localparam integer MAX_CHOOSEN=122;
 localparam integer NWORDS=WIDTH/256;

 typedef enum logic [3:0] {
  IDLE,PREPARE,LOOKUP_REQ,LOOKUP_WAIT,CHECK_PARENT,
  CALC_OLD,CALC_FRESH,SELECT,DONE,FAILED
 } state_t;
 typedef enum logic [1:0] {LK_PARENT,LK_OLD,LK_FRESH} lookup_kind_t;
 state_t state;
 lookup_kind_t lookup_kind;

 logic [6:0] lengths [1:47];
 logic [12:0] remaining [1:47];
 logic [12:0] accum [1:47];
 logic [WIDTH-1:0] fast_child_factor [1:47];
 logic [WIDTH-1:0] child [1:47];

 logic [5:0] m,started,first_active;
 logic [12:0] position,n,target_position_hold,total_days_hold;
 logic [WIDTH-1:0] rank_value,parent_value,factor_value;
 logic [WIDTH-1:0] h_parent,h_old,h_fresh;
 logic [WIDTH-1:0] fresh_value,child_factor_value;
 logic [5:0] lookup_row_reg;
 logic [12:0] lookup_index_reg;

 integer i,total_work,sum_work,first_work,choice_work;
 integer new_remaining,new_n,new_started,new_position,day_work;
 logic calc_valid,calc_ok,calc_ok2,found_old;
 logic [WIDTH-1:0] split_mass,tmp_wide,old_sum_work;
 logic [WIDTH-1:0] selected_count,selected_factor,rank_work;
 logic [CWIDTH-1:0] choose_small;

 assign req_ready=(state==IDLE);
 assign done=(state==DONE);
 assign error=(state==FAILED);
 assign lookup_valid=(state==LOOKUP_REQ);
 assign lookup_row=lookup_row_reg;
 assign lookup_index=lookup_index_reg;
 assign result_ready=(state==LOOKUP_WAIT);

 task automatic exact_div_small(
  input logic [CWIDTH-1:0] value,input integer divisor,
  output logic [CWIDTH-1:0] quotient,output logic ok
 );
  logic [63:0] rem;
  integer idx;
  begin
   ok=1;rem=0;quotient='0;
   if(divisor<1) ok=0;
   else begin
    for(idx=CWORDS-1;idx>=0;idx=idx-1) begin
     rem=(rem<<32)|value[idx*32+:32];
     quotient[idx*32+:32]=rem/divisor;
     rem=rem%divisor;
    end
    if(rem!=0) ok=0;
   end
   if(!ok) quotient='0;
  end
 endtask

 task automatic choose_exact(
  input integer top,input integer bottom,
  output logic [CWIDTH-1:0] choose_value,output logic ok
 );
  logic [CWIDTH+31:0] wide_product;
  logic [CWIDTH-1:0] value,quotient;
  logic div_ok;
  integer idx;
  begin
   ok=1;value=CWIDTH'(1);wide_product='0;quotient='0;
   if(top<0 || top>DAYS || bottom<0 || bottom>MAX_CHOOSEN || bottom>top) begin
    ok=0;value='0;
   end else begin
    for(idx=1;idx<=bottom;idx=idx+1) begin
     wide_product={{32{1'b0}},value}*(top-bottom+idx);
     if(wide_product[CWIDTH+31:CWIDTH]!='0) ok=0;
     exact_div_small(wide_product[CWIDTH-1:0],idx,quotient,div_ok);
     value=quotient;
     if(!div_ok) ok=0;
    end
   end
   choose_value=ok ? value : '0;
  end
 endtask

 task automatic split_ratio_exact(
  input logic [WIDTH-1:0] x,input integer numerator,
  input integer denominator,output logic [WIDTH-1:0] quotient,
  output logic ok
 );
  logic [WIDTH-1:0] y,q;
  logic [63:0] m_ratio,d_ratio,inv,qword,word;
  logic signed [127:0] carry,u,delta;
  integer g,a,b,t,words,idx;
  begin
   ok=1;q='0;y='0;carry=0;u=0;delta=0;
   if(numerator<0 || denominator<1 || numerator>denominator || denominator>DAYS) ok=0;
   else if(numerator==0 || x=='0) q='0;
   else if(numerator==denominator) q=x;
   else begin
    a=numerator;b=denominator;
    while(b!=0) begin t=a%b;a=b;b=t;end
    g=a;
    if(g<1) ok=0;
    else begin
     m_ratio=$unsigned(numerator/g);
     d_ratio=$unsigned(denominator/g);
     words=WIDTH/64;
     while(words>0 && x[(words-1)*64+:64]=='0) words=words-1;
     y=x;
     while(d_ratio[0]==0) begin
      if(y[0]!=0) ok=0;
      y=y>>1;d_ratio=d_ratio>>1;
     end
     inv=64'd1;
     for(idx=0;idx<6;idx=idx+1) inv=inv*(64'd2-d_ratio*inv);
     if((d_ratio*inv)!=64'd1) ok=0;
     q='0;carry=128'sd0;
     for(idx=0;idx<words;idx=idx+1) begin
      word=y[idx*64+:64];
      u=$signed({64'b0,word})*$signed({64'b0,m_ratio})+carry;
      qword=u[63:0]*inv;
      delta=u-$signed({64'b0,qword})*$signed({64'b0,d_ratio});
      if(delta[63:0]!=0) ok=0;
      carry=delta>>>64;
      q[idx*64+:64]=qword;
     end
     if(carry!=128'sd0 || q>x) ok=0;
    end
   end
   quotient=ok ? q : '0;
  end
 endtask

 task automatic mul_checked(
  input logic [WIDTH-1:0] a,input logic [WIDTH-1:0] b,
  output logic [WIDTH-1:0] product,output logic ok
 );
  logic [WIDTH-1:0] q;
  logic [255:0] aa,bb,carry;
  logic [511:0] t;
  integer na,nb,ii,jj,k;
  begin
   ok=1;q='0;
   if(a=='0 || b=='0) q='0;
   else if(a==WIDTH'(1)) q=b;
   else if(b==WIDTH'(1)) q=a;
   else begin
    na=NWORDS;nb=NWORDS;
    while(na>0 && a[(na-1)*256+:256]=='0) na=na-1;
    while(nb>0 && b[(nb-1)*256+:256]=='0) nb=nb-1;
    q='0;
    for(jj=0;jj<nb;jj=jj+1) begin
     bb=b[jj*256+:256];carry='0;
     if(bb!='0) begin
      for(ii=0;ii<na;ii=ii+1) begin
       aa=a[ii*256+:256];k=ii+jj;
       if(k>=NWORDS) begin
        if(aa!='0 || carry!='0) ok=0;
       end else begin
        t=aa*bb+{256'b0,q[k*256+:256]}+{256'b0,carry};
        q[k*256+:256]=t[255:0];carry=t[511:256];
       end
      end
      k=na+jj;
      if(carry!='0) begin
       if(k>=NWORDS) ok=0;
       else if(q[k*256+:256]!='0) ok=0;
       else q[k*256+:256]=carry;
      end
     end
    end
   end
   product=ok ? q : '0;
  end
 endtask

 task automatic add_checked(
  input logic [WIDTH-1:0] a,input logic [WIDTH-1:0] b,
  output logic [WIDTH-1:0] result,output logic ok
 );
  logic [WIDTH:0] sum;
  begin
   sum={1'b0,a}+{1'b0,b};
   ok=!sum[WIDTH];
   result=sum[WIDTH-1:0];
  end
 endtask

 task automatic sub_checked(
  input logic [WIDTH-1:0] a,input logic [WIDTH-1:0] b,
  output logic [WIDTH-1:0] result,output logic ok
 );
  begin
   ok=(a>=b);
   result=ok ? (a-b) : '0;
  end
 endtask

 always_ff @(posedge clk or negedge reset_n) begin
  if(!reset_n) begin
   state<=IDLE;m<=0;started<=0;first_active<=0;
   position<=0;n<=0;target_position_hold<=0;total_days_hold<=0;
   rank_value<='0;parent_value<='0;factor_value<='0;
   h_parent<='0;h_old<='0;h_fresh<='0;
   fresh_value<='0;child_factor_value<='0;
   lookup_kind<=LK_PARENT;lookup_row_reg<=0;lookup_index_reg<=0;
   month_ordinal<=0;day_in_month<=0;
  end else case(state)
   IDLE: if(req_valid) begin
    calc_valid=1;total_work=0;
    if(month_count<1 || month_count>47 || target_position==0 ||
       root_value=='0 || rank_value_in=='0 || rank_value_in>root_value)
     calc_valid=0;
    for(i=1;i<=47;i=i+1) begin
     if(i<=month_count) begin
      lengths[i]=month_lengths_packed[(i-1)*7+:7];
      if(lengths[i]<4 || lengths[i]>123) calc_valid=0;
      total_work=total_work+lengths[i];
     end else lengths[i]=0;
     remaining[i]=0;accum[i]=0;fast_child_factor[i]='0;child[i]='0;
    end
    if(total_work>DAYS || target_position>total_work) calc_valid=0;
    if(!calc_valid) state<=FAILED;
    else begin
     m<=month_count;total_days_hold<=total_work;
     target_position_hold<=target_position;
     rank_value<=rank_value_in;parent_value<=root_value;
     factor_value<=WIDTH'(1);started<=1;position<=1;
     n<=lengths[1]-1;remaining[1]=lengths[1]-1;
     month_ordinal<=0;day_in_month<=0;
     if(target_position==1) begin
      month_ordinal<=1;day_in_month<=1;state<=DONE;
     end else state<=PREPARE;
    end
   end

   PREPARE: begin
    calc_valid=1;sum_work=0;first_work=0;
    for(i=1;i<=47;i=i+1) begin
     fast_child_factor[i]='0;child[i]='0;
     if(i<=started) begin
      accum[i]=sum_work+remaining[i];
      sum_work=accum[i];
      if(first_work==0 && remaining[i]>0) first_work=i;
     end else accum[i]=0;
    end
    if(sum_work!=n) calc_valid=0;
    if(calc_valid && first_work==0) begin
     // All started months are exhausted; the next symbol must introduce
     // the next month. The recurrence factor is exactly one in this state.
     if(n!=0 || factor_value!=WIDTH'(1) || started>=m) calc_valid=0;
     else first_active<=started+1;
    end else if(calc_valid) begin
     first_active<=first_work;
     split_mass=factor_value;
     for(i=47;i>=1;i=i-1) begin
      if(i<=started && i>first_work) begin
       split_ratio_exact(split_mass,remaining[i]-1,accum[i]-1,fast_child_factor[i],calc_ok);
       if(!calc_ok) calc_valid=0;
       sub_checked(split_mass,fast_child_factor[i],tmp_wide,calc_ok2);
       split_mass=tmp_wide;
       if(!calc_ok2) calc_valid=0;
      end
     end
     fast_child_factor[first_work]=split_mass;
    end
    if(!calc_valid) state<=FAILED;
    else begin
     lookup_kind<=LK_PARENT;lookup_row_reg<=started;
     lookup_index_reg<=n;state<=LOOKUP_REQ;
    end
   end

   LOOKUP_REQ: if(lookup_ready) state<=LOOKUP_WAIT;

   LOOKUP_WAIT: if(result_valid) begin
    if(result_error) state<=FAILED;
    else case(lookup_kind)
     LK_PARENT: begin h_parent<=result_data;state<=CHECK_PARENT;end
     LK_OLD: begin h_old<=result_data;state<=CALC_OLD;end
     LK_FRESH: begin h_fresh<=result_data;state<=CALC_FRESH;end
     default: state<=FAILED;
    endcase
   end

   CHECK_PARENT: begin
    mul_checked(factor_value,h_parent,tmp_wide,calc_ok);
    if(!calc_ok || tmp_wide!=parent_value) state<=FAILED;
    else if(n>0) begin
     lookup_kind<=LK_OLD;lookup_row_reg<=started;
     lookup_index_reg<=n-1;state<=LOOKUP_REQ;
    end else begin h_old<='0;state<=CALC_OLD;end
   end

   CALC_OLD: begin
    calc_valid=1;old_sum_work='0;
    for(i=1;i<=started;i=i+1) begin
     if(remaining[i]>0) begin
      mul_checked(fast_child_factor[i],h_old,child[i],calc_ok);
      if(!calc_ok) calc_valid=0;
      add_checked(old_sum_work,child[i],tmp_wide,calc_ok2);
      old_sum_work=tmp_wide;
      if(!calc_ok2) calc_valid=0;
     end else child[i]='0;
    end
    sub_checked(parent_value,old_sum_work,tmp_wide,calc_ok);
    if(!calc_ok) calc_valid=0;
    if(!calc_valid) state<=FAILED;
    else begin
     fresh_value<=tmp_wide;
     if(started<m) begin
      choose_exact(n+lengths[started+1]-2,lengths[started+1]-2,choose_small,calc_ok);
      if(!calc_ok) state<=FAILED;
      else begin
       mul_checked(factor_value,{{(WIDTH-CWIDTH){1'b0}},choose_small},tmp_wide,calc_ok2);
       child_factor_value<=tmp_wide;
       if(!calc_ok2) state<=FAILED;
       else begin
        lookup_kind<=LK_FRESH;lookup_row_reg<=started+1;
        lookup_index_reg<=n+lengths[started+1]-1;state<=LOOKUP_REQ;
       end
      end
     end else if(tmp_wide!='0) state<=FAILED;
     else state<=SELECT;
    end
   end

   CALC_FRESH: begin
    mul_checked(child_factor_value,h_fresh,tmp_wide,calc_ok);
    if(!calc_ok || tmp_wide!=fresh_value) state<=FAILED;
    else state<=SELECT;
   end

   SELECT: begin
    calc_valid=1;rank_work=rank_value;found_old=0;
    choice_work=0;selected_count='0;selected_factor='0;
    for(i=1;i<=started;i=i+1) begin
     if(i>=first_active && !found_old && child[i]!='0) begin
      if(rank_work<=child[i]) begin
       choice_work=i;selected_count=child[i];
       selected_factor=fast_child_factor[i];found_old=1;
      end else begin
       sub_checked(rank_work,child[i],tmp_wide,calc_ok);
       rank_work=tmp_wide;
       if(!calc_ok) calc_valid=0;
      end
     end
    end
    if(!calc_valid) state<=FAILED;
    else if(found_old) begin
     new_remaining=remaining[choice_work]-1;
     new_n=n-1;new_started=started;
     remaining[choice_work]=new_remaining;
     day_work=lengths[choice_work]-new_remaining;
     rank_value<=rank_work;parent_value<=selected_count;
     factor_value<=selected_factor;n<=new_n;
     started<=new_started;position<=position+1;
     new_position=position+1;
     if(new_position==total_days_hold &&
        (new_n!=0 || rank_work!=WIDTH'(1) ||
         selected_count!=WIDTH'(1) || new_started!=m))
      state<=FAILED;
     else if(new_position==target_position_hold) begin
      month_ordinal<=choice_work;day_in_month<=day_work;state<=DONE;
     end else state<=PREPARE;
    end else begin
     if(started>=m || fresh_value=='0 || rank_work>fresh_value) state<=FAILED;
     else begin
      choice_work=started+1;
      new_remaining=lengths[choice_work]-1;
      new_n=n+new_remaining;new_started=started+1;
      remaining[choice_work]=new_remaining;day_work=1;
      rank_value<=rank_work;parent_value<=fresh_value;
      factor_value<=child_factor_value;n<=new_n;
      started<=new_started;position<=position+1;
      new_position=position+1;
      if(new_position==total_days_hold &&
         (new_n!=0 || rank_work!=WIDTH'(1) ||
          fresh_value!=WIDTH'(1) || new_started!=m))
       state<=FAILED;
      else if(new_position==target_position_hold) begin
       month_ordinal<=choice_work;day_in_month<=day_work;state<=DONE;
      end else state<=PREPARE;
     end
    end
   end

   DONE: state<=IDLE;
   FAILED: state<=FAILED;
   default: state<=FAILED;
  endcase
 end
endmodule
`default_nettype wire
