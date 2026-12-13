"""Plot the cycling power (at the reference cadence) with the same steady-state heart rate as each road-running
grade-adjusted pace, with my personal bests in both sports at 20 and 45 minutes.

The post runs this as a code cell; to run it alone, do so from this folder: python _sport_equivalence.py
"""

import numpy as np
import matplotlib.pyplot as plt

from _fit_example_run import themed

params = {row[0]: [float(x) for x in row[1:]] for row in np.loadtxt("steady_state.csv", delimiter=",", skiprows=1, dtype=str)}
minutes, best_speed, best_power = np.loadtxt("personal_bests.csv", delimiter=",", skiprows=1, unpack=True)


def steady_hr(effort, sport):
    """Steady-state heart rate at a constant effort: h + k E + k_slow tau_slow max(E - E_min, 0)."""
    h, k, slow, e_min = params[sport]
    return h + k * effort + slow * np.maximum(effort - e_min, 0)


def pace(speed):
    return 1609.344 / 60 / speed  # min/mile


speeds = np.linspace(2.2, 5.0, 200)  # m/s
powers = np.linspace(0, 600, 1201)  # W
equivalent_power = np.interp(steady_hr(speeds, "run"), steady_hr(powers, "ride"), powers)  # ride HR rises with power

for fg, bg in themed():
    fig, ax = plt.subplots(figsize=(5, 3.5))
    ax.plot(pace(speeds), equivalent_power, color="#e4572e", lw=1.5, label="Same steady heart rate")
    ax.plot(pace(best_speed), best_power, "o", color="#3c91e6", label="Personal bests")
    for m, x, y in zip(minutes, pace(best_speed), best_power):
        left = m == 45  # its label would hit the 20-min point's
        ax.annotate(f"{m:.0f} min", (x, y), xytext=(-6 if left else 6, -10), textcoords="offset points",
                    ha="right" if left else "left")
    ax.set(xlabel="Road grade-adjusted pace (min/mile)", ylabel="Cycling power (W)", xlim=(12, 5.4))  # faster right
    ax.ticklabel_format(axis="y", style="plain")
    ax.legend(loc="upper left")

    # the steady heart rate along the line, on top
    h, k, slow, _ = params["run"]
    top = ax.secondary_xaxis("top", functions=(lambda p: h + (k + slow) * pace(p), lambda hr: pace((hr - h) / (k + slow))))
    top.set_xlabel("Steady heart rate (bpm)")
    top.set_xticks(range(140, 200, 10))
    top.ticklabel_format(style="plain")
    plt.show()
