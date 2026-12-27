#!/usr/bin/env python3
"""GCI after Celik et al. (2008), J. Fluids Eng. 130(7), 078001.
Index 1 = fine, 2 = medium, 3 = coarse. Run with --selftest to verify."""
import math
import sys

CELLS = {"fine": 336056, "medium": 172444, "coarse": 80452}
RESULTS = {                      # replace None with (fine, medium, coarse)
    "CL": (0.85283127, 0.85776389, 0.86627759),
    "CD": (0.01464913, 0.01493479, 0.01564413),
}
DIM = 2
N_SPAN = {"fine": 4, "medium": 4, "coarse": 4}
SPAN = 0.2
AREA = 0.5 * math.pi * 12.0 ** 2 + 24.0 * 21.0 - 0.0817
FS = 1.25


def grid_size(level):
    n = CELLS[level]
    if DIM == 2:
        return math.sqrt(AREA * N_SPAN[level] / n)
    return (AREA * SPAN / n) ** (1.0 / 3.0)


def gci(f1, f2, f3, h1, h2, h3):
    r21, r32 = h2 / h1, h3 / h2
    if min(r21, r32) <= 1.0:
        raise ValueError("Grids must be ordered fine, medium, coarse.")
    e21, e32 = f2 - f1, f3 - f2
    if e21 == 0.0 or e32 == 0.0:
        raise ValueError("Two grids agree exactly: p is undefined.")
    s = 1.0 if e32 / e21 > 0.0 else -1.0
    p, ok = abs(math.log(abs(e32 / e21))) / math.log(r21), False
    for _ in range(500):
        num, den = r21 ** p - s, r32 ** p - s
        if num <= 0.0 or den <= 0.0:
            break
        q = math.log(num / den)
        new = abs(math.log(abs(e32 / e21)) + q) / math.log(r21)
        if abs(new - p) < 1e-10:
            p, ok = new, True
            break
        p = 0.5 * (p + new)
    if not ok or p < 1e-6:
        raise ValueError("Order p did not converge. Check the three values.")
    ext = (r21 ** p * f1 - f2) / (r21 ** p - 1.0)
    ea21, ea32 = abs((f1 - f2) / f1), abs((f2 - f3) / f2)
    g21 = FS * ea21 / (r21 ** p - 1.0)
    g32 = FS * ea32 / (r32 ** p - 1.0)
    return {"r21": r21, "r32": r32, "eps32/eps21": e32 / e21, "p": p,
            "phi_ext_21": ext, "e_a_21 [%]": 100 * ea21,
            "e_ext_21 [%]": 100 * abs((ext - f1) / ext),
            "GCI_fine_21 [%]": 100 * g21, "GCI_32 [%]": 100 * g32,
            "asymptotic ratio": g32 / (r21 ** p * g21)}


def report(name, res):
    print("\n" + name)
    for k, v in res.items():
        print("  %-18s %12.6f" % (k, v))
    if res["eps32/eps21"] < 0.0:
        print("  ! Oscillatory convergence: state this in the report.")
    if min(res["r21"], res["r32"]) < 1.3:
        print("  ! Refinement ratio below the recommended 1.3.")
    if not 0.5 <= res["p"] <= 3.0:
        print("  ! p is far from the formal order 2: treat GCI with caution.")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        t = gci(6.063, 5.972, 5.863, 1.0, 1.5, 1.5 * 4.0 / 3.0)
        report("Celik et al. example", t)
        assert abs(t["p"] - 1.53) < 0.02
        assert abs(t["phi_ext_21"] - 6.1685) < 0.002
        assert abs(t["GCI_fine_21 [%]"] - 2.2) < 0.06
        print("\nSelf-test passed.")
        sys.exit(0)
    hs = [grid_size(k) for k in ("fine", "medium", "coarse")]
    print("h fine/medium/coarse [m]: %.6f %.6f %.6f" % tuple(hs))
    for key, vals in RESULTS.items():
        if vals is None:
            print("%s: enter (fine, medium, coarse) in RESULTS." % key)
            continue
        try:
            report(key, gci(*(tuple(vals) + tuple(hs))))
        except ValueError as err:
            print("%s: %s" % (key, err))
