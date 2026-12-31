"""Table of the path-loss sensitivity (E16 part B, layouts 0-2; exponent 2.7 from the main runs) and the numbers used in the text,
including part A (PSO-C with 30 particles). Same conventions as e13_tables.py: Best/UB is the mean over layouts of the best protocol
of each layout; the protocol named is the one with the highest mean FND; Best/ILB uses the completed rounds, FND - 1.
Usage (from Paper5/): python -I src/paper/e16_table.py -> draft/tab_pathloss_body.tex
"""
import re
from statistics import mean

P = {"DIRECT": "DIRECT", "LEACH": "LEACH", "KMRE": "KMRE", "PSOC": "PSO-C"}
NAME = {"CC2420": "CC2420", "nRF52840v3": "nRF52840", "CC1101-868": "CC1101"}
SETTINGS = [("CC2420", "edge"), ("CC2420", "centre"), ("nRF52840v3", "far"), ("nRF52840v3", "edge"), ("nRF52840v3", "centre")]
ETA = (2.4, 2.7, 3.0)


def load(path, pat):
    d = {}
    for l in open(path, encoding="utf-8"):
        m = re.match(pat, l)
        if m:
            v = {k: float(x) for k, x in re.findall(r"\b(DIRECT|LEACH|KMRE|PSOC|LB|UB|ILB)=([\d.]+)", l)}
            d[m[1], m[2], int(m[3]), float(m[4]) if m.lastindex == 4 else 2.7] = v
    return d


d = load("results/e13_main.txt", r"R13 (\S+) (\S+) seed ([012]) n 100 adv one:")
d.update(load("results/e16_B.txt", r"R16 (\S+) (\S+) seed (\d) parts 20 eta (\S+):"))
rows, new = [], []
for i, (m, s) in enumerate(SETTINGS):
    if i and SETTINGS[i - 1][0] != m:
        rows.append("\\midrule")
    ub, ilb = [], []
    for e in ETA:
        r = [d[m, s, x, e] for x in range(3)]
        w = max(P, key=lambda p: mean(x[p] for x in r))
        b = [max(x[p] for p in P) for x in r]
        ub.append(f"{mean(y / x['UB'] for x, y in zip(r, b)):.2f} ({P[w]})")
        ilb.append(f"{mean((y - 1) / x['ILB'] for x, y in zip(r, b)):.2f}")
        print(m, s, e, {p: round(mean(x[p] for x in r), 1) for p in P}, "winners", [max(P, key=x.get) for x in r], ub[-1], ilb[-1])
        if e != 2.7:
            new += [(x["LB"] / x["UB"], y / x["UB"], (y - 1) / x["ILB"], x["ILB"] / x["UB"], e, x["PSOC"] / x["UB"]) for x, y in zip(r, b)]
    rows.append(f"{NAME[m]} & {s} & " + " & ".join(ub + ilb) + " \\\\")
open("draft/tab_pathloss_body.tex", "w", encoding="utf-8").write("\n".join(rows) + "\n")
print("\n".join(rows))
conv, un = [x for x in new if x[0] >= 0.98], [x for x in new if x[0] < 0.98]
print(f"new bound cases {len(new)}, converged {len(conv)}: highest best/UB {max(x[1] for x in conv):.3f}; not converged {len(un)}: "
      f"LB/UB {min(x[0] for x in un):.3f}-{max(x[0] for x in un):.3f}, best/UB up to {max(x[1] for x in un):.3f}, best/ILB up to {max(x[2] for x in un):.3f}")
for e in (2.4, 3.0):
    z = [x for x in new if x[4] == e]
    print(e, f"best/ILB per layout {min(x[2] for x in z):.3f}-{max(x[2] for x in z):.3f}; PSO-C/UB {min(x[5] for x in z):.3f}-{max(x[5] for x in z):.3f}; ILB/UB min {min(x[3] for x in z):.3f}")
for e in (2.4, 3.0):
    for s in ("far", "edge", "centre"):
        r = [d["CC1101-868", s, x, e] for x in range(3)]
        print("CC1101", s, e, {p: round(mean(x[p] for x in r), 1) for p in P})
a = load("results/e16_A.txt", r"R16 (\S+) (\S+) seed (\d) parts 30 eta (\S+):")
main = load("results/e13_main.txt", r"R13 (\S+) (\S+) seed ([012]) n 100 adv one:")
for m, s in sorted({k[:2] for k in a}):
    o, n = (mean(z["PSOC"] for k, z in q.items() if k[:2] == (m, s) and k[2] < 3) for q in (main, a))
    if o:
        print("30 particles", m, s, f"{o:.1f} -> {n:.1f} ({100 * (n / o - 1):+.1f}%)")
