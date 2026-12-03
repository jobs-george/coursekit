"""Error of the five-point stencil against a smooth field, as h shrinks.

Writes two outputs from one computation, so they always agree:
a log-log plot (convergence.pdf) and the table of numbers (convergence-table.tex).
"""

import numpy as np

from coursekit_plot import WIDTH, outpath, plt, qlabel, save


def stencil_error(N):
    """Max |-lap_h T - 2 pi^2 T| over the interior, for T = sin(pi x) sin(pi y)."""
    h = 1.0 / (N + 1)
    x = np.linspace(0.0, 1.0, N + 2)
    X, Y = np.meshgrid(x, x, indexing="ij")
    T = np.sin(np.pi * X) * np.sin(np.pi * Y)
    lap = (
        4 * T[1:-1, 1:-1] - T[:-2, 1:-1] - T[2:, 1:-1] - T[1:-1, :-2] - T[1:-1, 2:]
    ) / h**2
    return h, np.max(np.abs(lap - 2 * np.pi**2 * T[1:-1, 1:-1]))


Ns = [8, 16, 32, 64, 128]
hs, errs = zip(*(stencil_error(N) for N in Ns))
orders = [None] + [
    np.log(errs[i - 1] / errs[i]) / np.log(hs[i - 1] / hs[i]) for i in range(1, len(Ns))
]

# The plot.
fig, ax = plt.subplots(figsize=(WIDTH["half"], 2.6))
ax.loglog(hs, errs, marker="o", label="five-point stencil")
ref = errs[0] * (np.array(hs) / hs[0]) ** 2
ax.loglog(hs, ref, ls="--", color="0.45", label=r"$\propto h^2$")
ax.set_xlabel(qlabel("h"))
ax.set_ylabel("max error")
ax.legend()
save(fig, "convergence")

# The table: just the tabular, so the document adds the caption and label.
rows = []
for N, h, e, p in zip(Ns, hs, errs, orders):
    order = "{--}" if p is None else f"{p:.2f}"
    rows.append(f"    {N} & {h:.4f} & {e:.2e} & {order} \\\\")
table = "\n".join(
    [
        (
            r"\begin{tabular}{S[table-format=3.0] S[table-format=1.4]"
            r" S[table-format=1.2e-1] S[table-format=1.2]}"
        ),
        r"  \toprule",
        r"  {$N$} & {$h$} & {max error} & {observed order} \\",
        r"  \midrule",
        *rows,
        r"  \bottomrule",
        r"\end{tabular}",
    ]
)
outpath("convergence-table.tex").write_text(table + "\n", encoding="utf-8")
