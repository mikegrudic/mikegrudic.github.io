"""Plot the Catskill 100 pacing plan: elevation, pace with GAP and TAP, vertical speed, and predicted heart rate.

The post runs this as a code cell; to run it alone, do so from this folder: python _plot_catskill_plan.py
"""

import numpy as np
import matplotlib.pyplot as plt

from _fit_example_run import themed

mi, ele, hours, speed, gap, tap, vert, hr, hr_lo, hr_hi, trail = np.loadtxt(
    "catskill_plan.csv", delimiter=",", skiprows=1, unpack=True
)
SMOOTH = 10  # grid points (100 m each) in the running mean of the speeds


def pace(s):
    s = np.convolve(s, np.ones(SMOOTH) / SMOOTH, mode="same")
    return 1609.344 / 60 / s  # min/mile


road_edges = np.flatnonzero(np.diff(np.r_[0, trail == 0, 0]))  # starts and ends of the road stretches
for fg, bg in themed():
    fig, (ax_ele, ax_pace, ax_vert, ax_hr) = plt.subplots(
        4, 1, sharex=True, figsize=(7, 6), height_ratios=[1, 1.4, 1, 1], gridspec_kw={"hspace": 0}
    )
    for ax in (ax_ele, ax_pace, ax_vert, ax_hr):
        for a, b in road_edges.reshape(-1, 2):
            ax.axvspan(mi[a], mi[b - 1], color="#8a8a8a", alpha=0.2, lw=0)  # road
    ax_ele.plot(mi, ele, color=fg, lw=1)
    ax_ele.set_ylabel("Elevation\n(ft)")
    ax_ele.ticklabel_format(axis="y", style="plain")

    ax_pace.plot(mi, pace(speed), color="#8a8a8a", lw=0.8, label="Pace")
    ax_pace.plot(mi, pace(gap), color="#3c91e6", lw=1, label="GAP")
    ax_pace.plot(mi, pace(tap), color="#e4572e", lw=1.5, label="TAP")
    ax_pace.set(ylabel="min/mile", yscale="log", ylim=(70, 9))  # inverted: faster is up
    ax_pace.set_yticks([10, 20, 40], labels=["10", "20", "40"])
    ax_pace.minorticks_off()
    ax_pace.legend(ncol=3, loc="lower right", bbox_to_anchor=(1, 0.02))

    ax_vert.plot(mi, vert, color="#59a14f", lw=0.8)
    ax_vert.axhline(-3000, color=fg, lw=0.8, ls="--")
    ax_vert.set(ylabel="Vertical speed\n(ft/h)", ylim=(-3600, 2600))
    ax_vert.ticklabel_format(axis="y", style="plain")

    ax_hr.fill_between(mi, hr_lo, hr_hi, color="#e4572e", alpha=0.3, lw=0)
    ax_hr.plot(mi, hr, color="#e4572e", lw=1)
    ax_hr.set(ylabel="Heart rate\n(bpm)", xlabel="Distance (miles)", xlim=(0, mi[-1]), ylim=(105, 140))
    ax_hr.ticklabel_format(axis="y", style="plain")

    top = ax_ele.secondary_xaxis("top", functions=(lambda x: np.interp(x, mi, hours), lambda h: np.interp(h, hours, mi)))
    top.set_xlabel("Elapsed time (h)")
    fig.align_ylabels()
    plt.show()
