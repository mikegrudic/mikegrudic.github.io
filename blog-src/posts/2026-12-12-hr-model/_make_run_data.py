"""Write run_2026-11-11.csv, the 1 Hz speed, grade and heart rate of the example run, from its Garmin FIT file.

Speed is a centred difference of distance over +-2 s; grade is the least-squares slope of barometric altitude
against distance over +-20 m. Needs hrmodel (github.com/mikegrudic/hrmodel); the leading underscore keeps
Quarto from rendering this file.

    python _make_run_data.py path/to/25042491620_ACTIVITY.fit
"""

import sys

import numpy as np
from hrmodel.sessions import load_run

run = load_run(sys.argv[1])
np.savetxt(
    "run_2026-11-11.csv",
    np.c_[run.t, run.channels["v"], run.channels["g"], run.hr],
    fmt=["%d", "%.3f", "%.2f", "%d"],
    delimiter=",",
    header="time_s,speed_m_per_s,grade_percent,heart_rate_bpm",
    comments="",
)
