// Tries every set of six parts on one car. Reads: parts, places, for each place its part, order and the places it blocks, and which part removes which. Prints the sets that find no place.
// cc -O2 -o ../work/sets sets.c && ../work/sets < in.txt
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#define W 16
typedef struct { uint64_t b[W]; } Set;
static int N, M, first[64], count[64], gone[64][64]; static Set ban[W * 64];
static int has(const Set *s, int i) { return s->b[i >> 6] >> (i & 63) & 1; }

static int solve(int *left, int n, const Set *no) {        // the part with the fewest free places goes first, so a dead end shows at once
    if (!n) return 1;
    int best = -1, few = 1 << 30;
    for (int k = 0; k < n; k++) { int c = 0, p = left[k]; for (int i = 0; i < count[p]; i++) c += !has(no, first[p] + i); if (!c) return 0; if (c < few) few = c, best = k; }
    int p = left[best], rest[6], m = 0; for (int k = 0; k < n; k++) if (k != best) rest[m++] = left[k];
    for (int i = 0; i < count[p]; i++) { int q = first[p] + i; if (has(no, q)) continue; Set t = *no; for (int w = 0; w < W; w++) t.b[w] |= ban[q].b[w]; if (solve(rest, m, &t)) return 1; }
    return 0;
}
int main(void) {
    if (scanf("%d %d", &N, &M) != 2 || M > W * 64) return 1;
    for (int i = 0; i < N; i++) if (scanf("%d %d", &first[i], &count[i]) != 2) return 1;
    for (int i = 0; i < N; i++) for (int j = 0; j < N; j++) if (scanf("%d", &gone[i][j]) != 1) return 1;
    for (int i = 0; i < M; i++) { int k, x; if (scanf("%d", &k) != 1) return 1; while (k--) { if (scanf("%d", &x) != 1) return 1; ban[i].b[x >> 6] |= 1ull << (x & 63); } }
    long sets = 0, fail = 0, in[64] = {0}; int s[6]; Set none; memset(&none, 0, sizeof none);
#define OK(d) int ok##d = 1; for (int e = 0; e < d; e++) if (gone[s[d]][s[e]] || gone[s[e]][s[d]]) ok##d = 0; if (!ok##d) continue;
    for (s[0] = 0; s[0] < N; s[0]++) for (s[1] = s[0] + 1; s[1] < N; s[1]++) { OK(1) for (s[2] = s[1] + 1; s[2] < N; s[2]++) { OK(2) for (s[3] = s[2] + 1; s[3] < N; s[3]++) { OK(3) for (s[4] = s[3] + 1; s[4] < N; s[4]++) { OK(4) for (s[5] = s[4] + 1; s[5] < N; s[5]++) { OK(5)
        sets++; if (!solve(s, 6, &none)) { fail++; for (int k = 0; k < 6; k++) in[s[k]]++; if (fail <= 4000) printf("F %d %d %d %d %d %d\n", s[0], s[1], s[2], s[3], s[4], s[5]); } } } } } }
    printf("SETS %ld FAIL %ld\n", sets, fail); for (int i = 0; i < N; i++) printf("IN %d %ld\n", i, in[i]); return 0;
}
