"""Fit the heart-rate model with the slow component, the personal grade-adjustment curve, and a heart-rate-dependent
response time tau(HR) to the example run, and plot tau(HR), with jackknife errors, against the constant tau of the
fit without it.

The post runs this as a code cell; to run it alone, do so from this folder: python _fit_tau_hr.py
"""

import math

import numpy as np
import matplotlib.pyplot as plt

from _fit_example_run import t, v, grade, hr, relax, after_warmup, fit, jackknife_sd, rms, themed
from _fit_grade_curve import params, personal_f

HR_REF = 145  # bpm; tau is quoted at this heart rate


def relax_tau_hr(target, start, tau_ref, beta_tau, t=t):
    """Solve dx/dt = (target - x) / tau(x), tau(x) = tau_ref exp(beta_tau (x - HR_REF) / 10), at times t from
    x = start, holding target and tau fixed over each time step."""
    x = [start]
    for y, dt in zip(target[1:].tolist(), np.diff(t).tolist()):
        tau = tau_ref * math.exp(beta_tau * (x[-1] - HR_REF) / 10)
        x.append(y + (x[-1] - y) * math.exp(-dt / tau))
    return np.array(x)


def heart_rate_tau_hr(t, h, k, tau, k_slow, tau_slow, a, b_up, b_down, beta_tau):
    """The model with the slow component and personal grade adjustment, with tau = tau(HR)."""
    effort = v * personal_f(grade, a, b_up, b_down)
    W = tau_slow * relax(effort, 0, tau_slow)
    return relax_tau_hr(h + k * effort + k_slow * W, hr[0], tau, beta_tau)


# start from the fit with the personal grade curve, with tau independent of heart rate
params_tau_hr = fit(heart_rate_tau_hr, p0=[*params, 0])
rms_error_tau_hr = rms(heart_rate_tau_hr(t, *params_tau_hr))
tau_145, beta_tau = params_tau_hr[2], params_tau_hr[-1]

# skipped when another script imports the fit
if __name__ == "__main__":
    hrs = np.linspace(*np.percentile(hr[after_warmup], [1, 99]), 100)  # the heart rates this run covers

    def tau_of_hr(p):
        return p[2] * np.exp(p[-1] * (hrs - HR_REF) / 10)

    tau_best = tau_of_hr(params_tau_hr)
    tau_sd = jackknife_sd(heart_rate_tau_hr, params_tau_hr, tau_of_hr)

    for fg, bg in themed():
        fig, ax = plt.subplots(figsize=(5, 3.5))
        ax.fill_between(hrs, tau_best - tau_sd, tau_best + tau_sd, color="#e4572e", alpha=0.3, lw=0)
        ax.plot(hrs, tau_best, color="#e4572e", lw=1.5, label="$\\tau(\\mathrm{HR})$")
        ax.axhline(params[2], color=fg, lw=1, ls="--", label="Constant $\\tau$")
        ax.set(xlabel="Heart rate (bpm)", ylabel="$\\tau$ (s)", xlim=(hrs[0], hrs[-1]), ylim=(0, None))
        ax.ticklabel_format(style="plain")
        ax.legend(loc="upper left")
        plt.show()
