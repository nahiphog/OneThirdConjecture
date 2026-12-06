// Finite posets as bitmasks. Elements are 0..n-1; the relation is stored transitively closed.
#pragma once
#include <cstdint>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

#include "exact.hpp"

struct Poset {
  int n = 0;
  uint64_t pred[64] = {0};  // pred[j]: bitmask of all i with i < j
  uint64_t succ[64] = {0};  // succ[i]: bitmask of all j with i < j
  uint64_t inc[64] = {0};   // inc[i]:  bitmask of all j != i incomparable to i

  uint64_t full() const { return n >= 64 ? ~0ULL : ((1ULL << n) - 1); }

  // Recompute succ and inc from pred (pred must already be transitively closed and acyclic).
  void finalize() {
    for (int i = 0; i < n; i++) succ[i] = 0;
    for (int j = 0; j < n; j++)
      for (int i = 0; i < n; i++)
        if ((pred[j] >> i) & 1) succ[i] |= 1ULL << j;
    for (int i = 0; i < n; i++) inc[i] = full() & ~(1ULL << i) & ~pred[i] & ~succ[i];
  }

  // Build from arbitrary direct relations a < b. Takes the transitive closure; rejects cycles.
  static Poset from_relations(int n, const std::vector<std::pair<int, int>>& rel) {
    if (n < 0 || n > kMaxN) throw std::runtime_error("n out of range");
    uint64_t up[64] = {0};
    for (auto& r : rel) {
      if (r.first < 0 || r.second < 0 || r.first >= n || r.second >= n)
        throw std::runtime_error("relation endpoint out of range");
      up[r.first] |= 1ULL << r.second;
    }
    for (int k = 0; k < n; k++)
      for (int i = 0; i < n; i++)
        if ((up[i] >> k) & 1) up[i] |= up[k];
    Poset P;
    P.n = n;
    for (int i = 0; i < n; i++) {
      if ((up[i] >> i) & 1) throw std::runtime_error("relation has a cycle");
      for (int j = 0; j < n; j++)
        if ((up[i] >> j) & 1) P.pred[j] |= 1ULL << i;
    }
    P.finalize();
    return P;
  }

  // Parse a digraph6 line (as written by genposetg). Arc i->j is read as i < j. Because
  // delta(P) equals delta of the dual, the orientation does not matter for any statistic here.
  static Poset from_digraph6(const char* s) {
    if (s[0] != '&') throw std::runtime_error("not digraph6");
    int n = s[1] - 63;
    if (n < 0 || n > 62) throw std::runtime_error("bad digraph6 size");
    std::vector<std::pair<int, int>> rel;
    const char* body = s + 2;
    for (int i = 0; i < n; i++)
      for (int j = 0; j < n; j++) {
        int t = i * n + j;
        int c = body[t / 6] - 63;
        if (c < 0 || c > 63) throw std::runtime_error("bad digraph6 byte");
        if ((c >> (5 - t % 6)) & 1) rel.push_back({i, j});
      }
    return from_relations(n, rel);
  }

  // The dual poset: reverse every relation.
  Poset dual() const {
    Poset D;
    D.n = n;
    for (int i = 0; i < n; i++) D.pred[i] = succ[i];
    D.finalize();
    return D;
  }

  // Relabel: element i becomes perm[i].
  Poset relabel(const std::vector<int>& perm) const {
    Poset R;
    R.n = n;
    for (int j = 0; j < n; j++)
      for (int i = 0; i < n; i++)
        if ((pred[j] >> i) & 1) R.pred[perm[j]] |= 1ULL << perm[i];
    R.finalize();
    return R;
  }

  int range() const {  // pi(P): maximum number of elements incomparable to one element
    int best = 0;
    for (int i = 0; i < n; i++) best = std::max(best, __builtin_popcountll(inc[i]));
    return best;
  }

  bool width_at_least_3() const {  // an antichain of size 3 exists
    for (int x = 0; x < n; x++) {
      uint64_t m = inc[x];
      while (m) {
        int y = __builtin_ctzll(m);
        m &= m - 1;
        if (inc[x] & inc[y]) return true;
      }
    }
    return false;
  }

  bool is_chain() const {
    for (int i = 0; i < n; i++)
      if (inc[i]) return false;
    return true;
  }

  // Ordinal sum P (+) Q: everything in P is below everything in Q.
  static Poset ordinal_sum(const Poset& P, const Poset& Q) {
    if (P.n + Q.n > kMaxN) throw std::runtime_error("too large");
    Poset R;
    R.n = P.n + Q.n;
    for (int j = 0; j < P.n; j++) R.pred[j] = P.pred[j];
    uint64_t allP = P.full();
    for (int j = 0; j < Q.n; j++) R.pred[P.n + j] = (Q.pred[j] << P.n) | allP;
    R.finalize();
    return R;
  }
};
