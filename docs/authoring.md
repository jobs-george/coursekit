# Writing the course materials

This guide is for anyone writing or editing a session. Following it keeps every session consistent with the others, with its slides, and with the Week 1 workbook and the handbook.

Where else to look:
- **Markup reference:** [`tex/coursekit/README.md`](../tex/coursekit/README.md) lists every box, command and option of the LaTeX kit. The specimen (`tex/coursekit/specimen/`) shows each one as it looks.
- **What students see:** the reader's guide (`guide/`) explains the colours, boxes and labels to students.
- **Folders:** see the layout in the [README](../README.md).

## The workflow for one session

1. **Check the session's data.** A session is a sequence of 15-minute blocks, each with one main learning type: Acquisition, Discussion, Practice, Collaboration, Investigation or Production. They are planned in `data/course.toml`, the source of truth for the timetable: the session's entry in `[[module.sessions]]` and its `[[module.blocks]]`, in order. Give each block a short `label`: its line in the agenda and the slide footer, like "Bisection: halving a bracket". Until it has one, the block's phase is used. If the title is long for a title slide, add a `short_title`.
2. **Create the skeleton:**

   ```
   python scripts/new_session.py D1-B1
   ```

   - The title, day and blocks come from the data; nothing is typed again.
   - A lecture (L) gets `slides.tex` and `notes.tex`; a lab (B) or a case study (CS) gets `slides.tex` and `workbook.tex`.
   - `session.tex` is one line, `\session{D1-B1}`, which every document reads.
3. **Write the notes or workbook first.** They own the numbers: the slides show the same equation and exercise numbers, read from the notes.
4. **Then write the slides,** block by block, in the same order.
5. **Build and read the warnings:**

   ```
   python scripts/build.py week1/day1-roots/d1-l1-root-finding
   ```

   - The build reports placeholders still to write, and any slide exercise or key equation that the notes don't have.
   - A finished session builds with no warnings.
6. **Add it to the week workbook:** one `\includesession{folder}{notes}` line in `week1/week-workbook.tex`, in timetable order.
7. **Lint and commit:** run `python scripts/lint.py`. The pre-commit hook runs the same checks.

## Files in a session folder

| File | What it holds |
|---|---|
| `session.tex` | `\session{ID}`: the session's title, day and blocks are read from `data/course.toml`. Read by every document. |
| `slides.tex` | the slides (Beamer) |
| `notes.tex` or `workbook.tex` | the long-form notes (lecture) or workbook (lab, case study) |
| `materials/` | code that students use; its tests sit beside it |
| `figures/` | Python scripts that make plots and generated tables (the outputs go to `build/`) |
| `diagrams/` | TikZ diagrams, one per file, shared by the slides and notes |

## Titles and blocks

- **Titles:** set by `\sessiontitles{Lecture notes}` (or `Lecture`, `Lab`, `Lab workbook`, `Case study`, `Case study workbook`), from `\session`. Change a title in `data/course.toml` (`short_title` for the slides and notes, else `title`), nowhere else.
- **Blocks:** `\startblock{D1-L1-Q2}` where each block starts, in both documents and in the same order. In slides, put it between frames. The IDs number the session's blocks in the data's order: Q1, Q2, ...
- **Changing a block's type or label:** change it in `data/course.toml`. The handbook, the handout, the learning-type mix, the agenda, the slide footer and the markers all follow. Adding, removing or reordering a session's blocks renumbers the ones after it, so check their `\startblock` lines.

## Labels and references

- **Prefixes:**

  | Prefix | For | Set by |
  |---|---|---|
  | `eq:` | equations | `\label`, or `\keylabel` in a key equation |
  | `ex:`, `sol:` | exercises and solutions | automatically, from the exercise's key |
  | `sec:` | sections | `\label` |
  | `fig:`, `tab:` | figures, tables | `\label` after the caption |
  | `lst:` | code listings | `label=lst:...` in `\codefile` |
  | `alg:` | algorithms | the optional argument of `algorithm` |

- **Writing references:** capitalise the name and use a non-breaking space: `Equation~\eqref{eq:bisection-bound}`, `Exercise~\ref{ex:bisect-by-hand}`, `Figure~\ref{fig:newton}`, `Listing~\ref{lst:bisect}, line~46`. The lint flags a lowercase name.
- **Each session has its own labels.** Write plain `\label{eq:x}` and `\ref{eq:x}`. The kit files them under the session's ID, so two sessions can use the same names.
- **Referring to another session:** add its ID, `Equation~\eqref{D1-L1/eq:bisection-bound} in D1-L1`. Say which session in words too, since numbers restart in each one.

## Slides and notes in step

- **Same keys:** an exercise on a slide needs the same key as in the notes (`\begin{exercise}{bisect-by-hand}`), and a key equation needs the same `\keylabel{eq:...}`. The slide then shows the notes' number.
- **Mismatches:** a slide key that the notes don't have gets a slide-only number, and the build prints a warning naming it. Fix every such warning.
- **Other equations on slides:** an equation that is not in the notes is unnumbered (`\[...\]` or `equation*`).
- **Solutions** belong in the notes or workbook. Put one on a slide only when the session works through it together.

## Boxes, exercises and solutions

- **Use the boxes for their meaning,** not their colour. The kit README's vocabulary says what each one is for: `keyequation`, `definition` (or `\definitionof{term}`), `keypoint`, `pitfall`, `checkpoint`, `goingfurther`, `exercise`.
- **A checkpoint ends every session,** in both documents: what students can now do (lecture) or have done and saved (lab). Title it for the moment, such as `[before the lab]` or `[before you leave]`.
- **Exercises:**
  - Give each one a short, meaningful key (`bisect-by-hand`, not `ex3`).
  - Mark optional exercises: `\begin{exercise}[optional]{key}`.
  - Use `exercise*` for an unnumbered warm-up or demonstration.
- **Solutions:**
  - **Lecture notes:** collected at the end, under `\section*{Solutions}`.
  - **Workbooks:** straight after each exercise.
  - Students get the solutions. Each solution links back to its exercise.

## Notation and the glossary

- **Every symbol with a meaning** (the tolerance, the step number, the error) has an entry in `data/notation.toml`, with its SI unit. Every term students must learn has one in `data/glossary.toml`. Write each once there, never in a document.
- **`\sym{key}` or a macro?**
  - **`\sym{tolerance}`:** introduces a symbol in prose. It prints the symbol and records the use, so the notation list includes it. Use it at least once per session for each symbol.
  - **Inside equations:** write the symbol directly (`\varepsilon`, `x_n`), or use a course macro.
  - **Course macros** (`\vect`, `\grad`, `\divg`, `\lap`, `\laph`, `\order`, `\dd`) are typesetting shorthand only. They carry no meaning or unit, and are not listed.
  - **Where both exist** (a symbol in the notation and a macro for it): introduce the symbol with `\sym`, then use the macro in equations.
- **Terms:** `\term{stencil}` in running text, and `\definitionof{stencil}` for the definition box. The glossary then says where each term is defined.
- **The end lists** close every notes and workbook document, in this order: `\printkeyequations`, `\printexercises`, `\printglossary`, `\printnotation`, then `\furtherreading`. A list with nothing in it prints nothing, so keep all of them.

## Units

- **Quantities with units:** always `siunitx`, as in `\qty{0.72}{\watt\per\metre\per\kelvin}`, `\num{1.25e-3}` and `\unit{\kelvin}`. Never type a unit by hand.
- **A symbol's unit:** `\symunit{key}` gives it from the notation file. For a table heading or axis label, use `\symlabel{key}` (for example "*k* / W m⁻¹ K⁻¹"), or `symlabel("key")` in a plot script.

## Figures, tables and diagrams

- **Plots** are made by Python scripts in `figures/`, using `coursekit_plot`. The build runs them. In notes, include a plot at its natural size, so its text matches the body text.
- **Tables:** `booktabs` rules, no vertical lines, numbers in `S` columns, caption above. A table of computed results is written by the script that computes it, never typed.
- **Figures:** caption below.
- **Diagrams:** TikZ with the kit's `kit/...` styles, one per file in `diagrams/`, included with `\input` in both documents.
- **The kit README** has the details and a script's shape.

## Code

- **Show real files.** Put code in `materials/` and show it with `\codefile[language=Python, label=lst:bisect]{materials/roots.py}`. The header names the file, and students copy from the file, not the PDF.
- **Lab Python** is a `.py` file divided into cells by `# %% Title` lines, which students run one at a time in VS Code; it also runs whole as a script. Plain files, not notebooks: they diff cleanly, run as scripts and are linted like any code.
- **Excerpts:** `linerange={12-17}` shows only those lines, numbered as in the file.
- **Line ranges are checked:** an edit, or the formatter (`lint.py --fix`), can move a file's lines. The lint then fails, showing what changed in each excerpt. Check the excerpt in its document, fix its `linerange` if needed, and run `python scripts/lint.py --accept-excerpts`. A new excerpt needs the same step once. Commit `excerpts.json` with the change.
- **Tests:** put `test_*` functions in the script, or in a `test_*.py` file beside it. `python scripts/check_materials.py` runs every script and its tests, and compiles the C++. It is part of the project check.
- **Commands at a terminal:** write them in a `terminal` environment as they appear on screen, each command after a `$ ` prompt, its output (if useful) on the lines below. Show the same command once for all systems; where it differs (activating a virtual environment, paths with `\`), give `\begin{terminal}[Linux and macOS]` and `\begin{terminal}[Windows (PowerShell)]`. Students may work on Linux, macOS or Windows. A command in a sentence: `\lstinline{git status}`.
- **Slides:** a frame with code or a terminal needs `[fragile]`.

## Reading lists

- **Sources:** each goes in `tex/references.bib` once. Its `note` field says what to read and why, and is printed in the list.
- **Citing:** `\cite{key}` in the text.
- **The list:** `\furtherreading[key1,key2]` ends each document. It lists everything cited, plus the keys given, and in the week workbook the lists are combined.
- **Optional depth:** use a `goingfurther` box, or an exercise marked `[optional]`.

## Before you commit

- `python scripts/lint.py` is clean (`--fix` formats Python and C++).
- `python scripts/check_materials.py` passes, if the session has code.
- `python scripts/build.py <session folder>` builds, with no warnings apart from placeholders you mean to leave.
- The session is in `week1/week-workbook.tex`, and the workbook builds.
