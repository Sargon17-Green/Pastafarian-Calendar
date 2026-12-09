#define _GNU_SOURCE
#include <malloc.h>
#include <stdint.h>
#include <stdio.h>

/* 返回由 glibc 分配器提供的实际可用载荷字节数。 */
size_t qa_malloc_usable_size(void *pointer) {
    if (pointer == NULL) {
        return 0;
    }
    return malloc_usable_size(pointer);
}

/* 读取当前及历史峰值虚拟内存/RSS；所有数值均以字节返回。 */
int qa_proc_memory(uint64_t *vm_size,
                   uint64_t *vm_rss,
                   uint64_t *vm_peak,
                   uint64_t *vm_hwm) {
    FILE *status_file;
    char line[256];
    unsigned long long value_kib;
    unsigned int found = 0;

    if (vm_size == NULL || vm_rss == NULL || vm_peak == NULL || vm_hwm == NULL) {
        return -1;
    }
    *vm_size = 0;
    *vm_rss = 0;
    *vm_peak = 0;
    *vm_hwm = 0;

    status_file = fopen("/proc/self/status", "r");
    if (status_file == NULL) {
        return -2;
    }
    while (fgets(line, sizeof(line), status_file) != NULL) {
        if (sscanf(line, "VmSize: %llu kB", &value_kib) == 1) {
            *vm_size = (uint64_t)value_kib * 1024U;
            found |= 1U;
        } else if (sscanf(line, "VmRSS: %llu kB", &value_kib) == 1) {
            *vm_rss = (uint64_t)value_kib * 1024U;
            found |= 2U;
        } else if (sscanf(line, "VmPeak: %llu kB", &value_kib) == 1) {
            *vm_peak = (uint64_t)value_kib * 1024U;
            found |= 4U;
        } else if (sscanf(line, "VmHWM: %llu kB", &value_kib) == 1) {
            *vm_hwm = (uint64_t)value_kib * 1024U;
            found |= 8U;
        }
    }
    fclose(status_file);
    return found == 15U ? 0 : -3;
}
