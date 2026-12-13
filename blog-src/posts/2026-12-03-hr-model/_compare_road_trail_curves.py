"""Plot my road and trail grade-adjustment curves, from one joint fit to my road and trail runs, with their error
bands, against Minetti et al. 2002's.

The post runs this as a code cell; to run it alone, do so from this folder: python _compare_road_trail_curves.py
"""

import numpy as np
import matplotlib.pyplot as plt

from _fit_example_run import minetti, themed

grade, road, road_sd, trail, trail_sd = np.loadtxt("road_trail_curves.csv", delimiter=",", skiprows=1, unpack=True)
covered = np.isfinite(road) | np.isfinite(trail)
xlim = (grade[covered][0], grade[covered][-1])

for fg, bg in themed():
    fig, ax = plt.subplots(figsize=(5, 3.5))
    for f, f_sd, color, label in [(road, road_sd, "#e4572e", "Road"), (trail, trail_sd, "#59a14f", "Trail")]:
        ax.fill_between(grade, f - f_sd, f + f_sd, color=color, alpha=0.3, lw=0)
        ax.plot(grade, f, color=color, lw=1.5, label=label)
    ax.plot(grade, minetti(grade / 100), color=fg, lw=1, ls="--", label="Minetti+02")
    ax.set(xlabel="Grade (\\%)", ylabel="Grade-adjustment factor $f$", xlim=xlim)
    ax.legend(loc="upper left")
    plt.show()
