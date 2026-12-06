// Numerical test of the BFT-triple lemmas used in ACPP (arXiv:2609.30888, section 2) on every poset.
//
//   triples n shard nshards outfile [genposetg_path]
//
// A BFT triple (x,y,z): distinct, not pairwise comparable, h(x) <= h(y) <= h(z) <= h(x) + 2, where
// h(x) is the expected position. All ordered triples meeting this are tested (ties give several orders).
//   Case A: x<z, y<z, x||y          Case B: y<z, x||y, x||z
//   Case C: pairwise incomparable    Case D: x<z, x||y, y||z
// Statements tested, with p = P[f(y)<f(x)], q = P[f(z)<f(y)], S = p + q,
//   p(i,j) = P[f(y)-f(x)=i, f(z)-f(y)=j], a1 = p(1,1), a2 = p(1,2)+p(2,1), a3 = p(2,2), R = S - 2 a1 - a2:
//   A, B : p >= 1/3                                      (BFT95 Thms 4.1, 4.2, as quoted in ACPP section 2.1)
//   C    : max(delta(x,y), delta(y,z)) > 67/242          (ACPP Lemma 2.3)
//   D    : 2a1 + a2 <= S ;  2a2 + 2a3 <= S ;  4 a1 a3 <= a2^2 ;  7 <= 9S + 7a1 + 3a2 + 3a3   (ACPP (2.1), (2.2))
//          R >= P[f(x)-f(y) >= 2] + P[f(y)-f(z) >= 2]    (ACPP (2.6))
//          max(delta(x,y), delta(y,z)) >= C_BFT + R/(5 + 3 sqrt 5)   (ACPP Lemma 2.4, (2.5))
// Every check except (2.5) is exact integer arithmetic. (2.5) is irrational and uses long double.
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

struct CaseStats {
  uint64_t tested = 0;
  std::map<std::string, uint64_t> fails;
  std::map<std::string, std::string> first_fail;
  long double min_slack25 = 1e9L;  // case D only: lhs - rhs of (2.5)
  std::string min_slack25_where;
};

int main(int argc, char** argv) {
  if (argc < 5) { std::fprintf(stderr, "usage: triples n shard nshards outfile [genposetg_path]\n"); return 2; }
  int n = std::atoi(argv[1]), shard = std::atoi(argv[2]), nshards = std::atoi(argv[3]);
  std::string outfile = argv[4];
  std::string gen = argc > 5 ? argv[5] : "genposetg.exe";
  if (n < 3 || n > 12) { std::fprintf(stderr, "bad n (3..12)\n"); return 2; }
  if (n <= 5 && nshards != 1) { std::fprintf(stderr, "n <= 5 supports only 1 shard\n"); return 2; }
  std::string split = n <= 5 ? "" : " m " + std::to_string(shard) + " " + std::to_string(nshards);
  std::string cmd = "\"" + gen + "\" " + std::to_string(n) + " t" + split + " 2>\"" + outfile + ".gen.err\"";
#ifdef _WIN32
  cmd = "\"" + cmd + "\"";
#endif
  FILE* in = POPEN(cmd.c_str(), "rb");
  if (!in) return 2;

  const long double kCBFT = (5.0L - sqrtl(5.0L)) / 10.0L;
  const long double kDen = 5.0L + 3.0L * sqrtl(5.0L);
  IdealDP dp;
  std::map<char, CaseStats> cs;
  uint64_t posets = 0, chains = 0, triples_seen = 0;
  char line[512];
  auto t0 = std::chrono::steady_clock::now();

  auto note_fail = [&](CaseStats& C, const char* name, const char* poset, int x, int y, int z) {
    if (C.fails[name]++ == 0) {
      char b[200];
      std::snprintf(b, sizeof b, "%s triple(%d,%d,%d)", poset, x, y, z);
      C.first_fail[name] = b;
    }
  };

  while (std::fgets(line, sizeof line, in)) {
    size_t len = std::strlen(line);
    while (len && (line[len - 1] == '\n' || line[len - 1] == '\r')) line[--len] = 0;
    if (!len || line[0] != '&') continue;
    Poset P = Poset::from_digraph6(line);
    posets++;
    if (P.is_chain()) { chains++; continue; }
    IdealDP::Out o = dp.run(P, true, true);
    const std::vector<u128>& S = dp.height_sums();
    const u128 T = o.total;
    const int N = P.n;
    auto less = [&](int a, int b) { return (P.pred[b] >> a) & 1; };
    auto inc = [&](int a, int b) { return (P.inc[a] >> b) & 1; };

    for (int x = 0; x < N; x++)
      for (int y = 0; y < N; y++) {
        if (y == x || S[y] < S[x]) continue;
        for (int z = 0; z < N; z++) {
          if (z == x || z == y || S[z] < S[y] || S[z] - S[x] > u128(2) * T) continue;
          if (!inc(x, y) && !inc(y, z) && !inc(x, z)) continue;  // forms a chain
          char which = 0;
          if (less(x, z) && less(y, z) && inc(x, y)) which = 'A';
          else if (less(y, z) && inc(x, y) && inc(x, z)) which = 'B';
          else if (inc(x, y) && inc(y, z) && inc(x, z)) which = 'C';
          else if (less(x, z) && inc(x, y) && inc(y, z)) which = 'D';
          if (!which) continue;
          triples_seen++;
          CaseStats& C = cs[which];
          C.tested++;
          auto dist = dp.triple_distribution(x, y, z);
          auto c = [&](int i, int j) -> u128 { auto it = dist.find({i, j}); return it == dist.end() ? 0 : it->second; };
          u128 cp = 0, cq = 0, n1 = 0, n2 = 0;  // #(f(y)<f(x)), #(f(z)<f(y)), #(f(x)-f(y)>=2), #(f(y)-f(z)>=2)
          for (auto& kv : dist) {
            if (kv.first.first < 0) cp += kv.second;
            if (kv.first.second < 0) cq += kv.second;
            if (kv.first.first <= -2) n1 += kv.second;
            if (kv.first.second <= -2) n2 += kv.second;
          }
          if (which == 'A' || which == 'B') {
            if (3 * cp < T) note_fail(C, "p>=1/3", line, x, y, z);
          } else if (which == 'C') {
            u128 dxy = cp < T - cp ? cp : T - cp, dyz = cq < T - cq ? cq : T - cq;
            u128 mx = dxy > dyz ? dxy : dyz;
            if (!(mx * 242 > u128(67) * T)) note_fail(C, "max_delta>67/242", line, x, y, z);
          } else {
            u128 c11 = c(1, 1), a2 = c(1, 2) + c(2, 1), c22 = c(2, 2), Sc = cp + cq;
            if (2 * c11 + a2 > Sc) note_fail(C, "(2.1a) 2a1+a2<=S", line, x, y, z);
            if (2 * a2 + 2 * c22 > Sc) note_fail(C, "(2.1b) 2a2+2a3<=S", line, x, y, z);
            if (4 * c11 * c22 > a2 * a2) note_fail(C, "(2.2a) 4a1a3<=a2^2", line, x, y, z);
            if (7 * T > 9 * Sc + 7 * c11 + 3 * a2 + 3 * c22) note_fail(C, "(2.2b) 7<=9S+7a1+3a2+3a3", line, x, y, z);
            u128 Rc = Sc - 2 * c11 - a2;  // R * T
            if (Rc < n1 + n2) note_fail(C, "(2.6) R>=P1+P2", line, x, y, z);
            u128 dxy = cp < T - cp ? cp : T - cp, dyz = cq < T - cq ? cq : T - cq;
            u128 mx = dxy > dyz ? dxy : dyz;
            long double lhs = (long double)mx / (long double)T;
            long double rhs = kCBFT + ((long double)Rc / (long double)T) / kDen;
            long double slack = lhs - rhs;
            if (slack < C.min_slack25) { C.min_slack25 = slack; C.min_slack25_where = std::string(line); }
            if (slack < -1e-15L) note_fail(C, "(2.5) max delta >= C_BFT + R/(5+3sqrt5)", line, x, y, z);
          }
        }
      }
  }
  PCLOSE(in);
  if (posets == 0) { std::fprintf(stderr, "error: generator produced no posets\n"); return 3; }
  double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();

  FILE* out = std::fopen(outfile.c_str(), "w");
  if (!out) return 2;
  auto kv = [&](const std::string& k, const std::string& v) { std::fprintf(out, "%s %s\n", k.c_str(), v.c_str()); };
  kv("n", std::to_string(n));
  kv("shard", std::to_string(shard) + "/" + std::to_string(nshards));
  kv("posets", std::to_string(posets));
  kv("chains", std::to_string(chains));
  kv("triples_tested", std::to_string(triples_seen));
  for (auto& p : cs) {
    std::string k = std::string("case_") + p.first;
    kv(k + "_tested", std::to_string(p.second.tested));
    for (auto& f : p.second.fails) kv(k + "_FAIL " + f.first, std::to_string(f.second) + " first: " + p.second.first_fail[f.first]);
    if (p.first == 'D') {
      char b[64];
      std::snprintf(b, sizeof b, "%.12Lf", p.second.min_slack25);
      kv(k + "_min_slack_2.5", std::string(b) + " " + p.second.min_slack25_where);
    }
  }
  kv("seconds", std::to_string(secs));
  std::fclose(out);
  std::printf("n=%d shard %d/%d: %llu posets, %llu triples in %.1fs\n", n, shard, nshards, (unsigned long long)posets,
              (unsigned long long)triples_seen, secs);
  return 0;
}
