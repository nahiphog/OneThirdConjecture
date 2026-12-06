// Differential-testing helper. Reads lines "n m a1 b1 a2 b2 ..." (m relations a < b, not necessarily
// closed) from stdin and prints
//   total best bx by width3 range decomposable ideals [S_0 ... S_{n-1}]
// where S_x is the sum over all linear extensions of the 1-based position of x.
#include <cstdio>
#include <iostream>
#include <sstream>
#include <string>

#include "ideal_dp.hpp"

int main() {
  IdealDP dp;
  std::string line;
  while (std::getline(std::cin, line)) {
    if (line.empty()) continue;
    std::istringstream is(line);
    int n, m;
    is >> n >> m;
    std::vector<std::pair<int, int>> rel;
    for (int i = 0; i < m; i++) { int a, b; is >> a >> b; rel.push_back({a, b}); }
    Poset P = Poset::from_relations(n, rel);
    bool heights = n <= 33;
    auto o = dp.run(P, true, heights);
    std::printf("%s %s %d %d %d %d %d %zu", to_str(o.total).c_str(), to_str(o.best).c_str(), o.bx, o.by,
                P.width_at_least_3() ? 1 : 0, P.range(), o.decomposable ? 1 : 0, o.ideals);
    if (heights) for (u128 s : dp.height_sums()) std::printf(" %s", to_str(s).c_str());
    std::printf("\n");
  }
  return 0;
}
