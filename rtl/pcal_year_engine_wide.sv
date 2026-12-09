// Ukiup naatsorsorneqarnera: ullut signed64, gate-it signed69, ukioq signed64.
// Toqqorsivik 278 record; F-imit cursor ingerlaarpoq, QA-mut paasissutissanik atuinngilaq.
// Creation domain: F±50000 ullut; target domain: F±55778 ullut; signed64 format, bounded scan.
module pcal_year_engine_wide(
 input logic clk,reset_n,req_valid,
 output logic req_ready,
 input logic signed [63:0] creation_day,target_day,
 output logic done,error,
 output logic signed [63:0] year_number,opening_index,closing_index,
 output logic signed [68:0] opening_day,closing_day,
 output logic [7:0] gate_count,
 output logic [1793:0] gate_offsets_packed
);
 localparam integer CAP=278, MAXLEN=5778;
 localparam logic signed [63:0] F=-64'sd15055671;
 localparam logic signed [63:0] CREATION_MIN=F-64'sd50000,CREATION_MAX=F+64'sd50000;
 localparam logic signed [63:0] TARGET_MIN=F-64'sd55778,TARGET_MAX=F+64'sd55778;
 typedef enum logic [4:0] {IDLE,SEEK_LO,MOVE_REQ,MOVE_WAIT,SCAN_START,SCAN_ADD,
 FIND_IX,CLEAR,ENUM_INIT,ENUM_PAIR,S_REQ,S_WAIT,C_REQ,C_WAIT,LENGTH,
 PICK_INIT,PICK_PAIR,CHECK_YEAR,EXT_SEEK,EXT_START,EXT_ADD,
 PUBLISH_GEOMETRY,FINISH} phase_t;
 phase_t phase,resume_phase;
 logic signed [68:0] c,t,lower,upper,sauce_t,anchor_day,op,cl;
 logic signed [68:0] g[0:CAP-1];
 logic signed [63:0] first_index,anchor_index,oi,ci,y;
 logic signed [69:0] diff;
 integer hist[0:MAXLEN];
 integer n,ix,a,b,len,total,left,ext,seal,selected;
 integer selected_start,selected_end,pack_i,gate_total;
 logic selected_reverse,pack_bad;
 logic signed [69:0] pack_offset,pack_prev;
 logic [1793:0] packed_tmp;
 logic seek_up,move_forward,ext_forward;
 logic gr,gd,ge,sr,sd,cr,cd,ce;
 logic signed [63:0] gate_index;
 logic signed [68:0] gate_day;
 logic [761:0] bowls;
 logic [17:0] order;
 logic [32767:0] rank;
 assign req_ready=reset_n && phase==IDLE;
 assign done=reset_n && phase==FINISH;
 pcal_gate_cursor_wide cursor(.clk(clk),.reset_n(reset_n),
  .req_valid(phase==MOVE_REQ),.forward(move_forward),.req_ready(gr),
  .done(gd),.error(ge),.cursor_index(gate_index),.cursor_day(gate_day));
 pcal_sauce_engine_wide sauce(.clk(clk),.reset_n(reset_n),
  .req_valid(phase==S_REQ),.req_ready(sr),.calculation_day(c),.target_day(sauce_t),
  .done(sd),.bowls_packed(bowls),.order_packed(order));
 pcal_choice_engine choice(.clk(clk),.reset_n(reset_n),
  .req_valid(phase==C_REQ),.req_ready(cr),.bowls_packed(bowls),.order_packed(order),
  .bowl(3'd1),.label_z(32'(seal)),.choice_count(32768'(total)),
  .done(cd),.error(ce),.choice_rank(rank));
 function automatic logic signed [69:0] delta(
  input logic signed [68:0] hi,lo);
  delta=$signed({hi[68],hi})-$signed({lo[68],lo});
 endfunction
 task automatic fail;
  begin error<=1;phase<=FINISH;end
 endtask
 task automatic walk(input logic dir,input phase_t next_phase);
  begin move_forward<=dir;resume_phase<=next_phase;phase<=MOVE_REQ;end
 endtask
 always @(posedge clk or negedge reset_n) begin
  if(!reset_n) begin
   phase<=IDLE;resume_phase<=IDLE;error<=0;
   year_number<=0;opening_index<=0;closing_index<=0;opening_day<=0;closing_day<=0;
   gate_count<=0;gate_offsets_packed<=0;
   selected_start<=0;selected_end<=0;selected_reverse<=0;
   c<=0;t<=0;lower<=0;upper<=0;sauce_t<=0;anchor_day<=0;op<=0;cl<=0;
   first_index<=0;anchor_index<=0;oi<=0;ci<=0;y<=0;
   n<=0;ix<=0;a<=0;b<=0;len<=0;total<=0;left<=0;ext<=0;seal<=0;
   seek_up<=0;move_forward<=0;ext_forward<=0;
  end else case(phase)
   IDLE: if(req_valid) begin
    error<=0;year_number<=0;opening_index<=0;closing_index<=0;opening_day<=0;closing_day<=0;
    gate_count<=0;gate_offsets_packed<=0;
    selected_start<=0;selected_end<=0;selected_reverse<=0;
    if(creation_day<CREATION_MIN || creation_day>CREATION_MAX || target_day<TARGET_MIN || target_day>TARGET_MAX) fail();
    else begin
     c<=$signed({{5{creation_day[63]}},creation_day});
     t<=$signed({{5{target_day[63]}},target_day});
     lower<=$signed({{5{creation_day[63]}},creation_day})-69'sd5778;
     upper<=$signed({{5{creation_day[63]}},creation_day})+69'sd5778;
     seek_up<=gate_day<($signed({{5{creation_day[63]}},creation_day})-69'sd5778);
     phase<=SEEK_LO;
    end
   end
   SEEK_LO: if(seek_up) begin
    if(gate_day>=lower) begin seek_up<=0;walk(0,SEEK_LO);end
    else walk(1,SEEK_LO);
   end else if(gate_day>=lower) walk(0,SEEK_LO);
   else phase<=SCAN_START;
   MOVE_REQ: if(gr) phase<=MOVE_WAIT;
   MOVE_WAIT: if(gd) begin if(ge) fail();else phase<=resume_phase;end
   SCAN_START: begin
    first_index<=gate_index;g[0]<=gate_day;n<=1;walk(1,SCAN_ADD);
   end
   SCAN_ADD: begin
    if(n>=CAP || gate_index!=first_index+64'(n) ||
       delta(gate_day,g[n-1])<70'sd42 || delta(gate_day,g[n-1])>70'sd963) fail();
    else begin
     g[n]<=gate_day;n<=n+1;
     if(gate_day>upper) begin ix<=1;phase<=FIND_IX;end
     else walk(1,SCAN_ADD);
    end
   end
   FIND_IX: if(ix>=n) fail();
    else if(g[ix]>=c) begin len<=0;total<=0;phase<=CLEAR;end
    else ix<=ix+1;
   CLEAR: begin
    hist[len]<=0;
    if(len==MAXLEN) begin a<=1;phase<=ENUM_INIT;end
    else len<=len+1;
   end
   ENUM_INIT: if(a>=ix) begin
    if(total<=0) fail();else begin seal<=10;sauce_t<=c;phase<=S_REQ;end
   end else begin b<=(ix>a+6)?ix:a+6;phase<=ENUM_PAIR;end
   ENUM_PAIR: if(b>=n) begin a<=a+1;phase<=ENUM_INIT;end
    else if(delta(g[b],g[a])>70'sd5778) begin a<=a+1;phase<=ENUM_INIT;end
    else if(delta(g[b],g[a])<=0) fail();
    else begin
     hist[int'(delta(g[b],g[a]))]<=hist[int'(delta(g[b],g[a]))]+1;
     total<=total+1;b<=b+1;
    end
   S_REQ: if(sr) phase<=S_WAIT;
   S_WAIT: if(sd) phase<=C_REQ;
   C_REQ: if(cr) phase<=C_WAIT;
   C_WAIT: if(cd) begin
    if(ce || rank<1 || rank>32768'(total)) fail();
    else if(seal==10) begin left<=int'(rank);len<=1;phase<=LENGTH;end
    else begin
     selected=5+int'(rank);
     if(selected<6 || selected>=ext) fail();
     else if(seal==11) begin
      oi<=anchor_index;op<=anchor_day;ci<=anchor_index+64'(selected);cl<=g[selected];
      selected_start<=0;selected_end<=selected;selected_reverse<=0;
      y<=y+64'sd1;phase<=CHECK_YEAR;
     end else if(seal==12) begin
      ci<=anchor_index;cl<=anchor_day;oi<=anchor_index-64'(selected);op<=g[selected];
      selected_start<=0;selected_end<=selected;selected_reverse<=1;
      y<=y-64'sd1;phase<=CHECK_YEAR;
     end else fail();
    end
   end
   LENGTH: if(len>MAXLEN || left<=0) fail();
    else if(left<=hist[len]) begin a<=1;phase<=PICK_INIT;end
    else begin left<=left-hist[len];len<=len+1;end
   PICK_INIT: if(a>=ix) fail();
    else begin b<=(ix>a+6)?ix:a+6;phase<=PICK_PAIR;end
   PICK_PAIR: if(b>=n) begin a<=a+1;phase<=PICK_INIT;end
    else if(delta(g[b],g[a])>70'sd5778) begin a<=a+1;phase<=PICK_INIT;end
    else if(delta(g[b],g[a])==70'(len) && left==1) begin
     oi<=first_index+64'(a);ci<=first_index+64'(b);op<=g[a];cl<=g[b];
     selected_start<=a;selected_end<=b;selected_reverse<=0;
     y<=64'sd5000;phase<=CHECK_YEAR;
    end else begin
     if(delta(g[b],g[a])==70'(len)) left<=left-1;
     b<=b+1;
    end
   CHECK_YEAR: if(ci-oi<64'sd6 || delta(cl,op)<70'sd252 || delta(cl,op)>70'sd5778) fail();
    else if(t>cl) begin
     seal<=11;anchor_index<=ci;anchor_day<=cl;sauce_t<=cl;ext_forward<=1;phase<=EXT_SEEK;
    end else if(t<=op) begin
     seal<=12;anchor_index<=oi;anchor_day<=op;sauce_t<=op;ext_forward<=0;phase<=EXT_SEEK;
    end else phase<=PUBLISH_GEOMETRY;
   PUBLISH_GEOMETRY: begin
    packed_tmp='0;pack_bad=0;pack_prev=-70'sd1;
    gate_total=selected_end-selected_start+1;
    if(gate_total<7 || gate_total>138 || (ci-oi)!=64'(gate_total-1))
     pack_bad=1;
    else begin
     for(pack_i=0;pack_i<138;pack_i=pack_i+1) begin
      if(pack_i<gate_total) begin
       if(selected_reverse)
        pack_offset=delta(g[selected_end-pack_i],op);
       else
        pack_offset=delta(g[selected_start+pack_i],op);
       if(pack_offset<0 || pack_offset>70'sd5778 ||
          (pack_i==0 && pack_offset!=0) ||
          (pack_i>0 && pack_offset<=pack_prev) ||
          (pack_i==gate_total-1 && pack_offset!=delta(cl,op)))
        pack_bad=1;
       else begin
        packed_tmp[pack_i*13+:13]=13'(pack_offset);
        pack_prev=pack_offset;
       end
      end
     end
    end
    if(pack_bad) fail();
    else begin
     year_number<=y;opening_index<=oi;closing_index<=ci;
     opening_day<=op;closing_day<=cl;
     gate_count<=8'(gate_total);gate_offsets_packed<=packed_tmp;
     phase<=FINISH;
    end
   end
   EXT_SEEK: if(gate_index<anchor_index) walk(1,EXT_SEEK);
    else if(gate_index>anchor_index) walk(0,EXT_SEEK);
    else if(gate_day!=anchor_day) fail();else phase<=EXT_START;
   EXT_START: begin g[0]<=anchor_day;ext<=1;walk(ext_forward,EXT_ADD);end
   EXT_ADD: begin
    diff=ext_forward?delta(gate_day,anchor_day):delta(anchor_day,gate_day);
    if(ext>138 || gate_index!=(ext_forward?anchor_index+64'(ext):anchor_index-64'(ext))) fail();
    else if(diff>70'sd5778) begin
     if(ext<7) fail();else begin total<=ext-6;phase<=S_REQ;end
    end else if(ext>=138 || diff<=0) fail();
    else begin
     g[ext]<=gate_day;ext<=ext+1;walk(ext_forward,EXT_ADD);
    end
   end
   FINISH: phase<=IDLE;
   default: fail();
  endcase
 end
endmodule
