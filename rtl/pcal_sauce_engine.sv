// Production component, owner alternative B (2026-12-05).
// Computes Sauce state from captured signed day inputs. Not a full date converter.
// Arithmetic adapted from native QA geometry blob 5c0cd3ff59e658285164fc243f47ec92270870eb;
// no expected values, oracle imports, host files, or testbench dependencies.
// One stone/stir/post-stir row per clock; not ASIC timing/synthesis qualified.
module pcal_sauce_engine (
    input logic clk, reset_n, req_valid,
    output logic req_ready,
    input logic signed [63:0] calculation_day, target_day,
    output logic done,
    output logic [761:0] bowls_packed,
    output logic [17:0] order_packed
);
    localparam logic signed [383:0] MODULUS =
        (384'sd1 << 127) - 384'sd1;
    logic signed [383:0] stones [1:46][0:4];
    logic signed [383:0] drops [-6:46];
    logic signed [383:0] bowls [1:6];
    logic signed [383:0] old_bowls [1:6];
    logic signed [383:0] new_bowls [1:6];
    logic signed [383:0] pour [1:3];
    logic signed [383:0] cnt_c,cnt_t,distance_count,sum_days,direction;
    logic signed [383:0] x,sr,u,sum_bowls,d;
    integer order [0:5];
    integer order_at46 [0:5];
    integer prime_bowl [1:6];
    integer a [1:11], bcoef [1:11], ccoef [1:11], dcoef [1:11];
    integer rank;
    integer i,j,k,r,q,b,p,n,stone_idx;

    function automatic logic signed [383:0] saved(
        input logic signed [383:0] value
    );
        logic signed [383:0] rem;
        begin
            rem = (value - 384'sd1) % MODULUS;
            if (rem < 0) rem = rem + MODULUS;
            saved = rem + 384'sd1;
        end
    endfunction

    task automatic lex_order(input integer ordinal);
        integer idx_local, remainder_local, row,col, available [0:5];
        integer factorials [0:5];
        begin
            factorials[0]=120; factorials[1]=24; factorials[2]=6;
            factorials[3]=2; factorials[4]=1; factorials[5]=1;
            for (row=0;row<6;row=row+1) available[row]=row+1;
            remainder_local=ordinal-1;
            for (row=0;row<6;row=row+1) begin
                idx_local=remainder_local/factorials[row];
                remainder_local=remainder_local%factorials[row];
                order[row]=available[idx_local];
                for(col=idx_local;col<5-row;col=col+1)
                    available[col]=available[col+1];
            end
        end
    endtask


    localparam logic signed [383:0] FOUNDATION = -384'sd15055671;
    typedef enum logic [2:0] {IDLE, STONES, HIDDEN, INIT_BOWLS, STIR,
                              POST_STIR, PUBLISH, FINISH} phase_t;
    phase_t phase;
    integer step;
    logic signed [383:0] cwide,twide,delta;
    assign req_ready=(phase==IDLE);
    assign done=(phase==FINISH);
    function automatic logic signed [383:0] day_count(input logic signed [383:0] day_value);
        if(day_value<FOUNDATION) day_count=(FOUNDATION-day_value)*384'sd2;
        else day_count=(day_value-FOUNDATION)*384'sd2+384'sd1;
    endfunction
    // Blocking assignments are private intermediate state within one clocked process.
    // Every array element is initialized before use after a new handshake.
    always @(posedge clk or negedge reset_n) begin
        if(!reset_n) begin
            phase<=IDLE; step<=0; bowls_packed<='0; order_packed<='0;
        end else case(phase)
            IDLE: if(req_valid) begin
                cwide={{320{calculation_day[63]}},calculation_day};
                twide={{320{target_day[63]}},target_day};
                // No result from the preceding request is exposed while busy.
                bowls_packed<='0; order_packed<='0;
                cnt_c=day_count(cwide); cnt_t=day_count(twide);
                delta=twide-cwide;
                distance_count=(delta<0?-delta:delta)+384'sd1;
                sum_days=cnt_c+cnt_t;
                direction=(delta<0)?384'sd1:(delta==0)?384'sd2:384'sd3;
        // The stone snapshot is immutable for each new row.
        stones[1][0]=384'sd17; stones[1][1]=384'sd29;
        stones[1][2]=384'sd43; stones[1][3]=384'sd71;
        stones[1][4]=384'sd101;

                step<=2; phase<=STONES;
            end
            STONES: begin
                i=step;
            stones[i][0]=saved(stones[i-1][0]*stones[i-1][0]
                               +384'sd3*stones[i-1][1]+i);
            stones[i][1]=saved(stones[i-1][1]*stones[i-1][1]
                               +384'sd5*stones[i-1][2]+stones[i-1][0]);
            stones[i][2]=saved(stones[i-1][2]*stones[i-1][2]
                               +384'sd7*stones[i-1][3]+stones[i-1][1]);
            stones[i][3]=saved(stones[i-1][3]*stones[i-1][3]
                               +384'sd11*stones[i-1][4]+stones[i-1][2]);
            stones[i][4]=saved(stones[i-1][4]*stones[i-1][4]
                               +384'sd13*stones[i-1][0]+stones[i-1][3]);

                if(step==46) phase<=HIDDEN;
                else step<=step+1;
            end
            HIDDEN: begin
        for(k=1;k<=7;k=k+1) begin
            x=cnt_c+(2*k+1)*cnt_t+(3*k+1)*distance_count
                +(4*k+2)*sum_days+(4*k+4)*direction;
            for(j=0;j<5;j=j+1) x=x+stones[k][j];
            x=saved(x);
            for(r=1;r<=7;r=r+1) begin
                stone_idx=(r-1)%5;
                x=saved(x*x+384'sd3*x+stones[k][stone_idx]+r);
            end
            drops[1-k]=x;
        end

                phase<=INIT_BOWLS;
            end
            INIT_BOWLS: begin
        a[1]=3; a[2]=5; a[3]=7; a[4]=11; a[5]=13;
        a[6]=17; a[7]=19; a[8]=23; a[9]=29; a[10]=31;a[11]=37;
        bcoef[1]=5;bcoef[2]=7;bcoef[3]=11;bcoef[4]=13;bcoef[5]=17;
        bcoef[6]=19;bcoef[7]=23;bcoef[8]=29;bcoef[9]=31;
        bcoef[10]=37;bcoef[11]=41;
        ccoef[1]=7;ccoef[2]=11;ccoef[3]=13;ccoef[4]=17;
        ccoef[5]=19;ccoef[6]=23;ccoef[7]=29;ccoef[8]=31;
        ccoef[9]=37;ccoef[10]=41;ccoef[11]=43;
        dcoef[1]=11;dcoef[2]=13;dcoef[3]=17;dcoef[4]=19;
        dcoef[5]=23;dcoef[6]=29;dcoef[7]=31;dcoef[8]=37;
        dcoef[9]=41;dcoef[10]=43;dcoef[11]=47;

        prime_bowl[1]=17;prime_bowl[2]=19;prime_bowl[3]=23;
        prime_bowl[4]=29;prime_bowl[5]=31;prime_bowl[6]=37;
        for(b=1;b<=6;b=b+1) begin
            x=cnt_c+b*cnt_t+distance_count+sum_days+direction
               +prime_bowl[b]*prime_bowl[b];
            bowls[b]=saved(x*x+b);
        end


                step<=1; phase<=STIR;
            end
            STIR: begin
                i=step;
            d=saved(stones[i][0]*cnt_c+stones[i][1]*cnt_t
               +stones[i][2]*distance_count+stones[i][3]*sum_days
               +stones[i][4]*direction+drops[i-1]
               +384'sd3*drops[i-3]+384'sd5*drops[i-7]+i);
            x=d;
            for(r=1;r<=11;r=r+1) begin
                stone_idx=(r-1)%5;
                x=saved(x*x+a[r]*x+bcoef[r]*drops[i-1]
                        +ccoef[r]*drops[i-3]+dcoef[r]*drops[i-7]
                        +stones[i][stone_idx]);
            end
            drops[i]=x;
            rank=1+int'((x-384'sd1)%384'sd720);
            lex_order(rank);
            for(b=1;b<=6;b=b+1) old_bowls[b]=bowls[b];
            pour[1]=saved(x*x+stones[i][0]*old_bowls[order[0]]+3*i);
            pour[2]=saved(x*x+stones[i][1]*old_bowls[order[1]]+5*i);
            pour[3]=saved(x*x+stones[i][2]*old_bowls[order[2]]+7*i);
            for(q=1;q<=6;q=q+1) begin
                b=order[q-1];
                p=order[(q+4)%6];
                n=order[q%6];
                stone_idx=(q-1)%5;
                u=old_bowls[b]+384'sd2*old_bowls[p]
                  +384'sd3*old_bowls[n]+x+stones[i][stone_idx];
                if(q<=3) u=u+pour[q];
                new_bowls[b]=saved(u*u+384'sd5*old_bowls[p]
                                   *old_bowls[n]+i*q);
            end
            for(b=1;b<=6;b=b+1) bowls[b]=new_bowls[b];
            if(i==46)
                for(q=0;q<6;q=q+1) order_at46[q]=order[q];

                if(step==46) begin step<=1; phase<=POST_STIR; end
                else step<=step+1;
            end
            POST_STIR: begin
                r=step;
            sum_bowls=384'sd0;
            for(b=1;b<=6;b=b+1) begin
                old_bowls[b]=bowls[b];
                sum_bowls=sum_bowls+old_bowls[b];
            end
            sr=saved(sum_bowls+149*r);
            rank=1+int'((sr-384'sd1)%384'sd720);
            lex_order(rank);
            for(q=1;q<=6;q=q+1) begin
                b=order[q-1];
                p=order[(q+4)%6];
                n=order[q%6];
                u=old_bowls[b]+384'sd3*old_bowls[p]
                  +384'sd5*old_bowls[n]+sr+r+q*q;
                new_bowls[b]=saved(u*u+384'sd7*old_bowls[p]
                                   *old_bowls[n]);
            end
            for(b=1;b<=6;b=b+1) bowls[b]=new_bowls[b];

                if(step==12) phase<=PUBLISH;
                else step<=step+1;
            end
            PUBLISH: begin
                for(b=1;b<=6;b=b+1) bowls_packed[(b-1)*127+:127]<=bowls[b][126:0];
                for(q=0;q<6;q=q+1) order_packed[q*3+:3]<=order_at46[q][2:0];
                phase<=FINISH;
            end
            FINISH: phase<=IDLE;
            default: phase<=IDLE;
        endcase
    end
endmodule
