// Simulated annealing for posets with small balance constant delta, among non-ordinal-sums of width <= w.
//
//   anneal n w seed steps restarts outfile
//
// State: a transitively closed relation on elements 0..n-1 in which i < j (as labels) whenever i is below j in
// the poset (a natural labelling; every poset has one, so nothing is lost).
// Moves: (a) add a relation i<j between two incomparable elements and re-close, or
//        (b) remove one cover relation (which keeps the relation closed).
// A move is rejected if the result has width > w, is a chain, or is a nontrivial ordinal sum.
// Energy: delta(P), computed exactly by IdealDP and converted to long double only for the acceptance rule.
// The best poset is tracked as an exact fraction. This is a heuristic: it never certifies a minimum.
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <string>
#include <vector>

#include "ideal_dp.hpp"

static int width_of(const Poset& P) {
  // Dilworth: width = n - size of a maximum matching in the comparability digraph.
  int n = P.n;
  int matchR[64];
  for (int i = 0; i < n; i++) matchR[i] = -1;
  int matching = 0;
  for (int u = 0; u < n; u++) {
    bool seen[64] = {false};
    // iterative-free recursive lambda via std::function-free approach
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
    } aug{P, matchR, seen};
    if (aug.go(u)) matching++;
  }
  return n - matching;
}

static std::vector<std::pair<int, int>> covers_of(const Poset& P) {
  std::vector<std::pair<int, int>> c;
  for (int b = 0; b < P.n; b++) {
    uint64_t m = P.pred[b];
    while (m) {
      int a = __builtin_ctzll(m);
      m &= m - 1;
      if ((P.succ[a] & P.pred[b]) == 0) c.push_back({a, b});
    }
  }
  return c;
}

int main(int argc, char** argv) {
  if (argc < 7) { std::fprintf(stderr, "usage: anneal n w seed steps restarts outfile\n"); return 2; }
  int n = std::atoi(argv[1]), w = std::atoi(argv[2]);
  uint64_t seed = std::strtoull(argv[3], nullptr, 10);
  long steps = std::atol(argv[4]);
  int restarts = std::atoi(argv[5]);
  std::string outfile = argv[6];
  if (n < 4 || n > 34 || w < 2 || w > 6) { std::fprintf(stderr, "bad parameters\n"); return 2; }

  std::mt19937_64 rng(seed);
  std::uniform_real_distribution<double> U(0, 1);
  IdealDP dp;
  auto t0 = std::chrono::steady_clock::now();
  u128 best_num = 0, best_den = 1;
  bool have_best = false;
  std::string best_desc;
  uint64_t evals = 0;
  std::vector<std::string> per_restart;

  auto describe = [&](const Poset& P) {
    std::string s = "covers:";
    for (auto& c : covers_of(P)) s += " " + std::to_string(c.first) + "<" + std::to_string(c.second);
    return s;
  };
  // returns energy in [0,1); 2.0 means invalid
  auto energy = [&](const Poset& P, u128& num, u128& den) -> long double {
    if (P.is_chain() || width_of(P) > w) return 2.0L;
    IdealDP::Out o = dp.run(P, true, false);
    evals++;
    if (o.decomposable) return 2.0L;
    num = o.best; den = o.total;
    return (long double)o.best / (long double)o.total;
  };

  for (int r = 0; r < restarts; r++) {
    // Start: w interleaved chains plus random cross relations; retry until valid.
    Poset P;
    u128 cn = 0, cd = 1;
    long double E = 2.0L;
    for (int attempt = 0; attempt < 1000 && E >= 1.5L; attempt++) {
      P = Poset();
      P.n = n;
      for (int j = 0; j < n; j++)
        for (int i = 0; i < j; i++)
          if (i % w == j % w) P.pred[j] |= 1ULL << i;  // chain relations (transitively closed within a chain)
      P.finalize();
      double dens = 0.15 + 0.5 * U(rng);
      for (int k = 0; k < n * n; k++) {
        if (U(rng) > dens / n) continue;
        int i = int(rng() % n), j = int(rng() % n);
        if (i > j) std::swap(i, j);
        if (i == j || ((P.pred[j] >> i) & 1)) continue;
        uint64_t low = P.pred[i] | (1ULL << i), high = P.succ[j] | (1ULL << j);
        Poset Q = P;
        uint64_t m = high;
        while (m) { int v = __builtin_ctzll(m); m &= m - 1; Q.pred[v] |= low; }
        Q.finalize();
        if (width_of(Q) <= w) P = Q;
      }
      E = energy(P, cn, cd);
    }
    if (E >= 1.5L) { per_restart.push_back("restart failed to find a valid start"); continue; }
    u128 rb_num = cn, rb_den = cd;
    std::string rb_desc = describe(P);

    double T0 = 0.02, T1 = 0.0002;
    for (long s = 0; s < steps; s++) {
      double T = T0 * std::pow(T1 / T0, double(s) / double(steps));
      Poset Q = P;
      bool add = U(rng) < 0.5;
      bool moved = false;
      if (add) {
        for (int tries = 0; tries < 40 && !moved; tries++) {
          int i = int(rng() % n), j = int(rng() % n);
          if (i > j) std::swap(i, j);
          if (i == j || ((Q.pred[j] >> i) & 1)) continue;
          uint64_t low = Q.pred[i] | (1ULL << i), high = Q.succ[j] | (1ULL << j);
          uint64_t m = high;
          while (m) { int v = __builtin_ctzll(m); m &= m - 1; Q.pred[v] |= low; }
          moved = true;
        }
      } else {
        auto cv = covers_of(Q);
        if (!cv.empty()) {
          auto c = cv[rng() % cv.size()];
          Q.pred[c.second] &= ~(1ULL << c.first);
          moved = true;
        }
      }
      if (!moved) continue;
      Q.finalize();
      u128 qn = 0, qd = 1;
      long double Eq = energy(Q, qn, qd);
      if (Eq >= 1.5L) continue;
      if (Eq <= E || U(rng) < std::exp(double((E - Eq) / T))) {
        P = Q; E = Eq; cn = qn; cd = qd;
        if (cmp_frac(cn, cd, rb_num, rb_den) < 0) { rb_num = cn; rb_den = cd; rb_desc = describe(P); }
      }
    }
    Frac f; f.num = rb_num; f.den = rb_den; f.set = true;
    per_restart.push_back(f.str());
    if (!have_best || cmp_frac(rb_num, rb_den, best_num, best_den) < 0) {
      best_num = rb_num; best_den = rb_den; best_desc = rb_desc; have_best = true;
    }
  }
  double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  FILE* out = std::fopen(outfile.c_str(), "w");
  if (!out) return 2;
  Frac f; f.num = best_num; f.den = best_den; f.set = have_best;
  std::fprintf(out, "n %d\nwidth_cap %d\nseed %llu\nsteps %ld\nrestarts %d\nevaluations %llu\n", n, w,
               (unsigned long long)seed, steps, restarts, (unsigned long long)evals);
  std::fprintf(out, "best %s\nbest_decimal %.9Lf\nbest_poset %s\nrestart_bests", f.str().c_str(),
               have_best ? (long double)best_num / (long double)best_den : 0.0L, best_desc.c_str());
  for (auto& s : per_restart) std::fprintf(out, " %s", s.c_str());
  std::fprintf(out, "\nseconds %.1f\n", secs);
  std::fclose(out);
  std::printf("n=%d w=%d seed=%llu best %s (%.1fs, %llu evals)\n", n, w, (unsigned long long)seed, f.str().c_str(), secs,
              (unsigned long long)evals);
  return 0;
}
