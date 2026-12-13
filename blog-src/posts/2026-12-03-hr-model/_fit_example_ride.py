"""Fit the full heart-rate model, with effort from power and cadence, to the example ride, and plot measured and
model heart rate above the power.

The post runs this as a code cell; to run it alone, do so from this folder: python _fit_example_ride.py
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

from _fit_example_run import relax, themed, WARMUP_S
from _fit_tau_hr import relax_tau_hr

# 1 Hz samples: time (s), power (W), cadence (rpm), heart rate (bpm)
t, power, cadence, hr = np.loadtxt("ride_2026-10-27.csv", delimiter=",", skiprows=1, unpack=True)
after_warmup = t >= WARMUP_S


CADENCE_REF = 80  # rpm, about my median cadence


def heart_rate_ride(t, h, k, c_cad, tau_145, beta_tau, k_slow, tau_slow):
    """The full model, with effort E = power + c_cad * (cadence - CADENCE_REF) while pedaling, and power alone when
    coasting."""
    effort = power + c_cad * np.where(cadence > 0, cadence - CADENCE_REF, 0)
    W = tau_slow * relax(effort, 0, tau_slow, t)
    return relax_tau_hr(h + k * effort + k_slow * W, hr[0], tau_145, beta_tau, t)


params_ride, _ = curve_fit(
    lambda t_, *p: heart_rate_ride(t, *p)[after_warmup], t[after_warmup], hr[after_warmup],
    p0=[60, 0.3, 0, 60, 0.1, 5e-5, 900],
)
h, k, c_cad, tau_145, beta_tau, k_slow, tau_slow = params_ride
hr_model_ride = heart_rate_ride(t, *params_ride)
rms_error_ride = np.sqrt(np.mean((hr_model_ride - hr)[after_warmup] ** 2))

minutes = t / 60
for fg, bg in themed():
    fig, (ax_hr, ax_power) = plt.subplots(
        2, 1, sharex=True, figsize=(7, 3.75), height_ratios=[2, 1], gridspec_kw={"hspace": 0}
    )
    for ax in (ax_hr, ax_power):
        ax.axvspan(0, WARMUP_S / 60, color="#8a8a8a", alpha=0.2, lw=0)  # left out of the fit
    ax_hr.plot(minutes, hr, color=fg, lw=1, label="Measured")
    ax_hr.plot(minutes, hr_model_ride, color="#e4572e", lw=1.5, label="Model")
    ax_hr.set_ylabel("Heart rate (bpm)")
    ax_hr.ticklabel_format(axis="y", style="plain")
    ax_hr.legend(ncol=2, loc="upper left")
    ax_hr.text(
        0.62, 0.04,
        f"$h = {h:.0f}$ bpm\n$k = {k:.2f}$ bpm per W\n$c_{{\\rm cad}} = {c_cad:.1f}$ W per rpm\n"
        f"$\\tau_{{145}} = {tau_145:.0f}$ s, $\\beta_\\tau = {beta_tau:.2f}$\n"
        # W is in joules: effort (watts) summed over time
        f"$k_{{\\rm slow}} = {1000 * k_slow:.2f}$ bpm per kJ\n$\\tau_{{\\rm slow}} = {tau_slow / 60:.0f}$ min",
        transform=ax_hr.transAxes, va="bottom",
    )

    ax_power.plot(minutes, np.convolve(power, np.ones(30) / 30, mode="same"), color="#3c91e6", lw=0.8)
    ax_power.set(ylabel="Power (W)", xlabel="Time (min)", xlim=(0, minutes[-1]))
    ax_power.ticklabel_format(axis="y", style="plain")

    fig.align_ylabels()
    plt.show()
