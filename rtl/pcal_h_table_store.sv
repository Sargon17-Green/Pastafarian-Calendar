`default_nettype none
// Record-level storage adapter. A write handshake commits one entire 4096-byte
// record (bit 7:0 at byte address +0); memory must flush outstanding reads on reset.
// No physical bus/DRAM controller is implied. A failed build requires reset.
module pcal_h_table_store(
 input logic clk,reset_n,
 input logic start_valid, output logic start_ready,
 input logic [5:0] month_count, input logic [328:0] month_lengths_packed,
 input logic [63:0] base_addr,
 input logic record_valid, output logic record_ready,
 input logic [5:0] record_row, input logic [12:0] record_index,
 input logic [32767:0] record_value,
 input logic build_done,build_error, input logic [32767:0] build_root,
 output logic table_valid, error,
 output logic mem_write_valid, input logic mem_write_ready,
 output logic [63:0] mem_write_addr, output logic [32767:0] mem_write_data,
 input logic lookup_valid, output logic lookup_ready,
 input logic [5:0] lookup_row, input logic [12:0] lookup_index,
 output logic mem_read_valid, input logic mem_read_ready,
 output logic [63:0] mem_read_addr,
 input logic mem_response_valid, output logic mem_response_ready,
 input logic [32767:0] mem_response_data, input logic mem_response_error,
 output logic result_valid, input logic result_ready,
 output logic [32767:0] result_data, output logic result_error
);
 typedef enum logic [3:0] {IDLE,SCAN,WRITE,WAIT_DONE,READY,READ_REQ,READ_WAIT,RESULT,FAILED} state_t;
 state_t state;
 logic [328:0] lengths;
 logic [63:0] base,total_records,committed;
 logic [5:0] m,j,expected_row;
 logic [12:0] expected_index,total_days;
 logic [12:0] caps[1:47];
 logic [63:0] prefix[1:47];
 logic [32767:0] last_value;
 logic [6:0] length_v;
 logic [63:0] days_v,cap_v,records_v;
 logic match_record;
 assign start_ready=state==IDLE || state==READY;
 assign lookup_ready=state==READY && !start_valid;
 assign match_record=record_row==expected_row && record_index==expected_index && record_value!=0;
 assign mem_write_valid=state==WRITE && record_valid && match_record && !build_error && !build_done;
 assign record_ready=mem_write_valid && mem_write_ready;
 assign mem_write_addr=base+(committed<<12);
 assign mem_write_data=record_value;
 assign mem_read_valid=state==READ_REQ;
 assign mem_response_ready=state==READ_WAIT;
 assign result_valid=state==RESULT;
 assign length_v=lengths[(j-1)*7+:7];
 assign days_v={51'b0,total_days}+length_v;
 assign cap_v=days_v-j;
 assign records_v=total_records+cap_v+1;
 task automatic fail;
  begin state<=FAILED;table_valid<=0;error<=1;end
 endtask
 always_ff @(posedge clk or negedge reset_n) begin
  if(!reset_n) begin
   state<=IDLE;table_valid<=0;error<=0;lengths<=0;base<=0;m<=0;j<=1;
   total_records<=0;committed<=0;total_days<=0;expected_row<=0;expected_index<=0;
   last_value<=0;mem_read_addr<=0;result_data<=0;result_error<=0;
  end else case(state)
   IDLE,READY: begin
    if(start_valid) begin
     table_valid<=0;error<=0;lengths<=month_lengths_packed;base<=base_addr;m<=month_count;
     j<=1;total_records<=0;committed<=0;total_days<=0;expected_index<=0;last_value<=0;
     if(month_count<1 || month_count>47) fail();else state<=SCAN;
    end else if(state==READY && lookup_valid) begin
     result_data<=0;result_error<=0;
     if(lookup_row<1 || lookup_row>m) begin result_error<=1;state<=RESULT;end
     else if(lookup_index>caps[lookup_row]) begin result_error<=1;state<=RESULT;end
     else begin
      mem_read_addr<=base+((total_records-prefix[lookup_row]+{51'b0,lookup_index})<<12);
      state<=READ_REQ;
     end
    end
   end
   SCAN: begin
    if(build_error || build_done || length_v<4 || length_v>123 || days_v>5778 || records_v>137660) fail();
    else begin
     total_days<=13'(days_v);caps[j]<=13'(cap_v);prefix[j]<=records_v;total_records<=records_v;
     if(j==m) begin
      if(base>64'hffff_ffff_ffff_ffff-((records_v<<12)-1)) fail();
      else begin expected_row<=m;expected_index<=0;state<=WRITE;end
     end else j<=j+1'b1;
    end
   end
   WRITE: begin
    if(build_error || build_done || (record_valid && !match_record)) fail();
    else if(record_ready) begin
     committed<=committed+1;last_value<=record_value;
     if(expected_index==caps[expected_row]) begin
      if(expected_row==1) state<=WAIT_DONE;
      else begin expected_row<=expected_row-1'b1;expected_index<=0;end
     end else expected_index<=expected_index+1'b1;
    end
   end
   WAIT_DONE: begin
    if(build_error || record_valid) fail();
    else if(build_done) begin
     if(committed!=total_records || last_value!=build_root || build_root==0) fail();
     else begin table_valid<=1;state<=READY;end
    end
   end
   READ_REQ: if(mem_read_ready) state<=READ_WAIT;
   READ_WAIT: if(mem_response_valid) begin
    result_error<=mem_response_error;
    result_data<=mem_response_error ? '0 : mem_response_data;
    state<=RESULT;
   end
   RESULT: if(result_ready) state<=READY;
   FAILED: begin table_valid<=0;error<=1;end
   default: fail();
  endcase
 end
endmodule
`default_nettype wire
