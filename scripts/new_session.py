"""Start a new session from the templates in templates/session/.

    python scripts/new_session.py D1-B1

The session must be in data/course.toml, with its blocks planned: its title,
day and 15-minute blocks are read from there, not typed again. Writes, in the
session's folder (week*/dayN-*/<id>-*, if it exists; give --slug to name a
new one, in an existing day folder):
  session.tex                 \\session{D1-B1}: the session reads its data
  slides.tex and notes.tex    for a lecture (L)
  slides.tex and workbook.tex for a lab (B) or a case study (CS)

Each block gets a section, a slide, and an exercise with the same key in the
slides and the notes or workbook, headed by the block's label (or its phase,
until a label is written in the data). Unwritten text is marked
\\placeholder{...}; the build reports how many are left.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates" / "session"
SESSION_ID = re.compile(r"^D(\d+)-(L|B|CS)(\d+)$")
# What each kind of session is made of: (file to write, template, kind word).
KINDS = {
    "L": [
        ("slides.tex", "lecture-slides.tex", "Lecture"),
        ("notes.tex", "lecture-notes.tex", "Lecture"),
    ],
    "B": [
        ("slides.tex", "lab-slides.tex", "Lab"),
        ("workbook.tex", "lab-workbook.tex", "Lab"),
    ],
    "CS": [
        ("slides.tex", "lab-slides.tex", "Case study"),
        ("workbook.tex", "lab-workbook.tex", "Case study"),
    ],
}
EACH, END = "%%% each block", "%%% end"


# Block text in the data is plain text: escaped for the LaTeX headings.
PLAIN = {c: "\\" + c for c in "{}#$%&_"} | {
    "\\": r"\textbackslash{}",
    "^": r"\textasciicircum{}",
    "~": r"\textasciitilde{}",
}


def latex(text: str) -> str:
    return "".join(PLAIN.get(ch, ch) for ch in text)


def session_blocks(sid: str) -> list[tuple[str, str]]:
    """The session's blocks in data/course.toml, in order: (type, heading),
    the heading being the block's label, or its phase if it has none."""
    with open(ROOT / "data" / "course.toml", "rb") as f:
        module = tomllib.load(f).get("module", {})
    if sid not in {s.get("id") for s in module.get("sessions", [])}:
        sys.exit(
            f"error: {sid} is not in data/course.toml; add it to [[module.sessions]]"
        )
    blocks = [
        (b["type"], latex(b.get("label") or b["phase"]))
        for b in module.get("blocks", [])
        if b.get("session") == sid
    ]
    if not blocks:
        sys.exit(
            f"error: {sid} has no blocks in data/course.toml; plan them "
            "([[module.blocks]]) before starting the session"
        )
    return blocks


def find_folder(sid: str, day: str, slug: str | None) -> pathlib.Path:
    """The session's folder: an existing one, or a new one named with slug."""
    prefix = sid.lower()
    existing = [
        p
        for p in ROOT.glob(f"week*/day{day}-*/{prefix}-*")
        if p.is_dir() and p.name.startswith(prefix + "-")
    ]
    if len(existing) == 1:
        return existing[0]
    if len(existing) > 1:
        sys.exit(f"error: more than one folder for {sid}: {existing}")
    days = sorted(ROOT.glob(f"week*/day{day}-*"))
    if not days:
        sys.exit(f"error: no folder for day {day} (week*/day{day}-*)")
    if not slug:
        sys.exit(f"error: no folder for {sid}; give --slug to name a new one")
    return days[0] / f"{prefix}-{slug}"


def fill(template: str, values: dict[str, str], blocks: list[dict[str, str]]) -> str:
    """Repeat each "%%% each block" ... "%%% end" part per block, then fill in."""
    out: list[str] = []
    lines = template.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].strip() == EACH:
            end = lines.index(END, i)
            part = lines[i + 1 : end]
            for block in blocks:
                out += [substitute(ln, block) for ln in part]
            i = end + 1
        else:
            out.append(lines[i])
            i += 1
    text = substitute("\n".join(out) + "\n", values)
    left = re.findall(r"@[A-Z]+@", text)
    if left:
        sys.exit(f"error: template fields not filled: {sorted(set(left))}")
    return text


def substitute(text: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        text = text.replace(f"@{key}@", value)
    return text


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Start a new session from the templates and data/course.toml.",
        epilog="Example: new_session.py D1-B1",
    )
    parser.add_argument("id", help="session ID, e.g. D1-L1, D2-B1, D3-CS1")
    parser.add_argument("--slug", help="folder name after the ID, for a new folder")
    parser.add_argument(
        "--force", action="store_true", help="overwrite existing session files"
    )
    args = parser.parse_args(argv)

    match = SESSION_ID.match(args.id)
    if not match:
        parser.error(f"{args.id!r} is not a session ID like D1-L1, D2-B1 or D3-CS1")
    day, kind = match.group(1), match.group(2)
    planned = session_blocks(args.id)
    folder = find_folder(args.id, day, args.slug)
    files = [("session.tex", "session.tex", "")] + KINDS[kind]
    clash = [f for f, _, _ in files if (folder / f).exists()]
    if clash and not args.force:
        sys.exit(
            f"error: {folder.relative_to(ROOT).as_posix()} already has {clash}; use --force"
        )

    blocks = [
        {
            "BLOCK": f"{args.id}-Q{n}",
            "TYPE": block_type,
            "SUMMARY": summary,
            "KEY": f"q{n}-exercise",
        }
        for n, (block_type, summary) in enumerate(planned, start=1)
    ]
    folder.mkdir(parents=True, exist_ok=True)
    for name, template, kind_word in files:
        values = {"ID": args.id, "KIND": kind_word}
        text = fill((TEMPLATES / template).read_text(encoding="utf-8"), values, blocks)
        (folder / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {(folder / name).relative_to(ROOT).as_posix()}")
    keep = folder / ".gitkeep"
    if keep.exists():
        keep.unlink()
    rel = folder.relative_to(ROOT).as_posix()
    print("\nNext: write the content (search for \\placeholder), then build it:")
    print(f"  python scripts/build.py {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
