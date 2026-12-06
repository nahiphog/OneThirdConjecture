"""Golden test: run the C++ census for n = 3..8 and compare with values from the independent
Python enumeration (raw/enumerate_n2_7_output.txt, raw/enumerate_n8_output.txt) and with
A000112 (number of posets up to isomorphism)."""
import pathlib
import subprocess
import sys
from fractions import Fraction as F

code = pathlib.Path(__file__).resolve().parent.parent
census = code / "bin" / "census.exe"
gen = code / "bin" / "genposetg.exe"
tmp = code.parent / "data" / "census" / "golden"
tmp.mkdir(parents=True, exist_ok=True)

A000112 = {3: 5, 4: 16, 5: 63, 6: 318, 7: 2045, 8: 16999}
EXPECT = {  # from the Python enumeration of all naturally labelled posets
    #      classes@1/3  min_nonsum    least_above    min_width>=3
    3: (1, F(1, 3), F(1, 2), F(1, 2)),
    4: (2, F(2, 5), F(2, 5), F(1, 2)),
    5: (3, F(4, 11), F(4, 11), F(4, 11)),
    6: (5, F(5, 14), F(5, 14), F(4, 11)),
    7: (8, F(14, 39), F(5, 14), F(14, 39)),
    8: (12, F(16, 45), F(16, 45), F(14, 39)),
}


def parse(path):
    d = {}
    for line in path.read_text().splitlines():
        k, _, v = line.partition(" ")
        d.setdefault(k, v)
    return d


def frac(s):
    a = s.split()[0]
    return F(a) if a != "-" else None


ok = True
for n in range(3, 9):
    out = tmp / f"n{n}.txt"
    subprocess.run([str(census), str(n), "0", "1", str(out), str(gen)], check=True, capture_output=True)
    d = parse(out)
    got = (int(d["at_one_third"]), frac(d["min_nonsum"]), frac(d["least_above_one_third"]), frac(d["min_width_ge_3"]))
    checks = {
        "posets": int(d["posets"]) == A000112[n],
        "min delta = 1/3": frac(d["min_delta"]) == F(1, 3),
        "none below 1/3": int(d["below_one_third"]) == 0,
        "all 1/3 are S/T sums": int(d["at_one_third_not_S_T_sum"]) == 0,
        "golden values": got == EXPECT[n],
    }
    bad = [k for k, v in checks.items() if not v]
    print(f"n={n}: posets={d['posets']} at_1/3={got[0]} min_nonsum={got[1]} least_above={got[2]} "
          f"min_w3={got[3]}  -> {'OK' if not bad else 'FAIL ' + str(bad)}")
    if bad:
        print("   expected", EXPECT[n])
        ok = False
sys.exit(0 if ok else 1)
