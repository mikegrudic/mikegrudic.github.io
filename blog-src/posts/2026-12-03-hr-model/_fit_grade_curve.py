"""Fit the heart-rate model with the slow component and a personal, piecewise-quadratic grade-adjustment curve to
the example run, and plot the curve, with jackknife errors, against Minetti et al. 2002's.

The post runs this as a code cell; to run it alone, do so from this folder: python _fit_grade_curve.py
"""

import numpy as np
import matplotlib.pyplot as plt

from _fit_example_run import t, v, grade, hr, minetti, relax, fit, jackknife_sd, rms, themed


def personal_f(g, a, b_up, b_down):
    """Grade-adjustment factor at grade g (%): 1 + a x + b x^2 in x = g / 100, with b_up uphill and b_down downhill."""
    x = g / 100
    return 1 + a * x + np.where(x < 0, b_down, b_up) * x**2


def heart_rate_grade(t, h, k, tau, k_slow, tau_slow, a, b_up, b_down):
    """The model with the slow component, with effort from the personal grade-adjustment curve."""
    effort = v * personal_f(grade, a, b_up, b_down)
    W = tau_slow * relax(effort, 0, tau_slow)
    return relax(h + k * effort + k_slow * W, hr[0], tau)


# start from the slow-component fit, with the curve at Minetti's slope and curvature at zero grade
params = fit(heart_rate_grade, p0=[90, 17, 70, 0.006, 900, 5.4, 12.9, 12.9])
rms_error_grade = rms(heart_rate_grade(t, *params))

# skipped when another script imports the fit
if __name__ == "__main__":
    grades = np.linspace(*np.percentile(grade, [1, 99]), 100)  # the grades this run covers
    f_best = personal_f(grades, *params[5:])
    f_sd = jackknife_sd(heart_rate_grade, params, lambda p: personal_f(grades, *p[5:]))

    for fg, bg in themed():
        fig, ax = plt.subplots(figsize=(5, 3.5))
        ax.fill_between(grades, f_best - f_sd, f_best + f_sd, color="#e4572e", alpha=0.3, lw=0)
        ax.plot(grades, f_best, color="#e4572e", lw=1.5, label="Fitted to this run")
        ax.plot(grades, minetti(grades / 100), color=fg, lw=1, ls="--", label="Minetti+02")
        ax.set(xlabel="Grade (\\%)", ylabel="Grade-adjustment factor $f$", xlim=(grades[0], grades[-1]))
        ax.legend(loc="upper left")
        plt.show()
