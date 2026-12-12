// حجب خلايا النداء في نموذج عددي عند العودة. لا نقل أو تحرير أو تعديل لخلايا المصدر.
#include <cstring>
unsigned char hidden[cap];
int input_end, floor_addr;
long long totals[41], links[41], checked_reads, multi;
inline void valid(int p) {
    assert(0<=p && p<z && (p<input_end || p>=floor_addr));
    assert(!hidden[p]);
}
struct Closure {
    int begin,n=0,slots[8192];
    explicit Closure(int b):begin(b){}
    void span(int p,int count){
        assert(count>=1 && p>=0 && p<=z-count);
        for(int j=0;j<count;++j){
            valid(p+j);
            if(p+j>=begin){
                assert(n<8192);
                slots[n++]=p+j;
            }
        }
    }
    void integer(int p){
        span(p,2);
        int digits=cell[p+1];
        assert(1<=digits && digits<=64);
        span(p+2,digits);
        assert(-1<=cell[p] && cell[p]<=1);
        for(int i=0;i<digits;++i)assert(0<=cell[p+2+i] && cell[p+2+i]<512);
        assert(cell[p]==0 ? (digits==1 && cell[p+2]==0) : (cell[p+1+digits]!=0));
    }
    void array(int p,int size,bool handles){
        span(p,size+1);assert(cell[p]==size);
        if(handles) for(int j=1;j<=size;++j)integer(cell[p+j]);
    }
    void mark(int id,int p){
        switch(id){
        case 1:case 2:case 3:case 4:case 5:case 12:case 20:
        case 26:case 27:case 28:case 32:case 36: break;
        case 15:span(p,2);integer(cell[p]);integer(cell[p+1]);break;
        case 24:
            array(p,46,false);
            for(int i=1;i<=46;++i)array(cell[p+i],5,true);
            break;
        case 29:array(p,7,true);break;
        case 31:array(p,46,true);break;
        case 33:{
            span(p,2);int q=cell[p+1];valid(q);
            assert(0<=cell[q] && cell[q]<=5);
            array(q,cell[q],false);break;
        }
        case 34:case 35:array(p,6,false);break;
        case 37:case 39:array(p,6,true);break;
        case 38:case 40:
            span(p,3);assert(cell[p]==2);
            array(cell[p+1],6,true);array(cell[p+2],6,false);break;
        case 0:case 6:case 7:case 8:case 9:case 10:case 11:case 13:
        case 14:case 16:case 17:case 18:case 19:case 21:case 22:case 23:
        case 25:case 30:integer(p);break;
        default:abort();
        }
    }
};
void finish(int id,int before,int result){
    ++totals[id];
    if(id>=1 && id<=4){assert(z==before);return;}
    Closure out(before);
    out.mark(id,result);
    // تختبر mark كل خلية قبل حجب النطاق. لا يمكن إحياء خلية محجوبة سلفاً.
    memset(hidden+before,1,z-before);
    for(int i=0;i<out.n;++i)hidden[out.slots[i]]=0;
    links[id]+=out.n;
    if(out.n)++multi;
}
