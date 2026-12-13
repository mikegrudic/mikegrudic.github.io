"""Write the grade-adjustment curves from Mike's App's fit "Cold Spring Fall 2026", a joint fit to my road and trail
runs. Each of my curves is the best fit and its bootstrap sd, where the fit has at least 20 minutes of data.

grade_curves.csv: my road curve, and the Strava, Garmin and TrainingPeaks curves. Strava's and Garmin's are the app's
reverse-engineered tables. TrainingPeaks' is 1 + 3.29 x + 18.4 x^2, reverse-engineered from its per-second
Normalized Graded Pace, on its own smoothed grade.

road_trail_curves.csv: my road and trail curves.

Needs mikes_app; the leading underscore keeps Quarto from rendering this file.

    python _make_grade_curves.py path/to/fits/<fit id>
"""

import sys
from pathlib import Path

import numpy as np
from mikes_app.core.curves import GradeCurve

fit_dir = Path(sys.argv[1])


def mine(name, grade):
    """One of my curves from the fit, and its sd, on the grid `grade`; NaN outside the grades it covers."""
    curve = np.load(fit_dir / name)
    f, f_sd = np.full_like(grade, np.nan), np.full_like(grade, np.nan)
    inside = np.isin(grade, curve["grade_pct"])
    f[inside], f_sd[inside] = curve["f"], curve["f_sd"]
    return f, f_sd


def save(path, columns, header):
    np.savetxt(path, np.column_stack(columns), fmt="%.4f", delimiter=",", header=header, comments="")


grade = np.arange(-20.0, 21.0)
x = grade / 100
save(
    "grade_curves.csv",
    [grade, *mine("curve.npz", grade), GradeCurve.load("strava")(grade), GradeCurve.load("garmin")(grade),
     1 + 3.29 * x + 18.4 * x**2],
    "grade_percent,mike_road,mike_road_sd,strava,garmin,trainingpeaks",
)

grade = np.arange(-30.0, 31.0)
save(
    "road_trail_curves.csv",
    [grade, *mine("curve.npz", grade), *mine("curve_trail.npz", grade)],
    "grade_percent,road,road_sd,trail,trail_sd",
)
