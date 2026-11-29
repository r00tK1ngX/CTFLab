#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <stdbool.h>

#define MAX_TICKS 4000
#define Y_MIN 3073
#define Y_MAX 119807
#define Y_BINS 240
#define V_BINS 40
#define MAX_ARENA 10000000

uint32_t xorshift32(uint32_t *state) {
    uint32_t x = *state;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *state = x;
    return x;
}

typedef struct {
    int x;
    int y_gap;
    int scored;
} Pipe;

typedef struct {
    int top;
    int bot;
} Box;

Box tick_boxes[MAX_TICKS][5];
int num_boxes[MAX_TICKS];
int score_at_tick[MAX_TICKS];

void precompute_pipes(uint32_t seed) {
    uint32_t rng = (seed == 0) ? 1 : seed;
    Pipe pipes[5];
    for (int i = 0; i < 5; i++) {
        pipes[i].x = ((i * 270) + 1040) << 8;
        rng = xorshift32(&rng);
        pipes[i].y_gap = (rng % 231) + 125;
        pipes[i].scored = 0;
    }

    int cur_score = 0;
    for (int t = 0; t < MAX_TICKS; t++) {
        for (int i = 0; i < 5; i++) {
            pipes[i].x -= 717;
        }

        int b_cnt = 0;
        for (int i = 0; i < 5; i++) {
            if (pipes[i].x > 0x7800 && pipes[i].x <= 0xd3ff) {
                tick_boxes[t][b_cnt].top = ((pipes[i].y_gap - 87) << 8) + 3071;
                tick_boxes[t][b_cnt].bot = ((pipes[i].y_gap + 87) << 8) - 3071;
                b_cnt++;
            }
            if (!pipes[i].scored && pipes[i].x <= 0x77ff) {
                pipes[i].scored = 1;
                cur_score++;
            }
        }
        num_boxes[t] = b_cnt;
        score_at_tick[t] = cur_score;

        for (int i = 0; i < 5; i++) {
            if (pipes[i].x < -17408) {
                int max_x = pipes[0].x;
                for (int j = 1; j < 5; j++) {
                    if (pipes[j].x > max_x) max_x = pipes[j].x;
                }
                pipes[i].x = max_x + 69120;
                rng = xorshift32(&rng);
                pipes[i].y_gap = (rng % 231) + 125;
                pipes[i].scored = 0;
            }
        }
    }
}

typedef struct {
    int y;
    int vy;
    int parent_idx;
    int tick;
    uint8_t flap;
} Node;

Node arena[MAX_ARENA];
int arena_size = 0;

int cur_indices[5000];
int next_indices[5000];
uint8_t visited_bin[Y_BINS][V_BINS];

int solve(uint32_t seed, int target_score, int *out_flaps, int *out_ticks) {
    precompute_pipes(seed);

    arena_size = 0;
    arena[0] = (Node){.y = 0xf000, .vy = 0, .parent_idx = -1, .tick = 0, .flap = 0};
    arena_size = 1;

    cur_indices[0] = 0;
    int cur_cnt = 1;

    int winning_node = -1;
    int winning_tick = -1;

    for (int t = 0; t < MAX_TICKS; t++) {
        if (score_at_tick[t] >= target_score) {
            winning_tick = t + 1;
            winning_node = cur_indices[0];
            break;
        }

        memset(visited_bin, 0, sizeof(visited_bin));
        int next_cnt = 0;

        for (int i = 0; i < cur_cnt; i++) {
            int p_idx = cur_indices[i];
            Node s = arena[p_idx];

            // Action 0: No flap
            {
                int n_vy = s.vy + 67;
                if (n_vy > 2048) n_vy = 2048;
                int n_y = s.y + n_vy;

                if (n_y > Y_MIN && n_y <= Y_MAX) {
                    bool safe = true;
                    for (int b = 0; b < num_boxes[t]; b++) {
                        if (n_y <= tick_boxes[t][b].top || n_y >= tick_boxes[t][b].bot) {
                            safe = false;
                            break;
                        }
                    }
                    if (safe) {
                        int y_b = (n_y - Y_MIN) / 512;
                        int v_b = (n_vy + 1724) / 100;
                        if (y_b >= 0 && y_b < Y_BINS && v_b >= 0 && v_b < V_BINS) {
                            if (!visited_bin[y_b][v_b] && next_cnt < 4900 && arena_size < MAX_ARENA - 10) {
                                visited_bin[y_b][v_b] = 1;
                                int new_idx = arena_size++;
                                arena[new_idx] = (Node){
                                    .y = n_y, .vy = n_vy, .parent_idx = p_idx, .tick = t, .flap = 0
                                };
                                next_indices[next_cnt++] = new_idx;
                            }
                        }
                    }
                }
            }

            // Action 1: Flap (only if vy > -1000)
            if (s.vy > -1000) {
                int n_vy = -1724 + 67; // GRAVITY IS ALWAYS APPLIED!
                if (n_vy > 2048) n_vy = 2048;
                int n_y = s.y + n_vy;

                if (n_y > Y_MIN && n_y <= Y_MAX) {
                    bool safe = true;
                    for (int b = 0; b < num_boxes[t]; b++) {
                        if (n_y <= tick_boxes[t][b].top || n_y >= tick_boxes[t][b].bot) {
                            safe = false;
                            break;
                        }
                    }
                    if (safe) {
                        int y_b = (n_y - Y_MIN) / 512;
                        int v_b = (n_vy + 1724) / 100;
                        if (y_b >= 0 && y_b < Y_BINS && v_b >= 0 && v_b < V_BINS) {
                            if (!visited_bin[y_b][v_b] && next_cnt < 4900 && arena_size < MAX_ARENA - 10) {
                                visited_bin[y_b][v_b] = 1;
                                int new_idx = arena_size++;
                                arena[new_idx] = (Node){
                                    .y = n_y, .vy = n_vy, .parent_idx = p_idx, .tick = t, .flap = 1
                                };
                                next_indices[next_cnt++] = new_idx;
                            }
                        }
                    }
                }
            }
        }

        if (next_cnt == 0) {
            fprintf(stderr, "[-] No surviving paths at tick %d (arena_size=%d)\n", t, arena_size);
            return 0;
        }

        memcpy(cur_indices, next_indices, next_cnt * sizeof(int));
        cur_cnt = next_cnt;
    }

    if (winning_node == -1) {
        fprintf(stderr, "[-] Failed to reach target score within max ticks\n");
        return 0;
    }

    *out_ticks = winning_tick;

    // Backtrack flaps
    int f_cnt = 0;
    int tmp_flaps[MAX_TICKS];
    int cur = winning_node;

    while (cur > 0) {
        Node s = arena[cur];
        if (s.flap) {
            tmp_flaps[f_cnt++] = s.tick;
        }
        cur = s.parent_idx;
    }

    for (int i = 0; i < f_cnt; i++) {
        out_flaps[i] = tmp_flaps[f_cnt - 1 - i];
    }
    return f_cnt;
}

int main(int argc, char **argv) {
    uint32_t seed = (argc > 1) ? (uint32_t)strtoul(argv[1], NULL, 10) : 12345;
    int target = (argc > 2) ? atoi(argv[2]) : 10;

    int flaps[MAX_TICKS];
    int ticks = 0;
    int n_flaps = solve(seed, target, flaps, &ticks);

    if (n_flaps > 0) {
        printf("SUCCESS ticks=%d flaps_count=%d\n", ticks, n_flaps);
        printf("FLAPS:");
        for (int i = 0; i < n_flaps; i++) {
            printf("%d%s", flaps[i], (i + 1 < n_flaps) ? "," : "");
        }
        printf("\n");
    } else {
        printf("FAILED\n");
    }
    return 0;
}
