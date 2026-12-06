// List posets with delta <= a threshold, together with their exact width (Dilworth), height and extension count.
//
//   findwidth n num den minwidth genposetg_path
//
// Prints one line per poset with delta <= num/den and width >= minwidth:
//   digraph6  width  e(P)  delta  non-sum?  covers
#include <cstdio>
#include <cstdlib>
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

// Width by brute force over antichains (n is small): largest set of pairwise incomparable elements.
static int width_bruteforce(const Poset& P) {
  int best = 1;
  std::vector<int> stack;
  // iterate over all subsets
  for (uint64_t S = 1; S < (1ULL << P.n); S++) {
    int sz = __builtin_popcountll(S);
    if (sz <= best) continue;
    bool ok = true;
    uint64_t m = S;
    while (m && ok) {
      int a = __builtin_ctzll(m);
      m &= m - 1;
      if ((P.inc[a] & S) != (S & ~(1ULL << a))) ok = false;
    }
    if (ok) best = sz;
  }
  return best;
}

int main(int argc, char** argv) {
  if (argc < 6) { std::fprintf(stderr, "usage: findwidth n num den minwidth genposetg_path\n"); return 2; }
  int n = std::atoi(argv[1]);
  u128 num = std::strtoull(argv[2], nullptr, 10), den = std::strtoull(argv[3], nullptr, 10);
  int minw = std::atoi(argv[4]);
  std::string cmd = "\"" + std::string(argv[5]) + "\" " + std::to_string(n) + " t 2>NUL";
#ifdef _WIN32
  cmd = "\"" + cmd + "\"";
#endif
  FILE* in = POPEN(cmd.c_str(), "rb");
  if (!in) return 2;
  IdealDP dp;
  char line[512];
  uint64_t seen = 0, hits = 0;
  while (std::fgets(line, sizeof line, in)) {
    size_t len = std::strlen(line);
    while (len && (line[len - 1] == '\n' || line[len - 1] == '\r')) line[--len] = 0;
    if (!len || line[0] != '&') continue;
    Poset P = Poset::from_digraph6(line);
    seen++;
    if (P.is_chain()) continue;
    IdealDP::Out o = dp.run(P, true, false);
    if (cmp_frac(o.best, o.total, num, den) > 0) continue;
    if (!P.width_at_least_3() && minw >= 3) continue;
    int w = width_bruteforce(P);
    if (w < minw) continue;
    hits++;
    Frac f; f.num = o.best; f.den = o.total; f.set = true;
    std::printf("%s width=%d e=%s delta=%s %s covers:", line, w, to_str(o.total).c_str(), f.str().c_str(),
                o.decomposable ? "sum" : "non-sum");
    for (int b = 0; b < P.n; b++) {
      uint64_t m = P.pred[b];
      while (m) { int a = __builtin_ctzll(m); m &= m - 1; if ((P.succ[a] & P.pred[b]) == 0) std::printf(" %d<%d", a, b); }
    }
    std::printf("\n");
  }
  PCLOSE(in);
  std::printf("# scanned %llu posets, %llu matched\n", (unsigned long long)seen, (unsigned long long)hits);
  return 0;
}
