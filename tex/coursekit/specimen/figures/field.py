"""A temperature field on a square plate, saved as a raster image (PNG)."""

import numpy as np

from coursekit_plot import WIDTH, plt, qlabel, save

L = 0.1  # plate side, m
T0, dT = 20.0, 30.0  # edge temperature and peak rise, degrees Celsius
x = np.linspace(0, L, 201)
X, Y = np.meshgrid(x, x, indexing="xy")
T = T0 + dT * np.sin(np.pi * X / L) * np.sin(np.pi * Y / L)

fig, ax = plt.subplots(figsize=(WIDTH["half"], 2.6))
im = ax.imshow(T, origin="lower", extent=[0, 1e3 * L, 0, 1e3 * L], cmap="viridis")
ax.set_xlabel(qlabel("x", "mm"))
ax.set_ylabel(qlabel("y", "mm"))
ax.grid(False)
cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
cbar.set_label(qlabel("T", r"$^{\circ}$C"))
save(fig, "field", fmt="png", dpi=200)
