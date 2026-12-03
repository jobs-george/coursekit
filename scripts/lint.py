r"""Format and lint the repository's Python, C++ and LaTeX.

    python scripts/lint.py            # check everything; exit 1 on problems
    python scripts/lint.py --fix      # apply formatting (Python, C++), then check
    python scripts/lint.py --staged   # only files staged for commit (the git hook)
    python scripts/lint.py --accept-excerpts   # record code excerpts, once checked

Tools, and their settings:
- Python: ruff (format and lint), settings in pyproject.toml. Run from .venv.
- C++: clang-format, settings in .clang-format.
- LaTeX: chktex, lint only (LaTeX is not auto-formatted: rewrapping prose makes
  noisy diffs). Warnings switched off are listed below, with the reason;
  .chktexrc adds the course's own rules (capitalised references).
- Code excerpts: each \codefile with a linerange is compared with the text it
  showed when last checked (excerpts.json); see "excerpts" below.

A missing tool is reported as skipped, not as a failure, so a machine without
(say) clang-format can still commit; the project check reports what it skipped.
Standard library only.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXCLUDE = {".git", ".venv", ".scratch", "build", "node_modules"}
VENDORED: set[pathlib.Path] = set()  # folders maintained elsewhere: not linted

# chktex warnings switched off, and why. Everything else stays on.
CHKTEX_OFF = {
    1: "command terminated with space: false alarms on macros at line ends",
    3: "enclose parenthesis in {}: false alarms in maths",
    8: "wrong dash length: hyphens in IDs (D1-L2) and option values (1-3)",
    13: "intersentence spacing: a typographic nit, not an error",
    22: "comment displayed: chktex's own notice",
    23: "quote spacing: false alarms on primes (T'') in maths",
    24: "space before \\label: harmless",
    27: "could not execute \\input: chktex cannot follow our inputs",
    29: "use \\times: false alarms in \\qtyproduct{100 x 100}",
    36: "space before parenthesis: false alarms in code (\\lstinline)",
    48: "ConTeXt pair: our \\startblock is not ConTeXt",
}


def tracked_files() -> list[pathlib.Path]:
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [ROOT / line for line in out.splitlines() if line]


def staged_files() -> list[pathlib.Path]:
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [ROOT / line for line in out.splitlines() if line]


def keep(p: pathlib.Path) -> bool:
    if not p.exists() or EXCLUDE & set(p.relative_to(ROOT).parts):
        return False
    return not any(v in p.parents for v in VENDORED)


def find_tool(name: str) -> list[str] | None:
    if name == "ruff":
        for py in (
            ROOT / ".venv" / "Scripts" / "python.exe",
            ROOT / ".venv" / "bin" / "python",
        ):
            if py.exists():
                return [str(py), "-m", "ruff"]
        return ["ruff"] if shutil.which("ruff") else None
    # The pinned version in .venv (requirements.txt) first, so every machine
    # formats the same way; then whatever is installed.
    for venv_tool in (
        ROOT / ".venv" / "Scripts" / f"{name}.exe",
        ROOT / ".venv" / "bin" / name,
    ):
        if venv_tool.exists():
            return [str(venv_tool)]
    found = shutil.which(name)
    if not found and os.name == "nt":
        candidate = pathlib.Path("C:/Program Files/LLVM/bin") / f"{name}.exe"
        found = str(candidate) if candidate.exists() else None
    return [found] if found else None


def run(cmd: list[str]) -> tuple[int, str]:
    r = subprocess.run(cmd, cwd=ROOT, check=False, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def rel(paths: list[pathlib.Path]) -> list[str]:
    return [p.relative_to(ROOT).as_posix() for p in paths]


# ---------------------------------------------------------------- excerpts
# A document can show part of a file: \codefile[linerange={12-17}]{path}.
# Editing or reformatting the file can move its lines, and the excerpt then
# silently shows the wrong code. excerpts.json records the text each excerpt
# showed when it was last checked; a difference fails the lint, with a diff.
# After checking the document, accept the new text: lint.py --accept-excerpts.
EXCERPTS = ROOT / "excerpts.json"
CODEFILE = re.compile(r"\\codefile\[([^\]]*)\]\{([^}]*)\}")
LINERANGE = re.compile(r"linerange\s*=\s*\{?([\d\s,-]+)\}?")


def find_excerpts(tex: list[pathlib.Path]) -> dict[str, list[str] | str]:
    """Every line-range excerpt in the documents: key -> its current lines,
    or an error message if the file or the lines are missing."""
    found: dict[str, list[str] | str] = {}
    for doc in tex:
        source = doc.read_text(encoding="utf-8")
        for options, path in CODEFILE.findall(source):
            ranges = LINERANGE.search(options)
            if not ranges:
                continue  # the whole file: nothing can shift out of view
            code = doc.parent / path
            key = f"{rel([doc])[0]}: {path} lines {ranges.group(1).strip()}"
            if not code.exists():
                found[key] = f"{path} not found"
                continue
            lines = code.read_text(encoding="utf-8").splitlines()
            shown: list[str] = []
            for part in ranges.group(1).split(","):
                first, _, last = part.strip().partition("-")
                a, b = int(first), int(last or first)
                if b > len(lines):
                    found[key] = f"{path} has only {len(lines)} lines"
                    break
                shown += lines[a - 1 : b]
            else:
                found[key] = shown
    return found


def check_excerpts(tex: list[pathlib.Path], accept: bool) -> tuple[bool, str]:
    current = find_excerpts(tex)
    errors = [
        f"{key}: {value}" for key, value in current.items() if isinstance(value, str)
    ]
    recorded = (
        json.loads(EXCERPTS.read_text(encoding="utf-8")) if EXCERPTS.exists() else {}
    )
    good = {k: v for k, v in current.items() if not isinstance(v, str)}
    if accept:
        EXCERPTS.write_text(
            json.dumps(good, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        recorded = good
    report = list(errors)
    for key, lines in sorted(good.items()):
        if key not in recorded:
            report.append(f"{key}: new excerpt, not yet checked")
        elif recorded[key] != lines:
            diff = difflib.unified_diff(
                recorded[key], lines, "as last checked", "now", lineterm="", n=1
            )
            report.append(f"{key}: the lines shown have changed")
            report += ["  " + d for d in list(diff)[2:]]
    stale = sorted(set(recorded) - set(good))
    report += [f"{key}: no longer in any document" for key in stale]
    if report:
        report.append(
            "Check each excerpt in its document (fix its linerange if needed), "
            "then: python scripts/lint.py --accept-excerpts"
        )
    return not report, "\n".join(report)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--fix", action="store_true", help="apply formatting before checking"
    )
    ap.add_argument(
        "--staged", action="store_true", help="only files staged for commit"
    )
    ap.add_argument(
        "--accept-excerpts",
        action="store_true",
        help="record the code excerpts as they are now, after checking them",
    )
    args = ap.parse_args(argv)

    files = [p for p in (staged_files() if args.staged else tracked_files()) if keep(p)]
    py = [p for p in files if p.suffix == ".py"]
    cpp = [p for p in files if p.suffix in {".cpp", ".hpp", ".h", ".cc"}]
    tex = [p for p in files if p.suffix == ".tex"]

    problems, skipped = 0, []

    def report(name: str, ok: bool, text: str) -> None:
        nonlocal problems
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
        if not ok:
            problems += 1
            print("\n".join("     " + line for line in text.splitlines()[:40]))

    if py:
        ruff = find_tool("ruff")
        if not ruff:
            skipped.append(
                "Python (ruff not installed: pip install -r requirements.txt)"
            )
        else:
            if args.fix:
                run(ruff + ["format", *rel(py)])
                run(ruff + ["check", "--fix", *rel(py)])
            code, out = run(ruff + ["format", "--check", *rel(py)])
            report(f"python format ({len(py)} files)", code == 0, out)
            code, out = run(ruff + ["check", *rel(py)])
            report(f"python lint ({len(py)} files)", code == 0, out)

    if cpp:
        fmt = find_tool("clang-format")
        if not fmt:
            skipped.append("C++ (clang-format not installed)")
        else:
            if args.fix:
                run(fmt + ["-i", *rel(cpp)])
            code, out = run(fmt + ["--dry-run", "-Werror", *rel(cpp)])
            report(f"c++ format ({len(cpp)} files)", code == 0, out)

    if tex:
        chktex = find_tool("chktex")
        if not chktex:
            skipped.append("LaTeX (chktex not installed)")
        else:
            off = [f"-n{n}" for n in CHKTEX_OFF]
            fmt = "-f%f:%l:%c: warning %n: %m%%"
            outputs = []
            for p in tex:
                # -I0: don't follow \input (it cannot find our generated files);
                # -l: the project's extra rules (capitalised references)
                _, out = run(
                    chktex + ["-q", "-I0", "-l", ".chktexrc", *off, fmt, rel([p])[0]]
                )
                if out:
                    outputs += [line for line in out.split("%") if line.strip()]
            report(f"latex lint ({len(tex)} files)", not outputs, "\n".join(outputs))

    # Always every document, even with --staged: a commit that changes only a
    # code file can still move an excerpt shown elsewhere. Runs after --fix,
    # so it catches lines moved by the formatter.
    all_tex = [p for p in tracked_files() if keep(p) and p.suffix == ".tex"]
    ok, out = check_excerpts(all_tex, args.accept_excerpts)
    count = sum(1 for _ in find_excerpts(all_tex))
    report(f"code excerpts ({count})", ok, out)

    for s in skipped:
        print(f"skip {s}")
    if not (py or cpp or tex):
        print("nothing to check")
    print(
        f"\nlint: {'clean' if not problems else f'{problems} check(s) failed'}"
        + (" (see --fix for formatting)" if problems and not args.fix else "")
    )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
