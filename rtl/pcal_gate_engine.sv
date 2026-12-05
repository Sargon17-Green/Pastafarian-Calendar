// Production Stage1 owner B: bounded deterministic gate index lookup.
// Computes each gap from the actual Sauce and Choice engines; no host data.
// Cache covers a contiguous interval around G(0), reset invalidates it.
// Valid output only on done && !error. No synthesis/timing qualification.
module pcal_gate_engine (
    input logic clk, reset_n, req_valid,
    output logic req_ready,
    input logic signed [31:0] gate_index,
    output logic done, error,
    output logic signed [63:0] gate_day
);
    localparam integer CAP=1400;
    localparam logic signed [63:0] F=-64'sd15055671;
    typedef enum logic [2:0] {IDLE,S_START,S_WAIT,C_START,C_WAIT,FINISH} phase_t;
    phase_t phase;
    integer lo,hi,wanted,step;
    logic positive;
    logic signed [63:0] dates [0:2*CAP];
    logic signed [63:0] sauce_target,new_day,gap;
    logic sr,sd,cr,cd,ce;
    logic [761:0] bowls;
    logic [17:0] order;
    logic [32767:0] rank;
    assign req_ready=phase==IDLE;
    assign done=phase==FINISH;
    assign sauce_target=F+64'(step);
    pcal_sauce_engine sauce(.clk(clk),.reset_n(reset_n),
        .req_valid(phase==S_START),.req_ready(sr),
        .calculation_day(F),.target_day(sauce_target),
        .done(sd),.bowls_packed(bowls),.order_packed(order));
    pcal_choice_engine choice(.clk(clk),.reset_n(reset_n),
        .req_valid(phase==C_START),.req_ready(cr),
        .bowls_packed(bowls),.order_packed(order),.bowl(3'd1),
        .label_z(32'd1),.choice_count(32768'd922),
        .done(cd),.error(ce),.choice_rank(rank));
    always @(posedge clk or negedge reset_n) begin
        if(!reset_n) begin
            phase<=IDLE; lo<=0; hi<=0; dates[CAP]<=F;
            wanted<=0; step<=0; positive<=0; gate_day<='0; error<=0;
        end else case(phase)
            IDLE: if(req_valid) begin
                gate_day<='0; error<=0;
                if(gate_index < -CAP || gate_index > CAP) begin
                    error<=1; phase<=FINISH;
                end else if(gate_index>=lo && gate_index<=hi) begin
                    gate_day<=dates[gate_index+CAP]; phase<=FINISH;
                end else begin
                    wanted<=gate_index;
                    positive<=gate_index>hi;
                    step<=(gate_index>hi)?hi+1:lo-1;
                    phase<=S_START;
                end
            end
            S_START: if(sr) phase<=S_WAIT;
            S_WAIT: if(sd) phase<=C_START;
            C_START: if(cr) phase<=C_WAIT;
            C_WAIT: if(cd) begin
                if(ce || rank<1 || rank>922 || step < -CAP || step > CAP ||
                   (positive && step!=hi+1) || (!positive && step!=lo-1)) begin
                    error<=1; gate_day<='0; phase<=FINISH;
                end else begin
                    gap=64'sd41+$signed({1'b0,rank[9:0]});
                    if(positive) new_day=dates[step-1+CAP]+gap;
                    else new_day=dates[step+1+CAP]-gap;
                    dates[step+CAP]<=new_day;
                    if(positive) hi<=step; else lo<=step;
                    if(step==wanted) begin gate_day<=new_day; phase<=FINISH; end
                    else begin step<=positive?step+1:step-1; phase<=S_START; end
                end
            end
            FINISH: phase<=IDLE;
            default: begin phase<=FINISH; error<=1; gate_day<='0; end
        endcase
    end
endmodule
