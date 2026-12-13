"""Write ride_2026-10-27.csv, the 1 Hz power, cadence and heart rate of the example ride, from its Garmin FIT file.

Needs hrmodel (github.com/mikegrudic/hrmodel); the leading underscore keeps Quarto from rendering this file.

    python _make_ride_data.py path/to/24867877904_ACTIVITY.fit
"""

import sys

import numpy as np
from hrmodel.sessions import load_ride

ride = load_ride(sys.argv[1])
np.savetxt(
    "ride_2026-10-27.csv",
    np.c_[ride.t, ride.channels["w"], ride.channels["cad"], ride.hr],
    fmt="%d",
    delimiter=",",
    header="time_s,power_w,cadence_rpm,heart_rate_bpm",
    comments="",
)
