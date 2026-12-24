"""Linux process-level screen; pass the output directory from tools/check."""
import csv
import os
from pathlib import Path
import statistics
import sys
import time

root = Path(sys.argv[1]).resolve()
arms = ("fallback", "native")
if "avx_vnni" not in Path("/proc/cpuinfo").read_text().split():
    sys.exit("AVX-VNNI required")
for arm in arms:
    asm = (root / f"chain-{arm}.asm").read_text()
    if ("vpdpbusd" in asm) != (arm == "native"):
        sys.exit(f"unexpected instructions: {arm}")


def run(arm):
    binary = str(root / f"chain-{arm}")
    start = time.monotonic_ns()
    pid = os.posix_spawn(binary, [binary], os.environ)
    _, status, usage = os.wait4(pid, 0)
    elapsed = time.monotonic_ns() - start
    if status:
        sys.exit(f"{arm} failed: wait status {status}")
    return elapsed / 1e6, (usage.ru_utime + usage.ru_stime) * 1000, usage.ru_maxrss


for arm in arms:
    run(arm)
samples = {arm: [] for arm in arms}
with (root / "pairs.csv").open("x", newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["pair", "arm", "wall_ms", "cpu_ms", "peak_KiB"])
    for pair in range(12):
        for arm in arms if pair % 2 == 0 else reversed(arms):
            row = run(arm)
            samples[arm].append(row)
            writer.writerow([pair, arm, *row])
for arm, rows in samples.items():
    wall, cpu, peak = zip(*rows)
    print(arm, "median wall/CPU ms", statistics.median(wall),
          statistics.median(cpu), "max RSS KiB", max(peak))
deltas = [a[0] - b[0] for a, b in zip(*samples.values())]
print("median paired saving ms", statistics.median(deltas),
      "native wins", sum(d > 0 for d in deltas), "/", len(deltas))
