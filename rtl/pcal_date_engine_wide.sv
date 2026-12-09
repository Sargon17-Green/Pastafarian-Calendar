// Production date engine-imi ukioq, cutlet, ullut, qaammat aamma qaammatip ullua ataatsimut naatsorsorneqassapput.
// Misilitsissutitut module, oracle imaluunniit host-ip tunniussai ullorsiutitigut paasissutissat atorneqanngillat.
// Reset-imi external memory-p response utaqqisut tamaasa unitsittariaqarpai.
// done/date_valid iluatsinnermi cycle ataatsimut pulse-upput; error reset-imut tikillugu sticky-uvoq.
// Transaction ataasiinnaq piffissami ataatsimi ingerlanneqassaaq; input-it tiguneqarneranni tiguneqassapput.
`default_nettype none
module pcal_date_engine_wide(
 input logic clk,reset_n,req_valid,
 output logic req_ready,
 input logic signed [63:0] creation_day,target_day,
 input logic [63:0] base_addr,
 output logic done,error,date_valid,
 output logic signed [63:0] year_number,
 output logic [4:0] cutlet_canonical_index,
 output logic [12:0] day_in_cutlet,
 output logic [5:0] month_canonical_index,
 output logic [12:0] day_in_month,
 output logic mem_flush,
 output logic mem_write_valid,
 input logic mem_write_ready,
 output logic [63:0] mem_write_addr,
 output logic [32767:0] mem_write_data,
 output logic mem_read_valid,
 input logic mem_read_ready,
 output logic [63:0] mem_read_addr,
 input logic mem_response_valid,
 output logic mem_response_ready,
 input logic [32767:0] mem_response_data,
 input logic mem_response_error
);
 typedef enum logic [3:0] {
  IDLE,BUILD_START,BUILD_WAIT,RANK_START,RANK_WAIT,
  LEX_START,LEX_WAIT,DONE,FAILED
 } state_t;
 state_t state;
 logic signed [63:0] c_hold,t_hold;
 logic [63:0] base_hold;
 logic signed [63:0] py;
 logic signed [68:0] po,pc;
 logic [4:0] pcut_count,pcut_name;
 logic [12:0] pcut_day;
 logic [220:0] pcut_ends;
 logic [84:0] pcut_names;
 logic [5:0] pm;
 logic [328:0] plengths;
 logic [281:0] pnames;
 logic [32767:0] proot,rank_out,rank_hold;
 logic [12:0] pos_hold;
 logic signed [69:0] position_wide,span_wide;
 logic pipeline_ready,pipeline_done,pipeline_error,table_valid;
 logic rank_ready,rank_done,rank_error,lex_ready,lex_done,lex_error;
 logic lookup_valid,lookup_ready,result_valid,result_ready,result_error;
 logic [5:0] lookup_row,lex_ordinal;
 logic [12:0] lookup_index,lex_day;
 logic [32767:0] result_data;
 logic [5:0] selected_name;
 logic [6:0] selected_length;
 always_comb begin
  selected_name=0;selected_length=0;
  if(lex_ordinal>=1 && lex_ordinal<=47) begin
   selected_name=pnames[(int'(lex_ordinal)-1)*6+:6];
   selected_length=plengths[(int'(lex_ordinal)-1)*7+:7];
  end
 end
 assign position_wide=$signed({{6{t_hold[63]}},t_hold})-$signed({po[68],po});
 assign span_wide=$signed({pc[68],pc})-$signed({po[68],po});
 assign req_ready=reset_n && state==IDLE && pipeline_ready && rank_ready && lex_ready;
 assign done=reset_n && state==DONE;
 assign date_valid=done;
 assign error=reset_n && state==FAILED;

 pcal_month_h_table_pipeline_wide pipeline(
  .clk(clk),.reset_n(reset_n),
  .req_valid(state==BUILD_START),.req_ready(pipeline_ready),
  .creation_day(c_hold),.target_day(t_hold),.base_addr(base_hold),
  .done(pipeline_done),.error(pipeline_error),
  .year_number(py),.opening_day(po),.closing_day(pc),
  .cut_count(pcut_count),.cut_name(pcut_name),.cut_day(pcut_day),
  .cut_ends_packed(pcut_ends),.cut_names_packed(pcut_names),
  .month_count(pm),.month_lengths_packed(plengths),.month_names_packed(pnames),
  .table_valid(table_valid),.table_root(proot),.mem_flush(mem_flush),
  .mem_write_valid(mem_write_valid),.mem_write_ready(mem_write_ready),
  .mem_write_addr(mem_write_addr),.mem_write_data(mem_write_data),
  .lookup_valid(lookup_valid),.lookup_ready(lookup_ready),
  .lookup_row(lookup_row),.lookup_index(lookup_index),
  .mem_read_valid(mem_read_valid),.mem_read_ready(mem_read_ready),
  .mem_read_addr(mem_read_addr),.mem_response_valid(mem_response_valid),
  .mem_response_ready(mem_response_ready),.mem_response_data(mem_response_data),
  .mem_response_error(mem_response_error),.result_valid(result_valid),
  .result_ready(result_ready),.result_data(result_data),.result_error(result_error)
 );
 pcal_weave_rank_engine_wide rank_unit(
  .clk(clk),.reset_n(reset_n),.req_valid(state==RANK_START),
  .req_ready(rank_ready),.calculation_day(c_hold),.first_day(po+69'sd1),
  .choice_count(proot),.done(rank_done),.error(rank_error),.rank(rank_out)
 );
 pcal_weave_lex_engine lex_unit(
  .clk(clk),.reset_n(reset_n),.req_valid(state==LEX_START),
  .req_ready(lex_ready),.month_count(pm),.month_lengths_packed(plengths),
  .root_value(proot),.rank_value_in(rank_hold),.target_position(pos_hold),
  .done(lex_done),.error(lex_error),.month_ordinal(lex_ordinal),
  .day_in_month(lex_day),.lookup_valid(lookup_valid),.lookup_ready(lookup_ready),
  .lookup_row(lookup_row),.lookup_index(lookup_index),
  .result_valid(result_valid),.result_ready(result_ready),
  .result_data(result_data),.result_error(result_error)
 );
 always_ff @(posedge clk or negedge reset_n) begin
  if(!reset_n) begin
   state<=IDLE;c_hold<=0;t_hold<=0;base_hold<=0;pos_hold<=0;rank_hold<=0;
   year_number<=0;cutlet_canonical_index<=0;day_in_cutlet<=0;
   month_canonical_index<=0;day_in_month<=0;
  end else case(state)
   IDLE: if(req_valid && req_ready) begin
    c_hold<=creation_day;t_hold<=target_day;base_hold<=base_addr;
    pos_hold<=0;rank_hold<=0;
    year_number<=0;cutlet_canonical_index<=0;day_in_cutlet<=0;
    month_canonical_index<=0;day_in_month<=0;
    if(base_addr[11:0]!=0) state<=FAILED;
    else state<=BUILD_START;
   end
   BUILD_START: if(pipeline_ready) state<=BUILD_WAIT;
   BUILD_WAIT: if(pipeline_error) state<=FAILED;
   else if(pipeline_done) begin
    if(!table_valid || proot=='0 || pm<1 || pm>47 ||
       span_wide<70'sd1 || span_wide>70'sd5778 ||
       position_wide<70'sd1 || position_wide>span_wide ||
       pcut_count<1 || pcut_count>17 || pcut_name<1 || pcut_name>17 ||
       pcut_day<1 || $signed({57'b0,pcut_day})>span_wide)
     state<=FAILED;
    else begin pos_hold<=position_wide[12:0];state<=RANK_START;end
   end
   RANK_START: if(!table_valid) state<=FAILED;
    else if(rank_ready) state<=RANK_WAIT;
   RANK_WAIT: if(rank_error || !table_valid) state<=FAILED;
    else if(rank_done) begin
     if(rank_out=='0 || rank_out>proot) state<=FAILED;
     else begin rank_hold<=rank_out;state<=LEX_START;end
    end
   LEX_START: if(!table_valid) state<=FAILED;
    else if(lex_ready) state<=LEX_WAIT;
   LEX_WAIT: if(lex_error || !table_valid) state<=FAILED;
    else if(lex_done) begin
     if(lex_ordinal<1 || lex_ordinal>pm || selected_name<1 ||
        selected_name>47 || lex_day<1 || lex_day>{6'b0,selected_length})
      state<=FAILED;
     else begin
      year_number<=py;cutlet_canonical_index<=pcut_name;day_in_cutlet<=pcut_day;
      month_canonical_index<=selected_name;day_in_month<=lex_day;state<=DONE;
     end
    end
   DONE: state<=IDLE;
   FAILED: state<=FAILED;
   default: state<=FAILED;
  endcase
 end
endmodule
`default_nettype wire
