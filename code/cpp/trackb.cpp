// Track B: numerical look at the quantities in the ACPP small-range proof (arXiv:2609.30888).
//
//   trackb n shard nshards outfile [genposetg_path]
//
// For every non-chain poset whose incomparability graph is connected (the paper's WLOG), compute exactly:
//   h(x)   expected position, from sums S_x / e(P)
//   d_i    h(v_i) - i for elements sorted by height (ties by index), M = max |d_i|, d_1 = h(v_1) - 1
//   Lemma 2.1 test: for h(x) <= h(y),  P[f(y) < f(x)] <= 1 - 1/e
//   Lemma 4.1 test: some k has (v_k, v_k+1, v_k+2) a non-chain with h(v_k+2) - h(v_k) <= 2 and
//                   max(|d_k|, |d_k+2|) = M
//   For that triple: a = max(delta(v_k,v_k+1), delta(v_k+1,v_k+2)) and the quantity a - (C_BFT + M/6).
//     Lemma 4.2 proves a >= C_BFT + M/6 ONLY under the hypothesis delta(P) <= C_BFT + eta_D, which no real
//     poset satisfies. The number is reported as a diagnostic, not as a test of the lemma.
// Exact integer arithmetic throughout, except the final decimal diagnostics (long double).
#include <chrono>
#include <cmath>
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

struct MinFrac {
  Frac f;
  uint64_t count = 0;
  std::string where;  // digraph6 of the first poset attaining the current minimum
  void update(u128 num, u128 den, const char* line) {
    if (!f.set) { f.num = num; f.den = den; f.set = true; count = 1; where = line; return; }
    int c = cmp_frac(num, den, f.num, f.den);
    if (c < 0) { f.num = num; f.den = den; count = 1; where = line; }
    else if (c == 0) count++;
  }
};

struct RangeStats {
  uint64_t posets = 0, ineq41_fail = 0;
  MinFrac min_delta, min_M, min_d1;
  long double min_slack41 = 1e9L;
  std::string min_slack41_where;
};

static long double ld(u128 a, u128 b) { return (long double)a / (long double)b; }

static bool inc_graph_connected(const Poset& P) {
  uint64_t seen = 1ULL, frontier = 1ULL;
  while (frontier) {
    int v = __builtin_ctzll(frontier);
    frontier &= frontier - 1;
    uint64_t nw = P.inc[v] & ~seen;
    seen |= nw;
    frontier |= nw;
  }
  return seen == P.full();
}

int main(int argc, char** argv) {
  if (argc < 5) { std::fprintf(stderr, "usage: trackb n shard nshards outfile [genposetg_path]\n"); return 2; }
  int n = std::atoi(argv[1]), shard = std::atoi(argv[2]), nshards = std::atoi(argv[3]);
  std::string outfile = argv[4];
  std::string gen = argc > 5 ? argv[5] : "genposetg.exe";
  if (n < 3 || n > 16) { std::fprintf(stderr, "bad n\n"); return 2; }
  if (n <= 5 && nshards != 1) { std::fprintf(stderr, "n <= 5 supports only 1 shard\n"); return 2; }
  std::string split = n <= 5 ? "" : " m " + std::to_string(shard) + " " + std::to_string(nshards);
  std::string cmd = "\"" + gen + "\" " + std::to_string(n) + " t" + split + " 2>\"" + outfile + ".gen.err\"";
#ifdef _WIN32
  cmd = "\"" + cmd + "\"";
#endif
  FILE* in = POPEN(cmd.c_str(), "rb");
  if (!in) { std::fprintf(stderr, "cannot start generator\n"); return 2; }

  const long double kCBFT = (5.0L - sqrtl(5.0L)) / 10.0L;
  const long double kOneMinusInvE = 1.0L - expl(-1.0L);

  IdealDP dp;
  uint64_t posets = 0, chains = 0, connected = 0, disconnected = 0;
  uint64_t l21_viol = 0, l41_fail = 0;
  long double l21_max = 0;
  std::string l21_max_where;
  std::map<int, RangeStats> rs;
  char line[512];
  auto t0 = std::chrono::steady_clock::now();

  while (std::fgets(line, sizeof line, in)) {
    size_t len = std::strlen(line);
    while (len && (line[len - 1] == '\n' || line[len - 1] == '\r')) line[--len] = 0;
    if (!len || line[0] != '&') continue;
    Poset P = Poset::from_digraph6(line);
    posets++;
    if (P.is_chain()) { chains++; continue; }
    if (!inc_graph_connected(P)) { disconnected++; continue; }
    connected++;
    IdealDP::Out o = dp.run(P, true, true);
    const std::vector<u128>& S = dp.height_sums();
    const u128 T = o.total;
    int n_ = P.n;

    // elements sorted by height, ties by index
    std::vector<int> v(n_);
    for (int i = 0; i < n_; i++) v[i] = i;
    for (int i = 1; i < n_; i++) {  // insertion sort, n is tiny
      int x = v[i], j = i - 1;
      while (j >= 0 && S[v[j]] > S[x]) { v[j + 1] = v[j]; j--; }
      v[j + 1] = x;
    }
    // |d_i| numerators over T: |S_{v_i} - i*T| with 1-based i
    std::vector<u128> dabs(n_);
    std::vector<bool> dneg(n_);
    u128 Mnum = 0;
    for (int i = 0; i < n_; i++) {
      u128 s = S[v[i]], t = u128(i + 1) * T;
      dneg[i] = s < t;
      dabs[i] = s >= t ? s - t : t - s;
      if (dabs[i] > Mnum) Mnum = dabs[i];
    }
    u128 d1num = dabs[0];  // d_1 >= 0 always (position >= 1)

    RangeStats& R = rs[P.range()];
    R.posets++;
    R.min_delta.update(o.best, T, line);
    R.min_M.update(Mnum, T, line);
    R.min_d1.update(d1num, T, line);

    // Lemma 2.1: h(x) <= h(y)  =>  P[f(y) < f(x)] <= 1 - 1/e
    for (int a = 0; a < n_; a++)
      for (int c = a + 1; c < n_; c++) {
        if (!((P.inc[a] >> c) & 1)) continue;
        u128 ac = dp.before(a, c);  // # extensions with a before c
        // x = lower height, y = higher height; P[y < x]
        int x = S[a] <= S[c] ? a : c, y = x == a ? c : a;
        u128 y_before_x = (y == c) ? T - ac : ac;
        long double p = ld(y_before_x, T);
        if (p > l21_max) { l21_max = p; l21_max_where = line; }
        if (p > kOneMinusInvE + 1e-15L) l21_viol++;
      }

    // Lemma 4.1: some k with a non-chain BFT triple and max(|d_k|,|d_{k+2}|) = M
    bool found = false;
    long double best_a = -1;
    for (int k = 0; k + 2 < n_; k++) {
      int x = v[k], y = v[k + 1], z = v[k + 2];
      if (S[z] - S[x] > u128(2) * T) continue;                       // h(z) - h(x) <= 2
      // any three pairwise comparable elements form a chain
      bool pairwise_comparable = !((P.inc[x] >> y) & 1) && !((P.inc[y] >> z) & 1) && !((P.inc[x] >> z) & 1);
      if (pairwise_comparable) continue;
      if (dabs[k] != Mnum && dabs[k + 2] != Mnum) continue;
      found = true;
      auto delta_pair = [&](int a, int b) -> long double {
        if (!((P.inc[a] >> b) & 1)) return 0.0L;
        int lo = a < b ? a : b, hi = a < b ? b : a;
        u128 bb = dp.before(lo, hi);
        u128 mn = bb < T - bb ? bb : T - bb;
        return ld(mn, T);
      };
      long double a_val = std::fmax(delta_pair(x, y), delta_pair(y, z));
      if (a_val > best_a) best_a = a_val;
    }
    if (!found) { l41_fail++; }
    else {
      long double slack = best_a - (kCBFT + ld(Mnum, T) / 6.0L);
      if (slack < R.min_slack41) { R.min_slack41 = slack; R.min_slack41_where = line; }
      if (slack < -1e-15L) R.ineq41_fail++;
    }
  }
  PCLOSE(in);
  if (posets == 0) { std::fprintf(stderr, "error: generator produced no posets\n"); return 3; }
  double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();

  FILE* out = std::fopen(outfile.c_str(), "w");
  if (!out) return 2;
  auto kv = [&](const std::string& k, const std::string& v) { std::fprintf(out, "%s %s\n", k.c_str(), v.c_str()); };
  char buf[128];
  kv("n", std::to_string(n));
  kv("shard", std::to_string(shard) + "/" + std::to_string(nshards));
  kv("posets", std::to_string(posets));
  kv("chains", std::to_string(chains));
  kv("incomparability_graph_connected", std::to_string(connected));
  kv("incomparability_graph_disconnected", std::to_string(disconnected));
  kv("lemma21_violations", std::to_string(l21_viol));
  std::snprintf(buf, sizeof buf, "%.12Lf", l21_max);
  kv("lemma21_max_P", std::string(buf) + " " + l21_max_where);
  kv("lemma41_no_triple_found", std::to_string(l41_fail));
  for (auto& p : rs) {
    std::string r = "range_" + std::to_string(p.first);
    RangeStats& R = p.second;
    kv(r + "_posets", std::to_string(R.posets));
    kv(r + "_min_delta", R.min_delta.f.str() + " " + std::to_string(R.min_delta.count) + " " + R.min_delta.where);
    kv(r + "_min_M", R.min_M.f.str() + " " + std::to_string(R.min_M.count) + " " + R.min_M.where);
    kv(r + "_min_d1", R.min_d1.f.str() + " " + std::to_string(R.min_d1.count) + " " + R.min_d1.where);
    std::snprintf(buf, sizeof buf, "%.12Lf", R.min_slack41);
    kv(r + "_min_slack41", std::string(buf) + " " + R.min_slack41_where);
    kv(r + "_ineq41_fail", std::to_string(R.ineq41_fail));
  }
  kv("seconds", std::to_string(secs));
  std::fclose(out);
  std::printf("n=%d shard %d/%d: %llu posets (%llu connected) in %.1fs\n", n, shard, nshards,
              (unsigned long long)posets, (unsigned long long)connected, secs);
  return 0;
}

