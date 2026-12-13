"""Plot measured and model heart rate for the example run fitted with the personal grade-adjustment curve, above
the grade-adjusted pace that curve gives.

The post runs this as a code cell; to run it alone, do so from this folder: python _fit_grade_curve_hr.py
"""

from _fit_example_run import v, grade, plot_fit
from _fit_grade_curve import t, params, personal_f, heart_rate_grade

h, k, tau, k_slow, tau_slow, a, b_up, b_down = params
plot_fit(
    heart_rate_grade(t, *params),
    f"$a = {a:.1f}$\n$b_{{\\rm up}} = {b_up:.1f}$\n$b_{{\\rm down}} = {b_down:.1f}$",
    speed=v * personal_f(grade, a, b_up, b_down),  # the flat-ground speed of equal effort
    speed_label="Grade-adjusted\npace (min/mile)",
    show_grade=False,
)
