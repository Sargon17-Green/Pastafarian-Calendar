// Production H-root component. Geometry input uses pcal_month_engine packing.
// Two private row banks; emit every completed cell for a future external table store.
// Clocked bank writes are blocking intentionally: the banks have one owner,
// no asynchronous readers, and CELL_STEP reads only the opposite bank before writing.
// Avoid wide delayed-array update temporaries in generated simulator code.
// No files, test package, reference results or simulation-only system tasks.
module pcal_h_root_engine(
 input logic clk, reset_n, req_valid,
 output logic req_ready,
 input logic [5:0] month_count,
 input logic [328:0] month_lengths_packed,
 output logic done,error,
 output logic [32767:0] root,
 output logic record_valid,
 input logic record_ready,
 output logic [5:0] record_row,
 output logic [12:0] record_index,
 output logic [32767:0] record_value
);
 localparam integer W=32768,C=896,MAXD=5778,MAXM=47;
 typedef enum logic [2:0] {IDLE,VALIDATE,BASE_ROW,ROW_INIT,CELL_STEP,FINISH,DONE} phase_t;
 phase_t phase;
 logic [328:0] packed_l;
 integer m,j,total,s,n,v,len_i;
 integer caps[1:MAXM],lens[1:MAXM];
 logic bank;
 logic [W-1:0] a[0:MAXD],b[0:MAXD];
 logic [C-1:0] coeff,cc;
 logic [C+12:0] numerator;
 logic [C:0] div_result;
 logic [W+C:0] prod;
 logic [W:0] sum;
 logic [W-1:0] running;
 assign req_ready=phase==IDLE;
 assign done=phase==DONE;
 // Quotient and high error bit, using exact radix-2^32 long division.
 function automatic logic [C:0] exact_div(input logic [C-1:0] value,input integer divisor);
  logic [C-1:0] q;
  logic [63:0] x,r;
  integer i;
  begin
   q='0;r=0;
   if(divisor<1 || divisor>MAXD) exact_div={1'b1,q};
   else begin
    for(i=C/32-1;i>=0;i=i-1) begin
     x=(r<<32)|{32'b0,value[i*32+:32]};
     q[i*32+:32]=32'(x/64'($unsigned(divisor)));
     r=x%64'($unsigned(divisor));
    end
    exact_div={r!=0,q};
   end
  end
 endfunction
 // Full product, including an explicit overflow bit for each chunk.
 function automatic logic [W+C:0] full_mul(input logic [W-1:0] x,input logic [C-1:0] y);
  localparam integer K=1024;
  logic [W+C-1:0] p;
  logic [C-1:0] carry;
  logic [K-1:0] blockv;
  logic [K+C:0] z;
  logic bad;
  integer i;
  begin
   p='0;carry='0;bad=0;
   for(i=0;i<W/K;i=i+1) begin
    blockv=x[i*K+:K];
    if(blockv==0 && carry==0) z=0;
    else z=(K+C+1)'(blockv)*y+(K+C+1)'(carry);
    bad=bad|z[K+C];
    p[i*K+:K]=z[K-1:0];carry=z[K+C-1:K];
   end
   p[W+:C]=carry;full_mul={bad,p};
  end
 endfunction
 task automatic fail;
  begin error<=1;root<=0;record_valid<=0;phase<=FINISH;end
 endtask
 task automatic emit_record(input integer row_i,idx,input logic [W-1:0] value);
  begin record_valid<=1;record_row<=6'(row_i);record_index<=13'(idx);record_value<=value;end
 endtask
 always @(posedge clk or negedge reset_n) begin
  if(!reset_n) begin
   phase<=IDLE;error<=0;root<=0;record_valid<=0;record_row<=0;record_index<=0;record_value<=0;
  end else if (record_valid && !record_ready) begin
   // Hold the current record and all FSM state until the consumer accepts it.
   record_valid<=1;
  end else begin
   record_valid<=0;
   case(phase)
    IDLE: if(req_valid) begin
     root<=0;error<=0;record_row<=0;record_index<=0;record_value<=0;
     if(month_count<1 || month_count>MAXM) fail();
     else begin
      packed_l<=month_lengths_packed;m<=int'(month_count);j<=1;total<=0;bank<=0;phase<=VALIDATE;
     end
    end
    VALIDATE: begin
     len_i=int'(packed_l[(j-1)*7+:7]);
     if(len_i<4 || len_i>123 || total+len_i>MAXD) fail();
     else begin
      lens[j]<=len_i;caps[j]<=total+len_i-j;total<=total+len_i;
      if(j==m) begin n<=0;phase<=BASE_ROW;end
      else j<=j+1;
     end
    end
    BASE_ROW: begin
     a[n]=W'(1);emit_record(m,n,W'(1));
     if(n==caps[m]) begin
      if(m==1) begin root<=W'(1);phase<=FINISH;end
      else begin s<=m-1;phase<=ROW_INIT;end
     end else n<=n+1;
    end
    ROW_INIT: begin
     v<=lens[s+1];coeff<=C'(1);running<=0;n<=0;phase<=CELL_STEP;
    end
    CELL_STEP: begin
     cc=coeff;div_result=0;numerator=0;prod=0;sum=0;
     if(n>0) begin
      numerator=(C+13)'(coeff)*$unsigned(n+v-2);
      div_result=exact_div(numerator[C-1:0],n);
      cc=div_result[C-1:0];
     end
     if(numerator[C+12:C]!=0 || div_result[C] || n+v-1>caps[s+1]) fail();
     else begin
      if(bank==0) prod=full_mul(a[n+v-1],cc);
      else prod=full_mul(b[n+v-1],cc);
      sum={1'b0,running}+{1'b0,prod[W-1:0]};
      if(prod[W+C:W]!=0 || sum[W] || sum[W-1:0]==0) fail();
      else begin
       coeff<=cc;running<=sum[W-1:0];
       if(bank==0) b[n]=sum[W-1:0];else a[n]=sum[W-1:0];
       if(n==caps[s] && s==1 && (sum[W-1:32095]!=0)) fail();
       else begin
        emit_record(s,n,sum[W-1:0]);
        if(n==caps[s]) begin
         if(s==1) begin root<=sum[W-1:0];phase<=FINISH;end
         else begin bank<=~bank;s<=s-1;phase<=ROW_INIT;end
        end else n<=n+1;
       end
      end
     end
    end
    FINISH: phase<=DONE;
    DONE: phase<=IDLE;
    default: fail();
   endcase
  end
 end
endmodule
