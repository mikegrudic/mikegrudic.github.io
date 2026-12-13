"""Fit eq-example to data.csv and plot it, once per site theme (light, then dark)."""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

plt.style.use("../../../matplotlibrc")
plt.rcParams["figure.dpi"] = 120  # sets the size on the page: about the text column's width

x, y = np.loadtxt("data.csv", delimiter=",", skiprows=1, unpack=True)


def model(x, a, b):
    return a * np.exp(-x / b)


(a_fit, b_fit), _ = curve_fit(model, x, y, p0=[1, 1])


def themed():
    """Yield (fg, bg) once per site theme, light then dark, with matplotlib's colours set to match."""
    for fg, bg in [("black", "white"), ("white", "#222")]:
        with plt.rc_context({"text.color": fg, "axes.edgecolor": fg, "axes.labelcolor": fg,
                             "xtick.color": fg, "ytick.color": fg,
                             "figure.facecolor": bg, "axes.facecolor": bg}):  # fmt: skip
            yield fg, bg


for fg, bg in themed():
    fig, ax = plt.subplots()
    ax.plot(x, y, "o", color=fg, ms=3, label="Data")
    ax.plot(x, model(x, a_fit, b_fit), color="C3", label="Fit")
    ax.set(xlabel="$x$", ylabel="$y$")
    ax.legend(frameon=False)
    plt.show()
