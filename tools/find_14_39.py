"""Find the 7-element width>=3 poset(s) with balance exactly 14/39 and print their covering relations."""
from fractions import Fraction
from enumerate_small import generate, delta, width, canon, is_chain

target = Fraction(14, 39)
seen = {}
for pred in generate(7):
    if is_chain(pred):
        continue
    d, total = delta(pred)
    if d == target and width(pred) >= 3:
        seen.setdefault(canon(pred), (pred, total))

print(f"classes with delta = 14/39 and width >= 3 at n=7: {len(seen)}")
for pred, total in seen.values():
    n = len(pred)
    rel = {(i, j) for j in range(n) for i in range(n) if (pred[j] >> i) & 1}
    covers = sorted((i, j) for (i, j) in rel if not any((i, k) in rel and (k, j) in rel for k in range(n)))
    print("extensions:", total, "width:", width(pred))
    print("cover relations (i<j):", covers)
