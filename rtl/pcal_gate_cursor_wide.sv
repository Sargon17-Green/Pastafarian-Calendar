// Stage1: gate-it tulleriiaarlugit naatsorsorneri; toqqorsivik aalajangersimasoq.
// G(0) aallaavigalugu ingerlaarneq. Uteqqinnermi gap taanna atorneqassaaq.
// Ullup inissisimanera 69 bit, index 64 bit. Production-mut atassuserneqanngilaq suli.
module pcal_gate_cursor_wide(
 input logic clk,reset_n,req_valid,
 input logic forward,
 output logic req_ready,done,error,
 output logic signed [63:0] cursor_index,
 output logic signed [68:0] cursor_day
);
 localparam logic signed [63:0] F=-64'sd15055671;
 localparam logic signed [63:0] LIMIT=64'sd220000000000000000;
 typedef enum logic [2:0] {IDLE,S_REQ,S_WAIT,C_REQ,C_WAIT,FINISH} phase_t;
 phase_t phase;
 logic direction;
 logic signed [63:0] next_index,gap_index,sauce_target;
 logic signed [68:0] gap_wide;
 logic sr,sd,cr,cd,ce;
 logic [761:0] bowls;
 logic [17:0] order;
 logic [32767:0] rank;
 assign req_ready=reset_n && phase==IDLE;
 assign done=reset_n && phase==FINISH;
 assign sauce_target=F+gap_index;
 assign gap_wide=69'sd41+$signed({59'b0,rank[9:0]});
 pcal_sauce_engine sauce(.clk(clk),.reset_n(reset_n),
  .req_valid(phase==S_REQ),.req_ready(sr),.calculation_day(F),
  .target_day(sauce_target),.done(sd),.bowls_packed(bowls),.order_packed(order));
 pcal_choice_engine choice(.clk(clk),.reset_n(reset_n),
  .req_valid(phase==C_REQ),.req_ready(cr),.bowls_packed(bowls),
  .order_packed(order),.bowl(3'd1),.label_z(32'd1),
  .choice_count(32768'd922),.done(cd),.error(ce),.choice_rank(rank));
 always @(posedge clk or negedge reset_n) begin
  if(!reset_n) begin
   phase<=IDLE;error<=0;cursor_index<=0;cursor_day<=69'sd0-69'sd15055671;
   direction<=0;next_index<=0;gap_index<=0;
  end else case(phase)
   IDLE: if(req_valid) begin
    error<=0;direction<=forward;
    if((forward && cursor_index==LIMIT) || (!forward && cursor_index==-LIMIT)) begin
     error<=1;phase<=FINISH;
    end else begin
     next_index<=forward?cursor_index+64'sd1:cursor_index-64'sd1;
     if(forward)
      gap_index<=cursor_index<0?cursor_index:cursor_index+64'sd1;
     else
      gap_index<=cursor_index>0?cursor_index:cursor_index-64'sd1;
     phase<=S_REQ;
    end
   end
   S_REQ: if(sr) phase<=S_WAIT;
   S_WAIT: if(sd) phase<=C_REQ;
   C_REQ: if(cr) phase<=C_WAIT;
   C_WAIT: if(cd) begin
    if(ce || rank<1 || rank>922) error<=1;
    else begin
     cursor_index<=next_index;
     cursor_day<=direction?cursor_day+gap_wide:cursor_day-gap_wide;
    end
    phase<=FINISH;
   end
   FINISH: phase<=IDLE;
   default: begin error<=1;phase<=FINISH;end
  endcase
 end
endmodule
