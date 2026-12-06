// Exact linear-extension statistics by dynamic programming over the lattice of order ideals.
//
//   f[I] = number of ways to build ideal I from the empty ideal
//   g[I] = number of ways to complete the poset from I
//   e(P) = g[empty]
//   #extensions where y immediately follows ideal I = f[I] * g[I + y]
//
// For every incomparable pair a < c (by index), the number of extensions with a before c is the
// sum of f[I] * g[I + a] over ideals I that do not contain c and to which a can be added.
// All quantities are at most e(P) <= n!, so unsigned 128-bit integers are exact for n <= 34.
#pragma once
#include <cstdint>
#include <cstring>
#include <map>
#include <stdexcept>
#include <unordered_map>
#include <utility>
#include <vector>

#include "exact.hpp"
#include "poset.hpp"

class IdealDP {
 public:
  struct Out {
    u128 total = 0;   // e(P)
    u128 best = 0;    // max over incomparable pairs of min(b, total - b); delta = best / total
    int bx = -1, by = -1;
    bool decomposable = false;       // nontrivial ordinal sum
    size_t ideals = 0;
    std::vector<uint64_t> cuts;      // ideals through which every extension passes, 0 < size < n
  };

  // want_pairs: compute best pair and the matrix behind before().
  // want_heights: compute height_sums() (needs n <= 33).
  Out run(const Poset& P, bool want_pairs = true, bool want_heights = false) {
    if (P.n > kMaxN) throw std::runtime_error("n > 34: counts could overflow 128 bits");
    if (want_heights && P.n > 33) throw std::runtime_error("heights need n <= 33");
    n_ = P.n;
    reset_table();
    masks_.clear(); f_.clear(); g_.clear();
    tstart_.clear(); ty_.clear(); tto_.clear();
    lbeg_.assign(n_ + 1, 0);
    lsz_.assign(n_ + 1, 0);

    masks_.push_back(0);
    f_.push_back(1);
    insert_new(0, 0);
    size_t cb = 0, ce = 1;
    lsz_[0] = 1;
    for (int k = 0; k < n_; k++) {
      lbeg_[k] = cb;
      for (size_t i = cb; i < ce; i++) {
        tstart_.push_back(ty_.size());
        uint64_t I = masks_[i];
        uint64_t avail = P.full() & ~I;
        while (avail) {
          int y = __builtin_ctzll(avail);
          avail &= avail - 1;
          if ((P.pred[y] & ~I) == 0) {
            uint64_t J = I | (1ULL << y);
            int j = find_or_insert(J);
            f_[j] += f_[i];
            ty_.push_back(y);
            tto_.push_back(j);
          }
        }
      }
      cb = ce;
      ce = masks_.size();
      lsz_[k + 1] = ce - cb;
    }
    lbeg_[n_] = cb;
    size_t N = masks_.size();
    tstart_.push_back(ty_.size());  // the full ideal has no transitions
    tstart_.push_back(ty_.size());  // end marker

    g_.assign(N, 0);
    g_[N - 1] = 1;
    for (size_t i = N - 1; i-- > 0;) {
      u128 s = 0;
      for (size_t t = tstart_[i]; t < tstart_[i + 1]; t++) s += g_[tto_[t]];
      g_[i] = s;
    }

    Out out;
    out.total = g_[0];
    out.ideals = N;
    for (int k = 1; k < n_; k++)
      if (lsz_[k] == 1) {
        out.decomposable = true;
        out.cuts.push_back(masks_[lbeg_[k]]);
      }

    if (want_pairs) bb_.assign(size_t(n_) * n_, 0);
    if (want_heights) S_.assign(n_, 0);
    if (want_pairs || want_heights) {
      for (size_t i = 0; i + 1 < N; i++) {
        uint64_t I = masks_[i];
        int k0 = __builtin_popcountll(I);
        for (size_t t = tstart_[i]; t < tstart_[i + 1]; t++) {
          int y = ty_[t];
          u128 w = f_[i] * g_[tto_[t]];
          if (want_heights) S_[y] += w * u128(k0 + 1);
          if (want_pairs) {
            uint64_t rem = P.inc[y] & ~I & ~((2ULL << y) - 1);
            while (rem) {
              int x = __builtin_ctzll(rem);
              rem &= rem - 1;
              bb_[size_t(y) * n_ + x] += w;
            }
          }
        }
      }
    }
    if (want_pairs) {
      for (int y = 0; y < n_; y++) {
        uint64_t m = P.inc[y] & ~((2ULL << y) - 1);
        while (m) {
          int x = __builtin_ctzll(m);
          m &= m - 1;
          u128 b = bb_[size_t(y) * n_ + x];
          u128 mn = b < out.total - b ? b : out.total - b;
          if (out.bx < 0 || mn > out.best) { out.best = mn; out.bx = y; out.by = x; }
        }
      }
    }
    return out;
  }

  // Joint distribution, over all linear extensions, of (f(y)-f(x), f(z)-f(y)) for distinct x, y, z.
  // Returns counts keyed by (i, j). Must be called after run() on the same poset. Each ideal keeps a map
  // from the positions already assigned to x, y, z to a path count, so cost grows like
  // (#ideals) * (#position combinations); intended for n <= 12.
  std::map<std::pair<int, int>, u128> triple_distribution(int x, int y, int z) const {
    size_t N = masks_.size();
    std::vector<std::unordered_map<uint32_t, u128>> st(N);
    st[0][0] = 1;
    auto pack = [](int px, int py, int pz) { return uint32_t(px | (py << 6) | (pz << 12)); };
    for (size_t i = 0; i + 1 < N; i++) {
      int k = __builtin_popcountll(masks_[i]) + 1;  // position the next element receives
      for (auto& kv : st[i]) {
        uint32_t key = kv.first;
        for (size_t t = tstart_[i]; t < tstart_[i + 1]; t++) {
          int e = ty_[t];
          uint32_t nk = key;
          if (e == x) nk = (nk & ~0x3Fu) | uint32_t(k);
          else if (e == y) nk = (nk & ~(0x3Fu << 6)) | (uint32_t(k) << 6);
          else if (e == z) nk = (nk & ~(0x3Fu << 12)) | (uint32_t(k) << 12);
          st[tto_[t]][nk] += kv.second;
        }
      }
      st[i].clear();
    }
    std::map<std::pair<int, int>, u128> out;
    for (auto& kv : st[N - 1]) {
      int px = kv.first & 0x3F, py = (kv.first >> 6) & 0x3F, pz = (kv.first >> 12) & 0x3F;
      out[{py - px, pz - py}] += kv.second;
    }
    (void)pack;
    return out;
  }

  // Number of extensions with a before c, for incomparable a < c (by index). Needs want_pairs.
  u128 before(int a, int c) const { return bb_[size_t(a) * n_ + c]; }
  // S_x = sum over extensions of the position of x (1-based). Needs want_heights.
  const std::vector<u128>& height_sums() const { return S_; }

 private:
  static constexpr uint64_t kEmpty = ~0ULL;
  int n_ = 0;
  std::vector<uint64_t> masks_;
  std::vector<u128> f_, g_, bb_, S_;
  std::vector<size_t> tstart_, lbeg_, lsz_;
  std::vector<int> ty_, tto_;
  // Open-addressing hash table from ideal mask to index in masks_.
  std::vector<uint64_t> keys_ = std::vector<uint64_t>(1 << 8, kEmpty);
  std::vector<int> vals_ = std::vector<int>(1 << 8, 0);
  std::vector<uint32_t> used_;
  int shift_ = 64 - 8;

  size_t slot(uint64_t key) const { return size_t((key * 0x9E3779B97F4A7C15ULL) >> shift_); }

  void reset_table() {
    for (uint32_t s : used_) keys_[s] = kEmpty;
    used_.clear();
  }
  void insert_new(uint64_t key, int val) {
    size_t mask = keys_.size() - 1;
    size_t s = slot(key);
    while (keys_[s] != kEmpty) s = (s + 1) & mask;
    keys_[s] = key;
    vals_[s] = val;
    used_.push_back(uint32_t(s));
  }
  void grow() {
    size_t cap = keys_.size() * 2;
    keys_.assign(cap, kEmpty);
    vals_.assign(cap, 0);
    shift_--;
    used_.clear();
    for (size_t i = 0; i < masks_.size(); i++) insert_new(masks_[i], int(i));
  }
  int find_or_insert(uint64_t key) {
    size_t mask = keys_.size() - 1;
    size_t s = slot(key);
    while (keys_[s] != kEmpty) {
      if (keys_[s] == key) return vals_[s];
      s = (s + 1) & mask;
    }
    int idx = int(masks_.size());
    masks_.push_back(key);
    f_.push_back(0);
    if ((masks_.size()) * 2 > keys_.size()) {
      grow();  // reinserts every mask including the new one
    } else {
      keys_[s] = key;
      vals_[s] = idx;
      used_.push_back(uint32_t(s));
    }
    return idx;
  }
};

