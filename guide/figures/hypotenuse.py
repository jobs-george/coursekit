"""The hypotenuse c against side a, for a fixed side b (the guide's example)."""

import numpy as np

from coursekit_plot import WIDTH, plt, qlabel, save

a = np.linspace(0.0, 8.0, 161)  # cm
fig, ax = plt.subplots(figsize=(WIDTH["half"], 2.2))
for b in (3.0, 6.0):
    ax.plot(a, np.hypot(a, b), label=f"$b = {b:.0f}$ cm")
ax.plot([4.0], [5.0], marker="o", color="0.3")
ax.annotate(
    "3, 4, 5", (4.0, 5.0), textcoords="offset points", xytext=(6, -10), fontsize=9
)
ax.set_xlabel(qlabel("a", "cm"))
ax.set_ylabel(qlabel("c", "cm"))
ax.set_xlim(0, 8)
ax.set_ylim(0, 11)
ax.legend()
save(fig, "hypotenuse")
