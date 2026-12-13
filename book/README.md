# TransLang Book

This directory contains the LaTeX source for an introductory book about the
implemented TransLang language and compiler. The book is written for readers
who know basic programming concepts; it introduces TransLang from first
principles and includes runnable code examples.

## Build

Install a LaTeX distribution that includes `latexmk`, `pdflatex`, and the
`listings`, `xcolor`, `hyperref`, and `microtype` packages. From this directory,
run:

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

This creates `main.pdf` beside the LaTeX source. Build output files and the PDF
are ignored by Git.

To clean generated files:

```sh
latexmk -C
```

## Contents

- `main.tex`: document class, formatting, and chapter order.
- `chapters/`: chapter sources included by the main document.

The book describes the language as it is implemented in this repository. For
normative details, see `../docs/LANGUAGE_SPEC.md` and `../docs/GRAMMAR.md`.
Installation steps for specific operating systems are in
`../docs/UBUNTU_SETUP.md`, `../docs/MACOS_SETUP.md`, and
`../docs/WINDOWS_SETUP.md`.
