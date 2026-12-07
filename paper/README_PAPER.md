# Compiling the Paper

This directory contains the LaTeX source for the paper "Simplicial Consistency Verification for Multi-Agent LLM Systems".

## Requirements

You need a LaTeX distribution installed:
- **Windows**: MiKTeX or TeX Live
- **macOS**: MacTeX
- **Linux**: TeX Live

Required packages (usually auto-installed):
- `amsmath`, `amssymb`, `amsthm`
- `algorithm`, `algorithmic`
- `booktabs`, `multirow`
- `graphicx`, `subcaption`
- `tikz`, `pgfplots`
- `hyperref`, `url`

## Compilation Steps

### Method 1: Using pdflatex (Recommended)

```bash
cd paper/
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

The first `pdflatex` generates `.aux` files, `bibtex` processes citations, and the final two `pdflatex` runs resolve all references.

### Method 2: Using latexmk (Automated)

```bash
cd paper/
latexmk -pdf main.tex
```

This automatically handles multiple passes and bibliography.

### Method 3: Compiling Figures Separately

If you want to generate figures as standalone PDFs:

```bash
pdflatex architecture.tex
pdflatex ablation_optimization.tex
pdflatex case_study.tex
```

Then in `main.tex`, the `\includegraphics` commands will find these PDFs.

## Expected Output

After successful compilation, you should have:
- `main.pdf` - The complete paper (approximately 10-12 pages)
- Auxiliary files: `.aux`, `.bbl`, `.blg`, `.log`, `.out`

## Troubleshooting

### Missing Packages

If compilation fails due to missing packages:

**MiKTeX (Windows)**:
- Packages are auto-installed on first use
- Or use MiKTeX Console → Updates → Check for updates

**TeX Live (Linux/macOS)**:
```bash
tlmgr install <package-name>
```

### Figure Compilation Issues

If figures don't compile:
1. Compile them separately first (see Method 3)
2. Or comment out `\includegraphics` lines temporarily
3. Check that `pgfplots` version is 1.16+

### Bibliography Issues

If citations show as `[?]`:
```bash
bibtex main
pdflatex main.tex
pdflatex main.tex
```

## File Structure

```
paper/
├── main.tex                    # Main paper document
├── references.bib              # Bibliography
├── architecture.tex            # Figure: System architecture
├── ablation_optimization.tex   # Figure: Performance ablation
├── case_study.tex             # Figure: Case study example
└── README_PAPER.md            # This file
```

## Customization for Specific Venues

### For AAAI Format

Replace the first line of `main.tex`:
```latex
\documentclass{article}
```
with:
```latex
\documentclass{aaai24}
```

Download the AAAI style file from: https://aaai.org/authorkit

### For IJCAI Format

```latex
\documentclass{ijcai24}
```

Download from: https://www.ijcai.org/authors_kit

### For AAMAS Format

```latex
\documentclass{aamas2024}
```

Download from: https://www.aamas2024-conference.auckland.ac.nz/calls/submission-instruction/

### For NeurIPS Format

```latex
\documentclass{neurips_2024}
```

Download from: https://neurips.cc/Conferences/2024/PaperInformation/StyleFiles

## Notes

- The paper is currently in **anonymous submission format** (no author names)
- When accepted, replace "Anonymous Authors" with actual names and affiliations
- Figures use TikZ for vector graphics (scalable and high quality)
- All experimental data is placeholder - update Tables 4 and 5 after running real experiments
- Code availability URL is included (remove "anonymous" wrapper for final version)

## Questions?

If you encounter compilation issues, check:
1. LaTeX distribution is up to date
2. All `.tex` files are in the same directory
3. Run `pdflatex` → `bibtex` → `pdflatex` → `pdflatex` in sequence

Happy compiling! 🎓
