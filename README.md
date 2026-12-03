# coursekit

A way of writing university course materials in LaTeX, so that a module's slides, notes, lab workbooks and handbook stay consistent with each other and with the module's plan.

- **Slides and notes from one plan.** Each session is planned in 15-minute blocks, each with one main kind of learning (by default the six types of the ABC learning design). The slides' footer, the notes' markers and every agenda show the current block in its colour.
- **Numbers that match.** An equation or exercise has the same number in the slides as in the notes, because the slides read the notes' numbers.
- **Written once, printed everywhere.** The programme, the module, its outcomes and its timetable live in one data file (`data/course.toml`). The handbook, a session-by-session handout and each session's title and blocks are printed from it. Terms and symbols are defined once (`data/glossary.toml`, `data/notation.toml`) and listed at the end of each document.
- **Code from real files.** Code in the notes is read from the files students run, with their own line numbers, and every lab file is run and tested by `scripts/check_materials.py`. Commands at a terminal have their own box.
- **Checked.** A build script builds every document. A lint script formats and checks the Python, C++ and LaTeX, and checks that code excerpts still show the lines the text refers to.

The repository comes with a small **invented example module**, *Numerical Methods* in an *MSc Applied Computing*: one day's lecture and lab on root finding, a second day planned but not yet written, a handbook and a handout. Every name in it is made up. Build it, read it, then replace it with your own.

## What you need

- **A LaTeX distribution** with `latexmk` and `chktex`: TeX Live, or MiKTeX on Windows. `latexmk` needs Perl: TeX Live and macOS have it; on Windows, install Strawberry Perl or build from Git Bash.
- **Python 3.11 or newer.** The scripts use only the standard library; the figures and lab code use NumPy and Matplotlib, installed by the setup script.
- **Git.** Optionally a C++ compiler, if your labs use C++.
- **VS Code** with the LaTeX Workshop and Python extensions is the editor the settings are written for (`.vscode/settings.json`), but any editor works.

## Quick start

```
git clone <this repository> my-module
cd my-module
python scripts/setup.py          # .venv with the pinned packages, git hooks, tool check
python scripts/lint.py           # format and lint checks
python scripts/check_materials.py  # run the lab code and its tests
python scripts/build.py          # build every document into build/
```

Then open the PDFs in `build/`: start with `build/guide/guide.pdf` (what students are told about the materials), `build/handbook/handbook.pdf`, and the example lecture's `notes.pdf` and `slides.pdf` under `build/week1/`.

## What is where

| Folder | What it holds |
|---|---|
| `data/` | the course data: `course.toml` (programme, module, outcomes, days, sessions and their 15-minute blocks), `glossary.toml`, `notation.toml` |
| `week1/` | one folder per day, one per session (`session.tex`, `slides.tex`, `notes.tex` or `workbook.tex`, and `figures/`, `materials/`); the week workbook (every session's notes in one PDF) and the handout *Week 1, session by session* |
| `handbook/` | the module handbook |
| `guide/` | the reader's guide for students: what each colour, box and label means |
| `tex/coursekit/` | the LaTeX kit: boxes, exercises, code, timetables, learning-type charts, the Beamer theme, the generator for the data, and the specimen showing every object |
| `tex/course.sty` | your course's style on top of the kit: learning types and colours, maths shorthand, the author line |
| `tex/references.bib` | the shared reading list |
| `templates/session/` | the skeletons `new_session.py` fills in |
| `scripts/` | `setup.py`, `build.py`, `lint.py`, `check_materials.py`, `new_session.py` |
| `docs/authoring.md` | how to write a session: the workflow and conventions |
| `githooks/` | a pre-commit hook that lints the staged files (switched on by `setup.py`) |
| `.scratch/` | (yours to create) source documents you work from, such as Word, Excel or PowerPoint files: ignored by git and by the checks |

## Starting your own module

1. **Describe the programme and the module** in `data/course.toml`: replace the example's names, outcomes and module list with yours.
2. **Plan the days and sessions** in the same file. A session has an ID (`D1-L1`: day 1, lecture 1; `B` for a lab, `CS` for a case study), a format, a length and a title. Its 15-minute blocks follow, in order, each with a learning type, a phase, what students do and what they will have at the end. The handbook's timetable and learning-type charts, and the handout, are printed from this plan.
3. **Set your course's style** in `tex/course.sty`: the author line (`\courseauthor`), and the learning types and their colours if you don't use the ABC types.
4. **Start each session** from its data: make the day's folder (`week1/day1-<name>/`), then run

   ```
   python scripts/new_session.py D1-L1 --slug <short-name>
   ```

   It writes the session's slides and notes (or workbook), with a section, a slide and an exercise for each block. Fill in the text marked `\placeholder{...}`; the build counts what is left.
5. **Write the handbook's text** around the data in `handbook/handbook.tex`, and add each finished session to `week1/week-workbook.tex`.
6. **Delete the example:** its sessions in `week1/`, and anything of it left in `data/`.

The workflow and conventions are in [`docs/authoring.md`](docs/authoring.md). Every markup command is in [`tex/coursekit/README.md`](tex/coursekit/README.md), and the specimen (`build/tex/coursekit/specimen/`) shows how each looks.

## Licence

The code and the LaTeX kit (scripts, `.py`, `.sty`, `.tex` markup and templates) are under the [MIT licence](LICENSE). The guides and the example module's text (`guide/`, `docs/`, the example's notes, slides, workbook, handbook and data) are under [Creative Commons Attribution 4.0](LICENSE-docs.md): reuse and adapt them, with credit.
