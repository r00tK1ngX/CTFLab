/* Brute-force XorShift32 seed (30-bit) for LWE noise, filtered by null-space relations.
 * Filter: y^T (b - e) == 0 (mod q) for each null vector y (y^T A == 0 mod q).
 * Build: gcc -O3 -march=native -fopenmp -o seedscan seedscan.c
 * Run:   ./seedscan filter.bin [hi_seed]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

#define MAXM 300

static uint32_t q, M, K;
static uint32_t b[MAXM];
static uint32_t Y[8][MAXM];

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s filter.bin [hi]\n", argv[0]); return 1; }
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror("open"); return 1; }
    if (fread(&q, 4, 1, f) != 1 || fread(&M, 4, 1, f) != 1 || fread(&K, 4, 1, f) != 1) return 1;
    if (M > MAXM || K > 8) { fprintf(stderr, "bad header M=%u K=%u\n", M, K); return 1; }
    if (fread(b, 4, M, f) != M) return 1;
    for (uint32_t k = 0; k < K; k++)
        if (fread(Y[k], 4, M, f) != M) return 1;
    fclose(f);

    uint64_t hi = (argc > 2) ? strtoull(argv[2], NULL, 10) : (1ULL << 30);
    uint64_t hits = 0;
    double t0 = (double)clock() / CLOCKS_PER_SEC;

#pragma omp parallel for schedule(static) reduction(+:hits)
    for (uint64_t seed = 0; seed < hi; seed++) {
        uint32_t x = (uint32_t)(seed & 0xFFFFFFFFu);
        if (x == 0) x = 1;
        int64_t acc0 = 0, acc1 = 0;
        const uint32_t *y0 = Y[0], *y1 = Y[1];
        for (uint32_t i = 0; i < M; i++) {
            x ^= x << 13;
            x ^= x >> 17;
            x ^= x << 5;
            int e = (int)(x % 201u) - 100;
            int64_t t = (int64_t)b[i] - e;
            acc0 += (int64_t)y0[i] * t;
            acc1 += (int64_t)y1[i] * t;
        }
        if (acc0 % (int64_t)q == 0 && acc1 % (int64_t)q == 0) {
#pragma omp critical
            { printf("HIT seed=%llu\n", (unsigned long long)seed); fflush(stdout); }
            hits++;
        }
    }
    double dt = (double)clock() / CLOCKS_PER_SEC - t0;
    fprintf(stderr, "scanned up to %llu in %.1fs (cpu), hits=%llu\n",
            (unsigned long long)hi, dt, (unsigned long long)hits);
    return 0;
}
