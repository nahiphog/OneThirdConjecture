"""Best balance among pairs of the finite Fibonacci poset F_m restricted to a central window.

The 'infinite barrier' claim: for fixed i, j the balance of (x_i, x_j) in F_m tends to
(5 - sqrt5)/10 = 0.276393 as m grows, so no pair near the middle beats BFT's bound
in the limit, while pairs at the ends reach (3 - sqrt5)/2 = 0.381966.
Only incomparable pairs (|i - j| <= 1) matter, since comparable pairs have balance 0.
"""
import math
from fractions import Fraction as F
from balance import pair_counts

target_mid = (5 - math.sqrt(5)) / 10
print(f"BFT value (5-sqrt5)/10 = {target_mid:.6f}\n")
print(f"{'m':>3} {'n':>3} {'window':>8} {'best mid pair':>14} {'pair (i,j)':>11} {'gap to 0.276393':>16}")
for m in (6, 10, 14, 18, 22, 26):
    n = 2 * m + 1
    idx = lambda i: i + m
    rel = {(idx(i), idx(j)) for i in range(-m, m + 1) for j in range(-m, m + 1) if j - i >= 2}
    total, bef = pair_counts(n, rel)
    w = m // 3
    best, arg = 0.0, None
    for i in range(-w, w + 1):
        for j in (i + 1,):
            if j > w:
                continue
            p = F(bef[idx(i)][idx(j)], total)
            d = float(min(p, 1 - p))
            if d > best:
                best, arg = d, (i, j)
    print(f"{m:>3} {n:>3} {'|i|<=' + str(w):>8} {best:>14.6f} {str(arg):>11} {best - target_mid:>+16.6f}")
