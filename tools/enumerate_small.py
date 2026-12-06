"""Exhaustively enumerate every poset on n <= N elements and compute delta exactly.

Generation: every poset has a natural labelling (a < b implies label(a) < label(b)).
So we build posets by appending element k whose set of predecessors is a down-set
of the existing poset. This produces every isomorphism class at least once.

Checks, for each n:
  * the minimum of delta over non-chains (the conjecture says it is >= 1/3)
  * how many isomorphism classes attain exactly 1/3
  * whether every such class is an ordinal sum of the 1-element poset S and the
    3-element poset T (a<b, c free), as Aigner (width two) and Gupta (n <= 14) report
  * the smallest delta strictly above 1/3
  * the smallest delta among posets of width >= 3
"""
import sys
import time
from fractions import Fraction
from itertools import permutations, combinations

sys.setrecursionlimit(10000)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 7
START = int(sys.argv[2]) if len(sys.argv) > 2 else 2


_LAST_DECOMPOSABLE = False  # set by counts(); see comment there


def counts(pred):
    n = len(pred)
    full = (1 << n) - 1
    f = {0: 1}
    layer = [0]
    layers = [layer]
    for _ in range(n):
        nxt = {}
        for I in layer:
            fi = f[I]
            for y in range(n):
                if not (I >> y) & 1 and (pred[y] & ~I) == 0:
                    J = I | (1 << y)
                    nxt[J] = nxt.get(J, 0) + fi
        f.update(nxt)
        layer = list(nxt)
        layers.append(layer)
    g = {full: 1}
    for layer in reversed(layers[:-1]):
        for I in layer:
            tot = 0
            for y in range(n):
                if not (I >> y) & 1 and (pred[y] & ~I) == 0:
                    tot += g[I | (1 << y)]
            g[I] = tot
    total = g[0]
    # P is a nontrivial ordinal sum iff some interior layer of its ideal lattice has
    # exactly one ideal: every linear extension then passes through that ideal.
    global _LAST_DECOMPOSABLE
    _LAST_DECOMPOSABLE = any(len(layers[k]) == 1 for k in range(1, n))
    before = [[0] * n for _ in range(n)]
    for I, fi in f.items():
        for y in range(n):
            if not (I >> y) & 1 and (pred[y] & ~I) == 0:
                w = fi * g[I | (1 << y)]
                row = before[y]
                for x in range(n):
                    if x != y and not (I >> x) & 1:
                        row[x] += w
    return total, before


def delta(pred):
    n = len(pred)
    total, before = counts(pred)
    best = 0
    for x in range(n):
        for y in range(x + 1, n):
            b = before[x][y]
            m = min(b, total - b)
            if m > best:
                best = m
    return Fraction(best, total), total


def is_chain(pred):
    n = len(pred)
    return sum(bin(p).count("1") for p in pred) == n * (n - 1) // 2


def width(pred):
    n = len(pred)
    comp = [[False] * n for _ in range(n)]
    for j in range(n):
        for i in range(n):
            if (pred[j] >> i) & 1:
                comp[i][j] = comp[j][i] = True
    best = 1
    # width is small here; brute force over subsets by size
    for size in range(2, n + 1):
        found = False
        for S in combinations(range(n), size):
            if all(not comp[a][b] for a, b in combinations(S, 2)):
                found = True
                break
        if found:
            best = size
        else:
            break
    return best


def canon(pred):
    """Canonical form: least relation tuple over relabellings that respect the
    (number of predecessors, number of successors) colouring of the vertices."""
    from itertools import product
    n = len(pred)
    rel = [(i, j) for j in range(n) for i in range(n) if (pred[j] >> i) & 1]
    indeg = [bin(pred[v]).count("1") for v in range(n)]
    outdeg = [sum(1 for (i, j) in rel if i == v) for v in range(n)]
    colour = [(indeg[v], outdeg[v]) for v in range(n)]
    groups = {}
    for v in range(n):
        groups.setdefault(colour[v], []).append(v)
    keys = sorted(groups)
    best = None
    # labels are handed out group by group in sorted colour order
    start, ranges = 0, []
    for k in keys:
        ranges.append(range(start, start + len(groups[k])))
        start += len(groups[k])
    for choice in product(*[permutations(groups[k]) for k in keys]):
        label = {}
        for rg, perm in zip(ranges, choice):
            for lab, v in zip(rg, perm):
                label[v] = lab
        key = tuple(sorted((label[i], label[j]) for i, j in rel))
        if best is None or key < best:
            best = key
    return (tuple(keys), tuple(len(groups[k]) for k in keys), best)

def pred_from_rel(n, rel):
    pred = [0] * n
    for i, j in rel:
        pred[j] |= 1 << i
    return pred


def ordinal_sum_classes(n):
    """Canonical forms of all ordinal sums of S and T with n elements in total."""
    out = set()

    def build(parts, left):
        if left == 0:
            if all(s == 1 for s in parts):
                return  # that is the chain, not a non-chain
            # assemble
            off, rel, blocks = 0, [], []
            for size in parts:
                if size == 3:
                    rel.append((off, off + 1))
                blocks.append(range(off, off + size))
                off += size
            for a in range(len(blocks)):
                for b in range(a + 1, len(blocks)):
                    rel += [(i, j) for i in blocks[a] for j in blocks[b]]
            out.add(canon(pred_from_rel(n, rel)))
            return
        build(parts + [1], left - 1)
        if left >= 3:
            build(parts + [3], left - 3)

    build([], n)
    return {c for c in out}


def generate(n):
    """All naturally labelled posets on n elements as lists of predecessor masks."""
    def rec(pred):
        k = len(pred)
        if k == n:
            yield tuple(pred)
            return
        for D in range(1 << k):
            ok = True
            m = D
            while m:
                d = (m & -m).bit_length() - 1
                m &= m - 1
                if pred[d] & ~D:
                    ok = False
                    break
            if ok:
                yield from rec(pred + [D])
    yield from rec([])


def main():
    print(f"{'n':>2} {'nat.lab.posets':>14} {'non-chains':>10} {'min delta':>10} {'#classes@1/3':>12} "
          f"{'all ord.sums?':>13} {'least >1/3':>14} {'min w>=3':>10} {'min non-sum':>12} {'sec':>6}")
    for n in range(START, N + 1):
        t0 = time.time()
        cnt = nonchain = 0
        mind = None
        at_third = {}
        above = None
        minw3 = None
        minns = None
        for pred in generate(n):
            cnt += 1
            if is_chain(pred):
                continue
            nonchain += 1
            d, _ = delta(pred)
            if not _LAST_DECOMPOSABLE and (minns is None or d < minns):
                minns = d
            if mind is None or d < mind:
                mind = d
            if d == Fraction(1, 3):
                at_third.setdefault(canon(pred), pred)
            elif d > Fraction(1, 3) and (above is None or d < above[0]):
                above = (d, pred)
            if d < Fraction(1, 3):
                print("COUNTEREXAMPLE FOUND", pred, d)
            if minw3 is None or d < minw3[0]:
                if width(pred) >= 3:
                    minw3 = (d, pred)
        os_classes = ordinal_sum_classes(n) if n >= 3 else set()
        match = set(at_third) == os_classes
        sub = set(at_third) <= os_classes
        flag = "yes (equal)" if match else ("subset" if sub else "NO")
        a = f"{above[0]} ={float(above[0]):.5f}" if above else "-"
        w3 = f"{float(minw3[0]):.5f}" if minw3 else "-"
        print(f"{n:>2} {cnt:>14} {nonchain:>10} {str(mind):>10} {len(at_third):>12} {flag:>13} {a:>14} {w3:>10} {str(minns):>12} {time.time()-t0:>6.1f}")
        sys.stdout.flush()
    print("\nExpected number of classes at 1/3 (a(n)-1, a(n)=a(n-1)+a(n-3)): n=3..: 1,2,3,5,8,12,18,27,...")


if __name__ == "__main__":
    main()


