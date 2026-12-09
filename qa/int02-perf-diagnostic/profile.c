#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <inttypes.h>
/* 单线程诊断：每次服务调用测量线程CPU；不包含收据输出时间。 */
static const char *const names[]={"COPY","EXPORT-CHUNKS","MUL","MUL-SMALL-N","DIV-SMALL-N","ADD","FREE-A"};
enum { N=7 };
struct stat { uint64_t calls,a,b,out,pairs,ns,peak,live,scan; };
static struct stat stats[N];
static int phase,row,current=-1;
static uint64_t start,a0,b0,scan0;
static uint64_t now(void) {
    struct timespec t;
    if(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t)!=0) abort();
    return (uint64_t)t.tv_sec*UINT64_C(1000000000)+(uint64_t)t.tv_nsec;
}
int qa_prof_start(int p,int r) {
    if(current!=-1) abort();
    phase=p; row=r; memset(stats,0,sizeof stats);
    return 0;
}
int qa_prof_begin(const char *op,uint64_t a,uint64_t b,uint64_t scan) {
    if(!phase) return 0;
    if(current!=-1) abort();
    char key[17]; memcpy(key,op,16); key[16]=0;
    for(int i=15;i>=0 && key[i]==' ';--i) key[i]=0;
    for(int i=0;i<N;++i) if(strcmp(key,names[i])==0){current=i;break;}
    if(current<0) {fprintf(stderr,"DIAG_UNKNOWN %s\n",key);abort();}
    a0=a; b0=(current==2||current==5)?b:0; scan0=scan; start=now();
    return 0;
}
int qa_prof_end(uint64_t out,unsigned int status,uint64_t live,uint64_t peak,uint64_t scan) {
    if(!phase) return 0;
    uint64_t end=now();
    if(current<0 || end<start || scan<scan0) abort();
    struct stat *s=&stats[current];
    s->calls++;s->a+=a0;s->b+=b0;
    if(current==0||current==2||current==3||current==4||current==5)s->out+=out;
    if(current==2)s->pairs+=a0*b0;
    s->ns+=end-start;s->live=live;s->scan+=scan-scan0;
    if(peak>s->peak)s->peak=peak;
    current=-1;
    if(status){fprintf(stderr,"DIAG_SERVICE_ERROR %u\n",status);fflush(stderr);}
    return 0;
}
int qa_prof_emit(int processed,int complete) {
    if(current!=-1 || !phase) abort();
    printf("DIAG_PHASE %d %d %d %d\n",phase,row,processed,complete);
    for(int i=0;i<N;++i) {
        const struct stat *s=&stats[i];
        if(s->calls) printf("DIAG_STAT %d %d %d %d %s %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
            phase,row,processed,complete,names[i],s->calls,s->a,s->b,s->out,s->pairs,s->ns,s->peak,s->live,s->scan);
    }
    fflush(stdout);
    return 0;
}
int qa_prof_stop(void){if(current!=-1)abort();phase=0;return 0;}
