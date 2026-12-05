// Stage1 owner B: production exact one-based small/wide choice.
// Consumes the actual packed Sauce state. No fixtures or QA imports.
// Bounded to 253 base-M digits (32131 bits); no wide division operator.
// req_valid/req_ready capture; done is one cycle, result valid only if !error.
module pcal_choice_engine (
    input logic clk, reset_n, req_valid,
    output logic req_ready,
    input logic [761:0] bowls_packed,
    input logic [17:0] order_packed,
    input logic [2:0] bowl,
    input logic [31:0] label_z,
    input logic [32767:0] choice_count,
    output logic done, error,
    output logic [32767:0] choice_rank
);
    localparam integer W=32768;
    localparam logic signed [383:0] M=(384'sd1<<127)-384'sd1;
    typedef enum logic [2:0] {IDLE, DOMAIN, WORD, REDUCE, RESULT, FINISH} phase_t;
    phase_t phase;
    logic [W-1:0] n, domain, word_value, rem_domain, rem_word;
    logic [W:0] tmp_domain,tmp_word;
    logic signed [383:0] q[1:6], a, z, x, digit;
    logic forward_step;
    integer order[0:5], seen, pos, i, successor, digits, j, bit_index;
    logic valid_state;
    assign req_ready=(phase==IDLE);
    assign done=(phase==FINISH);
    function automatic logic signed [383:0] saved(input logic signed [383:0] v);
        logic signed [383:0] r;
        begin
            r=(v-384'sd1)%M;
            if(r<0) r=r+M;
            saved=r+384'sd1;
        end
    endfunction
    always @(posedge clk or negedge reset_n) begin
        if(!reset_n) begin
            phase<=IDLE; error<=0; choice_rank<='0;
        end else case(phase)
            IDLE: if(req_valid) begin
                error<=0; choice_rank<='0;
                valid_state=1; seen=0; pos=-1;
                for(i=1;i<=6;i=i+1) begin
                    q[i]={257'b0,bowls_packed[(i-1)*127+:127]};
                    if(q[i]==0) valid_state=0;
                end
                for(i=0;i<6;i=i+1) begin
                    order[i]=int'(order_packed[i*3+:3]);
                    if(order[i]<1 || order[i]>6) valid_state=0;
                    else begin
                        if((seen & (1<<order[i]))!=0) valid_state=0;
                        seen=seen | (1<<order[i]);
                    end
                    if(order[i]==int'(bowl)) pos=i;
                end
                if(!valid_state || pos<0 || bowl<1 || bowl>6 ||
                   choice_count==0 || choice_count[32767:32131]!=0) begin
                    error<=1; phase<=FINISH;
                end else begin
                    successor=order[(pos+1)%6];
                    z={352'b0,label_z};
                    x=q[bowl]+z+384'sd181;
                    a=saved(x*x+384'sd179*q[successor]+z);
                    x=a+z+384'sd194;
                    x=saved(x*x+384'sd193*a+384'sd197*q[6]);
                    forward_step=x[0];
                    n<=choice_count; domain<={{(W-127){1'b0}},{127{1'b1}}};
                    digits<=1; phase<=DOMAIN;
                end
            end
            DOMAIN: begin
                if(domain>=n) begin
                    word_value<='0; j<=digits-1; phase<=WORD;
                end else if(digits==253) begin
                    error<=1; phase<=FINISH;
                end else begin
                    domain<=(domain<<127)-domain; digits<=digits+1;
                end
            end
            WORD: begin
                if(j==0) digit=a;
                else if(forward_step) digit=saved(a+384'(j))-384'sd1;
                else digit=saved(a-384'(j))-384'sd1;
                word_value<=((word_value<<127)-word_value)+{{(W-127){1'b0}},digit[126:0]};
                if(j==0) begin
                    rem_domain<='0; rem_word<='0; bit_index<=127*digits-1; phase<=REDUCE;
                end else j<=j-1;
            end
            REDUCE: begin
                // Binary remainder, both operands in parallel; one bit per cycle.
                tmp_domain={rem_domain,domain[bit_index]};
                tmp_word={rem_word,word_value[bit_index]};
                if(tmp_domain>={1'b0,n}) tmp_domain=tmp_domain-{1'b0,n};
                if(tmp_word>={1'b0,n}) tmp_word=tmp_word-{1'b0,n};
                rem_domain<=tmp_domain[W-1:0]; rem_word<=tmp_word[W-1:0];
                if(bit_index==0) phase<=RESULT;
                else bit_index<=bit_index-1;
            end
            RESULT: begin
                if(word_value>domain-rem_domain) choice_rank<=forward_step?{{(W-1){1'b0}},1'b1}:n;
                else choice_rank<=(rem_word==0)?n:rem_word;
                phase<=FINISH;
            end
            FINISH: phase<=IDLE;
            default: begin error<=1; choice_rank<='0; phase<=FINISH; end
        endcase
    end
endmodule
