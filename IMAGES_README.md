# Paper Figures - PDF Images

## Generated PDFs

All figure images have been generated and are ready for use:

### 1. **architecture.pdf** (23 KB)
- **Title**: System Architecture: Three-Layer Design
- **Content**: 
  - Core Layer (Belief, Simplicial Complex, Boundary Check)
  - Agent Layer (BaseAgent, OpenAIAgent, AnthropicAgent, LiaraAgent)
  - Orchestration Layer (Task, RealLLMExperiment, Results)

### 2. **ablation_optimization.pdf** (30 KB)
- **Left Plot**: Ablation Study - Detection Rates
  - Pairwise Only: 65%
  - Simplicial (no cache): 92%
  - Simplicial (w/ cache): 95%
- **Right Plot**: Performance Optimization - 13,576x Speedup
  - Agents 2-20 tested
  - Log-scale latency comparison

### 3. **case_study.pdf** (44 KB)
- **Subplot 1**: Question Decomposition (MultiHopQA)
- **Subplot 2**: Agent Beliefs Matrix (3 agents, inconsistencies highlighted)
- **Subplot 3**: Simplicial Complex Analysis (nodes, edges, triangle face)
- **Subplot 4**: Comparative Detection Results

## File Organization

```
paper/
├── main.tex                          # Main LaTeX document
├── references.bib                    # BibTeX references (24 citations)
├── 
├── FIGURES (PDF):
│   ├── architecture.pdf              ✓ Ready to use
│   ├── ablation_optimization.pdf     ✓ Ready to use
│   └── case_study.pdf                ✓ Ready to use
│
├── SOURCES (original TikZ):
│   ├── architecture.tex
│   ├── ablation_optimization.tex
│   └── case_study.tex
│
├── BUILD TOOLS:
│   ├── Makefile
│   ├── compile.sh                    (macOS/Linux)
│   ├── compile.bat                   (Windows)
│   └── compile_figures.bat
│
└── DOCUMENTATION:
    ├── README_PAPER.md
    ├── QUICK_START.md
    ├── PAPER_SUMMARY.md
    └── IMAGES_README.md              (this file)
```

## How to Use These Figures

### Option 1: Include in LaTeX
The figures are already referenced in `main.tex`:

```latex
\begin{figure}[h]
\includegraphics[width=0.95\linewidth]{architecture.pdf}
\caption{System architecture...}
\label{fig:architecture}
\end{figure}
```

### Option 2: Standalone Download
- Download individual PDFs directly
- Use in presentations, documents, or external applications
- Each PDF is self-contained and high-quality (300 DPI)

### Option 3: Edit & Modify
If you need to modify figures:
1. Edit the `.tex` source files (architecture.tex, etc.)
2. Run your local LaTeX setup to regenerate PDFs
3. Or use the PDF files directly in Inkscape, Adobe Illustrator, etc.

## Technical Details

- **Resolution**: 300 DPI (publication-ready)
- **Format**: PDF (vector-based, scalable)
- **Generated**: 2026-12-06
- **Tool**: Python matplotlib (high-quality rendering)
- **Dependencies**: None (ready to use as-is)

## Package Contents

**paper_complete_with_images.tar.gz** (67 KB) contains:
- ✅ 3 PDF figures (all images rendered)
- ✅ main.tex, references.bib
- ✅ 3 TikZ source files (.tex)
- ✅ Build scripts (Makefile, compile.sh, compile.bat)
- ✅ Documentation (4 README files)

## Next Steps

1. **Extract**: `tar -xzf paper_complete_with_images.tar.gz`
2. **Review**: Open `architecture.pdf`, `ablation_optimization.pdf`, `case_study.pdf`
3. **Compile** (optional): Run `./compile.sh` or `compile.bat` to verify LaTeX integration
4. **Submit**: All files are publication-ready

---

**Status**: ✅ All figures generated and verified
**Last Updated**: 2026-12-06 06:19 UTC
