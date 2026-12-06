// Unit, property and brute-force tests for the exact engine. Exit code 0 means all passed.
#include <algorithm>
#include <cstdio>
#include <numeric>
#include <random>
#include <string>
#include <vector>

#include "ideal_dp.hpp"

static int g_fail = 0, g_checks = 0;
#define CHECK(cond)                                                                  \
  do {                                                                               \
    g_checks++;                                                                      \
    if (!(cond)) { g_fail++; std::printf("FAIL %s:%d  %s\n", __FILE__, __LINE__, #cond); } \
  } while (0)

static std::mt19937_64 rng(12345);

static Poset random_poset(int n, double p) {
  std::vector<int> order(n);
  std::iota(order.begin(), order.end(), 0);
  std::shuffle(order.begin(), order.end(), rng);
  std::vector<std::pair<int, int>> rel;
  std::uniform_real_distribution<double> U(0, 1);
  for (int a = 0; a < n; a++)
    for (int b = a + 1; b < n; b++)
      if (U(rng) < p) rel.push_back({order[a], order[b]});
  return Poset::from_relations(n, rel);
}

static bool delta_equal(const IdealDP::Out& a, const IdealDP::Out& b) {
  return cmp_frac(a.best, a.total, b.best, b.total) == 0;
}

static u128 binom(int n, int k) {
  u128 r = 1;
  for (int i = 1; i <= k; i++) r = r * u128(n - k + i) / u128(i);
  return r;
}

int main() {
  IdealDP dp;

  // 1. The 3-element extreme case: a < b, c free.
  {
    Poset T = Poset::from_relations(3, {{0, 1}});
    auto o = dp.run(T);
    CHECK(o.total == 3);
    CHECK(cmp_frac(o.best, o.total, 1, 3) == 0);
    CHECK(dp.before(0, 2) == 2);  // a before c in 2 of 3
    CHECK(!o.decomposable);
  }

  // 2. Fibonacci posets: extension counts are Fibonacci numbers; delta >= 1/3.
  {
    std::vector<u128> expect = {3, 8, 21, 55, 144, 377, 987, 2584, 6765, 17711, 46368, 121393};
    for (int m = 1; m <= 12; m++) {
      int n = 2 * m + 1;
      std::vector<std::pair<int, int>> rel;
      for (int i = -m; i <= m; i++)
        for (int j = -m; j <= m; j++)
          if (j - i >= 2) rel.push_back({i + m, j + m});
      auto o = dp.run(Poset::from_relations(n, rel));
      CHECK(o.total == expect[m - 1]);
      CHECK(cmp_frac(o.best, o.total, 1, 3) >= 0);
    }
  }

  // 3. Brute force over all permutations agrees with the DP (n <= 8).
  for (int n = 2; n <= 8; n++) {
    for (int rep = 0; rep < 40; rep++) {
      Poset P = random_poset(n, 0.05 + 0.5 * (rep % 8) / 8.0);
      auto o = dp.run(P);
      std::vector<int> perm(n), pos(n);
      std::iota(perm.begin(), perm.end(), 0);
      u128 total = 0;
      std::vector<u128> bf(n * n, 0);
      do {
        for (int k = 0; k < n; k++) pos[perm[k]] = k;
        bool ok = true;
        for (int j = 0; j < n && ok; j++)
          for (int i = 0; i < n; i++)
            if (((P.pred[j] >> i) & 1) && pos[i] > pos[j]) { ok = false; break; }
        if (!ok) continue;
        total++;
        for (int a = 0; a < n; a++)
          for (int c = a + 1; c < n; c++)
            if (pos[a] < pos[c]) bf[a * n + c]++;
      } while (std::next_permutation(perm.begin(), perm.end()));
      CHECK(total == o.total);
      u128 best = 0;
      for (int a = 0; a < n; a++)
        for (int c = a + 1; c < n; c++)
          if ((P.inc[a] >> c) & 1) {
            CHECK(bf[a * n + c] == dp.before(a, c));
            u128 b = bf[a * n + c];
            best = std::max(best, std::min(b, total - b));
          }
      CHECK(best == o.best);
    }
  }

  // 4. Invariance under relabelling and duality.
  for (int rep = 0; rep < 300; rep++) {
    int n = 3 + rep % 10;
    Poset P = random_poset(n, 0.1 + 0.5 * (rep % 5) / 5.0);
    auto o = dp.run(P);
    std::vector<int> perm(n);
    std::iota(perm.begin(), perm.end(), 0);
    std::shuffle(perm.begin(), perm.end(), rng);
    auto o2 = dp.run(P.relabel(perm));
    auto o3 = dp.run(P.dual());
    CHECK(o2.total == o.total && delta_equal(o, o2));
    CHECK(o3.total == o.total && delta_equal(o, o3));
    CHECK(P.range() == P.dual().range());
    CHECK(P.width_at_least_3() == P.dual().width_at_least_3());
  }

  // 5. Ordinal sum rule: delta(P (+) Q) = max(delta(P), delta(Q)), and it is decomposable.
  for (int rep = 0; rep < 200; rep++) {
    Poset P = random_poset(2 + rep % 5, 0.3), Q = random_poset(2 + (rep / 5) % 5, 0.3);
    if (P.is_chain() && Q.is_chain()) continue;
    auto a = dp.run(P), b = dp.run(Q);
    auto s = dp.run(Poset::ordinal_sum(P, Q));
    CHECK(s.decomposable);
    CHECK(s.total == a.total * b.total);
    bool a_ge = cmp_frac(a.best, a.total, b.best, b.total) >= 0;
    const IdealDP::Out& m = a_ge ? a : b;
    CHECK(delta_equal(s, m));
  }

  // 6. Heights: the positions form a permutation, so sum_x S_x = e(P) * n(n+1)/2.
  for (int rep = 0; rep < 200; rep++) {
    int n = 2 + rep % 12;
    Poset P = random_poset(n, 0.2 + 0.4 * (rep % 4) / 4.0);
    auto o = dp.run(P, true, true);
    u128 sum = 0;
    for (u128 s : dp.height_sums()) sum += s;
    CHECK(sum == o.total * u128(n) * u128(n + 1) / 2);
  }
  {  // chain: S_i = i+1 (single extension); antichain n=4: each element has mean (n+1)/2
    std::vector<std::pair<int, int>> r;
    for (int i = 0; i + 1 < 5; i++) r.push_back({i, i + 1});
    auto o = dp.run(Poset::from_relations(5, r), true, true);
    CHECK(o.total == 1);
    for (int i = 0; i < 5; i++) CHECK(dp.height_sums()[i] == u128(i + 1));
    auto a = dp.run(Poset::from_relations(4, {}), true, true);
    CHECK(a.total == 24);
    for (int i = 0; i < 4; i++) CHECK(dp.height_sums()[i] == 24 * 5 / 2);
  }

  // 7. Large counts above 2^64: six disjoint chains of 5 give 30!/(5!)^6 extensions.
  {
    std::vector<std::pair<int, int>> r;
    for (int c = 0; c < 6; c++)
      for (int i = 0; i + 1 < 5; i++) r.push_back({c * 5 + i, c * 5 + i + 1});
    auto o = dp.run(Poset::from_relations(30, r));
    u128 expect = binom(30, 5) * binom(25, 5) * binom(20, 5) * binom(15, 5) * binom(10, 5);
    CHECK(o.total == expect);
    CHECK(o.total > (u128(1) << 64));
    CHECK(o.ideals == 46656);  // 6^6
  }

  // 8. Overflow guard refuses n > 34.
  {
    bool threw = false;
    try {
      Poset P;
      P.n = 35;
      P.finalize();
      dp.run(P);
    } catch (const std::exception&) { threw = true; }
    CHECK(threw);
    threw = false;
    try { Poset::from_relations(35, {}); } catch (const std::exception&) { threw = true; }
    CHECK(threw);
  }

  // 9. cmp_frac against cross-multiplication on small values, plus equality of reduced forms.
  {
    std::uniform_int_distribution<int> D(1, 200);
    for (int rep = 0; rep < 20000; rep++) {
      int a = D(rng), b = D(rng), c = D(rng), d = D(rng);
      long long l = (long long)a * d, r = (long long)c * b;
      int expect = l < r ? -1 : (l > r ? 1 : 0);
      CHECK(cmp_frac(a, b, c, d) == expect);
    }
    CHECK(cmp_frac(2, 6, 1, 3) == 0);
    u128 big = (u128(1) << 120) + 12345;
    CHECK(cmp_frac(big, big * 3, 1, 3) == 0);
    CHECK(cmp_frac(big, big * 3 + 1, 1, 3) < 0);
  }

  // 10. Cycles are rejected.
  {
    bool threw = false;
    try { Poset::from_relations(3, {{0, 1}, {1, 2}, {2, 0}}); } catch (const std::exception&) { threw = true; }
    CHECK(threw);
  }

  // 11. Joint distribution of (f(y)-f(x), f(z)-f(y)) against brute force over all permutations.
  for (int n = 3; n <= 8; n++) {
    for (int rep = 0; rep < 15; rep++) {
      Poset P = random_poset(n, 0.1 + 0.5 * (rep % 5) / 5.0);
      dp.run(P);
      int x = rng() % n, y = rng() % n, z = rng() % n;
      if (x == y || y == z || x == z) continue;
      std::map<std::pair<int, int>, u128> bf;
      std::vector<int> perm(n), pos(n);
      std::iota(perm.begin(), perm.end(), 0);
      do {
        for (int k = 0; k < n; k++) pos[perm[k]] = k + 1;
        bool ok = true;
        for (int j = 0; j < n && ok; j++)
          for (int i = 0; i < n; i++)
            if (((P.pred[j] >> i) & 1) && pos[i] > pos[j]) { ok = false; break; }
        if (ok) bf[{pos[y] - pos[x], pos[z] - pos[y]}]++;
      } while (std::next_permutation(perm.begin(), perm.end()));
      auto got = dp.triple_distribution(x, y, z);
      CHECK(got == bf);
    }
  }

  std::printf("%d checks, %d failures\n", g_checks, g_fail);
  return g_fail == 0 ? 0 : 1;
}
