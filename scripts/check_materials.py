"""Run the code that students use, so the documents can't quote broken code.

    python scripts/check_materials.py          # every materials/ folder
    python scripts/check_materials.py guide    # one folder

For each materials/ folder:
- Python: runs each script as a student would (python name.py, from its
  folder, with .venv), then imports it and calls every test_* function in it.
  A script that fails, or a test that fails, fails the check.
- C++: compiles each file without linking (-fsyntax-only, warnings as
  errors), with clang++ or g++. With neither installed, this is reported as
  skipped, not as a failure, as in lint.py.

Part of the project check (see the README). Standard library only.
"""

from __future__ import annotations

import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXCLUDE = {".git", ".venv", ".scratch", "build", "node_modules"}
CXX_FLAGS = ["-std=c++17", "-fsyntax-only", "-Wall", "-Wextra", "-Werror"]
# Imports the script as a module (so its main block does not run again) and
# calls each test_* function, printing how many passed.
RUN_TESTS = """
import importlib.util, pathlib, sys
path = pathlib.Path(sys.argv[1])
spec = importlib.util.spec_from_file_location(path.stem, path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
tests = [f for n, f in sorted(vars(module).items()) if n.startswith("test_") and callable(f)]
for test in tests:
    test()
print(len(tests))
"""


def python() -> str:
    """The project's Python: .venv if it exists, else the one running this."""
    for candidate in (
        ROOT / ".venv" / "Scripts" / "python.exe",
        ROOT / ".venv" / "bin" / "python",
    ):
        if candidate.exists():
            return str(candidate)
    return sys.executable


def material_files(paths: list[str]) -> list[pathlib.Path]:
    roots = [(ROOT / p).resolve() for p in paths] if paths else [ROOT]
    found = set()
    for root in roots:
        for p in root.rglob("materials/*"):
            rel = p.relative_to(ROOT).parts
            if p.is_file() and not EXCLUDE.intersection(rel):
                found.add(p)
    return sorted(found)


def run(cmd: list[str], cwd: pathlib.Path) -> subprocess.CompletedProcess:
    # MPLBACKEND: a script that plots must not open a window
    env = {**os.environ, "MPLBACKEND": "Agg"}
    # A compiler's own folder goes first on PATH, so its helper programs load
    # its own DLLs: in Git Bash, Git's mingw64 folder otherwise supplies older
    # ones, and MSYS2's g++ fails without a message.
    tool = pathlib.Path(cmd[0])
    if tool.is_absolute() and tool.stem.lower() in {"g++", "clang++", "c++"}:
        env["PATH"] = str(tool.parent) + os.pathsep + env.get("PATH", "")
    return subprocess.run(
        cmd, cwd=cwd, env=env, check=False, capture_output=True, text=True
    )


def tail(result: subprocess.CompletedProcess) -> str:
    lines = (result.stdout + result.stderr).strip().splitlines()
    return "\n".join("     " + ln for ln in lines[-12:])


def check_python(path: pathlib.Path) -> bool:
    rel = path.relative_to(ROOT).as_posix()
    result = run([python(), path.name], path.parent)
    if result.returncode != 0:
        print(f"FAIL {rel} (running it)\n{tail(result)}")
        return False
    tests = run([python(), "-c", RUN_TESTS, str(path)], path.parent)
    if tests.returncode != 0:
        print(f"FAIL {rel} (its tests)\n{tail(tests)}")
        return False
    count = tests.stdout.strip().splitlines()[-1] if tests.stdout.strip() else "0"
    print(f"ok   {rel} (runs; {count} test(s) pass)")
    return True


def check_cpp(path: pathlib.Path, compiler: str | None) -> bool | None:
    rel = path.relative_to(ROOT).as_posix()
    if compiler is None:
        print(f"skip {rel} (no working C++ compiler; set CXX to one)")
        return None
    result = run([compiler, *CXX_FLAGS, path.name], path.parent)
    if result.returncode != 0:
        print(f"FAIL {rel} (compiling)\n{tail(result)}")
        return False
    print(f"ok   {rel} (compiles)")
    return True


def working_compiler(probe_dir: pathlib.Path) -> str | None:
    """The first of $CXX, clang++ and g++ that can compile a file using the
    standard library. Installed is not enough: on Windows, clang++ may lack
    the SDK headers, and MSYS2's g++ runs only with its folder on PATH."""
    candidates = [os.environ.get("CXX"), "clang++", "g++"]
    probe = probe_dir / "probe.cpp"
    probe.write_text("#include <vector>\nint main() { return 0; }\n", encoding="utf-8")
    try:
        for name in filter(None, candidates):
            exe = shutil.which(name)
            if exe and run([exe, *CXX_FLAGS, probe.name], probe_dir).returncode == 0:
                return exe
    finally:
        probe.unlink()
    return None


def main(argv: list[str]) -> int:
    files = material_files(argv)
    compiler = None
    if any(p.suffix in {".cpp", ".cc", ".cxx"} for p in files):
        probe_dir = ROOT / "build"
        probe_dir.mkdir(exist_ok=True)
        compiler = working_compiler(probe_dir)
    results = []
    for path in files:
        if path.suffix == ".py":
            results.append(check_python(path))
        elif path.suffix in {".cpp", ".cc", ".cxx"}:
            results.append(check_cpp(path, compiler))
    failed = results.count(False)
    skipped = results.count(None)
    summary = f"materials: {len(results) - failed - skipped} ok"
    summary += f", {failed} failed" if failed else ""
    summary += f", {skipped} skipped" if skipped else ""
    print(f"\n{summary}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
