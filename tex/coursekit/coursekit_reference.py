"""Turn a project's reference data (glossary, notation, course) into LaTeX.

Reads up to three TOML files (any may be missing) and writes one .tex file of
definitions (\\kitdefterm, \\kitdefsym, \\kitset, ...) for coursekit to load:

    python coursekit_reference.py DATA_DIR OUTPUT.tex

glossary.toml, one table per term (keys are what documents use: \\term{bracket}):

    [bracket]
    term = 'bracket'
    definition = 'The pattern of neighbouring grid points ...'
    introduced = 'D1-L1'                 # optional: where it is introduced

notation.toml, one table per symbol (\\sym{conductivity} prints k):

    [conductivity]
    symbol = 'k'                         # LaTeX maths
    meaning = 'thermal conductivity'
    unit = '\\watt\\per\\metre\\per\\kelvin'   # siunitx; '' for a pure number
    plot_unit = 'W m$^{-1}$ K$^{-1}$'     # optional: matplotlib text, for plots
    introduced = 'D1-L1'

course.toml, optional: the programme, this module, and its days, sessions
and 15-minute blocks (the timetable's source of truth). Scalar fields become
\\kitset{programme/name}{...} (printed with \\kitget); lists become
\\kitdefoutcome, \\kitdefmodule, \\kitdefday, \\kitdefsession and \\kitdefblock:

    [programme]                          # name, level, credits, about, ...
    [[programme.outcomes]]               # id = 'PLO1', group, text
    [[programme.modules]]                # id = 'LA', title, credits, term
    [module]                             # id (one of the modules), code, ...
    [[module.outcomes]]                  # id = 'MLO1', week, text
    [[module.days]]                      # id = 'D1', week, title, narrative,
                                         #   outcome; optional: mlos
    [[module.sessions]]                  # id = 'D1-L1', day, format, minutes,
                                         #   title, summary; optional:
                                         #   short_title (slides and notes),
                                         #   start ('09:00', not printed), mlos
    [[module.blocks]]                    # session, type, phase, activity,
                                         #   evidence; optional: label (the
                                         #   agenda and slide footer; else the
                                         #   phase). Plain text, escaped; in
                                         #   order, 15 minutes each

A list entry with a key not listed here is an error (a misspelt key would
otherwise be dropped without a word).

In long text ('''...'''), a blank line starts a new paragraph.

Use TOML literal strings ('...') so LaTeX backslashes need no escaping.
Standard library only.
"""

from __future__ import annotations

import pathlib
import re
import sys
import tomllib

KEY = re.compile(r"[A-Za-z][A-Za-z0-9-]*")


class DataError(Exception):
    pass


def load(path: pathlib.Path) -> dict:
    if not path.exists():
        return {}
    try:
        with path.open("rb") as fh:
            return tomllib.load(fh)
    except tomllib.TOMLDecodeError as e:
        hint = (
            " (a '...' string cannot contain an apostrophe: use \"...\" for that entry)"
            if "'" in path.read_text(encoding="utf-8")
            else ""
        )
        raise DataError(f"{path.as_posix()}: {e}{hint}") from None


def check(kind: str, data: dict, fields: tuple[str, ...]) -> list[str]:
    errors = []
    for key, entry in data.items():
        if not KEY.fullmatch(key):
            errors.append(f"{kind}: key {key!r} must be letters, digits and hyphens")
        for field in fields:
            if field not in entry:
                errors.append(f"{kind}: [{key}] has no {field!r}")
    return errors


def plain(text: str) -> str:
    """A sort key: drop LaTeX commands' backslashes and braces, lower case."""
    return re.sub(r"[\\{}$^_]", "", text).lower()


def symbol_key(item):
    key, entry = item
    sym = entry["symbol"].strip()
    # Latin letters first, then Greek and other commands, then operators.
    group = (
        0
        if sym[:1].isalpha()
        else (
            1
            if re.match(r"\\[a-zA-Z]+", sym)
            and not sym.startswith(("\\nabla", "\\partial"))
            else 2
        )
    )
    return (group, plain(sym), key)


# Characters pdfLaTeX does not set by default, as LaTeX
UNICODE = {"\u2212": "\\textminus{}"}


def tex_text(value) -> str:
    """A TOML value as one line of LaTeX: blank lines become \\par."""
    text = str(value)
    for char, tex in UNICODE.items():
        text = text.replace(char, tex)
    paragraphs = re.split(r"\n\s*\n", text.strip())
    return " \\par ".join(" ".join(p.split()) for p in paragraphs)


COURSE_LISTS = {
    ("programme", "outcomes"): ("id", "group", "text"),
    ("programme", "modules"): ("id", "title", "credits", "term"),
    ("module", "outcomes"): ("id", "week", "text"),
    # a day: \kitdefday{id}{week}; a session: \kitdefsession{id}{day}. Their
    # other fields become \kitset{day/D1/title}, \kitset{session/D1-L1/...}.
    ("module", "days"): ("id", "week", "title", "narrative", "outcome"),
    ("module", "sessions"): ("id", "day", "format", "minutes", "title", "summary"),
}
# Fields a day or session may leave out: empty if missing. Not printed yet:
# mlos (the outcomes a day or session works towards) and start (the planned
# start time, HH:MM, which may change).
COURSE_OPTIONAL = {
    ("module", "days"): ("mlos",),
    ("module", "sessions"): ("short_title", "start", "mlos"),
}
# A 15-minute block: its session and its student-facing fields, as plain text
# (often copied from a spreadsheet; escaped for LaTeX). Blocks have no
# ID: \kitdefblock{D1-B1}{3} numbers them within their session, in order.
BLOCK_FIELDS = ("session", "type", "phase", "activity", "evidence")
# Optional: a short label for the block, for a session's agenda and slide
# footer (the kit falls back to the phase).
BLOCK_OPTIONAL = ("label",)


PLAIN = {
    "\\": r"\textbackslash{}",
    "{": r"\{",
    "}": r"\}",
    "#": r"\#",
    "$": r"\$",
    "%": r"\%",
    "&": r"\&",
    "_": r"\_",
    "^": r"\textasciicircum{}",
    "~": r"\textasciitilde{}",
    # without T1 font encoding (not loaded), these print as other characters
    "<": r"\textless{}",
    ">": r"\textgreater{}",
    "|": r"\textbar{}",
}


def tex_plain(value) -> str:
    """Plain text (not LaTeX), such as text copied from a spreadsheet, as
    LaTeX: special characters are escaped, so it prints as written."""
    return tex_text("".join(PLAIN.get(ch, ch) for ch in str(value)))


def block_lines(module: dict) -> tuple[list[str], list[str]]:
    """The blocks, numbered within their sessions; and each session's learning
    types in order (session/D1-B1/blocks), calculated from them."""
    lines, errors = [], []
    sessions = {s.get("id"): s for s in module.get("sessions", [])}
    types: dict[str, list[str]] = {sid: [] for sid in sessions}
    for block in module.get("blocks", []):
        missing = [f for f in BLOCK_FIELDS if f not in block]
        extra = [k for k in block if k not in BLOCK_FIELDS + BLOCK_OPTIONAL]
        sid = block.get("session")
        if missing or extra or sid not in sessions:
            errors.append(
                f"course: block in {sid}: unknown session, or lacks {missing}, "
                f"or has unknown keys {extra}"
            )
            continue
        types[sid].append(block["type"])
        n = len(types[sid])
        lines.append(f"\\kitdefblock{{{sid}}}{{{n}}}")
        lines += [
            f"\\kitset{{block/{sid}/{n}/{f}}}{{{tex_plain(block.get(f, ''))}}}"
            for f in BLOCK_FIELDS[1:] + BLOCK_OPTIONAL
        ]
    for sid, session in sessions.items():
        listed = types.get(sid, [])
        lines.append(f"\\kitset{{session/{sid}/blocks}}{{{','.join(listed)}}}")
        if not isinstance(session.get("minutes"), int):
            errors.append(f"course: session {sid}: minutes must be a whole number")
        elif listed and len(listed) * 15 != session["minutes"]:
            errors.append(
                f"course: session {sid}: {len(listed)} blocks of 15 minutes, "
                f"but {session.get('minutes')} minutes long"
            )
    return lines, errors


def course_lines(course: dict) -> tuple[list[str], list[str]]:
    """LaTeX lines for course.toml, and any errors in it."""
    lines, errors = [], []
    for section in ("programme", "module"):
        table = course.get(section, {})
        if not isinstance(table, dict):
            errors.append(f"course: [{section}] must be a table")
            continue
        for field, value in table.items():
            if section == "module" and field == "blocks":
                continue  # after the sessions, below
            if isinstance(value, list):
                fields = COURSE_LISTS.get((section, field))
                optional = COURSE_OPTIONAL.get((section, field), ())
                if fields is None:
                    errors.append(f"course: unknown list {section}.{field}")
                    continue
                seen = set()
                for item in value:
                    missing = [f for f in fields if f not in item]
                    extra = [k for k in item if k not in fields + optional]
                    if missing or extra:
                        errors.append(
                            f"course: {section}.{field} entry {item.get('id', '?')}: "
                            f"lacks {missing}, or has unknown keys {extra}"
                        )
                        continue
                    if not KEY.fullmatch(item["id"]) or item["id"] in seen:
                        errors.append(
                            f"course: {section}.{field}: bad or repeated id {item['id']}"
                        )
                    seen.add(item["id"])
                    args = "".join(f"{{{tex_text(item[f])}}}" for f in fields[1:])
                    if field in ("days", "sessions"):
                        kind = field[:-1]
                        lines.append(
                            f"\\kitdef{kind}{{{item['id']}}}{{{tex_text(item[fields[1]])}}}"
                        )
                        lines += [
                            f"\\kitset{{{kind}/{item['id']}/{f}}}"
                            f"{{{tex_text(item.get(f, ''))}}}"
                            for f in fields[2:] + optional
                        ]
                    elif field == "modules":
                        lines.append(f"\\kitdefmodule{{{item['id']}}}{args}")
                    else:
                        lines.append(
                            f"\\kitdefoutcome{{{section}}}{{{item['id']}}}{args}"
                        )
            else:
                lines.append(f"\\kitset{{{section}/{field}}}{{{tex_text(value)}}}")
    lines_blocks, errors_blocks = block_lines(course.get("module", {}))
    lines += lines_blocks
    errors += errors_blocks
    days = {d.get("id") for d in course.get("module", {}).get("days", [])}
    for s in course.get("module", {}).get("sessions", []):
        if s.get("day") not in days:
            errors.append(f"course: session {s.get('id')}: unknown day {s.get('day')}")
        if s.get("start") and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", s["start"]):
            errors.append(f"course: session {s.get('id')}: start must be HH:MM")
    module_id = course.get("module", {}).get("id")
    module_ids = {m.get("id") for m in course.get("programme", {}).get("modules", [])}
    if module_id and module_ids and module_id not in module_ids:
        errors.append(
            f"course: module id {module_id} is not one of the programme's modules"
        )
    return lines, errors


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.splitlines()[0])
        print("usage: coursekit_reference.py DATA_DIR OUTPUT.tex")
        return 2
    data_dir, out = pathlib.Path(argv[0]), pathlib.Path(argv[1])
    try:
        glossary = load(data_dir / "glossary.toml")
        notation = load(data_dir / "notation.toml")
        course = load(data_dir / "course.toml")
    except DataError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    errors = check("glossary", glossary, ("term", "definition"))
    errors += check("notation", notation, ("symbol", "meaning", "unit"))
    course_tex, course_errors = course_lines(course)
    errors += course_errors
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors:
        return 1

    lines = [
        f"% Generated by coursekit_reference.py from {data_dir.as_posix()}; do not edit."
    ]
    for key, e in sorted(
        glossary.items(), key=lambda kv: (plain(kv[1]["term"]), kv[0])
    ):
        lines.append(
            f"\\kitdefterm{{{key}}}{{{e['term']}}}{{{e['definition']}}}"
            f"{{{e.get('introduced', '')}}}"
        )
    for key, e in sorted(notation.items(), key=symbol_key):
        lines.append(
            f"\\kitdefsym{{{key}}}{{{e['symbol']}}}{{{e['meaning']}}}"
            f"{{{e['unit']}}}{{{e.get('introduced', '')}}}"
        )
    lines += course_tex
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    extra = ", course data" if course else ""
    print(
        f"ref  {out.as_posix()} ({len(glossary)} terms, {len(notation)} symbols{extra})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
