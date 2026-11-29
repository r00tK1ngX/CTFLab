#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <openssl/sha.h>
#include <stdbool.h>

static const char *prefix;
static int prefix_len;
static int zero_bits;
static volatile bool found = false;
static unsigned long long winning_nonce = 0;

void *worker(void *arg) {
    int thread_id = *(int *)arg;
    unsigned long long nonce = thread_id;
    char buffer[128];
    unsigned char digest[SHA256_DIGEST_LENGTH];

    int full_bytes = zero_bits / 8;
    int rem_bits = zero_bits % 8;
    unsigned char mask = rem_bits ? (0xFF << (8 - rem_bits)) : 0;

    memcpy(buffer, prefix, prefix_len);

    while (!found) {
        int n_len = sprintf(buffer + prefix_len, "%llu", nonce);
        SHA256((unsigned char *)buffer, prefix_len + n_len, digest);

        bool match = true;
        for (int i = 0; i < full_bytes; i++) {
            if (digest[i] != 0) {
                match = false;
                break;
            }
        }
        if (match && rem_bits > 0) {
            if ((digest[full_bytes] & mask) != 0) {
                match = false;
            }
        }

        if (match) {
            winning_nonce = nonce;
            found = true;
            break;
        }

        nonce += 8;
    }
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "Usage: %s <prefix> <zero_bits>\n", argv[0]);
        return 1;
    }
    prefix = argv[1];
    prefix_len = strlen(prefix);
    zero_bits = atoi(argv[2]);

    int num_threads = 8;
    pthread_t threads[8];
    int tids[8];

    for (int i = 0; i < num_threads; i++) {
        tids[i] = i;
        pthread_create(&threads[i], NULL, worker, &tids[i]);
    }

    for (int i = 0; i < num_threads; i++) {
        pthread_join(threads[i], NULL);
    }

    printf("%llu\n", winning_nonce);
    return 0;
}
