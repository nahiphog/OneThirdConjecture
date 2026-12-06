"""Independent checks of numbers quoted in the literature. Prints a report."""
import math
from fractions import Fraction
from balance import balance, pair_prob, pair_counts, transitive_closure, is_chain

F = Fraction


def sec(t):
    print("\n## " + t)


# --- 1. The 3-element extreme case -----------------------------------------
sec("1. Three-element poset a<b, c free")
rel = {(0, 1)}
tot, bef = pair_counts(3, rel)
print("linear extensions:", tot)
for (x, y, nm) in [(0, 1, "a,b"), (0, 2, "a,c"), (1, 2, "b,c")]:
    print(f"P[{nm[0]}<{nm[2]}] =", F(bef[x][y], tot))
d, pair, _ = balance(3, rel)
print("delta =", d, "(expected 1/3)")
assert d == F(1, 3)

# --- 2. Ordinal sums of the 3-element poset keep delta = 1/3 -----------------
sec("2. Ordinal sums of T = (a<b, c) and singletons")


def ordinal_sum(parts):
    """parts: list of (n_i, rel_i). Everything in an earlier part is below everything later."""
    off, rel, blocks = 0, set(), []
    for n_i, r_i in parts:
        rel |= {(a + off, b + off) for a, b in r_i}
        blocks.append(range(off, off + n_i))
        off += n_i
    for i in range(len(blocks)):
        for j in range(i + 1, len(blocks)):
            rel |= {(a, b) for a in blocks[i] for b in blocks[j]}
    return off, rel


T = (3, {(0, 1)})
S = (1, set())
for name, parts in [("T+T", [T, T]), ("T+S+T", [T, S, T]), ("T+T+T", [T, T, T]), ("S+T+T+S", [S, T, T, S])]:
    n, r = ordinal_sum(parts)
    d, _, tot = balance(n, r)
    print(f"{name:8s} n={n} extensions={tot} delta={d}")
    assert d == F(1, 3)
print("(the spec in the survey says every such sum has delta exactly 1/3)")

# --- 3. Fibonacci posets ----------------------------------------------------
sec("3. Finite Fibonacci posets F_m: x_i < x_j iff j - i >= 2, indices -m..m")
print("Claims to test (ACPP section 1.3, from BFT95 section 7):")
print("  middle pair delta(F_m; x_i, x_j) -> (5-sqrt5)/10 = %.6f" % ((5 - math.sqrt(5)) / 10))
print("  end pair    delta(F_m; x_{m-1}, x_m) -> (3-sqrt5)/2 = %.6f" % ((3 - math.sqrt(5)) / 2))
print("  whole poset delta(F_m) >= 1/3 for every m (as the conjecture predicts)")
print()
print(f"{'m':>3} {'n':>3} {'extensions':>22} {'mid x0,x1':>10} {'end x_{m-1},x_m':>16} {'delta(F_m)':>11}")
for m in range(1, 13):
    n = 2 * m + 1
    idx = lambda i: i + m
    rel = {(idx(i), idx(j)) for i in range(-m, m + 1) for j in range(-m, m + 1) if j - i >= 2}
    total, bef = pair_counts(n, rel)

    def dl(i, j):
        if abs(i) > m or abs(j) > m:
            return float("nan")  # element does not exist for this m
        p = F(bef[idx(i)][idx(j)], total)
        return float(min(p, 1 - p))

    best, _, _ = balance(n, rel)
    end = dl(m - 1, m)
    print(f"{m:>3} {n:>3} {total:>22} {dl(0, 1):>10.5f} {end:>16.5f} {float(best):>11.5f}")
    assert best >= F(1, 3)
print("\nNote: delta(F_m) is the maximum over ALL pairs, so it stays above 1/3 because of")
print("pairs near the ends. The middle pair oscillates around 0.2764 and converges to it as m grows.")

