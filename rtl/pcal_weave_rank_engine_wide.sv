// Weave-rank production stage: Choice(bowl=4, seal=32, count=H-root) Sauce(c, first_day) atorlugu.
// first_day tassaavoq ukiup opening_day + 1; target t atorneqanngilaq.
`default_nettype none
module pcal_weave_rank_engine_wide(
 input logic clk,reset_n,req_valid,
 output logic req_ready,
 input logic signed [63:0] calculation_day,
 input logic signed [68:0] first_day,
 input logic [32767:0] choice_count,
 output logic done,error,
 output logic [32767:0] rank
);
 typedef enum logic [2:0] {
  IDLE,SAUCE_START,SAUCE_WAIT,CHOICE_START,CHOICE_WAIT,DONE,FAILED
 } state_t;
 state_t state;
 logic signed [68:0] calculation_hold,first_day_hold,calculation_day_wide;
 logic [32767:0] count_hold,choice_rank;
 logic [761:0] bowls_packed;
 logic [17:0] order_packed;
 logic sauce_req_ready,sauce_req_valid,sauce_done;
 logic choice_req_ready,choice_req_valid,choice_done,choice_error;

 assign calculation_day_wide={{5{calculation_day[63]}},calculation_day};
 assign req_ready=(state==IDLE) && sauce_req_ready && choice_req_ready;
 assign done=(state==DONE);
 assign error=(state==FAILED);
 assign rank=(state==DONE) ? choice_rank : '0;
 assign sauce_req_valid=(state==SAUCE_START) && sauce_req_ready;
 assign choice_req_valid=(state==CHOICE_START) && choice_req_ready;

 pcal_sauce_engine_wide sauce_unit(
  .clk(clk),.reset_n(reset_n),.req_valid(sauce_req_valid),
  .req_ready(sauce_req_ready),.calculation_day(calculation_hold),
  .target_day(first_day_hold),.done(sauce_done),
  .bowls_packed(bowls_packed),.order_packed(order_packed)
 );

 pcal_choice_engine choice_unit(
  .clk(clk),.reset_n(reset_n),.req_valid(choice_req_valid),
  .req_ready(choice_req_ready),.bowl(3'd4),.label_z(32'd32),
  .choice_count(count_hold),.bowls_packed(bowls_packed),
  .order_packed(order_packed),.done(choice_done),.error(choice_error),
  .choice_rank(choice_rank)
 );

 always_ff @(posedge clk or negedge reset_n) begin
  if(!reset_n) begin
   state<=IDLE;calculation_hold<=0;first_day_hold<=0;count_hold<=0;
  end else case(state)
   IDLE: if(req_valid && req_ready) begin
    if(choice_count=='0) state<=FAILED;
    else begin
     calculation_hold<=calculation_day_wide;first_day_hold<=first_day;
     count_hold<=choice_count;state<=SAUCE_START;
    end
   end
   SAUCE_START: if(sauce_req_ready) state<=SAUCE_WAIT;
   SAUCE_WAIT: if(sauce_done) state<=CHOICE_START;
   CHOICE_START: if(choice_req_ready) state<=CHOICE_WAIT;
   CHOICE_WAIT: if(choice_done) begin
    if(choice_error) state<=FAILED;
    else state<=DONE;
   end
   DONE: state<=IDLE;
   FAILED: state<=FAILED;
   default: state<=FAILED;
  endcase
 end
endmodule
`default_nettype wire
