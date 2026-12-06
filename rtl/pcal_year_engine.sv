// Stage1 owner B: bounded production year selection, using actual Gate/Sauce/Choice.
// The caller must check done && !error. Bounds are explicit, not an unrestricted calendar claim.
module pcal_year_engine(
    input logic clk,reset_n,req_valid,
    output logic req_ready,
    input logic signed [63:0] creation_day,target_day,
    output logic done,error,
    output logic signed [31:0] year_number,opening_index,closing_index,
    output logic signed [63:0] opening_day,closing_day
);
    localparam integer CAP=1400, MAXLEN=5778;
    localparam logic signed [63:0] F=-64'sd15055671;
    typedef enum logic [4:0] {IDLE,G_REQ,G_WAIT,FIND_LOW,FIND_IX,CLEAR,
      ENUM_INIT,ENUM_PAIR,S_REQ,S_WAIT,C_REQ,C_WAIT,LENGTH,PICK_INIT,
      PICK_PAIR,CHECK,EXT_COUNT,FINISH} phase_t;
    phase_t phase;
    logic signed [63:0] c,t,lower,upper,sauce_t;
    logic signed [63:0] g[0:2*CAP];
    integer hist[0:MAXLEN];
    integer lo,hi,gi,low,ix,a,b,aa,bb,y,len,total,left,ext;
    integer seal;
    logic negative,gr,gd,ge,sr,sd,cr,cd,ce;
    logic signed [63:0] gate_value;
    logic [761:0] bowls;
    logic [17:0] order;
    logic [32767:0] rank;
    assign req_ready=(phase==IDLE);
    assign done=(phase==FINISH);
    pcal_gate_engine gate_unit(.clk(clk),.reset_n(reset_n),
      .req_valid(phase==G_REQ),.req_ready(gr),.gate_index(gi),
      .done(gd),.error(ge),.gate_day(gate_value));
    pcal_sauce_engine sauce(.clk(clk),.reset_n(reset_n),
      .req_valid(phase==S_REQ),.req_ready(sr),.calculation_day(c),
      .target_day(sauce_t),.done(sd),.bowls_packed(bowls),.order_packed(order));
    pcal_choice_engine choice(.clk(clk),.reset_n(reset_n),
      .req_valid(phase==C_REQ),.req_ready(cr),.bowls_packed(bowls),
      .order_packed(order),.bowl(3'd1),.label_z(32'(seal)),
      .choice_count(32768'(total)),.done(cd),.error(ce),.choice_rank(rank));
    task automatic fail;
      begin error<=1; phase<=FINISH; end
    endtask
    always @(posedge clk or negedge reset_n) begin
      if(!reset_n) begin
        phase<=IDLE; error<=0; year_number<=0; opening_index<=0; closing_index<=0;
        opening_day<=0; closing_day<=0;
      end else case(phase)
        IDLE: if(req_valid) begin
          error<=0; year_number<=0; opening_index<=0; closing_index<=0;
          opening_day<=0; closing_day<=0;
          if(creation_day<F-64'sd50000 || creation_day>F+64'sd50000 ||
             target_day<F-64'sd50000 || target_day>F+64'sd50000) fail();
          else begin
            c<=creation_day;t<=target_day;
            lower<=((creation_day<target_day)?creation_day:target_day)-MAXLEN;
            upper<=((creation_day>target_day)?creation_day:target_day)+MAXLEN;
            lo<=0;hi<=0;g[CAP]<=F;gi<=-1;negative<=1;phase<=G_REQ;
          end
        end
        G_REQ: if(gi < -CAP || gi > CAP) fail(); else if(gr) phase<=G_WAIT;
        G_WAIT: if(gd) begin
          if(ge) fail();
          else if(negative) begin
            if(gate_value>=g[gi+1+CAP]) fail();
            else begin
              g[gi+CAP]<=gate_value;lo<=gi;
              if(gate_value<lower) begin gi<=1;negative<=0;phase<=G_REQ;end
              else begin gi<=gi-1;phase<=G_REQ;end
            end
          end else begin
            if(gate_value<=g[gi-1+CAP]) fail();
            else begin
              g[gi+CAP]<=gate_value;hi<=gi;
              if(gate_value>upper) begin low<=lo+1;phase<=FIND_LOW;end
              else begin gi<=gi+1;phase<=G_REQ;end
            end
          end
        end
        FIND_LOW: if(low>hi) fail();
          else if(g[low+CAP]>=c-MAXLEN) begin ix<=low;phase<=FIND_IX;end
          else low<=low+1;
        FIND_IX: if(ix>hi) fail();
          else if(g[ix+CAP]>=c) begin len<=0;total<=0;phase<=CLEAR;end
          else ix<=ix+1;
        CLEAR: begin
          hist[len]<=0;
          if(len==MAXLEN) begin a<=low;phase<=ENUM_INIT;end
          else len<=len+1;
        end
        ENUM_INIT: if(a>=ix) begin
          if(total<=0) fail();
          else begin seal<=10;sauce_t<=c;phase<=S_REQ;end
        end else begin b<=(ix>a+6)?ix:a+6;phase<=ENUM_PAIR;end
        ENUM_PAIR: if(b>hi) fail();
          else if(g[b+CAP]-g[a+CAP]>MAXLEN) begin a<=a+1;phase<=ENUM_INIT;end
          else if(g[b+CAP]<=g[a+CAP]) fail();
          else begin
            hist[g[b+CAP]-g[a+CAP]]<=hist[g[b+CAP]-g[a+CAP]]+1;
            total<=total+1;b<=b+1;
          end
        S_REQ: if(sr) phase<=S_WAIT;
        S_WAIT: if(sd) phase<=C_REQ;
        C_REQ: if(cr) phase<=C_WAIT;
        C_WAIT: if(cd) begin
          if(ce || rank<1 || rank>32768'(total)) fail();
          else case(seal)
            10: begin left<=int'(rank);len<=1;phase<=LENGTH;end
            11: begin aa<=bb;bb<=bb+5+int'(rank);y<=y+1;phase<=CHECK;end
            12: begin bb<=aa;aa<=aa-5-int'(rank);y<=y-1;phase<=CHECK;end
            default: fail();
          endcase
        end
        LENGTH: if(len>MAXLEN || left<=0) fail();
          else if(left<=hist[len]) begin a<=low;phase<=PICK_INIT;end
          else begin left<=left-hist[len];len<=len+1;end
        PICK_INIT: if(a>=ix) fail();
          else begin b<=(ix>a+6)?ix:a+6;phase<=PICK_PAIR;end
        PICK_PAIR: if(b>hi) fail();
          else if(g[b+CAP]-g[a+CAP]>MAXLEN) begin a<=a+1;phase<=PICK_INIT;end
          else if(g[b+CAP]-g[a+CAP]==len && left==1) begin aa<=a;bb<=b;y<=5000;phase<=CHECK;end
          else begin
            if(g[b+CAP]-g[a+CAP]==len) left<=left-1;
            b<=b+1;
          end
        CHECK: if(aa<lo || bb>hi || bb-aa<6) fail();
          else if(g[bb+CAP]-g[aa+CAP]>MAXLEN) fail();
          else if(t>g[bb+CAP]) begin seal<=11;sauce_t<=g[bb+CAP];ext<=bb+6;total<=0;phase<=EXT_COUNT;end
          else if(t<=g[aa+CAP]) begin seal<=12;sauce_t<=g[aa+CAP];ext<=aa-6;total<=0;phase<=EXT_COUNT;end
          else begin
            year_number<=y;opening_index<=aa;closing_index<=bb;
            opening_day<=g[aa+CAP];closing_day<=g[bb+CAP];phase<=FINISH;
          end
        EXT_COUNT: if(ext<lo || ext>hi) fail();
          else if((seal==11 && g[ext+CAP]-sauce_t>MAXLEN) ||
                  (seal==12 && sauce_t-g[ext+CAP]>MAXLEN)) begin
            if(total==0) fail();else phase<=S_REQ;
          end else begin total<=total+1;ext<=(seal==11)?ext+1:ext-1;end
        FINISH: phase<=IDLE;
        default: fail();
      endcase
    end
endmodule
