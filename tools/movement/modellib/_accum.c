/* Sums over shortest-path trees, for tools/movement/modellib/assign.py. Compiled once with the system's C compiler into the
   model's cache (.geo/<city>/movement/model/); assign.py falls back to numpy, much slower, where no compiler is found.

   accumulate: S holds, for every node of a forest, C masses (row-major, n rows). `order` lists the nodes so that every child
   comes before its parent (by distance from the root, farthest first); parent[v] is v's parent or -1 at a root. Afterwards each
   row holds the sum of its subtree: what passes along the tree's edge into that node.

   scatter: adds row v of S to row edge[v] of L (L has C columns); edge[v] < 0 is skipped. */
#include <stdint.h>

void accumulate(int64_t n, int32_t C, const int64_t *order, const int64_t *parent, float *S) {
  for (int64_t i = 0; i < n; i++) {
    int64_t v = order[i], p = parent[v];
    if (p < 0) continue;
    float *sv = S + v * C, *sp = S + p * C;
    for (int32_t c = 0; c < C; c++) sp[c] += sv[c];
  }
}

void scatter(int64_t n, int32_t C, const int64_t *edge, const float *S, double *L) {
  for (int64_t v = 0; v < n; v++) {
    int64_t e = edge[v];
    if (e < 0) continue;
    const float *sv = S + v * C; double *le = L + e * C;
    for (int32_t c = 0; c < C; c++) le[c] += sv[c];
  }
}
