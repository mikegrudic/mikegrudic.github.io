"""Fit the heart-rate model with the slow component W, a leaky running total of effort, to the example run.

The post runs this as a code cell; to run it alone, do so from this folder: python _fit_slow_component.py
"""

from _fit_example_run import t, hr, effort, relax, fit, rms, plot_fit


def heart_rate_slow(t, h, k, tau, k_slow, tau_slow):
    """Heart rate relaxing towards h + k * effort + k_slow * W, where dW/dt = effort - W / tau_slow from W = 0."""
    W = tau_slow * relax(effort, 0, tau_slow)
    return relax(h + k * effort + k_slow * W, hr[0], tau)


h, k, tau, k_slow, tau_slow = fit(heart_rate_slow, p0=[80, 20, 60, 0.002, 1000])
hr_model_slow = heart_rate_slow(t, h, k, tau, k_slow, tau_slow)
rms_error_slow = rms(hr_model_slow)
plot_fit(
    hr_model_slow,
    f"$h = {h:.0f}$ bpm\n$k = {k:.1f}$ bpm per m/s\n$\\tau = {tau:.0f}$ s\n"
    # W is in metres: effort (grade-adjusted speed) summed over time
    f"$k_{{\\rm slow}} = {1000 * k_slow:.1f}$ bpm per km\n$\\tau_{{\\rm slow}} = {tau_slow / 60:.0f}$ min",
    speed=None,
    show_grade=False,
)
