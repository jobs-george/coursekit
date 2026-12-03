"""Set up a clone of this repository, once. Safe to run again.

    python scripts/setup.py

1. Creates the Python environment .venv and installs requirements.txt
   (pinned versions of NumPy, matplotlib, ruff and clang-format).
2. Switches on the git hooks (githooks/: lint the staged files before each
   commit). Git keeps this setting per clone, so a fresh clone has none
   until this runs.
3. Checks the LaTeX tools: latexmk (which needs Perl) and chktex.

Standard library only; needs Python 3.11 or newer.
"""

from __future__ import annotations

import pathlib
import shutil
import subprocess
import sys
import venv

ROOT = pathlib.Path(__file__).resolve().parent.parent
VENV = ROOT / ".venv"


def venv_python() -> pathlib.Path:
    win = VENV / "Scripts" / "python.exe"
    return win if win.exists() else VENV / "bin" / "python"


def step(title: str) -> None:
    print(f"\n== {title}")


def main() -> int:
    # Deliberate: give a clear message to someone running an older Python.
    if sys.version_info < (3, 11):  # noqa: UP036
        print("error: Python 3.11 or newer is needed (for tomllib)")
        return 1
    ok = True

    step("Python environment (.venv)")
    if not venv_python().exists():
        print("creating .venv")
        venv.create(VENV, with_pip=True)
    pip = [str(venv_python()), "-m", "pip"]
    result = subprocess.run(
        [*pip, "install", "--quiet", "-r", str(ROOT / "requirements.txt")],
        check=False,
    )
    if result.returncode == 0:
        print("packages installed from requirements.txt")
    else:
        print("error: pip install failed")
        ok = False

    step("Git hooks")
    subprocess.run(
        ["git", "config", "core.hooksPath", "githooks"], cwd=ROOT, check=True
    )
    print("git config core.hooksPath githooks")

    step("LaTeX tools")
    for tool, why in (
        ("latexmk", "builds the documents (MiKTeX or TeX Live)"),
        ("perl", "latexmk is a Perl script; on Windows install Strawberry Perl"),
        ("chktex", "lints the LaTeX (comes with MiKTeX and TeX Live)"),
    ):
        found = shutil.which(tool)
        print(f"{'ok  ' if found else 'MISSING'} {tool:8} {found or why}")
        ok = ok and bool(found)

    print("\nSet up." if ok else "\nSet up, with problems (above).")
    print("Next: python scripts/lint.py, then python scripts/build.py")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
