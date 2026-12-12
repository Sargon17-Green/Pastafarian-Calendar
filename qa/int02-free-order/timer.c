#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <time.h>

/* 每批只取两次线程时间，计时区间内不输出收据。 */
int qa_read_cpu(uint64_t *out) {
    struct timespec t;
    if (clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t)) return -1;
    *out = (uint64_t)t.tv_sec * UINT64_C(1000000000) + (uint64_t)t.tv_nsec;
    return 0;
}
