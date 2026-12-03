"""Newton's method on f(x) = x^2 - 2: a plot of its tangent lines, and a table
of its iterates and errors.

Writes two outputs: newton-tangents.pdf (three steps from x0 = 3, drawn as
tangents) and newton-table.tex (the iterates from x0 = 1, computed here so the
numbers in the notes cannot be mistyped).
"""

import math

import numpy as np

from coursekit_plot import WIDTH, outpath, plt, qlabel, save


def f(x):
    return x**2 - 2


def df(x):
    return 2 * x


def newton_iterates(x0, steps):
    xs = [x0]
    for _ in range(steps):
        xs.append(xs[-1] - f(xs[-1]) / df(xs[-1]))
    return xs


# The plot: each tangent, from (x_n, f(x_n)) down to where it crosses zero.
xs = newton_iterates(3.0, 3)
fig, ax = plt.subplots(figsize=(WIDTH["twothirds"], 2.6))
x = np.linspace(0.9, 3.2, 200)
ax.axhline(0.0, color="0.6", linewidth=0.8)
ax.plot(x, f(x), label=r"$f(x) = x^2 - 2$")
for n in range(3):
    ax.plot([xs[n], xs[n + 1]], [f(xs[n]), 0.0], ls="--", color="C1")
    ax.plot([xs[n], xs[n]], [0.0, f(xs[n])], ls=":", color="0.5")
    ax.plot([xs[n]], [f(xs[n])], marker="o", color="C1")
    ax.annotate(
        f"$x_{n}$",
        (xs[n], 0.0),
        textcoords="offset points",
        xytext=(0, -13),
        ha="center",
    )
ax.plot([math.sqrt(2)], [0.0], marker="o", color="0.2")
ax.annotate(r"$x^*$", (math.sqrt(2), 0.0), textcoords="offset points", xytext=(-12, 4))
ax.set_xlim(0.9, 3.2)
ax.set_ylim(-1.6, 7.8)
ax.set_xlabel(qlabel("x"))
ax.legend(loc="upper left")
save(fig, "newton-tangents")

# The table: just the tabular, so the document adds the caption and label.
xs = newton_iterates(1.0, 4)
errors = [abs(x - math.sqrt(2)) for x in xs]
rows = []
for n, (x, e) in enumerate(zip(xs, errors)):
    ratio = "{--}" if n == 0 else f"{e / errors[n - 1] ** 2:.3f}"
    rows.append(f"    {n} & {x:.15f} & {e:.1e} & {ratio} \\\\")
table = "\n".join(
    [
        (
            r"\begin{tabular}{S[table-format=1.0] S[table-format=1.15]"
            r" S[table-format=1.1e-2] S[table-format=1.3]}"
        ),
        r"  \toprule",
        r"  {$n$} & {$x_n$} & {$e_n = |x_n - \sqrt{2}|$} & {$e_n / e_{n-1}^2$} \\",
        r"  \midrule",
        *rows,
        r"  \bottomrule",
        r"\end{tabular}",
    ]
)
outpath("newton-table.tex").write_text(table + "\n", encoding="utf-8")
