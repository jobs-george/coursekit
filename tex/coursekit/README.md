# The coursekit LaTeX kit

Semantic LaTeX markup for lecture slides, notes and workbooks. Documents say what something *is* (a key equation, a pitfall, an exercise). A theme decides how it looks. It is the same markup in Beamer and in article-like classes.

The kit is institution-neutral: nothing in this folder is specific to one course or institution. Course-specific things, such as which activity types exist or the notation, belong in the course's own style file.

For readers of the materials, see `guide/` at the repository root. This README is for authors. To see every object as it looks, build the **specimen**: `specimen/specimen.tex` (document) and `specimen/slides.tex` (slides). They are the kit's visual reference, and its test: rebuild them after any change to the kit and check that nothing has moved.

## Loading

```latex
% slides
\documentclass[aspectratio=169]{beamer}
\usetheme{coursekit}          % loads coursekit
\usepackage{course}           % the course's own style

% notes and workbooks
\documentclass[11pt,a4paper]{article}
\usepackage{course}           % loads coursekit
```

The theme is a package option, `plain` by default. Themes live in `themes/coursekit-theme-<name>.sty` and only define the colour names the kit uses. Because the course style and the Beamer theme load the kit themselves, choose a theme before them, in the document's first lines: `\PassOptionsToPackage{plain}{coursekit}`.

## Vocabulary

| Markup | Use for | Slides | Notes |
|---|---|---|---|
| `\begin{keyequation}[title]` | a result to remember; put a numbered `equation` inside | block | box |
| `\begin{definition}{term}` | a precise meaning | block | box |
| `\begin{keypoint}[title]` | an idea to build on | block | box |
| `\begin{pitfall}[title]` | a common mistake | block | box |
| `\begin{checkpoint}[title]` | what you should be able to do, or have, now; titled "Checkpoint: title" | block | box |
| `\begin{goingfurther}[title]` | optional material: a harder idea, a link ahead, reading | block | box |
| `\begin{exercise}[optional]{key}` | something to do, numbered; the tag is shown, e.g. "(optional)" | block | box, linked to its solution |
| `\begin{exercise*}` | an unnumbered exercise, for demonstrations and warm-ups | block | box |
| `\begin{solution}{key}` | its solution, placed anywhere | (rarely) | heading linked back to the exercise |
| `\cite{key}` | cite a source in the shared `.bib` file | [n] | [n] |
| `\furtherreading[key,...]` | the reading list: everything cited, plus the keys given | closing frame | unnumbered section |
| `\codefile[opts]{path}` | code read from a real file: numbered ("Listing 2"), with a header comment naming the file, and the file's own line numbers (`language`, `linerange`, `label`; `numbers=none` to switch numbering off) | listing (`[fragile]` frame) | listing |
| `\begin{code}[opts]` | inline code, unnumbered, no header | listing (`[fragile]` frame) | listing |
| `\begin{terminal}[title]` | commands at a terminal and what they print, written as on screen: a line starting with `$ ` is a command (text colour), any other line is output (grey). The optional title heads the panel, e.g. `Windows (PowerShell)` | listing (`[fragile]` frame) | listing |
| `\lstinline{git status}` | code or a command in running text | inline | inline |

**Code listings.**
- **Header:** each `\codefile` listing starts with a header line in the panel, styled as a comment: `# materials/hypotenuse.py · Listing 2`, with `//` for C, C++, Java, JavaScript, Rust and Go. The header is the listing's caption, not a line of code, so it is not numbered.
- **Line numbers:** they match the file. For an excerpt (`linerange={6-11}`) the first number is taken from the range, so no `firstnumber` is needed.
- **Referring to code:** give `label=lst:name` and write `Listing~\ref{lst:name}, line~9`. The listing reference is a link; line numbers are written as plain numbers.
- **Quotes** in code and terminals print straight (`'`, not a curly quote), so copied code and commands work.
- **Terminals:** the prompt is a generic `$`, standing for bash (Linux), zsh (macOS) and PowerShell (Windows) alike; most commands (git, cmake, python, ssh) are typed the same in each. Where a command differs, give each form its own `terminal` with a title, side by side on slides. The prompt is copied with the command; readers are told to type what follows it. A `$ ` in the middle of a line (rare) would also start the command colour.
- **Copying:** copying from a PDF picks the numbers up and can lose indentation, because indentation is not stored as spaces. The known workaround (`accsupp` ActualText) works in Acrobat but not in many other viewers. So the header names the file, and readers copy from the real file.

Every box looks the same in slides and notes: a title bar in the box's colour, with white text, over a body tinted with the same colour, with slightly rounded corners. Both formats use one `tcolorbox` style (`kit/box`), so they cannot drift apart. In notes, a long box breaks across pages.

### References

- **One shared file:** sources live once in `references.bib` (change it with `\setbibliography{name}`). BibTeX is part of LaTeX and `latexmk` runs it, so this needs no extra package.
- **Style:** `plain`, giving numbered citations.
- **Notes on entries:** an entry's `note` field is printed in the list, so use it to say what to read and why.
- **The footer:** `\furtherreading` clears the current block, because reading is independent study, not a timed block.

### Units

Every quantity with a unit uses `siunitx`: `\qty{0.72}{\watt\per\metre\per\kelvin}`, `\num{1.25e-3}`, `\unit{\kelvin}`, `\qtyrange{-5}{20}{\degreeCelsius}`. Units follow the surrounding font (sans on slides, serif in notes) and use SI powers (W m⁻¹ K⁻¹).

- **Labels for table headings and plot axes:** `\qlabel{T}{\kelvin}` gives *T* / K, the SI convention *quantity / unit*. Leave the unit empty for a pure number: `\qlabel{h}{}`.
- **In plots:** `qlabel("T", "K")` from `coursekit_plot` gives the same.
- Units go in headings and labels, never in table cells.

### Tables, figures and captions

- **Captions:** one style for figures, tables and algorithms in both formats ("**Figure 2.**" in bold sans).
- **Tables:** `booktabs` rules (`\toprule`, `\midrule`, `\bottomrule`), no vertical lines, numbers in `siunitx` `S` columns aligned on the decimal point, and the caption *above*.
- **Figures:** the caption *below*. Side-by-side figures use `subfigure` (from `subcaption`), each lettered and referable.

### Plots and generated tables

- **Where scripts live:** plots are made in Python, by scripts in a document's `figures/` folder.
- **Running them:** `scripts/build.py` runs each script (rerunning only what changed) with the output folder as its argument, before LaTeX. The document then writes `\includegraphics{figures/name}`, or `\input{figures/name}` for a generated table.
- **A script's shape:**

  ```python
  from coursekit_plot import plt, save, qlabel, WIDTH
  fig, ax = plt.subplots(figsize=(WIDTH["half"], 2.4))
  ...
  save(fig, "profile")   # vector PDF; save(fig, "field", fmt="png", dpi=200) for raster
  ```

- **Shared style:** `coursekit.mplstyle` gives Computer Modern fonts (as in the notes), quiet axes, and series colours from Paul Tol's colour-blind-safe "bright" palette. That palette is deliberately different from the learning-type colours.
- **Size:** include a plot at its natural size in notes, so its text matches the body text. Scale it only on slides and in sub-figures.
- **Tables of results** are written by the script that computes them (`outpath("name.tex")`), so the numbers can't be mistyped.
- **Python environment:** NumPy and matplotlib, from the repository's `requirements.txt` into `.venv`.

### Diagrams

- **TikZ, with shared styles:** `kit/grid`, `kit/point` (interior point), `kit/boundary` (boundary point), `kit/highlight`, `kit/arrow`, `kit/label` and `kit/node` (flow-chart box).
- **One diagram per file** under `diagrams/`, `\input` where it's needed, so slides and notes use the same one.
- **Diagrams from other tools:** export them to PDF and include them like images.

### Algorithms

```latex
\begin{algorithm}[alg:jacobi]{Jacobi iteration}
  \State $n \gets 0$
  \Repeat ... \Until{converged}
\end{algorithm}
```

- **Typesetting:** pseudocode uses `algpseudocode` commands (`\State`, `\For`, `\Repeat`, `\Require`, ...) in a panel like a code listing, with numbered lines.
- **Caption:** numbered and captioned like a table ("Algorithm 1."), referable with `\ref`.
- **Placement:** not a float, so it stays where it is written, on slides as in notes.

### Glossary, notation and lists

**Where entries live.** Terms and symbols are written once, in the project's data files: `data/glossary.toml` and `data/notation.toml` (the format is in `coursekit_reference.py`). The build turns them into `reference.tex`, sorted, and `\loadreference` loads it; a course's style file does this.

| Markup | Gives |
|---|---|
| `\term{bracket}`, `\term[brackets]{bracket}` | the term in running text |
| `\definitionof{bracket}` | the definition box, with its text from the glossary, so it is written once |
| `\sym{conductivity}` | the symbol, *k*, in or out of maths |
| `\symunit{conductivity}`, `\symlabel{conductivity}` | its unit; a heading or axis label, *k* / W m⁻¹ K⁻¹ |
| `symlabel("conductivity")` (Python, `coursekit_plot`) | the same label for plots |

- **What gets listed:** using an entry records it, so a document's lists show only what it uses. An unknown key stops the build, naming the data file to add it to.
- **The lists**, at the end of notes and workbooks:
  - `\printkeyequations`, `\printexercises`: numbered, with pages and links;
  - `\printglossary`: the terms used, each with its definition and where it is defined, or the session that introduces it;
  - `\printnotation`: the symbols used, with meanings and SI units.

  The starred forms (`\printglossary*`, `\printnotation*`) list every entry, for a handbook.
- **Key equations:** `\begin{keyequation}[Five-point stencil]` is titled "Key equation: Five-point stencil", and the list uses the title. Give each one a numbered `equation` with `\keylabel{eq:...}`. A box with no numbered equation inside (one that only shows the style) is not listed.
- **Empty lists:** a list with nothing to show prints nothing, not even its heading. Lists fill in on the build's second LaTeX run, which `latexmk` does automatically.

### Facts

Lists of labels and values, such as a module's level, credits and coordinators, always look the same, as on many universities' module pages: left-aligned, labels in small bold capitals, values as normal text.

```latex
\begin{facts}
  \factitem{Level}{7}
  \factitem{Credits}{15}
\end{facts}
```

`\printmodulesummary` uses it. The labels' column is `\factlabelwidth` wide (4.4 cm; `\setlength` to change). A table with column headings is a table, with the usual rules, not a list of facts.

### Programme and module data

The programme and the module are described once, in `data/course.toml`: their facts, aims, learning outcomes, the programme's modules, and the module's days, sessions and 15-minute blocks, each with a short ID. The format is in `coursekit_reference.py`'s docstring. A handbook, a handout or opening slides print from it:

| Markup | Gives |
|---|---|
| `\kitget{module/aims}` | a field; an unknown field stops the build |
| `\kitif{module/code}{set}{empty}` | whether a field has a value |
| `\printoutcomes{programme}`, `\printoutcomes{module}` | the learning outcomes. The programme's come under "core" and "subject" headings, and those the module develops are marked. The module's show their week. |
| `\printprogrammestructure` | a table of terms, modules and credits, with this module in bold |
| `\printmodulesummary` | the module's key facts, as on many universities' module pages. A code not assigned yet shows as a placeholder. |
| `\moduletitle{LA}`, `\thismoduletitle` | a module's title, from its ID |
| `\printweektimetable[options]{Week 1}` | the week as a timetable drawn with TikZ: days as columns, each session a box as tall as it is long, one after another, shaded by its format, with its ID, format, length and text. Options: `blocks=false` leaves out the strip of 15-minute blocks in learning-type colours down each box (and the legend below); `text=summary` shows the session's summary instead of its title (default `title`); `unit=0.038` sets the height per minute in cm (default 0.03). `\printweektimetable*` leaves out the legend. Put it in a `table` (read as a timetable) or a `figure`. |
| `\settimetableshade{Lab}{kitaccent!8}`, `\timetableformatlegend` | a session format's shade in the timetable (set in the course style; other formats are white), and a key to the shades |
| `\weekcontacthours{Week 1}` | the week's scheduled hours, added up from its sessions |
| `\printlearningmix{Week 1}` | the week's mix of learning types, calculated from its blocks (each 15 minutes towards its type): one bar with percentages, and a key with each type's hours |
| `\printlearningmixbyday{Week 1}` | the same, as a bar for each day and then one for the week, so the days can be compared |
| `\printdaybreakdown{D1}`, `\printweekbreakdown{Week 1}` | a day (or each day of a week, a page each), block by block, for landscape pages: the day's heading, outcome and mix bar, then its sessions side by side, each block with its type, time, phase, what you do and what you will have. A day too full for the page is set one size smaller. |
| (no blocks yet) | a week or day with no blocks planned says so instead of drawing a bar, so a week can be listed before it is planned; a day with no sessions says so too |
| `\printactivitytypes` | the learning types, with their colours and descriptions (`\defineactivitytype[description]{Practice}{colour}`) |

Days, sessions and their 15-minute blocks are listed in `course.toml` too (`[[module.days]]`, `[[module.sessions]]`, `[[module.blocks]]`). A block has its session, learning type, phase, what you do (`activity`) and what you will have (`evidence`), as plain text: special characters are escaped, so text copied from a spreadsheet prints as written. A block's learning type must be one the course style declares (`\defineactivitytype`), or the build stops naming it. A session's learning types, and every mix, are calculated from its blocks; the build checks that a session's blocks add up to its length. Optional: a block's `label` (its line in a session's agenda and slide footer), a session's `short_title` (for its slides and notes), and, not printed yet, a session's `start` (HH:MM) and the `mlos` of days and sessions. A key the format does not list stops the build, so a misspelt one is not lost.

Behind the markup, the generated file defines `\kitdefday`, `\kitdefsession`, `\kitdefblock`, `\kitdefoutcome` and `\kitdefmodule` entries and `\kitset{key}{value}` fields; documents read them only through the commands above.

### Numbers shared with the notes

- **Slides take their numbers from the companion document:** `notes`, else `workbook`, or the one named with `\companiondocument{guide}`. So "equation (4)" and "Exercise 3" mean the same thing in both.
- **How:** the build compiles the companion first, and the slides read its `.aux` (package `xr`, labels prefixed `N-`).
- **Equations:** in slides, a key equation shows the notes' number when its equation uses the same `\keylabel{eq:...}`.
- **Exercises:** an exercise shows the notes' number when it has the same key.
- **Mismatches are reported:** if a slide uses an exercise key or `\keylabel` that the notes don't have, it gets a slide-only number, and the build prints a warning naming the key.
- **Other equations on slides:** if they don't come from the notes, write them unnumbered (`equation*`, `\[...\]`).

### Labels per session, and combining sessions

- **Each session's labels have their own namespace.** `\labelnamespace{D1-L1}` (the course's `\session` calls it) stores `\label{eq:bisection-bound}` as `D1-L1/eq:bisection-bound`. Write plain `\label` and `\ref`: a reference without a `/` looks in the current session.
- **Referring to another session:** put its ID in front, `Equation~\eqref{D1-L1/eq:bisection-bound} in D1-L1`. In the session's own PDF the number comes from the other session's built `.aux` (the build lists every session in `sessions.tex`), without a link; in a combined document it is a link.
- **Combining sessions** into one document (such as the week workbook):

  ```latex
  \documentclass[11pt,a4paper]{article}
  \usepackage{course}
  \combinedocument
  \begin{document}
  \includesession{day1-roots/d1-l1-root-finding}{notes}
  \includesession{day1-roots/d1-b1-root-finder}{workbook}
  \printkeyequations \printexercises \printglossary \printnotation \printreadinglist
  \end{document}
  ```

  Each session starts on a new page with its ID and title (from its `session.tex`; its own preamble is skipped), and keeps its own numbering, so numbers match its slides and its own PDF. Its figures, diagrams and code files are found in its folder. Its end lists and reading list are gathered into combined ones, which show the session IDs.
- **Not in slides:** a deck is never combined, so Beamer keeps its own `\label` and `\ref`.

### Placeholders

- `\placeholder{the solution}` marks text not written yet. It shows as a muted "[To write: the solution]", and at the end of the document a warning says how many are left; the build prints it, so unfinished documents stay visible.

### Activity types and timed blocks

```latex
\defineactivitytype{Practice}{colour}           % in the course style
\definesessionblocks{D1-L1}                     % a session's blocks, from the course data
\defineblock{D1-L1-Q1}{Practice}{15}{Summary}   % or one block by hand
\startblock{D1-L1-Q1}                           % where the block starts
\clearblock                                     % no current block (e.g. closing slides)
\blockagenda  \activitylegend  \activityswatch{Practice}
```

- **Slides:** the footline shows the current block as a coloured bar, with its type and ID. Put `\startblock` between frames.
- **Notes:** `\startblock` prints a marker line.
- **From the course data:** `\definesessionblocks{D1-L1}` defines the session's blocks in `course.toml`, in order, as `D1-L1-Q1`, `D1-L1-Q2`, ... (15 minutes each), each summarised by its `label`, or by its `phase` if it has none. A course's `\session` calls it.
- An unknown block ID or type stops the build.
- **Themes** read the current block through `\kitcurrentblocklabel` (its type and ID) and `\kitcurrentblockcolour` (its type's colour).

## Packages

As few as is reasonable: a package earns its place by a clear win, recorded here, but nothing is added just in case.

| Package | Why | Loaded in |
|---|---|---|
| `amsmath`, `amssymb` | display maths, `\text`, symbols | both |
| `listings` | highlighted code read from files, with line ranges; no `--shell-escape` | both |
| `tcolorbox` (+ `breakable` library) | one box style for slides and notes, so they are identical; boxes break across pages in notes; can number boxes and collect them into lists. It loads TikZ, `verbatim`, `environ` and `etoolbox`, adding about 1 s per document. | both |
| `xcolor` | theme colours | notes (Beamer loads it itself) |
| `graphicx` | figures made outside LaTeX (Python plots) | notes (Beamer loads it itself) |
| `geometry` | 25 mm margins, a 160 mm text column on A4, wide enough for equations, boxes and 80-column code | notes |
| `parskip` | paragraphs separated by space, not indented; it also corrects the list and contents spacing that setting `\parskip` by hand would upset | notes |
| `hyperref` | links between exercises and solutions; loaded last | notes (Beamer loads it itself) |
| `siunitx` | quantities and units written one way everywhere; decimal-aligned table columns. Essential wherever quantities have units. | both |
| `booktabs` | clean table rules | both |
| `caption`, `subcaption` | one caption style in slides and notes; lettered, referable sub-figures; the "Algorithm" caption type | both |
| `algpseudocode` | pseudocode with maths set properly (the `algorithm` float package is not used) | both |
| TikZ libraries `arrows.meta`, `positioning`, `calc` | the shared diagram styles; TikZ itself comes with `tcolorbox` | both |
| `xr` | slides read the notes' labels, so equation and exercise numbers agree; a session's notes read other sessions' labels | both |
| `docmute` | a combined document includes each session's notes or workbook as written, skipping its preamble | combined documents |

Not used: `minted` (needs `--shell-escape` and Pygments), `biblatex`, `pgfplots` and LaTeX data packages (Python makes plots and generated tables).

Python side (`requirements.txt`): NumPy and matplotlib, for plots and generated tables. `coursekit_reference.py` (glossary, notation and course data) uses only the standard library.

Not used for the glossary: the `glossaries` package. The data-driven approach keeps one source for documents, plots and the handbook, and needs no external indexing tool.
