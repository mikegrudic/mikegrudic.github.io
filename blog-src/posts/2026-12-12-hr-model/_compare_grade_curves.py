"""Plot my road grade-adjustment curve, with its error band, against Minetti et al. 2002's and those of Strava,
Garmin and TrainingPeaks.

The post runs this as a code cell; to run it alone, do so from this folder: python _compare_grade_curves.py
"""

import numpy as np
import matplotlib.pyplot as plt

from _fit_example_run import minetti, themed

grade, mine, mine_sd, strava, garmin, trainingpeaks = np.loadtxt(
    "grade_curves.csv", delimiter=",", skiprows=1, unpack=True
)

for fg, bg in themed():
    fig, ax = plt.subplots(figsize=(5, 3.5))
    ax.fill_between(grade, mine - mine_sd, mine + mine_sd, color="#e4572e", alpha=0.3, lw=0)
    ax.plot(grade, mine, color="#e4572e", lw=1.5, label="Mine (road)")
    ax.plot(grade, minetti(grade / 100), color=fg, lw=1, ls="--", label="Minetti+02")
    ax.plot(grade, strava, color="#3c91e6", lw=1, label="Strava")
    ax.plot(grade, garmin, color="#8a8a8a", lw=1, label="Garmin")
    ax.plot(grade, trainingpeaks, color="#59a14f", lw=1, ls="-.", label="TrainingPeaks")
    ax.set(xlabel="Grade (\\%)", ylabel="Grade-adjustment factor $f$", xlim=(grade[0], grade[-1]))
    ax.legend(loc="upper left")
    plt.show()
