"""The lab's convergence plot, made by running materials/roots.py itself.

roots.py saves convergence.png in the folder it runs in, so this script runs
it in the output folder: the plot in the workbook is exactly the one students
make. Importing coursekit_plot first applies the documents' plot style.
The build reruns this only when this file changes: after editing roots.py,
touch this file (or delete build/) to refresh the plot.
"""

import contextlib
import io
import os
import pathlib
import runpy

from coursekit_plot import outpath

roots = pathlib.Path(__file__).resolve().parent.parent / "materials" / "roots.py"
os.chdir(outpath("convergence.png").parent)
with contextlib.redirect_stdout(io.StringIO()):  # its printed output is not needed
    runpy.run_path(str(roots), run_name="__main__")
