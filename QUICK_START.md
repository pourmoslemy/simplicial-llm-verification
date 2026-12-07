# Paper Compilation Guide

This directory contains the complete LaTeX source for the paper submission.

## 📁 Files

- `main.tex` - Main paper document (~10-12 pages)
- `references.bib` - Bibliography with 24 references
- `architecture.tex` - System architecture diagram
- `ablation_optimization.tex` - Performance comparison graph
- `case_study.tex` - Multi-hop QA example diagram
- `README_PAPER.md` - Detailed compilation instructions
- `Makefile` - For Unix/Linux/macOS compilation
- `compile.sh` - Shell script for Unix/Linux/macOS
- `compile.bat` - Batch script for Windows

## 🚀 Quick Start

### Windows
```cmd
cd paper
compile.bat
```

### macOS/Linux
```bash
cd paper
./compile.sh
```

Or use Make:
```bash
cd paper
make
```

## 📊 Paper Structure

1. **Abstract** - Overview of simplicial consistency verification
2. **Introduction** - Motivation and contributions (1.5 pages)
3. **Related Work** - Multi-agent systems, topology, verification (1 page)
4. **Framework** - Mathematical foundation with theorems (2 pages)
5. **Architecture** - Implementation and optimization (2 pages)
6. **Experiments** - Synthetic + real LLM results (2.5 pages)
7. **Discussion** - Advantages, limitations, applications (1.5 pages)
8. **Conclusion** - Summary and future work (0.5 pages)

## 📝 Key Highlights

✅ **Complete theoretical framework** with formal definitions and proofs
✅ **Algorithm pseudocode** for lazy evaluation
✅ **Performance tables** with 61 synthetic benchmarks
✅ **Real experiment results** (placeholder - update after Day 24-26)
✅ **Three TikZ figures** for architecture and case studies
✅ **24 academic references** to establish context
✅ **Code availability statement** with GitHub link

## ⚠️ Before Submission

### Update These Sections:

1. **Table 4 (Real LLM Results)** - After running Week 4 experiments
2. **Author Information** - Replace "Anonymous Authors"
3. **Acknowledgments** - Add funding sources
4. **Venue-Specific Formatting** - See README_PAPER.md for style files

### Venue Options:

- **AAAI 2025** - Use `\documentclass{aaai24}`
- **IJCAI 2025** - Use `\documentclass{ijcai24}`
- **AAMAS 2025** - Use `\documentclass{aamas2024}`
- **NeurIPS 2024** - Use `\documentclass{neurips_2024}`

## 🎯 Submission Checklist

- [ ] Compile successfully with no errors
- [ ] All figures render correctly
- [ ] Bibliography complete (run bibtex)
- [ ] Real experiment data added (Table 4)
- [ ] Code repository link verified
- [ ] Anonymized for review (no author names)
- [ ] Page limit met (usually 8-10 pages + references)
- [ ] Supplementary materials prepared (code archive)

## 📧 Support

If compilation fails:
1. Check you have LaTeX installed (MiKTeX/TeX Live/MacTeX)
2. Read `README_PAPER.md` for detailed troubleshooting
3. Run manually: `pdflatex main.tex` → `bibtex main` → `pdflatex main.tex` × 2

---

**Current Status**: Paper framework complete, ready for real experiment data insertion.
