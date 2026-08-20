# Building the research report

`sts_report.tex` is the single source of truth. Both outputs are generated from it;
neither is edited by hand.

## PDF (the submission artifact)

Self-contained: one file, no `.bib`, no BibTeX step, no graphics files, no
shell-escape. Packages are all standard: `geometry`, `amsmath`, `amssymb`,
`amsthm`, `mathtools`, `booktabs`, `enumitem`, `hyperref`.

### Overleaf
1. New Blank Project, delete the default `main.tex`, upload `sts_report.tex`.
2. Compiler must be **pdfLaTeX** (Menu -> Compiler).
3. Recompile. Overleaf runs the two passes needed to resolve cross-references.

### Local
```
pdflatex sts_report.tex
pdflatex sts_report.tex
```

## HTML (reading copy)

Generated with tex4ht, which honours `amsthm`'s section-based theorem numbering,
so the HTML and the PDF always agree on every theorem number. Pandoc is **not**
suitable here: it renumbers theorems sequentially (22, 23, ...) instead of by
section (10.1, 10.2, ...), which silently desynchronises the two documents.

```
mkdir _ht && cp sts_report.tex _ht/ && cd _ht
make4ht -u sts_report.tex
```

Then inline the generated CSS and the math PNGs as base64 data URIs so the page is
self-contained.

## Before shipping a rebuilt PDF, check

- `pages` is what you expect;
- the log has no `!` lines and no `LaTeX Warning`;
- the `.tex` contains **no control characters** other than tab, LF, CR.

The last one is not paranoia. A heredoc that eats backslashes can delete a
`\begin{...}` and still produce a PDF with a plausible page count; the corruption
shows up only as a missing theorem environment. Check bytes, not page counts:

```
python -c "d=open('sts_report.tex','rb').read(); print([hex(b) for b in d if b<32 and b not in (9,10,13)])"
```
