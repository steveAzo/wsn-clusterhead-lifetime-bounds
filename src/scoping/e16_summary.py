"""Summary of E16 part B: best protocol and share of the bounds by path-loss exponent (2.7 from e13_main.txt), layouts 0-2.
Usage (from Paper5/): python -I src/scoping/e16_summary.py"""
import re

K = ("DIRECT", "LEACH", "KMRE", "PSOC")
D = {}
for f, pat in (("results/e13_main.txt", r"R13 (\S+) (\S+) seed ([012]) "), ("results/e16_B.txt", r"R16 (\S+) (\S+) seed (\d) parts 20 eta (\S+):")):
    for l in open(f, encoding="utf-8"):
        m = re.match(pat, l)
        if m:
            eta = float(m[4]) if m.lastindex == 4 else 2.7
            D[m[1], m[2], eta, int(m[3])] = {k: float(v) for k, v in re.findall(r"\b(DIRECT|LEACH|KMRE|PSOC|LB|UB|ILB)=([\d.]+)", l)}
for m in ("CC2420", "nRF52840v3", "CC1101-868"):
    for s in ("far", "edge", "centre"):
        for eta in (2.4, 2.7, 3.0):
            r = [D[m, s, eta, i] for i in range(3) if (m, s, eta, i) in D]
            if not r or all(x.get("DIRECT", 0) == 0 for x in r):
                print(f"{m:11s} {s:7s} {eta}: {len(r)} layouts, unreachable or not run")
                continue
            a = {k: sum(x[k] for x in r) / len(r) for k in K}
            b = max(a, key=a.get)
            t = f"{m:11s} {s:7s} {eta}: n={len(r)} " + " ".join(f"{k}={a[k]:.0f}" for k in K) + f" best={b} per-layout={[max(K, key=x.get) for x in r]}"
            if all("UB" in x for x in r):
                t += f" best/UB={sum(x[b] / x['UB'] for x in r) / len(r):.3f} max={max(max(x[k] for k in K) / x['UB'] for x in r):.3f} PSOC/UB={sum(x['PSOC'] / x['UB'] for x in r) / len(r):.3f} best/ILB={sum((x[b] - 1) / x['ILB'] for x in r) / len(r):.3f} minLB/UB={min(x['LB'] / x['UB'] for x in r):.3f}"
            print(t)
