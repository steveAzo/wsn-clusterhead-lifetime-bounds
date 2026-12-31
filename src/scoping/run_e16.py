"""Runner for E16: one process per lane, lanes A and B may run together (3.7 GB RAM: no more), resumable (finished lines are skipped), detached from any console.
Usage (from any folder): pythonw -I src/scoping/run_e16.py A|B"""
import os
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
os.chdir(ROOT)
PY = os.path.join(os.path.dirname(sys.executable), "python.exe")
FLAGS = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
LANE = sys.argv[1]
OUT, LOG = f"results/e16_{LANE}.txt", f"results/runner_run_e16_{LANE}.log"
SINKS = ("far", "edge", "centre")
jobs = []
for s in (0, 1, 2):  # part A
    for m in ("FO", "CC2420", "nRF52840v3", "CC1101-868"):
        for k in SINKS:
            if (m, k) != ("CC2420", "far"):
                jobs.append((m, k, s, 30, 2.7, ["--only", "PSOC"]))
for s in (0, 1, 2):  # part B
    for eta in (2.4, 3.0):
        for m in ("CC1101-868", "CC2420", "nRF52840v3"):
            for k in SINKS:
                jobs.append((m, k, s, 20, eta, [] if m == "CC1101-868" else ["--lp"]))

jobs = [j for j in jobs if (j[3] == 30) == (LANE == "A")]


def log(x):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + x + "\n")


log(f"runner start pid {os.getpid()} jobs {len(jobs)}")
fails = 0
for i, (m, k, s, p, e, extra) in enumerate(jobs, 1):
    key = f"R16 {m} {k} seed {s} parts {p} eta {e}:"
    if os.path.exists(OUT) and key in open(OUT, encoding="utf-8").read():
        continue
    t0 = time.time()
    r = subprocess.run([PY, "-I", "src/scoping/e16_sensitivity.py", m, k, str(s), "--parts", str(p), "--eta", str(e)] + extra,
                       stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", creationflags=FLAGS)
    line = [x for x in r.stdout.splitlines() if x.startswith(key)]
    if line:
        with open(OUT, "a", encoding="utf-8") as f:
            f.write(line[0] + "\n")
    else:
        fails += 1
        log(f"FAIL rc={r.returncode} {key} {r.stderr[-400:]}")
    log(f"{i}/{len(jobs)} {key} {time.time() - t0:.0f}s")
log(f"runner DONE fails {fails}")
