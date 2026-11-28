`timescale 1ns/1ps
// QA only: native year, cutlet, month lengths and names. Expected values from pinned oracle; no geometry inputs.
module tb_native_general_geometry;
    localparam logic signed [63:0] F=-64'sd15055671;
    logic signed [63:0] creation,target;
    import pcal_stage1_oracle_pkg::*;
    localparam logic signed [383:0] MODULUS =
        (384'sd1 << 127) - 384'sd1;
    logic signed [383:0] stones [1:46][0:4];
    logic signed [383:0] hidden [1:7];
    logic signed [383:0] drops [-6:46];
    logic signed [383:0] bowls [1:6];
    logic signed [383:0] old_bowls [1:6];
    logic signed [383:0] new_bowls [1:6];
    logic signed [383:0] start_post_stir_bowls [1:6];
    logic signed [383:0] pour [1:3];
    logic signed [383:0] cnt_c,cnt_t,distance_count,sum_days,direction;
    logic signed [383:0] x,sr,u,sum_bowls,d;
    integer order [0:5];
    integer order_at46 [0:5];
    integer prime_bowl [1:6];
    integer a [1:11], bcoef [1:11], ccoef [1:11], dcoef [1:11];
    integer rank, av [0:5], facts [0:5];
    integer i,j,k,r,q,b,p,n,idx,rank0,stone_idx,z;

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

    task automatic sauce_state(input logic signed [63:0] cc,tt);
      begin
        creation=cc; target=tt;
        cnt_c=oracle_day_count(creation); cnt_t=oracle_day_count(target);
        distance_count=oracle_distance(creation,target);
        sum_days=oracle_sum(creation,target); direction=oracle_direction(creation,target);
        // The stone snapshot is immutable for each new row.
        stones[1][0]=384'sd17; stones[1][1]=384'sd29;
        stones[1][2]=384'sd43; stones[1][3]=384'sd71;
        stones[1][4]=384'sd101;
        for (i=2;i<=46;i=i+1) begin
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
        end

        for(k=1;k<=7;k=k+1) begin
            x=cnt_c+(2*k+1)*cnt_t+(3*k+1)*distance_count
                +(4*k+2)*sum_days+(4*k+4)*direction;
            for(j=0;j<5;j=j+1) x=x+stones[k][j];
            x=saved(x);
            for(r=1;r<=7;r=r+1) begin
                stone_idx=(r-1)%5;
                x=saved(x*x+384'sd3*x+stones[k][stone_idx]+r);
            end
            hidden[k]=x;
            drops[1-k]=x;
        end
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

        for(i=1;i<=46;i=i+1) begin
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
        end
        for(b=1;b<=6;b=b+1) start_post_stir_bowls[b]=bowls[b];
        for(r=1;r<=12;r=r+1) begin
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
        end
      end
    endtask

    function automatic integer select_small(input integer bowl,seal,count);
        logic signed [383:0] aa,flow,lim;
        integer nb,ii;
        begin
            if(count<1) $fatal(1,"YEAR_EMPTY_CHOICE");
            nb=0;
            for(ii=0;ii<6;ii=ii+1)
                if(order_at46[ii]==bowl) nb=order_at46[(ii+1)%6];
            if(nb<1 || nb>6) $fatal(1,"YEAR_NEIGHBOR");
            aa=saved((bowls[bowl]+seal+384'sd181)*(bowls[bowl]+seal+384'sd181)
                     +384'sd179*bowls[nb]+seal);
            flow=saved((aa+seal+384'sd194)*(aa+seal+384'sd194)
                       +384'sd193*aa+384'sd197*bowls[6]);
            lim=MODULUS-(MODULUS%count);
            if(aa>lim) aa=flow[0] ? 384'sd1 : lim;
            select_small=1+int'((aa-384'sd1)%count);
        end
    endfunction
    integer gates[-1400:1400],glo,ghi;
    task automatic get_gate(input integer gi,output integer value);
        integer gap;
        begin
            if(gi < -1400 || gi > 1400) $fatal(1,"YEAR_GATE_CAP");
            while(ghi<gi) begin
                ghi=ghi+1; sauce_state(F,F+ghi);
                gap=41+select_small(1,1,922);
                gates[ghi]=gates[ghi-1]+gap;
            end
            while(glo>gi) begin
                glo=glo-1; sauce_state(F,F+glo);
                gap=41+select_small(1,1,922);
                gates[glo]=gates[glo+1]-gap;
            end
            value=gates[gi];
        end
    endtask
    integer geo_ai,geo_bi,geo_op,geo_cl,geo_year;
    integer hist[0:5778];
    task automatic select_year(input integer cc,tt,output integer yy,op,cl);
        integer ix,low,ai,bi,ga,gb,total,rr,len,aa,bb,nc,ch,trial;
        begin
            if(cc<F-50000 || cc>F+50000 || tt<F-50000 || tt>F+50000)
                $fatal(1,"YEAR_BOUNDED_DOMAIN");
            ix=0; get_gate(ix,ga);
            while(ga<cc) begin ix=ix+1; get_gate(ix,ga); end
            get_gate(ix-1,ga);
            while(ga>=cc) begin ix=ix-1; get_gate(ix-1,ga); end
            low=ix-1; get_gate(low,ga);
            while(ga>=cc-5778) begin low=low-1; get_gate(low,ga); end
            low=low+1;
            for(len=0;len<=5778;len=len+1) hist[len]=0;
            total=0;
            for(ai=low;ai<ix;ai=ai+1) begin
                get_gate(ai,ga); bi=(ix>ai+6)?ix:ai+6; get_gate(bi,gb);
                while(gb-ga<=5778) begin
                    hist[gb-ga]=hist[gb-ga]+1; total=total+1;
                    bi=bi+1; get_gate(bi,gb);
                end
            end
            sauce_state(cc,cc); rr=select_small(1,10,total); len=1;
            while(len<=5778 && rr>hist[len]) begin rr=rr-hist[len]; len=len+1; end
            if(len>5778) $fatal(1,"YEAR_LENGTH_RANK");
            aa=1401; bb=1401;
            for(ai=low;ai<ix;ai=ai+1) begin
                get_gate(ai,ga); bi=(ix>ai+6)?ix:ai+6; get_gate(bi,gb);
                while(gb-ga<=5778) begin
                    if(gb-ga==len) begin
                        rr=rr-1;
                        if(rr==0) begin aa=ai;bb=bi;end
                    end
                    bi=bi+1; get_gate(bi,gb);
                end
            end
            if(aa==1401 || bb==1401) $fatal(1,"YEAR_PAIR_RANK");
            yy=5000; get_gate(aa,op);get_gate(bb,cl);
            while(tt>cl) begin
                nc=0;get_gate(bb+6,trial);
                while(trial-cl<=5778) begin nc=nc+1;get_gate(bb+6+nc,trial);end
                sauce_state(cc,cl);ch=select_small(1,11,nc);
                aa=bb;bb=bb+5+ch;yy=yy+1;
                get_gate(aa,op);get_gate(bb,cl);
            end
            while(tt<=op) begin
                nc=0;get_gate(aa-6,trial);
                while(op-trial<=5778) begin nc=nc+1;get_gate(aa-6-nc,trial);end
                sauce_state(cc,op);ch=select_small(1,12,nc);
                bb=aa;aa=aa-5-ch;yy=yy-1;
                get_gate(aa,op);get_gate(bb,cl);
            end
            geo_ai=aa; geo_bi=bb; geo_op=op; geo_cl=cl; geo_year=yy;
            if(!(op<tt && tt<=cl && cl-op<=5778 && bb-aa>=6))
                $fatal(1,"YEAR_INTERVAL");
        end
    endtask
    integer cases;
    task automatic verify_case(input integer cc,tt,ey,eo,ec);
        integer yy,op,cl;
        begin
            select_year(cc,tt,yy,op,cl);
            if(yy!==ey || op!==eo || cl!==ec)
                $fatal(1,"YEAR_MISMATCH c=%0d t=%0d got=%0d,%0d,%0d expected=%0d,%0d,%0d",cc,tt,yy,op,cl,ey,eo,ec);
            cases=cases+1;
            $display("NATIVE_YEAR_CASE_PASS c=%0d t=%0d year=%0d open=%0d close=%0d",cc,tt,yy,op,cl);
        end
    endtask

    // Counts fit: 120^47 < 2^325; 47! < 2^198; three Mersenne digits < 2^381.
    typedef logic signed [383:0] wide_t;
    wide_t mdp [0:47][0:5778];
    integer lengths[0:46], month_names[0:46], cut_names[0:16];
    integer month_count, cut_name, cut_day, cut_count_native;
    integer cut_ends_native[0:16];
    function automatic wide_t pick(input integer bowl,seal,input wide_t count);
        wide_t aa,flow,domain,wordv,power,lim,step;
        integer nb,ii,digit;
        begin
            if(count<1 || count> (384'sd1<<325)) $fatal(1,"GEO_CHOICE_DOMAIN");
            nb=0;
            for(ii=0;ii<6;ii=ii+1)
                if(order_at46[ii]==bowl) nb=order_at46[(ii+1)%6];
            if(nb<1 || nb>6) $fatal(1,"GEO_NEIGHBOR");
            aa=saved((bowls[bowl]+seal+384'sd181)*(bowls[bowl]+seal+384'sd181)
                   +384'sd179*bowls[nb]+seal);
            flow=saved((aa+seal+384'sd194)*(aa+seal+384'sd194)
                   +384'sd193*aa+384'sd197*bowls[6]);
            step=flow[0]?384'sd1:-384'sd1;
            domain=MODULUS; power=MODULUS; wordv=aa; digit=1;
            while(domain<count) begin
                if(digit>2) $fatal(1,"GEO_DIGIT_CAP");
                wordv=wordv+(saved(aa+step*digit)-1)*power;
                power=power*MODULUS; domain=power; digit=digit+1;
            end
            lim=domain-domain%count;
            if(wordv>lim) wordv=flow[0]?384'sd1:lim;
            pick=1+(wordv-1)%count;
        end
    endfunction
    function automatic wide_t comb(input integer nn,kk);
        wide_t value;
        integer ii;
        begin
            if(nn<0 || kk<0 || kk>nn) comb=0;
            else begin
                value=1;
                for(ii=1;ii<=kk;ii=ii+1) value=value*(nn-ii+1)/ii;
                comb=value;
            end
        end
    endfunction
    function automatic wide_t cut_count(input integer left,k,offset,input bit hit);
        begin
            if(k==0) cut_count=(left==0 && hit)?1:0;
            else if(left<k) cut_count=0;
            else if(hit) cut_count=comb(left-1,k-1);
            else if(offset<=0 || offset>=left) cut_count=0;
            else cut_count=comb(left-2,k-2);
        end
    endfunction
    task automatic choose_names(input integer nn,kk,seal);
        wide_t total,rr,blockv;
        integer available[0:46],ii,jj,slot,remaining;
        begin
            total=1;
            for(ii=0;ii<kk;ii=ii+1) total=total*(nn-ii);
            rr=pick(5,seal,total);
            for(ii=0;ii<nn;ii=ii+1) available[ii]=ii+1;
            for(ii=0;ii<kk;ii=ii+1) begin
                blockv=1;
                for(jj=1;jj<kk-ii;jj=jj+1) blockv=blockv*(nn-ii-jj);
                slot=int'((rr-1)/blockv); rr=1+(rr-1)%blockv;
                remaining=nn-ii;
                if(slot<0 || slot>=remaining) $fatal(1,"GEO_NAME_SLOT");
                if(seal==22) cut_names[ii]=available[slot];
                else month_names[ii]=available[slot];
                for(jj=slot;jj<remaining-1;jj=jj+1) available[jj]=available[jj+1];
            end
            if(rr!=1) $fatal(1,"GEO_NAME_RESIDUAL");
        end
    endtask
    task automatic select_geometry(input integer cc,tt,op,cl);
        integer G,K,boundary,gi,gv,parts[0:16],left,k,xx,offset,idx,found,lo,hi,L,nn;
        bit hit,nhit;
        wide_t rr,blockv,total,windowv;
        begin
            G=geo_bi-geo_ai;
            if(G<6 || G>137) $fatal(1,"GEO_GATE_COUNT");
            boundary=0;
            for(gi=geo_ai+1;gi<geo_bi;gi=gi+1) begin
                get_gate(gi,gv);
                if(gv==cc) boundary=gi-geo_ai;
            end
            sauce_state(cc,op+1);
            K=5+select_small(2,20,((G<17)?G:17)-5);
            hit=(boundary==0);
            total=cut_count(G,K,boundary,hit);
            rr=pick(2,21,total); left=G; k=K; idx=0;
            while(k>0) begin
                found=0;
                for(xx=1;xx<=left-k+1 && !found;xx=xx+1) begin
                    offset=boundary-(G-left+xx);
                    if(hit || offset>=0) begin
                        nhit=hit || offset==0;
                        blockv=cut_count(left-xx,k-1,offset,nhit);
                        if(rr>blockv) rr=rr-blockv;
                        else begin
                            parts[idx]=xx; idx=idx+1; left=left-xx;
                            k=k-1;hit=nhit;found=1;
                        end
                    end
                end
                if(!found) $fatal(1,"GEO_CUT_UNRANK");
            end
            if(left!=0 || rr!=1 || !hit) $fatal(1,"GEO_CUT_RESIDUAL");
            choose_names(17,K,22);
            cut_count_native=K;
            gi=geo_ai;cut_name=0;cut_day=0;
            for(idx=0;idx<K;idx=idx+1) begin
                get_gate(gi,lo);get_gate(gi+parts[idx],hi);
                cut_ends_native[idx]=hi-op;
                if(lo<tt && tt<=hi) begin
                    cut_name=cut_names[idx];cut_day=tt-lo;
                end
                gi=gi+parts[idx];
            end
            if(gi!=geo_bi || cut_name==0) $fatal(1,"GEO_CUT_MISSING");
            L=cl-op;lo=(L+122)/123;hi=L/4;if(hi>47)hi=47;
            month_count=lo-1+select_small(3,30,hi-lo+1);
            for(nn=0;nn<=L;nn=nn+1) mdp[0][nn]=(nn==0)?1:0;
            for(k=1;k<=month_count;k=k+1) begin
                windowv=0;
                for(nn=0;nn<=L;nn=nn+1) begin
                    if(nn>=4) windowv=windowv+mdp[k-1][nn-4];
                    if(nn>=124) windowv=windowv-mdp[k-1][nn-124];
                    if(windowv<0 || windowv>(384'sd1<<325)) $fatal(1,"GEO_DP_BOUND");
                    mdp[k][nn]=windowv;
                end
            end
            rr=pick(3,31,mdp[month_count][L]);left=L;idx=0;
            for(k=month_count;k>0;k=k-1) begin
                found=0;
                for(xx=4;xx<=123 && xx<=left && !found;xx=xx+1) begin
                    blockv=mdp[k-1][left-xx];
                    if(rr>blockv) rr=rr-blockv;
                    else begin lengths[idx]=xx;idx=idx+1;left=left-xx;found=1;end
                end
                if(!found) $fatal(1,"GEO_MONTH_UNRANK");
            end
            if(left!=0 || rr!=1) $fatal(1,"GEO_MONTH_RESIDUAL");
            choose_names(47,month_count,33);
        end
    endtask
    task automatic verify_geometry(input integer cc,tt,ey,eo,ec,en,ed,em);
        integer ii;
        begin
            verify_case(cc,tt,ey,eo,ec);
            select_geometry(cc,tt,geo_op,geo_cl);
            if(cut_name!==en || cut_day!==ed || month_count!==em)
                $fatal(1,"GEO_HEADER_MISMATCH c=%0d t=%0d",cc,tt);
            // QA evidence: actual computed lengths, not expected literals.
            $write("NATIVE_GEOMETRY_LENGTHS %0d %0d %0d %0d %0d",cc,tt,geo_op,geo_cl,month_count);
            for(ii=0;ii<month_count;ii=ii+1) $write(" %0d",lengths[ii]);
            $write("\n");
            // Full actual Native geometry for the downstream tuple join.
            $write("NATIVE_TUPLE_GEOMETRY %0d %0d %0d %0d %0d %0d %0d",cc,tt,geo_op,geo_cl,geo_year,month_count,cut_count_native);
            for(ii=0;ii<cut_count_native;ii=ii+1) $write(" %0d %0d",cut_ends_native[ii],cut_names[ii]);
            for(ii=0;ii<month_count;ii=ii+1) $write(" %0d %0d",lengths[ii],month_names[ii]);
            $write("\n");
        end
    endtask

    initial begin
        gates[0]=int'(F);glo=0;ghi=0;cases=0;
        verify_geometry(-15055671,-15055671,5000,-15057703,-15053459,10,503,45);
        if(lengths[0]!==115 || month_names[0]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=0");
        if(lengths[1]!==108 || month_names[1]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=1");
        if(lengths[2]!==119 || month_names[2]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=2");
        if(lengths[3]!==109 || month_names[3]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=3");
        if(lengths[4]!==106 || month_names[4]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=4");
        if(lengths[5]!==81 || month_names[5]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=5");
        if(lengths[6]!==115 || month_names[6]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=6");
        if(lengths[7]!==114 || month_names[7]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=7");
        if(lengths[8]!==117 || month_names[8]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=8");
        if(lengths[9]!==120 || month_names[9]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=9");
        if(lengths[10]!==98 || month_names[10]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=10");
        if(lengths[11]!==52 || month_names[11]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=11");
        if(lengths[12]!==81 || month_names[12]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=12");
        if(lengths[13]!==97 || month_names[13]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=13");
        if(lengths[14]!==121 || month_names[14]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=14");
        if(lengths[15]!==97 || month_names[15]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=15");
        if(lengths[16]!==115 || month_names[16]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=16");
        if(lengths[17]!==96 || month_names[17]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=17");
        if(lengths[18]!==107 || month_names[18]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=18");
        if(lengths[19]!==61 || month_names[19]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=19");
        if(lengths[20]!==106 || month_names[20]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=20");
        if(lengths[21]!==115 || month_names[21]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=21");
        if(lengths[22]!==119 || month_names[22]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=22");
        if(lengths[23]!==39 || month_names[23]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=23");
        if(lengths[24]!==84 || month_names[24]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=24");
        if(lengths[25]!==103 || month_names[25]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=25");
        if(lengths[26]!==115 || month_names[26]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=26");
        if(lengths[27]!==107 || month_names[27]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=27");
        if(lengths[28]!==55 || month_names[28]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=28");
        if(lengths[29]!==119 || month_names[29]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=29");
        if(lengths[30]!==97 || month_names[30]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=30");
        if(lengths[31]!==50 || month_names[31]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=31");
        if(lengths[32]!==122 || month_names[32]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=32");
        if(lengths[33]!==110 || month_names[33]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=33");
        if(lengths[34]!==81 || month_names[34]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=34");
        if(lengths[35]!==54 || month_names[35]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=35");
        if(lengths[36]!==101 || month_names[36]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=36");
        if(lengths[37]!==83 || month_names[37]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=37");
        if(lengths[38]!==88 || month_names[38]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=38");
        if(lengths[39]!==40 || month_names[39]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=39");
        if(lengths[40]!==25 || month_names[40]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=40");
        if(lengths[41]!==77 || month_names[41]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=41");
        if(lengths[42]!==98 || month_names[42]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=42");
        if(lengths[43]!==122 || month_names[43]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=43");
        if(lengths[44]!==105 || month_names[44]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=1 index=44");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15055671 t=-15055671 months=45");
        verify_geometry(-15055671,-15055672,5000,-15057703,-15053459,10,502,45);
        if(lengths[0]!==115 || month_names[0]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=0");
        if(lengths[1]!==108 || month_names[1]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=1");
        if(lengths[2]!==119 || month_names[2]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=2");
        if(lengths[3]!==109 || month_names[3]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=3");
        if(lengths[4]!==106 || month_names[4]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=4");
        if(lengths[5]!==81 || month_names[5]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=5");
        if(lengths[6]!==115 || month_names[6]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=6");
        if(lengths[7]!==114 || month_names[7]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=7");
        if(lengths[8]!==117 || month_names[8]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=8");
        if(lengths[9]!==120 || month_names[9]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=9");
        if(lengths[10]!==98 || month_names[10]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=10");
        if(lengths[11]!==52 || month_names[11]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=11");
        if(lengths[12]!==81 || month_names[12]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=12");
        if(lengths[13]!==97 || month_names[13]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=13");
        if(lengths[14]!==121 || month_names[14]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=14");
        if(lengths[15]!==97 || month_names[15]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=15");
        if(lengths[16]!==115 || month_names[16]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=16");
        if(lengths[17]!==96 || month_names[17]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=17");
        if(lengths[18]!==107 || month_names[18]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=18");
        if(lengths[19]!==61 || month_names[19]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=19");
        if(lengths[20]!==106 || month_names[20]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=20");
        if(lengths[21]!==115 || month_names[21]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=21");
        if(lengths[22]!==119 || month_names[22]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=22");
        if(lengths[23]!==39 || month_names[23]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=23");
        if(lengths[24]!==84 || month_names[24]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=24");
        if(lengths[25]!==103 || month_names[25]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=25");
        if(lengths[26]!==115 || month_names[26]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=26");
        if(lengths[27]!==107 || month_names[27]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=27");
        if(lengths[28]!==55 || month_names[28]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=28");
        if(lengths[29]!==119 || month_names[29]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=29");
        if(lengths[30]!==97 || month_names[30]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=30");
        if(lengths[31]!==50 || month_names[31]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=31");
        if(lengths[32]!==122 || month_names[32]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=32");
        if(lengths[33]!==110 || month_names[33]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=33");
        if(lengths[34]!==81 || month_names[34]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=34");
        if(lengths[35]!==54 || month_names[35]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=35");
        if(lengths[36]!==101 || month_names[36]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=36");
        if(lengths[37]!==83 || month_names[37]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=37");
        if(lengths[38]!==88 || month_names[38]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=38");
        if(lengths[39]!==40 || month_names[39]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=39");
        if(lengths[40]!==25 || month_names[40]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=40");
        if(lengths[41]!==77 || month_names[41]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=41");
        if(lengths[42]!==98 || month_names[42]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=42");
        if(lengths[43]!==122 || month_names[43]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=43");
        if(lengths[44]!==105 || month_names[44]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=2 index=44");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15055671 t=-15055672 months=45");
        verify_geometry(-15055671,-15055670,5000,-15057703,-15053459,14,1,45);
        if(lengths[0]!==115 || month_names[0]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=0");
        if(lengths[1]!==108 || month_names[1]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=1");
        if(lengths[2]!==119 || month_names[2]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=2");
        if(lengths[3]!==109 || month_names[3]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=3");
        if(lengths[4]!==106 || month_names[4]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=4");
        if(lengths[5]!==81 || month_names[5]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=5");
        if(lengths[6]!==115 || month_names[6]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=6");
        if(lengths[7]!==114 || month_names[7]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=7");
        if(lengths[8]!==117 || month_names[8]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=8");
        if(lengths[9]!==120 || month_names[9]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=9");
        if(lengths[10]!==98 || month_names[10]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=10");
        if(lengths[11]!==52 || month_names[11]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=11");
        if(lengths[12]!==81 || month_names[12]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=12");
        if(lengths[13]!==97 || month_names[13]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=13");
        if(lengths[14]!==121 || month_names[14]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=14");
        if(lengths[15]!==97 || month_names[15]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=15");
        if(lengths[16]!==115 || month_names[16]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=16");
        if(lengths[17]!==96 || month_names[17]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=17");
        if(lengths[18]!==107 || month_names[18]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=18");
        if(lengths[19]!==61 || month_names[19]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=19");
        if(lengths[20]!==106 || month_names[20]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=20");
        if(lengths[21]!==115 || month_names[21]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=21");
        if(lengths[22]!==119 || month_names[22]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=22");
        if(lengths[23]!==39 || month_names[23]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=23");
        if(lengths[24]!==84 || month_names[24]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=24");
        if(lengths[25]!==103 || month_names[25]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=25");
        if(lengths[26]!==115 || month_names[26]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=26");
        if(lengths[27]!==107 || month_names[27]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=27");
        if(lengths[28]!==55 || month_names[28]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=28");
        if(lengths[29]!==119 || month_names[29]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=29");
        if(lengths[30]!==97 || month_names[30]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=30");
        if(lengths[31]!==50 || month_names[31]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=31");
        if(lengths[32]!==122 || month_names[32]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=32");
        if(lengths[33]!==110 || month_names[33]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=33");
        if(lengths[34]!==81 || month_names[34]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=34");
        if(lengths[35]!==54 || month_names[35]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=35");
        if(lengths[36]!==101 || month_names[36]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=36");
        if(lengths[37]!==83 || month_names[37]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=37");
        if(lengths[38]!==88 || month_names[38]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=38");
        if(lengths[39]!==40 || month_names[39]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=39");
        if(lengths[40]!==25 || month_names[40]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=40");
        if(lengths[41]!==77 || month_names[41]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=41");
        if(lengths[42]!==98 || month_names[42]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=42");
        if(lengths[43]!==122 || month_names[43]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=43");
        if(lengths[44]!==105 || month_names[44]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=3 index=44");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15055671 t=-15055670 months=45");
        verify_geometry(-15055671,-15056171,5000,-15057703,-15053459,10,3,45);
        if(lengths[0]!==115 || month_names[0]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=0");
        if(lengths[1]!==108 || month_names[1]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=1");
        if(lengths[2]!==119 || month_names[2]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=2");
        if(lengths[3]!==109 || month_names[3]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=3");
        if(lengths[4]!==106 || month_names[4]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=4");
        if(lengths[5]!==81 || month_names[5]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=5");
        if(lengths[6]!==115 || month_names[6]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=6");
        if(lengths[7]!==114 || month_names[7]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=7");
        if(lengths[8]!==117 || month_names[8]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=8");
        if(lengths[9]!==120 || month_names[9]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=9");
        if(lengths[10]!==98 || month_names[10]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=10");
        if(lengths[11]!==52 || month_names[11]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=11");
        if(lengths[12]!==81 || month_names[12]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=12");
        if(lengths[13]!==97 || month_names[13]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=13");
        if(lengths[14]!==121 || month_names[14]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=14");
        if(lengths[15]!==97 || month_names[15]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=15");
        if(lengths[16]!==115 || month_names[16]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=16");
        if(lengths[17]!==96 || month_names[17]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=17");
        if(lengths[18]!==107 || month_names[18]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=18");
        if(lengths[19]!==61 || month_names[19]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=19");
        if(lengths[20]!==106 || month_names[20]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=20");
        if(lengths[21]!==115 || month_names[21]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=21");
        if(lengths[22]!==119 || month_names[22]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=22");
        if(lengths[23]!==39 || month_names[23]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=23");
        if(lengths[24]!==84 || month_names[24]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=24");
        if(lengths[25]!==103 || month_names[25]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=25");
        if(lengths[26]!==115 || month_names[26]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=26");
        if(lengths[27]!==107 || month_names[27]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=27");
        if(lengths[28]!==55 || month_names[28]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=28");
        if(lengths[29]!==119 || month_names[29]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=29");
        if(lengths[30]!==97 || month_names[30]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=30");
        if(lengths[31]!==50 || month_names[31]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=31");
        if(lengths[32]!==122 || month_names[32]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=32");
        if(lengths[33]!==110 || month_names[33]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=33");
        if(lengths[34]!==81 || month_names[34]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=34");
        if(lengths[35]!==54 || month_names[35]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=35");
        if(lengths[36]!==101 || month_names[36]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=36");
        if(lengths[37]!==83 || month_names[37]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=37");
        if(lengths[38]!==88 || month_names[38]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=38");
        if(lengths[39]!==40 || month_names[39]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=39");
        if(lengths[40]!==25 || month_names[40]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=40");
        if(lengths[41]!==77 || month_names[41]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=41");
        if(lengths[42]!==98 || month_names[42]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=42");
        if(lengths[43]!==122 || month_names[43]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=43");
        if(lengths[44]!==105 || month_names[44]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=4 index=44");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15055671 t=-15056171 months=45");
        verify_geometry(-15055671,-15055171,5000,-15057703,-15053459,14,500,45);
        if(lengths[0]!==115 || month_names[0]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=0");
        if(lengths[1]!==108 || month_names[1]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=1");
        if(lengths[2]!==119 || month_names[2]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=2");
        if(lengths[3]!==109 || month_names[3]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=3");
        if(lengths[4]!==106 || month_names[4]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=4");
        if(lengths[5]!==81 || month_names[5]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=5");
        if(lengths[6]!==115 || month_names[6]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=6");
        if(lengths[7]!==114 || month_names[7]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=7");
        if(lengths[8]!==117 || month_names[8]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=8");
        if(lengths[9]!==120 || month_names[9]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=9");
        if(lengths[10]!==98 || month_names[10]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=10");
        if(lengths[11]!==52 || month_names[11]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=11");
        if(lengths[12]!==81 || month_names[12]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=12");
        if(lengths[13]!==97 || month_names[13]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=13");
        if(lengths[14]!==121 || month_names[14]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=14");
        if(lengths[15]!==97 || month_names[15]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=15");
        if(lengths[16]!==115 || month_names[16]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=16");
        if(lengths[17]!==96 || month_names[17]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=17");
        if(lengths[18]!==107 || month_names[18]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=18");
        if(lengths[19]!==61 || month_names[19]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=19");
        if(lengths[20]!==106 || month_names[20]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=20");
        if(lengths[21]!==115 || month_names[21]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=21");
        if(lengths[22]!==119 || month_names[22]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=22");
        if(lengths[23]!==39 || month_names[23]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=23");
        if(lengths[24]!==84 || month_names[24]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=24");
        if(lengths[25]!==103 || month_names[25]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=25");
        if(lengths[26]!==115 || month_names[26]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=26");
        if(lengths[27]!==107 || month_names[27]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=27");
        if(lengths[28]!==55 || month_names[28]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=28");
        if(lengths[29]!==119 || month_names[29]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=29");
        if(lengths[30]!==97 || month_names[30]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=30");
        if(lengths[31]!==50 || month_names[31]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=31");
        if(lengths[32]!==122 || month_names[32]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=32");
        if(lengths[33]!==110 || month_names[33]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=33");
        if(lengths[34]!==81 || month_names[34]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=34");
        if(lengths[35]!==54 || month_names[35]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=35");
        if(lengths[36]!==101 || month_names[36]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=36");
        if(lengths[37]!==83 || month_names[37]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=37");
        if(lengths[38]!==88 || month_names[38]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=38");
        if(lengths[39]!==40 || month_names[39]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=39");
        if(lengths[40]!==25 || month_names[40]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=40");
        if(lengths[41]!==77 || month_names[41]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=41");
        if(lengths[42]!==98 || month_names[42]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=42");
        if(lengths[43]!==122 || month_names[43]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=43");
        if(lengths[44]!==105 || month_names[44]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=5 index=44");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15055671 t=-15055171 months=45");
        verify_geometry(-15055671,-15061671,4999,-15061829,-15057703,5,158,34);
        if(lengths[0]!==123 || month_names[0]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=0");
        if(lengths[1]!==123 || month_names[1]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=1");
        if(lengths[2]!==122 || month_names[2]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=2");
        if(lengths[3]!==120 || month_names[3]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=3");
        if(lengths[4]!==123 || month_names[4]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=4");
        if(lengths[5]!==120 || month_names[5]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=5");
        if(lengths[6]!==120 || month_names[6]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=6");
        if(lengths[7]!==123 || month_names[7]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=7");
        if(lengths[8]!==121 || month_names[8]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=8");
        if(lengths[9]!==123 || month_names[9]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=9");
        if(lengths[10]!==123 || month_names[10]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=10");
        if(lengths[11]!==122 || month_names[11]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=11");
        if(lengths[12]!==122 || month_names[12]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=12");
        if(lengths[13]!==122 || month_names[13]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=13");
        if(lengths[14]!==123 || month_names[14]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=14");
        if(lengths[15]!==123 || month_names[15]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=15");
        if(lengths[16]!==123 || month_names[16]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=16");
        if(lengths[17]!==118 || month_names[17]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=17");
        if(lengths[18]!==120 || month_names[18]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=18");
        if(lengths[19]!==121 || month_names[19]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=19");
        if(lengths[20]!==122 || month_names[20]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=20");
        if(lengths[21]!==122 || month_names[21]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=21");
        if(lengths[22]!==123 || month_names[22]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=22");
        if(lengths[23]!==117 || month_names[23]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=23");
        if(lengths[24]!==121 || month_names[24]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=24");
        if(lengths[25]!==120 || month_names[25]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=25");
        if(lengths[26]!==123 || month_names[26]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=26");
        if(lengths[27]!==123 || month_names[27]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=27");
        if(lengths[28]!==118 || month_names[28]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=28");
        if(lengths[29]!==120 || month_names[29]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=29");
        if(lengths[30]!==119 || month_names[30]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=30");
        if(lengths[31]!==123 || month_names[31]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=31");
        if(lengths[32]!==119 || month_names[32]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=32");
        if(lengths[33]!==121 || month_names[33]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=6 index=33");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15055671 t=-15061671 months=34");
        verify_geometry(-15055671,-15049671,5001,-15053459,-15047892,12,95,46);
        if(lengths[0]!==123 || month_names[0]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=0");
        if(lengths[1]!==120 || month_names[1]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=1");
        if(lengths[2]!==121 || month_names[2]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=2");
        if(lengths[3]!==121 || month_names[3]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=3");
        if(lengths[4]!==119 || month_names[4]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=4");
        if(lengths[5]!==123 || month_names[5]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=5");
        if(lengths[6]!==123 || month_names[6]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=6");
        if(lengths[7]!==122 || month_names[7]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=7");
        if(lengths[8]!==118 || month_names[8]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=8");
        if(lengths[9]!==123 || month_names[9]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=9");
        if(lengths[10]!==120 || month_names[10]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=10");
        if(lengths[11]!==123 || month_names[11]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=11");
        if(lengths[12]!==123 || month_names[12]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=12");
        if(lengths[13]!==118 || month_names[13]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=13");
        if(lengths[14]!==120 || month_names[14]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=14");
        if(lengths[15]!==117 || month_names[15]!==47) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=15");
        if(lengths[16]!==123 || month_names[16]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=16");
        if(lengths[17]!==118 || month_names[17]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=17");
        if(lengths[18]!==120 || month_names[18]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=18");
        if(lengths[19]!==121 || month_names[19]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=19");
        if(lengths[20]!==121 || month_names[20]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=20");
        if(lengths[21]!==123 || month_names[21]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=21");
        if(lengths[22]!==123 || month_names[22]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=22");
        if(lengths[23]!==123 || month_names[23]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=23");
        if(lengths[24]!==123 || month_names[24]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=24");
        if(lengths[25]!==116 || month_names[25]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=25");
        if(lengths[26]!==122 || month_names[26]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=26");
        if(lengths[27]!==120 || month_names[27]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=27");
        if(lengths[28]!==120 || month_names[28]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=28");
        if(lengths[29]!==122 || month_names[29]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=29");
        if(lengths[30]!==122 || month_names[30]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=30");
        if(lengths[31]!==120 || month_names[31]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=31");
        if(lengths[32]!==123 || month_names[32]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=32");
        if(lengths[33]!==122 || month_names[33]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=33");
        if(lengths[34]!==123 || month_names[34]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=34");
        if(lengths[35]!==114 || month_names[35]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=35");
        if(lengths[36]!==123 || month_names[36]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=36");
        if(lengths[37]!==123 || month_names[37]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=37");
        if(lengths[38]!==122 || month_names[38]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=38");
        if(lengths[39]!==123 || month_names[39]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=39");
        if(lengths[40]!==122 || month_names[40]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=40");
        if(lengths[41]!==114 || month_names[41]!==21) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=41");
        if(lengths[42]!==118 || month_names[42]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=42");
        if(lengths[43]!==123 || month_names[43]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=43");
        if(lengths[44]!==123 || month_names[44]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=44");
        if(lengths[45]!==123 || month_names[45]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=7 index=45");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15055671 t=-15049671 months=46");
        verify_geometry(-15056905,-15056448,5000,-15058136,-15054508,9,167,38);
        if(lengths[0]!==108 || month_names[0]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=0");
        if(lengths[1]!==109 || month_names[1]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=1");
        if(lengths[2]!==99 || month_names[2]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=2");
        if(lengths[3]!==123 || month_names[3]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=3");
        if(lengths[4]!==76 || month_names[4]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=4");
        if(lengths[5]!==83 || month_names[5]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=5");
        if(lengths[6]!==115 || month_names[6]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=6");
        if(lengths[7]!==117 || month_names[7]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=7");
        if(lengths[8]!==110 || month_names[8]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=8");
        if(lengths[9]!==50 || month_names[9]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=9");
        if(lengths[10]!==113 || month_names[10]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=10");
        if(lengths[11]!==52 || month_names[11]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=11");
        if(lengths[12]!==66 || month_names[12]!==21) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=12");
        if(lengths[13]!==111 || month_names[13]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=13");
        if(lengths[14]!==109 || month_names[14]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=14");
        if(lengths[15]!==117 || month_names[15]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=15");
        if(lengths[16]!==90 || month_names[16]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=16");
        if(lengths[17]!==95 || month_names[17]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=17");
        if(lengths[18]!==104 || month_names[18]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=18");
        if(lengths[19]!==105 || month_names[19]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=19");
        if(lengths[20]!==113 || month_names[20]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=20");
        if(lengths[21]!==113 || month_names[21]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=21");
        if(lengths[22]!==13 || month_names[22]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=22");
        if(lengths[23]!==122 || month_names[23]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=23");
        if(lengths[24]!==96 || month_names[24]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=24");
        if(lengths[25]!==80 || month_names[25]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=25");
        if(lengths[26]!==110 || month_names[26]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=26");
        if(lengths[27]!==122 || month_names[27]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=27");
        if(lengths[28]!==25 || month_names[28]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=28");
        if(lengths[29]!==116 || month_names[29]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=29");
        if(lengths[30]!==121 || month_names[30]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=30");
        if(lengths[31]!==103 || month_names[31]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=31");
        if(lengths[32]!==66 || month_names[32]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=32");
        if(lengths[33]!==118 || month_names[33]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=33");
        if(lengths[34]!==76 || month_names[34]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=34");
        if(lengths[35]!==75 || month_names[35]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=35");
        if(lengths[36]!==117 || month_names[36]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=36");
        if(lengths[37]!==90 || month_names[37]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=8 index=37");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15056905 t=-15056448 months=38");
        verify_geometry(-15054437,-15053449,5000,-15055326,-15051795,14,10,43);
        if(lengths[0]!==121 || month_names[0]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=0");
        if(lengths[1]!==50 || month_names[1]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=1");
        if(lengths[2]!==70 || month_names[2]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=2");
        if(lengths[3]!==74 || month_names[3]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=3");
        if(lengths[4]!==13 || month_names[4]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=4");
        if(lengths[5]!==101 || month_names[5]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=5");
        if(lengths[6]!==98 || month_names[6]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=6");
        if(lengths[7]!==119 || month_names[7]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=7");
        if(lengths[8]!==98 || month_names[8]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=8");
        if(lengths[9]!==74 || month_names[9]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=9");
        if(lengths[10]!==118 || month_names[10]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=10");
        if(lengths[11]!==75 || month_names[11]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=11");
        if(lengths[12]!==106 || month_names[12]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=12");
        if(lengths[13]!==14 || month_names[13]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=13");
        if(lengths[14]!==64 || month_names[14]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=14");
        if(lengths[15]!==119 || month_names[15]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=15");
        if(lengths[16]!==45 || month_names[16]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=16");
        if(lengths[17]!==75 || month_names[17]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=17");
        if(lengths[18]!==122 || month_names[18]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=18");
        if(lengths[19]!==78 || month_names[19]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=19");
        if(lengths[20]!==72 || month_names[20]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=20");
        if(lengths[21]!==95 || month_names[21]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=21");
        if(lengths[22]!==119 || month_names[22]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=22");
        if(lengths[23]!==101 || month_names[23]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=23");
        if(lengths[24]!==113 || month_names[24]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=24");
        if(lengths[25]!==14 || month_names[25]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=25");
        if(lengths[26]!==71 || month_names[26]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=26");
        if(lengths[27]!==34 || month_names[27]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=27");
        if(lengths[28]!==43 || month_names[28]!==21) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=28");
        if(lengths[29]!==41 || month_names[29]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=29");
        if(lengths[30]!==119 || month_names[30]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=30");
        if(lengths[31]!==75 || month_names[31]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=31");
        if(lengths[32]!==69 || month_names[32]!==47) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=32");
        if(lengths[33]!==95 || month_names[33]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=33");
        if(lengths[34]!==123 || month_names[34]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=34");
        if(lengths[35]!==119 || month_names[35]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=35");
        if(lengths[36]!==89 || month_names[36]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=36");
        if(lengths[37]!==73 || month_names[37]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=37");
        if(lengths[38]!==56 || month_names[38]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=38");
        if(lengths[39]!==109 || month_names[39]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=39");
        if(lengths[40]!==118 || month_names[40]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=40");
        if(lengths[41]!==113 || month_names[41]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=41");
        if(lengths[42]!==36 || month_names[42]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=9 index=42");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15054437 t=-15053449 months=43");
        verify_geometry(-15058171,-15053171,5002,-15053677,-15049766,5,288,44);
        if(lengths[0]!==80 || month_names[0]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=0");
        if(lengths[1]!==81 || month_names[1]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=1");
        if(lengths[2]!==121 || month_names[2]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=2");
        if(lengths[3]!==105 || month_names[3]!==21) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=3");
        if(lengths[4]!==102 || month_names[4]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=4");
        if(lengths[5]!==24 || month_names[5]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=5");
        if(lengths[6]!==82 || month_names[6]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=6");
        if(lengths[7]!==83 || month_names[7]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=7");
        if(lengths[8]!==112 || month_names[8]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=8");
        if(lengths[9]!==9 || month_names[9]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=9");
        if(lengths[10]!==118 || month_names[10]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=10");
        if(lengths[11]!==64 || month_names[11]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=11");
        if(lengths[12]!==111 || month_names[12]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=12");
        if(lengths[13]!==120 || month_names[13]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=13");
        if(lengths[14]!==92 || month_names[14]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=14");
        if(lengths[15]!==67 || month_names[15]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=15");
        if(lengths[16]!==114 || month_names[16]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=16");
        if(lengths[17]!==123 || month_names[17]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=17");
        if(lengths[18]!==74 || month_names[18]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=18");
        if(lengths[19]!==71 || month_names[19]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=19");
        if(lengths[20]!==39 || month_names[20]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=20");
        if(lengths[21]!==116 || month_names[21]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=21");
        if(lengths[22]!==19 || month_names[22]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=22");
        if(lengths[23]!==123 || month_names[23]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=23");
        if(lengths[24]!==78 || month_names[24]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=24");
        if(lengths[25]!==42 || month_names[25]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=25");
        if(lengths[26]!==86 || month_names[26]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=26");
        if(lengths[27]!==72 || month_names[27]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=27");
        if(lengths[28]!==86 || month_names[28]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=28");
        if(lengths[29]!==108 || month_names[29]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=29");
        if(lengths[30]!==64 || month_names[30]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=30");
        if(lengths[31]!==114 || month_names[31]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=31");
        if(lengths[32]!==32 || month_names[32]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=32");
        if(lengths[33]!==114 || month_names[33]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=33");
        if(lengths[34]!==119 || month_names[34]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=34");
        if(lengths[35]!==111 || month_names[35]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=35");
        if(lengths[36]!==119 || month_names[36]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=36");
        if(lengths[37]!==94 || month_names[37]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=37");
        if(lengths[38]!==98 || month_names[38]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=38");
        if(lengths[39]!==103 || month_names[39]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=39");
        if(lengths[40]!==110 || month_names[40]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=40");
        if(lengths[41]!==69 || month_names[41]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=41");
        if(lengths[42]!==122 || month_names[42]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=42");
        if(lengths[43]!==120 || month_names[43]!==47) $fatal(1,"GEO_MONTH_MISMATCH case=10 index=43");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15058171 t=-15053171 months=44");
        verify_geometry(-15055671,-15057703,4999,-15061829,-15057703,15,433,34);
        if(lengths[0]!==123 || month_names[0]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=0");
        if(lengths[1]!==123 || month_names[1]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=1");
        if(lengths[2]!==122 || month_names[2]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=2");
        if(lengths[3]!==120 || month_names[3]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=3");
        if(lengths[4]!==123 || month_names[4]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=4");
        if(lengths[5]!==120 || month_names[5]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=5");
        if(lengths[6]!==120 || month_names[6]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=6");
        if(lengths[7]!==123 || month_names[7]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=7");
        if(lengths[8]!==121 || month_names[8]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=8");
        if(lengths[9]!==123 || month_names[9]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=9");
        if(lengths[10]!==123 || month_names[10]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=10");
        if(lengths[11]!==122 || month_names[11]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=11");
        if(lengths[12]!==122 || month_names[12]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=12");
        if(lengths[13]!==122 || month_names[13]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=13");
        if(lengths[14]!==123 || month_names[14]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=14");
        if(lengths[15]!==123 || month_names[15]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=15");
        if(lengths[16]!==123 || month_names[16]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=16");
        if(lengths[17]!==118 || month_names[17]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=17");
        if(lengths[18]!==120 || month_names[18]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=18");
        if(lengths[19]!==121 || month_names[19]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=19");
        if(lengths[20]!==122 || month_names[20]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=20");
        if(lengths[21]!==122 || month_names[21]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=21");
        if(lengths[22]!==123 || month_names[22]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=22");
        if(lengths[23]!==117 || month_names[23]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=23");
        if(lengths[24]!==121 || month_names[24]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=24");
        if(lengths[25]!==120 || month_names[25]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=25");
        if(lengths[26]!==123 || month_names[26]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=26");
        if(lengths[27]!==123 || month_names[27]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=27");
        if(lengths[28]!==118 || month_names[28]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=28");
        if(lengths[29]!==120 || month_names[29]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=29");
        if(lengths[30]!==119 || month_names[30]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=30");
        if(lengths[31]!==123 || month_names[31]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=31");
        if(lengths[32]!==119 || month_names[32]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=32");
        if(lengths[33]!==121 || month_names[33]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=11 index=33");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15055671 t=-15057703 months=34");
        verify_geometry(-15055671,-15057702,5000,-15057703,-15053459,15,1,45);
        if(lengths[0]!==115 || month_names[0]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=0");
        if(lengths[1]!==108 || month_names[1]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=1");
        if(lengths[2]!==119 || month_names[2]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=2");
        if(lengths[3]!==109 || month_names[3]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=3");
        if(lengths[4]!==106 || month_names[4]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=4");
        if(lengths[5]!==81 || month_names[5]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=5");
        if(lengths[6]!==115 || month_names[6]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=6");
        if(lengths[7]!==114 || month_names[7]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=7");
        if(lengths[8]!==117 || month_names[8]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=8");
        if(lengths[9]!==120 || month_names[9]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=9");
        if(lengths[10]!==98 || month_names[10]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=10");
        if(lengths[11]!==52 || month_names[11]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=11");
        if(lengths[12]!==81 || month_names[12]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=12");
        if(lengths[13]!==97 || month_names[13]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=13");
        if(lengths[14]!==121 || month_names[14]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=14");
        if(lengths[15]!==97 || month_names[15]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=15");
        if(lengths[16]!==115 || month_names[16]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=16");
        if(lengths[17]!==96 || month_names[17]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=17");
        if(lengths[18]!==107 || month_names[18]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=18");
        if(lengths[19]!==61 || month_names[19]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=19");
        if(lengths[20]!==106 || month_names[20]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=20");
        if(lengths[21]!==115 || month_names[21]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=21");
        if(lengths[22]!==119 || month_names[22]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=22");
        if(lengths[23]!==39 || month_names[23]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=23");
        if(lengths[24]!==84 || month_names[24]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=24");
        if(lengths[25]!==103 || month_names[25]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=25");
        if(lengths[26]!==115 || month_names[26]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=26");
        if(lengths[27]!==107 || month_names[27]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=27");
        if(lengths[28]!==55 || month_names[28]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=28");
        if(lengths[29]!==119 || month_names[29]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=29");
        if(lengths[30]!==97 || month_names[30]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=30");
        if(lengths[31]!==50 || month_names[31]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=31");
        if(lengths[32]!==122 || month_names[32]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=32");
        if(lengths[33]!==110 || month_names[33]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=33");
        if(lengths[34]!==81 || month_names[34]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=34");
        if(lengths[35]!==54 || month_names[35]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=35");
        if(lengths[36]!==101 || month_names[36]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=36");
        if(lengths[37]!==83 || month_names[37]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=37");
        if(lengths[38]!==88 || month_names[38]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=38");
        if(lengths[39]!==40 || month_names[39]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=39");
        if(lengths[40]!==25 || month_names[40]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=40");
        if(lengths[41]!==77 || month_names[41]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=41");
        if(lengths[42]!==98 || month_names[42]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=42");
        if(lengths[43]!==122 || month_names[43]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=43");
        if(lengths[44]!==105 || month_names[44]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=12 index=44");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15055671 t=-15057702 months=45");
        verify_geometry(-15055671,-15053459,5000,-15057703,-15053459,13,218,45);
        if(lengths[0]!==115 || month_names[0]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=0");
        if(lengths[1]!==108 || month_names[1]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=1");
        if(lengths[2]!==119 || month_names[2]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=2");
        if(lengths[3]!==109 || month_names[3]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=3");
        if(lengths[4]!==106 || month_names[4]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=4");
        if(lengths[5]!==81 || month_names[5]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=5");
        if(lengths[6]!==115 || month_names[6]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=6");
        if(lengths[7]!==114 || month_names[7]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=7");
        if(lengths[8]!==117 || month_names[8]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=8");
        if(lengths[9]!==120 || month_names[9]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=9");
        if(lengths[10]!==98 || month_names[10]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=10");
        if(lengths[11]!==52 || month_names[11]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=11");
        if(lengths[12]!==81 || month_names[12]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=12");
        if(lengths[13]!==97 || month_names[13]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=13");
        if(lengths[14]!==121 || month_names[14]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=14");
        if(lengths[15]!==97 || month_names[15]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=15");
        if(lengths[16]!==115 || month_names[16]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=16");
        if(lengths[17]!==96 || month_names[17]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=17");
        if(lengths[18]!==107 || month_names[18]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=18");
        if(lengths[19]!==61 || month_names[19]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=19");
        if(lengths[20]!==106 || month_names[20]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=20");
        if(lengths[21]!==115 || month_names[21]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=21");
        if(lengths[22]!==119 || month_names[22]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=22");
        if(lengths[23]!==39 || month_names[23]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=23");
        if(lengths[24]!==84 || month_names[24]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=24");
        if(lengths[25]!==103 || month_names[25]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=25");
        if(lengths[26]!==115 || month_names[26]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=26");
        if(lengths[27]!==107 || month_names[27]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=27");
        if(lengths[28]!==55 || month_names[28]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=28");
        if(lengths[29]!==119 || month_names[29]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=29");
        if(lengths[30]!==97 || month_names[30]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=30");
        if(lengths[31]!==50 || month_names[31]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=31");
        if(lengths[32]!==122 || month_names[32]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=32");
        if(lengths[33]!==110 || month_names[33]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=33");
        if(lengths[34]!==81 || month_names[34]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=34");
        if(lengths[35]!==54 || month_names[35]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=35");
        if(lengths[36]!==101 || month_names[36]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=36");
        if(lengths[37]!==83 || month_names[37]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=37");
        if(lengths[38]!==88 || month_names[38]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=38");
        if(lengths[39]!==40 || month_names[39]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=39");
        if(lengths[40]!==25 || month_names[40]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=40");
        if(lengths[41]!==77 || month_names[41]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=41");
        if(lengths[42]!==98 || month_names[42]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=42");
        if(lengths[43]!==122 || month_names[43]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=43");
        if(lengths[44]!==105 || month_names[44]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=13 index=44");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15055671 t=-15053459 months=45");
        verify_geometry(-15055671,-15053458,5001,-15053459,-15047892,9,1,46);
        if(lengths[0]!==123 || month_names[0]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=0");
        if(lengths[1]!==120 || month_names[1]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=1");
        if(lengths[2]!==121 || month_names[2]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=2");
        if(lengths[3]!==121 || month_names[3]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=3");
        if(lengths[4]!==119 || month_names[4]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=4");
        if(lengths[5]!==123 || month_names[5]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=5");
        if(lengths[6]!==123 || month_names[6]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=6");
        if(lengths[7]!==122 || month_names[7]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=7");
        if(lengths[8]!==118 || month_names[8]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=8");
        if(lengths[9]!==123 || month_names[9]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=9");
        if(lengths[10]!==120 || month_names[10]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=10");
        if(lengths[11]!==123 || month_names[11]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=11");
        if(lengths[12]!==123 || month_names[12]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=12");
        if(lengths[13]!==118 || month_names[13]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=13");
        if(lengths[14]!==120 || month_names[14]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=14");
        if(lengths[15]!==117 || month_names[15]!==47) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=15");
        if(lengths[16]!==123 || month_names[16]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=16");
        if(lengths[17]!==118 || month_names[17]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=17");
        if(lengths[18]!==120 || month_names[18]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=18");
        if(lengths[19]!==121 || month_names[19]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=19");
        if(lengths[20]!==121 || month_names[20]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=20");
        if(lengths[21]!==123 || month_names[21]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=21");
        if(lengths[22]!==123 || month_names[22]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=22");
        if(lengths[23]!==123 || month_names[23]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=23");
        if(lengths[24]!==123 || month_names[24]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=24");
        if(lengths[25]!==116 || month_names[25]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=25");
        if(lengths[26]!==122 || month_names[26]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=26");
        if(lengths[27]!==120 || month_names[27]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=27");
        if(lengths[28]!==120 || month_names[28]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=28");
        if(lengths[29]!==122 || month_names[29]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=29");
        if(lengths[30]!==122 || month_names[30]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=30");
        if(lengths[31]!==120 || month_names[31]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=31");
        if(lengths[32]!==123 || month_names[32]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=32");
        if(lengths[33]!==122 || month_names[33]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=33");
        if(lengths[34]!==123 || month_names[34]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=34");
        if(lengths[35]!==114 || month_names[35]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=35");
        if(lengths[36]!==123 || month_names[36]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=36");
        if(lengths[37]!==123 || month_names[37]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=37");
        if(lengths[38]!==122 || month_names[38]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=38");
        if(lengths[39]!==123 || month_names[39]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=39");
        if(lengths[40]!==122 || month_names[40]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=40");
        if(lengths[41]!==114 || month_names[41]!==21) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=41");
        if(lengths[42]!==118 || month_names[42]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=42");
        if(lengths[43]!==123 || month_names[43]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=43");
        if(lengths[44]!==123 || month_names[44]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=44");
        if(lengths[45]!==123 || month_names[45]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=14 index=45");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15055671 t=-15053458 months=46");
        verify_geometry(-15105671,-15105671,5000,-15107347,-15101857,15,63,47);
        if(lengths[0]!==122 || month_names[0]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=0");
        if(lengths[1]!==121 || month_names[1]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=1");
        if(lengths[2]!==122 || month_names[2]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=2");
        if(lengths[3]!==121 || month_names[3]!==21) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=3");
        if(lengths[4]!==122 || month_names[4]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=4");
        if(lengths[5]!==123 || month_names[5]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=5");
        if(lengths[6]!==123 || month_names[6]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=6");
        if(lengths[7]!==114 || month_names[7]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=7");
        if(lengths[8]!==123 || month_names[8]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=8");
        if(lengths[9]!==123 || month_names[9]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=9");
        if(lengths[10]!==114 || month_names[10]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=10");
        if(lengths[11]!==116 || month_names[11]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=11");
        if(lengths[12]!==121 || month_names[12]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=12");
        if(lengths[13]!==120 || month_names[13]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=13");
        if(lengths[14]!==121 || month_names[14]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=14");
        if(lengths[15]!==120 || month_names[15]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=15");
        if(lengths[16]!==120 || month_names[16]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=16");
        if(lengths[17]!==115 || month_names[17]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=17");
        if(lengths[18]!==113 || month_names[18]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=18");
        if(lengths[19]!==99 || month_names[19]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=19");
        if(lengths[20]!==122 || month_names[20]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=20");
        if(lengths[21]!==112 || month_names[21]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=21");
        if(lengths[22]!==100 || month_names[22]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=22");
        if(lengths[23]!==119 || month_names[23]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=23");
        if(lengths[24]!==120 || month_names[24]!==47) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=24");
        if(lengths[25]!==115 || month_names[25]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=25");
        if(lengths[26]!==123 || month_names[26]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=26");
        if(lengths[27]!==105 || month_names[27]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=27");
        if(lengths[28]!==122 || month_names[28]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=28");
        if(lengths[29]!==123 || month_names[29]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=29");
        if(lengths[30]!==122 || month_names[30]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=30");
        if(lengths[31]!==121 || month_names[31]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=31");
        if(lengths[32]!==122 || month_names[32]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=32");
        if(lengths[33]!==112 || month_names[33]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=33");
        if(lengths[34]!==112 || month_names[34]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=34");
        if(lengths[35]!==118 || month_names[35]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=35");
        if(lengths[36]!==119 || month_names[36]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=36");
        if(lengths[37]!==115 || month_names[37]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=37");
        if(lengths[38]!==98 || month_names[38]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=38");
        if(lengths[39]!==114 || month_names[39]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=39");
        if(lengths[40]!==118 || month_names[40]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=40");
        if(lengths[41]!==104 || month_names[41]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=41");
        if(lengths[42]!==122 || month_names[42]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=42");
        if(lengths[43]!==121 || month_names[43]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=43");
        if(lengths[44]!==106 || month_names[44]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=44");
        if(lengths[45]!==115 || month_names[45]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=45");
        if(lengths[46]!==117 || month_names[46]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=15 index=46");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15105671 t=-15105671 months=47");
        verify_geometry(-15005671,-15005671,5000,-15011119,-15005659,13,708,45);
        if(lengths[0]!==121 || month_names[0]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=0");
        if(lengths[1]!==122 || month_names[1]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=1");
        if(lengths[2]!==123 || month_names[2]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=2");
        if(lengths[3]!==119 || month_names[3]!==21) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=3");
        if(lengths[4]!==120 || month_names[4]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=4");
        if(lengths[5]!==123 || month_names[5]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=5");
        if(lengths[6]!==123 || month_names[6]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=6");
        if(lengths[7]!==116 || month_names[7]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=7");
        if(lengths[8]!==122 || month_names[8]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=8");
        if(lengths[9]!==119 || month_names[9]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=9");
        if(lengths[10]!==121 || month_names[10]!==47) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=10");
        if(lengths[11]!==122 || month_names[11]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=11");
        if(lengths[12]!==123 || month_names[12]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=12");
        if(lengths[13]!==121 || month_names[13]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=13");
        if(lengths[14]!==123 || month_names[14]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=14");
        if(lengths[15]!==123 || month_names[15]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=15");
        if(lengths[16]!==123 || month_names[16]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=16");
        if(lengths[17]!==123 || month_names[17]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=17");
        if(lengths[18]!==123 || month_names[18]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=18");
        if(lengths[19]!==123 || month_names[19]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=19");
        if(lengths[20]!==123 || month_names[20]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=20");
        if(lengths[21]!==123 || month_names[21]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=21");
        if(lengths[22]!==121 || month_names[22]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=22");
        if(lengths[23]!==120 || month_names[23]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=23");
        if(lengths[24]!==123 || month_names[24]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=24");
        if(lengths[25]!==122 || month_names[25]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=25");
        if(lengths[26]!==121 || month_names[26]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=26");
        if(lengths[27]!==115 || month_names[27]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=27");
        if(lengths[28]!==122 || month_names[28]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=28");
        if(lengths[29]!==120 || month_names[29]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=29");
        if(lengths[30]!==120 || month_names[30]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=30");
        if(lengths[31]!==123 || month_names[31]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=31");
        if(lengths[32]!==123 || month_names[32]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=32");
        if(lengths[33]!==123 || month_names[33]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=33");
        if(lengths[34]!==123 || month_names[34]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=34");
        if(lengths[35]!==121 || month_names[35]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=35");
        if(lengths[36]!==122 || month_names[36]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=36");
        if(lengths[37]!==123 || month_names[37]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=37");
        if(lengths[38]!==120 || month_names[38]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=38");
        if(lengths[39]!==121 || month_names[39]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=39");
        if(lengths[40]!==122 || month_names[40]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=40");
        if(lengths[41]!==123 || month_names[41]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=41");
        if(lengths[42]!==119 || month_names[42]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=42");
        if(lengths[43]!==116 || month_names[43]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=43");
        if(lengths[44]!==118 || month_names[44]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=16 index=44");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15005671 t=-15005671 months=45");
        verify_geometry(-15058171,-15045671,5003,-15049766,-15045219,16,1565,46);
        if(lengths[0]!==109 || month_names[0]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=0");
        if(lengths[1]!==38 || month_names[1]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=1");
        if(lengths[2]!==118 || month_names[2]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=2");
        if(lengths[3]!==94 || month_names[3]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=3");
        if(lengths[4]!==53 || month_names[4]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=4");
        if(lengths[5]!==114 || month_names[5]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=5");
        if(lengths[6]!==108 || month_names[6]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=6");
        if(lengths[7]!==80 || month_names[7]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=7");
        if(lengths[8]!==115 || month_names[8]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=8");
        if(lengths[9]!==111 || month_names[9]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=9");
        if(lengths[10]!==74 || month_names[10]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=10");
        if(lengths[11]!==102 || month_names[11]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=11");
        if(lengths[12]!==104 || month_names[12]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=12");
        if(lengths[13]!==65 || month_names[13]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=13");
        if(lengths[14]!==94 || month_names[14]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=14");
        if(lengths[15]!==111 || month_names[15]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=15");
        if(lengths[16]!==98 || month_names[16]!==21) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=16");
        if(lengths[17]!==89 || month_names[17]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=17");
        if(lengths[18]!==104 || month_names[18]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=18");
        if(lengths[19]!==101 || month_names[19]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=19");
        if(lengths[20]!==89 || month_names[20]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=20");
        if(lengths[21]!==77 || month_names[21]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=21");
        if(lengths[22]!==83 || month_names[22]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=22");
        if(lengths[23]!==92 || month_names[23]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=23");
        if(lengths[24]!==101 || month_names[24]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=24");
        if(lengths[25]!==70 || month_names[25]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=25");
        if(lengths[26]!==120 || month_names[26]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=26");
        if(lengths[27]!==103 || month_names[27]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=27");
        if(lengths[28]!==117 || month_names[28]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=28");
        if(lengths[29]!==100 || month_names[29]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=29");
        if(lengths[30]!==111 || month_names[30]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=30");
        if(lengths[31]!==119 || month_names[31]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=31");
        if(lengths[32]!==108 || month_names[32]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=32");
        if(lengths[33]!==97 || month_names[33]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=33");
        if(lengths[34]!==91 || month_names[34]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=34");
        if(lengths[35]!==109 || month_names[35]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=35");
        if(lengths[36]!==90 || month_names[36]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=36");
        if(lengths[37]!==108 || month_names[37]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=37");
        if(lengths[38]!==117 || month_names[38]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=38");
        if(lengths[39]!==110 || month_names[39]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=39");
        if(lengths[40]!==121 || month_names[40]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=40");
        if(lengths[41]!==96 || month_names[41]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=41");
        if(lengths[42]!==89 || month_names[42]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=42");
        if(lengths[43]!==122 || month_names[43]!==47) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=43");
        if(lengths[44]!==108 || month_names[44]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=44");
        if(lengths[45]!==117 || month_names[45]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=17 index=45");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15058171 t=-15045671 months=46");
        verify_geometry(-15053171,-15065671,4996,-15070673,-15064992,16,171,47);
        if(lengths[0]!==122 || month_names[0]!==3) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=0");
        if(lengths[1]!==121 || month_names[1]!==4) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=1");
        if(lengths[2]!==123 || month_names[2]!==38) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=2");
        if(lengths[3]!==121 || month_names[3]!==12) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=3");
        if(lengths[4]!==123 || month_names[4]!==19) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=4");
        if(lengths[5]!==121 || month_names[5]!==23) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=5");
        if(lengths[6]!==123 || month_names[6]!==2) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=6");
        if(lengths[7]!==118 || month_names[7]!==29) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=7");
        if(lengths[8]!==120 || month_names[8]!==27) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=8");
        if(lengths[9]!==122 || month_names[9]!==25) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=9");
        if(lengths[10]!==123 || month_names[10]!==15) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=10");
        if(lengths[11]!==121 || month_names[11]!==21) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=11");
        if(lengths[12]!==120 || month_names[12]!==22) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=12");
        if(lengths[13]!==114 || month_names[13]!==28) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=13");
        if(lengths[14]!==120 || month_names[14]!==10) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=14");
        if(lengths[15]!==123 || month_names[15]!==39) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=15");
        if(lengths[16]!==122 || month_names[16]!==18) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=16");
        if(lengths[17]!==122 || month_names[17]!==31) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=17");
        if(lengths[18]!==123 || month_names[18]!==16) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=18");
        if(lengths[19]!==123 || month_names[19]!==40) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=19");
        if(lengths[20]!==123 || month_names[20]!==47) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=20");
        if(lengths[21]!==123 || month_names[21]!==11) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=21");
        if(lengths[22]!==122 || month_names[22]!==44) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=22");
        if(lengths[23]!==123 || month_names[23]!==20) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=23");
        if(lengths[24]!==121 || month_names[24]!==13) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=24");
        if(lengths[25]!==120 || month_names[25]!==35) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=25");
        if(lengths[26]!==111 || month_names[26]!==46) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=26");
        if(lengths[27]!==117 || month_names[27]!==14) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=27");
        if(lengths[28]!==119 || month_names[28]!==5) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=28");
        if(lengths[29]!==122 || month_names[29]!==43) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=29");
        if(lengths[30]!==122 || month_names[30]!==42) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=30");
        if(lengths[31]!==120 || month_names[31]!==32) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=31");
        if(lengths[32]!==123 || month_names[32]!==26) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=32");
        if(lengths[33]!==120 || month_names[33]!==30) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=33");
        if(lengths[34]!==117 || month_names[34]!==8) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=34");
        if(lengths[35]!==122 || month_names[35]!==6) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=35");
        if(lengths[36]!==121 || month_names[36]!==1) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=36");
        if(lengths[37]!==122 || month_names[37]!==36) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=37");
        if(lengths[38]!==122 || month_names[38]!==45) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=38");
        if(lengths[39]!==116 || month_names[39]!==41) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=39");
        if(lengths[40]!==121 || month_names[40]!==9) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=40");
        if(lengths[41]!==123 || month_names[41]!==24) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=41");
        if(lengths[42]!==122 || month_names[42]!==37) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=42");
        if(lengths[43]!==118 || month_names[43]!==33) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=43");
        if(lengths[44]!==123 || month_names[44]!==34) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=44");
        if(lengths[45]!==122 || month_names[45]!==17) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=45");
        if(lengths[46]!==121 || month_names[46]!==7) $fatal(1,"GEO_MONTH_MISMATCH case=18 index=46");
        $display("NATIVE_GEOMETRY_CASE_PASS c=-15053171 t=-15065671 months=47");
        if(cases!=18) $fatal(1,"GEO_CASE_COUNT");
        $display("NATIVE_GENERAL_GEOMETRY_PASS cases=18 QA_ONLY");
        $finish;
    end
endmodule
