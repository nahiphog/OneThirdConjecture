// Census resolved by exact width: for every poset with n points, the exact balance constant, grouped by the
// poset's width (size of a largest antichain, by Dilworth via maximum matching).
//
//   widthcensus n shard nshards outfile [genposetg_path]
//
// Per width w it records: number of non-chain posets, number of non-sums, the minimum delta over all of them,
// the minimum over non-sums, how many posets attain that minimum, and the digraph6 of the first one found.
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

struct Aug {  // augmenting-path search for maximum matching in the comparability digraph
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

struct MinFrac {
  Frac f;
  uint64_t count = 0;
  std::string where;
  void update(u128 num, u128 den, const char* line) {
    if (!f.set) { f.num = num; f.den = den; f.set = true; count = 1; where = line; return; }
    int c = cmp_frac(num, den, f.num, f.den);
    if (c < 0) { f.num = num; f.den = den; count = 1; where = line; }
    else if (c == 0) count++;
  }
};

struct W { uint64_t posets = 0, nonsums = 0; MinFrac all, nonsum; };

int main(int argc, char** argv) {
  if (argc < 5) { std::fprintf(stderr, "usage: widthcensus n shard nshards outfile [genposetg_path]\n"); return 2; }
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
  std::map<int, W> byw;
  uint64_t posets = 0, chains = 0;
  char line[512];
  auto t0 = std::chrono::steady_clock::now();
  while (std::fgets(line, sizeof line, in)) {
    size_t len = std::strlen(line);
    while (len && (line[len - 1] == '\n' || line[len - 1] == '\r')) line[--len] = 0;
    if (!len || line[0] != '&') continue;
    Poset P = Poset::from_digraph6(line);
    posets++;
    if (P.is_chain()) { chains++; continue; }
    IdealDP::Out o = dp.run(P, true, false);
    W& w = byw[width_of(P)];
    w.posets++;
    w.all.update(o.best, o.total, line);
    if (!o.decomposable) { w.nonsums++; w.nonsum.update(o.best, o.total, line); }
  }
  PCLOSE(in);
  if (posets == 0) { std::fprintf(stderr, "error: generator produced no posets\n"); return 3; }
  double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  FILE* out = std::fopen(outfile.c_str(), "w");
  if (!out) return 2;
  std::fprintf(out, "n %d\nshard %d/%d\nposets %llu\nchains %llu\n", n, shard, nshards, (unsigned long long)posets,
               (unsigned long long)chains);
  for (auto& kv : byw) {
    std::fprintf(out, "w%d_posets %llu\nw%d_nonsums %llu\nw%d_min_all %s %llu %s\nw%d_min_nonsum %s %llu %s\n", kv.first,
                 (unsigned long long)kv.second.posets, kv.first, (unsigned long long)kv.second.nonsums, kv.first,
                 kv.second.all.f.str().c_str(), (unsigned long long)kv.second.all.count, kv.second.all.where.c_str(),
                 kv.first, kv.second.nonsum.f.str().c_str(), (unsigned long long)kv.second.nonsum.count,
                 kv.second.nonsum.where.c_str());
  }
  std::fprintf(out, "seconds %.3f\n", secs);
  std::fclose(out);
  std::printf("n=%d shard %d/%d: %llu posets in %.1fs\n", n, shard, nshards, (unsigned long long)posets, secs);
  return 0;
}
