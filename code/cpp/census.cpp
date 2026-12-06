// Census of all posets with n points (up to isomorphism), one shard per process.
//
//   census n shard nshards outfile [genposetg_path] [limit]
//
// Runs genposetg (nauty) for the shard, computes the exact balance constant delta of each non-chain,
// and writes aggregate statistics as "key value" lines to outfile.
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

struct MinFrac {
  Frac f;
  uint64_t count = 0;  // number of posets attaining the current minimum
  void update(u128 num, u128 den) {
    if (!f.set) { f.num = num; f.den = den; f.set = true; count = 1; return; }
    int c = cmp_frac(num, den, f.num, f.den);
    if (c < 0) { f.num = num; f.den = den; count = 1; }
    else if (c == 0) count++;
  }
};

// Every block between consecutive cuts must be a single point or the 3-element poset a<b, c free.
static bool blocks_are_S_or_T(const Poset& P, const std::vector<uint64_t>& cuts) {
  std::vector<uint64_t> b;
  b.push_back(0);
  for (uint64_t c : cuts) b.push_back(c);
  b.push_back(P.full());
  for (size_t t = 0; t + 1 < b.size(); t++) {
    uint64_t B = b[t + 1] & ~b[t];
    int sz = __builtin_popcountll(B);
    if (sz == 1) continue;
    if (sz == 3) {
      int rel = 0;
      uint64_t m = B;
      while (m) { int j = __builtin_ctzll(m); m &= m - 1; rel += __builtin_popcountll(P.pred[j] & B); }
      if (rel == 1) continue;
    }
    return false;
  }
  return true;
}

int main(int argc, char** argv) {
  if (argc < 5) {
    std::fprintf(stderr, "usage: census n shard nshards outfile [genposetg_path] [limit]\n");
    return 2;
  }
  int n = std::atoi(argv[1]), shard = std::atoi(argv[2]), nshards = std::atoi(argv[3]);
  std::string outfile = argv[4];
  std::string gen = argc > 5 ? argv[5] : "genposetg.exe";
  uint64_t limit = argc > 6 ? std::strtoull(argv[6], nullptr, 10) : 0;
  if (n < 2 || n > 16 || shard < 0 || shard >= nshards) { std::fprintf(stderr, "bad arguments\n"); return 2; }

  // genposetg cannot split work for n <= 5 ("m x y" then produces nothing), so small n is unsharded.
  if (n <= 5 && nshards != 1) { std::fprintf(stderr, "n <= 5 supports only 1 shard\n"); return 2; }
  std::string split = n <= 5 ? "" : " m " + std::to_string(shard) + " " + std::to_string(nshards);
  std::string cmd = "\"" + gen + "\" " + std::to_string(n) + " t" + split + " 2>\"" + outfile + ".gen.err\"";
#ifdef _WIN32
  cmd = "\"" + cmd + "\"";  // cmd.exe strips the outer quotes of a command that contains several quoted parts
#endif
  FILE* in = POPEN(cmd.c_str(), "rb");
  if (!in) { std::fprintf(stderr, "cannot start generator\n"); return 2; }

  IdealDP dp;
  uint64_t posets = 0, chains = 0, below = 0, third = 0, third_bad = 0, nonsum = 0, w3 = 0;
  MinFrac min_all, least_above, min_nonsum, min_w3;
  std::map<int, MinFrac> by_range;
  std::vector<std::string> low_nonsum, flagged;
  size_t max_ideals = 0;
  const size_t kStoreCap = 200000;
  char line[512];
  auto t0 = std::chrono::steady_clock::now();

  while (std::fgets(line, sizeof line, in)) {
    size_t len = std::strlen(line);
    while (len && (line[len - 1] == '\n' || line[len - 1] == '\r')) line[--len] = 0;
    if (!len || line[0] != '&') continue;
    Poset P = Poset::from_digraph6(line);
    posets++;
    if (limit && posets > limit) break;
    if (P.is_chain()) { chains++; continue; }
    IdealDP::Out o = dp.run(P, true, false);
    if (o.ideals > max_ideals) max_ideals = o.ideals;

    min_all.update(o.best, o.total);
    int c13 = cmp_frac(o.best, o.total, 1, 3);
    if (c13 < 0) {
      below++;
      if (flagged.size() < 1000) flagged.push_back(std::string("BELOW_1/3 ") + line);
    } else if (c13 == 0) {
      third++;
      if (!blocks_are_S_or_T(P, o.cuts)) {
        third_bad++;
        if (flagged.size() < 1000) flagged.push_back(std::string("THIRD_NOT_SUM ") + line);
      }
    } else {
      least_above.update(o.best, o.total);
    }
    if (!o.decomposable) {
      nonsum++;
      min_nonsum.update(o.best, o.total);
      if (cmp_frac(o.best, o.total, 9, 25) < 0 && low_nonsum.size() < kStoreCap) {
        Frac f; f.num = o.best; f.den = o.total; f.set = true;
        low_nonsum.push_back(std::string(line) + " " + f.str());
      }
    }
    if (P.width_at_least_3()) { w3++; min_w3.update(o.best, o.total); }
    by_range[P.range()].update(o.best, o.total);
  }
  PCLOSE(in);
  if (posets == 0) {  // a silent empty run once hid a broken generator command; never report it as success
    std::fprintf(stderr, "error: generator produced no posets (see %s.gen.err)\n", outfile.c_str());
    return 3;
  }
  double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();

  FILE* out = std::fopen(outfile.c_str(), "w");
  if (!out) { std::fprintf(stderr, "cannot write %s\n", outfile.c_str()); return 2; }
  auto kv = [&](const char* k, const std::string& v) { std::fprintf(out, "%s %s\n", k, v.c_str()); };
  kv("n", std::to_string(n));
  kv("shard", std::to_string(shard) + "/" + std::to_string(nshards));
  kv("limit", std::to_string(limit));
  kv("posets", std::to_string(posets));
  kv("chains", std::to_string(chains));
  kv("below_one_third", std::to_string(below));
  kv("at_one_third", std::to_string(third));
  kv("at_one_third_not_S_T_sum", std::to_string(third_bad));
  kv("nonsums", std::to_string(nonsum));
  kv("width_ge_3", std::to_string(w3));
  kv("min_delta", min_all.f.str() + " " + std::to_string(min_all.count));
  kv("least_above_one_third", least_above.f.str() + " " + std::to_string(least_above.count));
  kv("min_nonsum", min_nonsum.f.str() + " " + std::to_string(min_nonsum.count));
  kv("min_width_ge_3", min_w3.f.str() + " " + std::to_string(min_w3.count));
  for (auto& kvp : by_range)
    kv(("range_" + std::to_string(kvp.first)).c_str(), kvp.second.f.str() + " " + std::to_string(kvp.second.count));
  kv("max_ideals", std::to_string(max_ideals));
  kv("low_nonsum_stored", std::to_string(low_nonsum.size()));
  kv("low_nonsum_capped", low_nonsum.size() >= kStoreCap ? "yes" : "no");
  kv("seconds", std::to_string(secs));
  for (auto& s : flagged) kv("FLAG", s);
  for (auto& s : low_nonsum) kv("LOW", s);
  std::fclose(out);
  std::printf("n=%d shard %d/%d: %llu posets in %.1fs (%.0f/s), min delta %s, below 1/3: %llu\n", n, shard,
              nshards, (unsigned long long)posets, secs, posets / (secs > 0 ? secs : 1), min_all.f.str().c_str(),
              (unsigned long long)below);
  return 0;
}

