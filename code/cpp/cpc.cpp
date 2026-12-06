// Cross-product conjecture (Felsner-Trotter; Chan-Pak survey, Conjecture 9.12), exhaustive over small posets.
//
//   cpc n shard nshards outfile [genposetg_path]
//
// For distinct x, y, z let F(a,b) = #{ linear extensions f : f(y)-f(x) = a, f(z)-f(y) = b }, a, b >= 1.
//   CPC:    F(a+1,b) * F(a,b+1) >= F(a,b) * F(a+1,b+1)                       for all a, b >= 1
//   (9.10): F(a,b) * F(c,d) <= F(c,b) * F(a,d)                                for all a <= c, b <= d
// Known: CPC holds for a = b = 1 (BFT95) and for width 2 (CPP22a, Thm 1.4); (9.10) with POSITIVE indices holds for
// width 2 (CPP22a, Thm 1.6). Chan-Pak-Panova (arXiv:2306.09240) prove Thm 1.7 (at least two of CPC, CPC1, CPC2 hold) and
// Thm 1.4 (a converse upper bound) for all posets, and say CPC1 and CPC2 are false on infinite families.
// So the program must find: no CPC violation at a = b = 1 or in width 2; no violation of Thm 1.7 or Thm 1.4; and some
// failures of CPC1 / CPC2 (the check that this code can detect a failure at all).
// NOTE: the survey says (9.10) fails for width 3. Its failures come via Prop 7.2 of arXiv:2306.09240, which uses a
// NEGATIVE first index. The (9.10) test below uses positive indices only, so no failure is required of it.
// All comparisons are exact in unsigned 128-bit integers (n <= 20 keeps every product below 2^128).
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <string>
#include <vector>

#include "ideal_dp.hpp"

#ifdef _WIN32
#define POPEN _popen
#define PCLOSE _pclose
#else
#define POPEN popen
#define PCLOSE pclose
#endif

struct Aug {
  const Poset& P; int* matchR; bool* seen;
  bool go(int a) {
    uint64_t m = P.succ[a];
    while (m) {
      int v = __builtin_ctzll(m);
      m &= m - 1;
      if (seen[v]) continue;
      seen[v] = true;
      if (matchR[v] < 0 || go(matchR[v])) { matchR[v] = a; return true; }
    }
    return false;
  }
};
static int width_of(const Poset& P) {
  int matchR[64];
  for (int i = 0; i < P.n; i++) matchR[i] = -1;
  int matching = 0;
  for (int u = 0; u < P.n; u++) {
    bool seen[64] = {false};
    Aug a{P, matchR, seen};
    if (a.go(u)) matching++;
  }
  return P.n - matching;
}

int main(int argc, char** argv) {
  if (argc < 5) { std::fprintf(stderr, "usage: cpc n shard nshards outfile [genposetg_path]\n"); return 2; }
  int n = std::atoi(argv[1]), shard = std::atoi(argv[2]), nshards = std::atoi(argv[3]);
  std::string outfile = argv[4];
  std::string gen = argc > 5 ? argv[5] : "genposetg.exe";
  if (n < 3 || n > 16) return 2;
  if (n <= 5 && nshards != 1) { std::fprintf(stderr, "n <= 5 supports only 1 shard\n"); return 2; }
  std::string split = n <= 5 ? "" : " m " + std::to_string(shard) + " " + std::to_string(nshards);
  std::string cmd = "\"" + gen + "\" " + std::to_string(n) + " t" + split + " 2>\"" + outfile + ".gen.err\"";
#ifdef _WIN32
  cmd = "\"" + cmd + "\"";
#endif
  FILE* in = POPEN(cmd.c_str(), "rb");
  if (!in) return 2;

  IdealDP dp;
  uint64_t posets = 0, chains = 0, triples = 0;
  uint64_t cpc_inst = 0, cpc_viol = 0, cpc_viol_w2 = 0, cpc_viol_ab11 = 0;
  uint64_t s_pairs = 0, s_viol_triples = 0, s_viol_w2 = 0, s_viol_w3 = 0, s_viol_w4p = 0;
  uint64_t cpc12_w2_chain = 0, cpc12_w2_nonchain = 0, cpc12_w3p_chain = 0, cpc12_w3p_nonchain = 0;
  uint64_t cpc1_fail = 0, cpc2_fail = 0, thm17_viol = 0, conv_viol = 0, cpc1_w2 = 0, cpc2_w2 = 0;
  std::string first_cpc1, first_cpc2, first_thm17, first_conv;
  long double max_ratio = 0;  // max of F(a,b)F(a+1,b+1) / (F(a+1,b)F(a,b+1)) over instances; > 1 means a violation
  std::string max_ratio_where, first_cpc_viol, first_s_viol_w3;
  char line[512];
  auto t0 = std::chrono::steady_clock::now();

  while (std::fgets(line, sizeof line, in)) {
    size_t len = std::strlen(line);
    while (len && (line[len - 1] == '\n' || line[len - 1] == '\r')) line[--len] = 0;
    if (!len || line[0] != '&') continue;
    Poset P = Poset::from_digraph6(line);
    posets++;
    if (P.is_chain()) { chains++; continue; }
    dp.run(P, false, false);
    int w = width_of(P);
    const int N = P.n;
    for (int x = 0; x < N; x++)
      for (int y = 0; y < N; y++) {
        if (y == x) continue;
        for (int z = 0; z < N; z++) {
          if (z == x || z == y) continue;
          // Quick filter: F is supported on a, b >= 1 only if some extension has x < y < z in position order.
          auto dist = dp.triple_distribution(x, y, z);
          std::vector<std::vector<u128>> F(N + 4, std::vector<u128>(N + 4, 0));
          std::vector<std::pair<int, int>> support;
          for (auto& kv : dist) {
            int a = kv.first.first, b = kv.first.second;
            if (a >= 1 && b >= 1 && a <= N && b <= N) { F[a][b] = kv.second; support.push_back({a, b}); }
          }
          if (support.empty()) continue;
          triples++;
          // CPC for all a, b >= 1
          for (int a = 1; a + 1 <= N; a++)
            for (int b = 1; b + 1 <= N; b++) {
              u128 lhs = F[a + 1][b] * F[a][b + 1], rhs = F[a][b] * F[a + 1][b + 1];
              if (rhs == 0) continue;
              cpc_inst++;
              if (lhs > 0) {
                long double r = (long double)rhs / (long double)lhs;
                if (r > max_ratio) {
                  max_ratio = r;
                  char b2[200];
                  std::snprintf(b2, sizeof b2, "%s triple(%d,%d,%d) a=%d b=%d width=%d", line, x, y, z, a, b, w);
                  max_ratio_where = b2;
                }
              }
              if (lhs < rhs) {
                cpc_viol++;
                if (w <= 2) cpc_viol_w2++;
                if (a == 1 && b == 1) cpc_viol_ab11++;
                if (first_cpc_viol.empty()) {
                  char b2[200];
                  std::snprintf(b2, sizeof b2, "%s triple(%d,%d,%d) a=%d b=%d width=%d", line, x, y, z, a, b, w);
                  first_cpc_viol = b2;
                }
              }
            }
          // Chan-Pak-Panova Thm 1.7 (at least two of CPC, CPC1, CPC2 hold) and Thm 1.4 (converse bound), all k, l >= 1
          for (int a = 1; a <= N; a++)
            for (int b = 1; b <= N; b++) {
              bool c0 = F[a + 1][b] * F[a][b + 1] >= F[a][b] * F[a + 1][b + 1];
              bool c1 = F[a + 2][b] * F[a][b + 1] <= F[a + 1][b] * F[a + 1][b + 1];
              bool c2 = F[a][b + 2] * F[a + 1][b] <= F[a][b + 1] * F[a + 1][b + 1];
              char tag[260];
              std::snprintf(tag, sizeof tag, "%s triple(%d,%d,%d) k=%d l=%d width=%d", line, x, y, z, a, b, w);
              bool chain3 = !((P.inc[x] >> y) & 1) && !((P.inc[y] >> z) & 1) && !((P.inc[x] >> z) & 1);
              if (!c1 || !c2) { if (w <= 2) (chain3 ? cpc12_w2_chain : cpc12_w2_nonchain)++; else (chain3 ? cpc12_w3p_chain : cpc12_w3p_nonchain)++; }
              if (!c1) { cpc1_fail++; if (w <= 2) cpc1_w2++; if (first_cpc1.empty()) first_cpc1 = tag; }
              if (!c2) { cpc2_fail++; if (w <= 2) cpc2_w2++; if (first_cpc2.empty()) first_cpc2 = tag; }
              if ((int)c0 + (int)c1 + (int)c2 < 2) { thm17_viol++; if (first_thm17.empty()) first_thm17 = tag; }
              u128 rhs0 = F[a][b] * F[a + 1][b + 1];
              if (rhs0 > 0) {
                u128 lhs0 = F[a + 1][b] * F[a][b + 1];
                u128 mult = u128(2) * a * b * (std::min(a, b) + 1) * N;
                if (lhs0 > mult * rhs0) { conv_viol++; if (first_conv.empty()) first_conv = tag; }
              }
            }          // (9.10): over pairs of support points p = (a,b) <= q = (c,d)
          bool viol = false;
          for (auto& p : support)
            for (auto& q : support) {
              int a = p.first, b = p.second, c = q.first, d = q.second;
              if (a > c || b > d) continue;
              s_pairs++;
              if (F[a][b] * F[c][d] > F[c][b] * F[a][d]) {
                if (!viol && w >= 3 && first_s_viol_w3.empty()) {
                  char b2[240];
                  std::snprintf(b2, sizeof b2, "%s triple(%d,%d,%d) (a,b)=(%d,%d) (c,d)=(%d,%d) width=%d", line, x, y, z, a, b, c, d, w);
                  first_s_viol_w3 = b2;
                }
                viol = true;
              }
            }
          if (viol) {
            s_viol_triples++;
            if (w <= 2) s_viol_w2++;
            else if (w == 3) s_viol_w3++;
            else s_viol_w4p++;
          }
        }
      }
  }
  PCLOSE(in);
  if (posets == 0) { std::fprintf(stderr, "error: generator produced no posets\n"); return 3; }
  double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  FILE* out = std::fopen(outfile.c_str(), "w");
  if (!out) return 2;
  auto kv = [&](const std::string& k, const std::string& v) { std::fprintf(out, "%s %s\n", k.c_str(), v.c_str()); };
  char b[64];
  kv("n", std::to_string(n));
  kv("shard", std::to_string(shard) + "/" + std::to_string(nshards));
  kv("posets", std::to_string(posets));
  kv("chains", std::to_string(chains));
  kv("triples_with_support", std::to_string(triples));
  kv("cpc_instances", std::to_string(cpc_inst));
  kv("cpc_violations", std::to_string(cpc_viol));
  kv("cpc_violations_width_le_2", std::to_string(cpc_viol_w2));
  kv("cpc_violations_a1_b1", std::to_string(cpc_viol_ab11));
  std::snprintf(b, sizeof b, "%.9Lf", max_ratio);
  kv("cpc_max_ratio_rhs_over_lhs", std::string(b) + " " + max_ratio_where);
  kv("cpc_first_violation", first_cpc_viol.empty() ? "none" : first_cpc_viol);
  kv("thm17_violations_fewer_than_two_of_CPC_CPC1_CPC2", std::to_string(thm17_viol));
  kv("thm17_first_violation", first_thm17.empty() ? "none" : first_thm17);
  kv("converse_thm14_violations", std::to_string(conv_viol));
  kv("converse_thm14_first_violation", first_conv.empty() ? "none" : first_conv);
  kv("cpc12_failure_instances_width_le2_chain_triple", std::to_string(cpc12_w2_chain));
  kv("cpc12_failure_instances_width_le2_nonchain_triple", std::to_string(cpc12_w2_nonchain));
  kv("cpc12_failure_instances_width_ge3_chain_triple", std::to_string(cpc12_w3p_chain));
  kv("cpc12_failure_instances_width_ge3_nonchain_triple", std::to_string(cpc12_w3p_nonchain));
  kv("cpc1_failures", std::to_string(cpc1_fail));
  kv("cpc1_failures_width_le_2", std::to_string(cpc1_w2));
  kv("cpc1_first_failure", first_cpc1.empty() ? "none" : first_cpc1);
  kv("cpc2_failures", std::to_string(cpc2_fail));
  kv("cpc2_failures_width_le_2", std::to_string(cpc2_w2));
  kv("cpc2_first_failure", first_cpc2.empty() ? "none" : first_cpc2);
  kv("s910_pairs_tested", std::to_string(s_pairs));
  kv("s910_violating_triples", std::to_string(s_viol_triples));
  kv("s910_violating_triples_width2", std::to_string(s_viol_w2));
  kv("s910_violating_triples_width3", std::to_string(s_viol_w3));
  kv("s910_violating_triples_width4plus", std::to_string(s_viol_w4p));
  kv("s910_first_violation_width_ge3", first_s_viol_w3.empty() ? "none" : first_s_viol_w3);
  kv("seconds", std::to_string(secs));
  std::fclose(out);
  std::printf("n=%d shard %d/%d: %llu posets, %llu triples, CPC violations %llu, in %.1fs\n", n, shard, nshards,
              (unsigned long long)posets, (unsigned long long)triples, (unsigned long long)cpc_viol, secs);
  return 0;
}

