// Simulated annealing over (poset of width <= w, ordered triple x,y,z) maximising a cross-product ratio.
//
//   cpcsearch n w mode seed steps restarts outfile        mode = cpc | cpc1 | s910
//
// F(a,b) = #{ extensions f : f(y)-f(x) = a, f(z)-f(y) = b }.
//   cpc : r = F(a,b)F(a+1,b+1) / ( F(a+1,b)F(a,b+1) )              r > 1 is a violation of the cross-product conjecture
//   cpc1: r = F(a+2,b)F(a,b+1) / ( F(a+1,b)F(a+1,b+1) )            r > 1 is a failure of (CPC1)  (known to fail)
//   s910: r = F(a,b)F(c,d) / ( F(c,b)F(a,d) ), a<=c, b<=d          r > 1 is a failure of (9.10) (known to fail at width 3)
// (a,b >= 1 throughout.) A numerator > 0 with a zero denominator is a violation of any of them.
// Energy = ln r, maximised. The search stops a restart as soon as a violation is found and records it.
// cpc1 and s910 are validation modes: the search must find their known failures, otherwise a null result in mode cpc
// would mean nothing. A heuristic search never certifies absence of a violation.
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <string>
#include <vector>

#include "ideal_dp.hpp"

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

struct Score {
  long double lnr = -1e30L;  // best ln r found (valid only if any numerator > 0)
  bool violation = false;
  std::string detail;
};

static Score evaluate(IdealDP& dp, const Poset& P, int x, int y, int z, int mode) {
  Score s;
  const int N = P.n;
  auto dist = dp.triple_distribution(x, y, z);
  std::vector<std::vector<u128>> F(N + 4, std::vector<u128>(N + 4, 0));
  std::vector<std::pair<int, int>> sup;
  for (auto& kv : dist) {
    int a = kv.first.first, b = kv.first.second;
    if (a >= 1 && b >= 1 && a <= N && b <= N) { F[a][b] = kv.second; sup.push_back({a, b}); }
  }
  auto consider = [&](u128 num, u128 den, const char* what, int a, int b, int c, int d) {
    if (num == 0) return;
    char buf[160];
    if (den == 0 || num > den) {
      s.violation = true;
      std::snprintf(buf, sizeof buf, "%s a=%d b=%d c=%d d=%d", what, a, b, c, d);
      s.detail = buf;
      s.lnr = 1e9L;
      return;
    }
    long double r = std::log((long double)num / (long double)den);
    if (r > s.lnr) s.lnr = r;
  };
  if (mode == 0) {
    for (int a = 1; a + 1 <= N; a++)
      for (int b = 1; b + 1 <= N; b++)
        consider(F[a][b] * F[a + 1][b + 1], F[a + 1][b] * F[a][b + 1], "CPC", a, b, a + 1, b + 1);
  } else if (mode == 1) {
    for (int a = 1; a + 1 <= N; a++)
      for (int b = 1; b + 1 <= N; b++)
        consider(F[a + 2][b] * F[a][b + 1], F[a + 1][b] * F[a + 1][b + 1], "CPC1", a, b, a + 2, b + 1);
  } else {
    for (auto& p : sup)
      for (auto& q : sup) {
        int a = p.first, b = p.second, c = q.first, d = q.second;
        if (a > c || b > d || (a == c && b == d)) continue;
        consider(F[a][b] * F[c][d], F[c][b] * F[a][d], "s910", a, b, c, d);
      }
  }
  return s;
}

int main(int argc, char** argv) {
  if (argc < 8) { std::fprintf(stderr, "usage: cpcsearch n w mode seed steps restarts outfile\n"); return 2; }
  int n = std::atoi(argv[1]), w = std::atoi(argv[2]);
  std::string ms = argv[3];
  int mode = ms == "cpc" ? 0 : ms == "cpc1" ? 1 : ms == "s910" ? 2 : -1;
  uint64_t seed = std::strtoull(argv[4], nullptr, 10);
  long steps = std::atol(argv[5]);
  int restarts = std::atoi(argv[6]);
  std::string outfile = argv[7];
  if (mode < 0 || n < 5 || n > 20 || w < 2 || w > 6) { std::fprintf(stderr, "bad parameters\n"); return 2; }

  std::mt19937_64 rng(seed);
  std::uniform_real_distribution<double> U(0, 1);
  IdealDP dp;
  auto t0 = std::chrono::steady_clock::now();
  uint64_t evals = 0;
  long double best_lnr = -1e30L;
  std::string best_desc;
  int violations = 0, first_violation_restart = -1;
  std::string viol_desc;
  std::vector<std::string> per_restart;

  auto describe = [&](const Poset& P, int x, int y, int z) {
    std::string s = "width=" + std::to_string(width_of(P)) + " triple=(" + std::to_string(x) + "," + std::to_string(y) + "," +
                    std::to_string(z) + ") covers:";
    for (auto& c : covers_of(P)) s += " " + std::to_string(c.first) + "<" + std::to_string(c.second);
    return s;
  };
  auto pick_triple = [&](int& x, int& y, int& z) {
    do { x = int(rng() % n); y = int(rng() % n); z = int(rng() % n); } while (x == y || y == z || x == z);
  };

  for (int r = 0; r < restarts; r++) {
    Poset P;
    P.n = n;
    for (int j = 0; j < n; j++)
      for (int i = 0; i < j; i++)
        if (i % w == j % w) P.pred[j] |= 1ULL << i;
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
    int x, y, z;
    pick_triple(x, y, z);
    dp.run(P, false, false);
    Score cur = evaluate(dp, P, x, y, z, mode);
    evals++;
    long double rbest = cur.lnr;
    std::string rbest_desc = describe(P, x, y, z);
    bool found = cur.violation;
    if (found) { viol_desc = describe(P, x, y, z) + " | " + cur.detail; }

    double T0 = 0.5, T1 = 0.01;
    for (long s = 0; s < steps && !found; s++) {
      double T = T0 * std::pow(T1 / T0, double(s) / double(steps));
      Poset Q = P;
      int qx = x, qy = y, qz = z;
      double u = U(rng);
      bool moved = false;
      if (u < 0.15) {  // change the triple
        pick_triple(qx, qy, qz);
        moved = true;
      } else if (u < 0.575) {  // add a relation
        for (int tries = 0; tries < 40 && !moved; tries++) {
          int i = int(rng() % n), j = int(rng() % n);
          if (i > j) std::swap(i, j);
          if (i == j || ((Q.pred[j] >> i) & 1)) continue;
          uint64_t low = Q.pred[i] | (1ULL << i), high = Q.succ[j] | (1ULL << j);
          uint64_t m = high;
          while (m) { int v = __builtin_ctzll(m); m &= m - 1; Q.pred[v] |= low; }
          moved = true;
        }
      } else {  // remove a cover relation
        auto cv = covers_of(Q);
        if (!cv.empty()) {
          auto c = cv[rng() % cv.size()];
          Q.pred[c.second] &= ~(1ULL << c.first);
          moved = true;
        }
      }
      if (!moved) continue;
      Q.finalize();
      if (Q.is_chain() || width_of(Q) > w) continue;
      dp.run(Q, false, false);
      Score sq = evaluate(dp, Q, qx, qy, qz, mode);
      evals++;
      if (sq.lnr < -1e29L) continue;  // no usable instance (all numerators zero)
      if (cur.lnr < -1e29L || sq.lnr >= cur.lnr || U(rng) < std::exp(double((sq.lnr - cur.lnr) / T))) {
        P = Q; x = qx; y = qy; z = qz; cur = sq;
        if (cur.lnr > rbest) { rbest = cur.lnr; rbest_desc = describe(P, x, y, z); }
        if (cur.violation) { found = true; viol_desc = describe(P, x, y, z) + " | " + cur.detail; }
      }
    }
    if (found) { violations++; if (first_violation_restart < 0) first_violation_restart = r; }
    char buf[64];
    std::snprintf(buf, sizeof buf, found ? "VIOLATION" : "%.6Lf", rbest);
    per_restart.push_back(buf);
    if (rbest > best_lnr) { best_lnr = rbest; best_desc = rbest_desc; }
  }
  double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  FILE* out = std::fopen(outfile.c_str(), "w");
  if (!out) return 2;
  std::fprintf(out, "n %d\nwidth_cap %d\nmode %s\nseed %llu\nsteps %ld\nrestarts %d\nevaluations %llu\n", n, w, ms.c_str(),
               (unsigned long long)seed, steps, restarts, (unsigned long long)evals);
  std::fprintf(out, "restarts_with_violation %d\nviolation %s\n", violations, violations ? viol_desc.c_str() : "none");
  std::fprintf(out, "best_ln_ratio %.9Lf\nbest_ratio %.9Lf\nbest_poset %s\nrestart_bests", best_lnr, std::exp(best_lnr), best_desc.c_str());
  for (auto& s : per_restart) std::fprintf(out, " %s", s.c_str());
  std::fprintf(out, "\nseconds %.1f\n", secs);
  std::fclose(out);
  std::printf("n=%d w=%d mode=%s seed=%llu: %d violating restarts, best ratio %.6Lf (%.1fs, %llu evals)\n", n, w, ms.c_str(),
              (unsigned long long)seed, violations, std::exp(best_lnr), secs, (unsigned long long)evals);
  return 0;
}
