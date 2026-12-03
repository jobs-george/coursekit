"""Steady temperature through a two-layer wall (insulation, then brick)."""

import numpy as np

from coursekit_plot import WIDTH, plt, save, symlabel

# Layers: thickness in m, conductivity in W m^-1 K^-1.
L1, k1 = 0.050, 0.040  # insulation
L2, k2 = 0.100, 0.72  # common brick
T_in, T_out = 20.0, -5.0  # degrees Celsius

q = (T_in - T_out) / (L1 / k1 + L2 / k2)  # heat flux, W m^-2
T_mid = T_in - q * L1 / k1  # interface temperature

x = np.array([0.0, L1, L1 + L2])
T = np.array([T_in, T_mid, T_out])

fig, ax = plt.subplots(figsize=(WIDTH["twothirds"], 2.4))
ax.axvspan(0, 1e3 * L1, color="0.93", lw=0)
ax.plot(1e3 * x, T, marker="o")
ax.text(1e3 * L1 / 2, 15, "insulation", ha="center", fontsize=9)
ax.text(1e3 * (L1 + L2 / 2), 15, "brick", ha="center", fontsize=9)
# Axis labels from the notation: symbol and unit as in the text.
ax.set_xlabel(symlabel("position-x", unit="mm"))
ax.set_ylabel(symlabel("temperature"))
ax.set_xlim(0, 1e3 * (L1 + L2))
save(fig, "profile")

print(f"q = {q:.2f} W m^-2, interface T = {T_mid:.2f} C")
