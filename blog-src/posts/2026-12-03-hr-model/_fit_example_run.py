"""Fit the one-timescale heart-rate model, with Minetti et al. 2002 grade adjustment, to the example run, and plot
measured and model heart rate above the run's pace and grade.

The post runs this as a code cell; to run it alone, do so from this folder: python _fit_example_run.py
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

plt.style.use("../../../matplotlibrc")
plt.rcParams["figure.dpi"] = 120  # sets the size on the page: about the text column's width

# 1 Hz samples: time (s), speed (m/s), grade (%), heart rate (bpm)
t, v, grade, hr = np.loadtxt("run_2026-11-11.csv", delimiter=",", skiprows=1, unpack=True)

# Fits and RMS errors leave out the first 2 minutes: heart rate climbs from rest faster than the model allows.
WARMUP_S = 120
after_warmup = t >= WARMUP_S


def minetti(g):
    """Cost of running at grade g (rise over run) relative to flat ground, from Minetti et al. 2002."""
    cost = 155.4 * g**5 - 30.4 * g**4 - 43.3 * g**3 + 46.3 * g**2 + 19.5 * g + 3.6  # J/kg/m
    return cost / 3.6


effort = v * minetti(grade / 100)


def relax(target, start, tau, t=t):
    """Solve dx/dt = (target - x) / tau at times t from x = start, holding target fixed over each time step."""
    x = [start]
    # plain Python floats: several times faster in a loop than numpy elements
    for y, decay in zip(target[1:].tolist(), np.exp(-np.diff(t) / tau).tolist()):
        x.append(y + (x[-1] - y) * decay)
    return np.array(x)


def fit(model, p0, keep=after_warmup):
    """Least-squares parameters of model(t, *params) for the measured heart rate where keep is True. The model is
    always run from the start, so the fit sees the warm-up's effect on what follows."""
    params, _ = curve_fit(lambda t_, *p: model(t, *p)[keep], t[keep], hr[keep], p0=p0)
    return params


def jackknife_sd(model, params, curve, block_s=300):
    """Standard deviation of curve(params) from a delete-one-block jackknife: refit with each block_s-second block
    of heart rate left out. The residuals are correlated over about a minute, so the naive least-squares errors are
    far too small."""
    blocks = (t // block_s).astype(int)
    curves = np.array([curve(fit(model, params, keep=after_warmup & (blocks != b))) for b in np.unique(blocks)])
    n = len(curves)
    return np.sqrt((n - 1) / n * np.sum((curves - curves.mean(axis=0)) ** 2, axis=0))


def rms(hr_model):
    """RMS error of a model heart rate after the warm-up (bpm)."""
    return np.sqrt(np.mean((hr_model - hr)[after_warmup] ** 2))


def themed():
    """Yield (fg, bg) once per site theme, light then dark, with matplotlib's colours set to match."""
    for fg, bg in [("black", "white"), ("white", "#222")]:
        with plt.rc_context({"text.color": fg, "axes.edgecolor": fg, "axes.labelcolor": fg,
                             "xtick.color": fg, "ytick.color": fg,
                             "figure.facecolor": bg, "axes.facecolor": bg}):
            yield fg, bg


def plot_fit(hr_model, fit_values, speed=v, speed_label="Pace\n(min/mile)", show_grade=True):
    """Measured and model heart rate, above the pace for `speed` (none if None) and the grade, once per site theme."""
    minutes = t / 60
    lower = (["pace"] if speed is not None else []) + (["grade"] if show_grade else [])
    for fg, bg in themed():
        fig, axes = plt.subplots(
            1 + len(lower), 1, sharex=True, squeeze=False, figsize=(7, 3 + 0.75 * len(lower)),
            height_ratios=[2] + [1] * len(lower), gridspec_kw={"hspace": 0},
        )
        ax_hr, *lower_axes = axes[:, 0]
        for ax in axes[:, 0]:
            ax.axvspan(0, WARMUP_S / 60, color="#8a8a8a", alpha=0.2, lw=0)  # left out of the fit
        ax_hr.plot(minutes, hr, color=fg, lw=1, label="Measured")
        ax_hr.plot(minutes, hr_model, color="#e4572e", lw=1.5, label="Model")
        ax_hr.set_ylabel("Heart rate (bpm)")
        ax_hr.ticklabel_format(axis="y", style="plain")
        ax_hr.legend(ncol=2, loc="lower right")
        ax_hr.text(0.3, 0.06, fit_values, transform=ax_hr.transAxes, va="bottom")

        for panel, ax in zip(lower, lower_axes):
            if panel == "pace":
                pace = 1609.34 / 60 / np.convolve(speed, np.ones(30) / 30, mode="same")  # min/mile, 30 s mean
                ax.plot(minutes, pace, color="#3c91e6", lw=0.8)
                ax.set(ylabel=speed_label, ylim=(12.5, 6), yticks=[7, 9, 11])  # inverted: faster is up
            else:
                ax.plot(minutes, grade, color="#8a8a8a", lw=0.8)
                ax.axhline(0, color=fg, lw=0.5, ls=":")
                ax.set_ylabel("Grade (\\%)")

        axes[-1, 0].set(xlabel="Time (min)", xlim=(0, minutes[-1]))
        fig.align_ylabels()
        plt.show()


def heart_rate(t, h, k, tau):
    """Heart rate relaxing towards h + k * effort over a timescale tau, starting from the measured value."""
    return relax(h + k * effort, hr[0], tau)


# skipped when another script imports the data and functions above
if __name__ == "__main__":
    h, k, tau = fit(heart_rate, p0=[80, 20, 60])
    hr_model = heart_rate(t, h, k, tau)
    rms_error = rms(hr_model)
    plot_fit(hr_model, f"$h = {h:.0f}$ bpm\n$k = {k:.1f}$ bpm per m/s\n$\\tau = {tau:.0f}$ s")
