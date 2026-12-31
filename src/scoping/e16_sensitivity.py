"""E16: sensitivity to the PSO-C swarm size (part A) and to the path-loss exponent (part B). Protocol: docs/E16_PROTOCOL.md.
Usage: python -I src/scoping/e16_sensitivity.py <model> <sink> <seed> [--parts 20] [--eta 2.7] [--only PSOC] [--lp]
Output: R16 <model> <sink> seed <s> parts <p> eta <e>: rmax= DIRECT= ... [LB= UB= ILB= pricing=] t=
"""
import functools
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e1_radio_model_gate as e1  # noqa: E402
import e2_lifetime_gate as e2  # noqa: E402
import e8_model_v2 as v2  # noqa: E402
import e13_revision as e13  # noqa: E402


def opt(a, k, d):
    return a[a.index(k) + 1] if k in a else d


a = sys.argv[1:]
name, sname, seed = a[0], a[1], int(a[2])
parts, eta = int(opt(a, "--parts", 20)), float(opt(a, "--eta", 2.7))
strategies = [opt(a, "--only", None)] if "--only" in a else ["DIRECT", "LEACH", "KMRE", "PSOC"]
e1.PL_N = eta  # read by v2.Model at run time
e2.pso = functools.partial(e2.pso, parts=parts)  # v2.simulate calls e2.pso with its default swarm size
t0 = time.time()
m = v2.Model(name)
pos = np.random.default_rng(100 + seed).uniform(0, 100, (100, 2))
sink = np.array(v2.SINKS[sname])
out = {"rmax": f"{m.rmax:.1f}"}
for s in strategies:
    out[s] = v2.simulate(s, m, pos, sink, 5, np.random.default_rng(11 + seed))
if "--lp" in a:
    lb, ub, cols = e13.lp_bound_cols(m, pos, sink, iters=800, seed=seed)
    if lb is None:
        out["LP"] = "unreachable"
    else:
        out.update(LB=f"{lb:.1f}", UB=f"{ub:.1f}", ILB=e13.integer_lb(cols, 0.5, 300), ncols=len(cols),
                   pricing=f"{v2.PRICE_CALLS[0]}/{v2.PRICE_CALLS[1]}nonopt")
out["t"] = f"{time.time() - t0:.0f}s"
print(f"R16 {name} {sname} seed {seed} parts {parts} eta {eta}: " + " ".join(f"{k}={v}" for k, v in out.items()), flush=True)
