"""Shared set-up for figure scripts, so every plot matches the documents.

A figure script lives in a session's figures/ folder. The build runs it with
the output folder as its only argument and this folder on PYTHONPATH:

    from coursekit_plot import plt, save, qlabel, WIDTH

    fig, ax = plt.subplots(figsize=(WIDTH["half"], 2.2))
    ax.plot(x, T)
    ax.set_xlabel(qlabel("x", "mm"))
    save(fig, "temperature-profile")      # -> <output>/temperature-profile.pdf

Scripts may also write other outputs (a .png, or a .tex table) with outpath().
"""

import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.style.use(pathlib.Path(__file__).with_name("coursekit.mplstyle"))

# Widths in inches: the notes' text column is 160 mm (6.3 in).
WIDTH = {"full": 6.3, "twothirds": 4.2, "half": 3.1}


def outpath(name: str) -> pathlib.Path:
    """Where to write an output: the folder given on the command line."""
    folder = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path.cwd()
    folder.mkdir(parents=True, exist_ok=True)
    return folder / name


def save(fig, name: str, fmt: str = "pdf", **kwargs) -> pathlib.Path:
    """Save a figure as <output>/<name>.<fmt> (vector PDF by default)."""
    path = outpath(f"{name}.{fmt}")
    fig.savefig(path, format=fmt, **kwargs)
    plt.close(fig)
    return path


def qlabel(symbol: str, unit: str = "") -> str:
    """An axis label in the SI convention 'quantity / unit', e.g. 'T / K'."""
    return f"${symbol}$ / {unit}" if unit else f"${symbol}$"


def symlabel(key: str, unit: str | None = None) -> str:
    """An axis label from the project's notation: symlabel('temperature') -> 'T / K'.

    The symbol and unit come from notation.toml (the build sets
    COURSEKIT_DATA), so plots and documents agree. Pass unit= to show the
    quantity in other units, e.g. symlabel('position-x', unit='mm').
    """
    import os
    import tomllib

    path = pathlib.Path(os.environ.get("COURSEKIT_DATA", ".")) / "notation.toml"
    with path.open("rb") as fh:
        entry = tomllib.load(fh)[key]
    shown = entry.get("plot_unit", "") if unit is None else unit
    return qlabel(entry["symbol"], shown)
