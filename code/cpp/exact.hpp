// Exact integer helpers. No floating point is used in any decision.
#pragma once
#include <algorithm>
#include <cstdint>
#include <stdexcept>
#include <string>

typedef unsigned __int128 u128;

// Largest n for which every count is guaranteed to fit in u128:
// every quantity the DP stores is at most e(P) <= n!, and 34! < 2^128 < 35!.
constexpr int kMaxN = 34;

inline std::string to_str(u128 v) {
  if (v == 0) return "0";
  std::string s;
  while (v) { s.push_back(char('0' + int(v % 10))); v /= 10; }
  std::reverse(s.begin(), s.end());
  return s;
}

inline u128 gcd128(u128 a, u128 b) {
  while (b) { u128 t = a % b; a = b; b = t; }
  return a;
}

// Compare a/b with c/d (b, d > 0) without overflow, by comparing continued fractions.
// Returns -1, 0 or 1.
inline int cmp_frac(u128 a, u128 b, u128 c, u128 d) {
  for (;;) {
    u128 q1 = a / b, q2 = c / d;
    if (q1 != q2) return q1 < q2 ? -1 : 1;
    u128 r1 = a - q1 * b, r2 = c - q2 * d;
    if (r1 == 0 && r2 == 0) return 0;
    if (r1 == 0) return -1;
    if (r2 == 0) return 1;
    // r1/b vs r2/d has the same sign as d/r2 vs b/r1.
    u128 na = d, nb = r2, nc = b, nd = r1;
    a = na; b = nb; c = nc; d = nd;
  }
}

struct Frac {
  u128 num = 0, den = 1;
  bool set = false;
  std::string str() const {
    if (!set) return "-";
    u128 g = gcd128(num, den);
    if (g == 0) g = 1;
    return to_str(num / g) + "/" + to_str(den / g);
  }
};
