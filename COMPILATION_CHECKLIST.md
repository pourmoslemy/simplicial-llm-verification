# LaTeX Compilation Checklist

## Pre-Compilation Checks

- [x] All sections written and integrated
- [x] Old sections (Architecture, Experimental Evaluation) removed
- [x] No references to removed sections
- [x] Related Work updated for new framework
- [x] Conclusion aligned with new contributions
- [ ] Check for unused figure files (architecture.pdf may need removal)

## Compilation Steps

### 1. Install LaTeX (if needed)
```bash
# On Ubuntu/Debian
sudo apt-get install texlive-full

# On macOS
brew install --cask mactex

# On Windows
# Download and install MiKTeX or TeX Live
```

### 2. Compile Paper
```bash
cd /mnt/data/paper
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

### 3. Check for Errors
Look for:
- Missing references (?)
- Missing citations ([?])
- Overfull/underfull hbox warnings
- Missing figures

## Common Issues and Fixes

### Issue 1: Missing References
**Symptoms**: `LaTeX Warning: Reference 'sec:architecture' on page X undefined`
**Fix**: Search for `\ref{sec:architecture}` or similar removed section references

### Issue 2: Missing Figures
**Symptoms**: `LaTeX Warning: File 'architecture.pdf' not found`
**Fix**: Remove figure references or comment out figure includes

### Issue 3: Bibliography Errors
**Symptoms**: `I found no \citation commands` or missing citations
**Fix**: Check references.bib file exists and citations are properly formatted

### Issue 4: Undefined Control Sequences
**Symptoms**: `Undefined control sequence \somemacro`
**Fix**: Check for custom macros in removed sections that are still referenced

## Post-Compilation Verification

### Visual Checks
- [ ] Title and author information correct
- [ ] Abstract appears on first page
- [ ] All sections appear in correct order
- [ ] Figures and tables are properly placed
- [ ] References are numbered/cited correctly
- [ ] Page numbers present

### Content Checks
- [ ] All theorems/propositions numbered correctly
- [ ] All cross-references resolve (no "??" in PDF)
- [ ] All citations resolve (no "[?]" in PDF)
- [ ] Equations display correctly
- [ ] Tables formatted properly
- [ ] No text overflow or truncation

### Quality Checks
- [ ] No widows/orphans (single lines at top/bottom of page)
- [ ] Consistent formatting throughout
- [ ] Proper hyphenation
- [ ] No overly stretched spacing

## Known Issues to Fix

### 1. Architecture Figure Reference
The paper may reference `architecture.pdf` which no longer exists.
**Action**: Search for `\includegraphics.*architecture` and remove if found

### 2. Table References
Old tables (tab:synthetic, tab:comparison, tab:real) are removed.
**Status**: ✅ Verified no broken references remain

### 3. Section References
Old section references (sec:architecture, sec:optimization, sec:lazy, sec:caching) removed.
**Status**: ✅ Verified no broken references remain

## Final Steps Before Submission

1. **Generate final PDF**: After all fixes, compile 3x to ensure all references resolve
2. **Check PDF metadata**: Ensure title, author, subject are set correctly
3. **File size check**: Ensure PDF is under venue size limits (typically 10-15 MB)
4. **Anonymization check**: If submitting to double-blind venue, remove author names
5. **Supplementary materials**: Package code, data, proofs as separate archive
6. **README**: Ensure repository README explains how to reproduce experiments

## Quick Compilation Test (Without LaTeX)

If LaTeX is not available, check these manually in the .tex file:

```bash
# Check for broken references
grep -n "ref{sec:architecture}\|ref{sec:optimization}\|ref{sec:lazy}\|ref{sec:caching}" /mnt/data/paper/main.tex

# Check for missing figures
grep -n "includegraphics" /mnt/data/paper/main.tex

# Check for undefined labels
grep -n "label{sec:architecture}\|label{sec:optimization}" /mnt/data/paper/main.tex

# Count sections
grep -c "\\\\section{" /mnt/data/paper/main.tex
```

Expected results:
- 0 broken references to removed sections
- Section count: 6 (Introduction, Related Work, Framework, Experiments, Discussion, Conclusion)
- Plus 2 unnumbered sections (Code Availability, Acknowledgments)

## Status: ✅ READY FOR COMPILATION

All content updates complete. Paper structure verified. Next step is LaTeX compilation to generate final PDF.
