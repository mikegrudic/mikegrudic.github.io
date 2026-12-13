"""Write data.csv, the input to _plot_example.py. Raw or private data stay out of the repo: reduce them here to the
small table the post needs and commit that. The leading underscore keeps Quarto from rendering this file.

    python _make_data.py
"""

import numpy as np

rng = np.random.default_rng(1)
x = np.linspace(0, 5, 40)
y = 2 * np.exp(-x / 1.5) + rng.normal(0, 0.05, x.size)
np.savetxt("data.csv", np.c_[x, y], fmt="%.4f", delimiter=",", header="x,y", comments="")
