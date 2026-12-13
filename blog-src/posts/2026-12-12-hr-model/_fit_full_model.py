"""Plot measured and model heart rate for the example run fitted with the full model: slow component, personal
grade-adjustment curve and tau(HR).

The post runs this as a code cell; to run it alone, do so from this folder: python _fit_full_model.py
"""

from _fit_example_run import plot_fit
from _fit_tau_hr import t, params_tau_hr, heart_rate_tau_hr

h, k, tau_145, k_slow, tau_slow, a, b_up, b_down, beta_tau = params_tau_hr
plot_fit(
    heart_rate_tau_hr(t, *params_tau_hr),
    f"$h = {h:.0f}$ bpm\n$k = {k:.1f}$ bpm per m/s\n$\\tau_{{145}} = {tau_145:.0f}$ s, $\\beta_\\tau = {beta_tau:.2f}$\n"
    f"$k_{{\\rm slow}} = {1000 * k_slow:.1f}$ bpm per km\n$\\tau_{{\\rm slow}} = {tau_slow / 60:.0f}$ min",
    speed=None,
    show_grade=False,
)
