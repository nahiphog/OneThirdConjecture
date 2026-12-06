// Exhaustive enumeration of all posets of width <= 2 on n elements, via two chains A (p elements) and
// B (q = n - p elements, p <= q) with cross relations.
//
//   width2 n shard nshards outfile            run a shard
//   width2 n count                            only count the parametrisations (cost estimate)
//
// Every poset of width <= 2 splits into two chains (Dilworth). Write A = a_1 < ... < a_p, B = b_1 < ... < b_q.
// For each a_i let l(i) = number of b's below a_i (b_1..b_l(i) < a_i) and u(i) = the index of the lowest b above a_i
// (a_i < b_u(i) .. b_q), with u(i) = q+1 meaning none. Transitivity and acyclicity hold exactly when
//   l and u are nondecreasing in i, and l(i) < u(i) for all i.
// Isomorphic posets can arise several times; that does not matter because only minima and counts of
// *distinct values* are reported, plus the number of parametrisations evaluated.
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>

#include "ideal_dp.hpp"

struct Best {
  Frac f;
  uint64_t count = 0;
  std::string where;
  void update(u128 num, u128 den, const std::string& w) {
    if (!f.set) { f.num = num; f.den = den; f.set = true; count = 1; where = w; return; }
    int c = cmp_frac(num, den, f.num, f.den);
    if (c < 0) { f.num = num; f.den = den; count = 1; where = w; }
    else if (c == 0) count++;
  }
};

static bool blocks_are_S_or_T(const Poset& P, const std::vector<uint64_t>& cuts) {
  std::vector<uint64_t> b;
  b.push_back(0);
  for (uint64_t c : cuts) b.push_back(c);
  b.push_back(P.full());
  for (size_t t = 0; t + 1 < b.size(); t++) {
    uint64_t B = b[t + 1] & ~b[t];
    int sz = __builtin_popcountll(B);
    if (sz == 1) continue;
    if (sz == 3) {
      int rel = 0;
      uint64_t m = B;
      while (m) { int j = __builtin_ctzll(m); m &= m - 1; rel += __builtin_popcountll(P.pred[j] & B); }
      if (rel == 1) continue;
    }
    return false;
  }
  return true;
}

static int g_p, g_q;
static std::vector<int> g_l, g_u;
static uint64_t g_leaf = 0;

template <class F>
static void rec(int i, int lprev, int uprev, F&& leaf) {
  if (i == g_p) { leaf(); return; }
  for (int l = lprev; l <= g_q; l++)
    for (int u = std::max(uprev, l + 1); u <= g_q + 1; u++) {
      g_l[i] = l;
      g_u[i] = u;
      rec(i + 1, l, u, leaf);
    }
}

int main(int argc, char** argv) {
  if (argc < 3) { std::fprintf(stderr, "usage: width2 n shard nshards outfile | width2 n count\n"); return 2; }
  int n = std::atoi(argv[1]);
  if (n < 2 || n > 30) return 2;
  bool count_only = std::string(argv[2]) == "count";
  int shard = 0, nshards = 1;
  std::string outfile;
  if (!count_only) {
    if (argc < 5) return 2;
    shard = std::atoi(argv[2]);
    nshards = std::atoi(argv[3]);
    outfile = argv[4];
  }

  IdealDP dp;
  uint64_t leaves = 0, evaluated = 0, chains = 0, nonsum = 0, third = 0, third_bad = 0, below = 0;
  Best min_all, min_nonsum, least_above;
  auto t0 = std::chrono::steady_clock::now();

  for (int p = 1; 2 * p <= n; p++) {
    g_p = p;
    g_q = n - p;
    g_l.assign(p, 0);
    g_u.assign(p, 0);
    g_leaf = 0;
    auto leaf = [&]() {
      leaves++;
      uint64_t idx = g_leaf++;
      if (count_only || (idx % nshards) != uint64_t(shard)) return;
      std::vector<std::pair<int, int>> rel;
      for (int i = 0; i + 1 < g_p; i++) rel.push_back({i, i + 1});
      for (int j = 0; j + 1 < g_q; j++) rel.push_back({g_p + j, g_p + j + 1});
      for (int i = 0; i < g_p; i++) {
        if (g_u[i] <= g_q) rel.push_back({i, g_p + g_u[i] - 1});
        if (g_l[i] >= 1) rel.push_back({g_p + g_l[i] - 1, i});
      }
      Poset P = Poset::from_relations(n, rel);
      evaluated++;
      if (P.is_chain()) { chains++; return; }
      IdealDP::Out o = dp.run(P, true, false);
      std::string where = "p=" + std::to_string(g_p) + " q=" + std::to_string(g_q) + " l=";
      for (int i = 0; i < g_p; i++) where += std::to_string(g_l[i]) + (i + 1 < g_p ? "," : "");
      where += " u=";
      for (int i = 0; i < g_p; i++) where += std::to_string(g_u[i]) + (i + 1 < g_p ? "," : "");
      min_all.update(o.best, o.total, where);
      int c13 = cmp_frac(o.best, o.total, 1, 3);
      if (c13 < 0) below++;
      else if (c13 == 0) { third++; if (!blocks_are_S_or_T(P, o.cuts)) third_bad++; }
      else least_above.update(o.best, o.total, where);
      if (!o.decomposable) { nonsum++; min_nonsum.update(o.best, o.total, where); }
    };
    rec(0, 0, 1, leaf);
  }
  double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  if (count_only) {
    std::printf("n=%d parametrisations (p<=q): %llu\n", n, (unsigned long long)leaves);
    return 0;
  }
  FILE* out = std::fopen(outfile.c_str(), "w");
  if (!out) return 2;
  auto kv = [&](const char* k, const std::string& v) { std::fprintf(out, "%s %s\n", k, v.c_str()); };
  kv("n", std::to_string(n));
  kv("shard", std::to_string(shard) + "/" + std::to_string(nshards));
  kv("parametrisations_total", std::to_string(leaves));
  kv("evaluated", std::to_string(evaluated));
  kv("chains", std::to_string(chains));
  kv("below_one_third", std::to_string(below));
  kv("at_one_third", std::to_string(third));
  kv("at_one_third_not_S_T_sum", std::to_string(third_bad));
  kv("nonsum_evaluated", std::to_string(nonsum));
  kv("min_delta", min_all.f.str() + " " + std::to_string(min_all.count) + " " + min_all.where);
  kv("least_above_one_third", least_above.f.str() + " " + std::to_string(least_above.count) + " " + least_above.where);
  kv("min_nonsum", min_nonsum.f.str() + " " + std::to_string(min_nonsum.count) + " " + min_nonsum.where);
  kv("seconds", std::to_string(secs));
  std::fclose(out);
  std::printf("n=%d shard %d/%d: %llu evaluated, min non-sum %s, %.1fs\n", n, shard, nshards,
              (unsigned long long)evaluated, min_nonsum.f.str().c_str(), secs);
  return 0;
}
