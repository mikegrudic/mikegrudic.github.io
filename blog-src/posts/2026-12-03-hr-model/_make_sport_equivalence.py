"""Write the data for the running-cycling equivalence plot, from two of Mike's App's fits: "Run road, 90-day window to
2026-12-12" (road runs, effort = grade-adjusted speed) and "Ride, 90-day window to 2026-12-12" (effort = power).

steady_state.csv: per sport, the steady-state heart rate HR = h + k E + slow * max(E - E_min, 0), where slow is
k_slow * tau_slow, and h is the sport's typical baseline. The ride fit has a threshold E_min for its slow stage;
the run fit does not.

personal_bests.csv: my best grade-adjusted speed on road and best power, all time, held for standard durations.

Needs mikes_app; the leading underscore keeps Quarto from rendering this file.

    python _make_sport_equivalence.py path/to/fits
"""

import json
import sys
from pathlib import Path

import numpy as np
from mikes_app.store.efforts import all_time_best

RUN_FIT, RIDE_FIT = "20261212-152933-457695", "20261212-120604-116145"
DURATIONS_MIN = [20, 45]  # long enough that the slow term is mostly built up in both sports

fits = Path(sys.argv[1])
rows = []
for sport, fid, unit in [("run", RUN_FIT, 1.0), ("ride", RIDE_FIT, 100.0)]:  # the ride fit's power is in 100 W
    result = json.loads((fits / fid / "result.json").read_text())
    p = dict(zip(result["params"]["names"], result["params"]["values"]))
    rows.append([sport, result["h_typ"], p["k"] / unit, p["d"] * p["tau_w"] / unit, p["p_d"] * unit])
with open("steady_state.csv", "w") as f:
    f.write("sport,h_bpm,k,slow,e_min\n")
    f.writelines(f"{s},{h:.3f},{k:.5f},{slow:.5f},{e_min:.2f}\n" for s, h, k, slow, e_min in rows)

root, pid = fits.parents[2], fits.parent.name  # fits is <root>/profiles/<pid>/fits
run, _ = all_time_best(root, pid, RUN_FIT)
ride, _ = all_time_best(root, pid, RIDE_FIT)
np.savetxt(
    "personal_bests.csv",
    [[m, run.at(60 * m)[0], ride.at(60 * m)[0]] for m in DURATIONS_MIN],
    fmt=["%d", "%.3f", "%.1f"],
    delimiter=",",
    header="duration_min,run_gap_m_per_s,ride_power_w",
    comments="",
)
