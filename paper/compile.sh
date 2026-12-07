#!/bin/bash
# Compilation script for Unix/Linux/macOS

set -e  # Exit on error

echo "Compiling Simplicial LLM Verification Paper..."
echo ""

# Check if pdflatex is available
if ! command -v pdflatex &> /dev/null; then
    echo "ERROR: pdflatex not found in PATH"
    echo "Please install TeX Live or MacTeX"
    exit 1
fi

# Compile figures first
echo "[1/4] Compiling figures..."
pdflatex -interaction=nonstopmode architecture.tex > /dev/null
pdflatex -interaction=nonstopmode ablation_optimization.tex > /dev/null
pdflatex -interaction=nonstopmode case_study.tex > /dev/null
echo "  ✓ Figures compiled"

# First pass
echo ""
echo "[2/4] First LaTeX pass..."
pdflatex -interaction=nonstopmode main.tex > /dev/null || {
    echo "ERROR: First pdflatex pass failed"
    echo "Check main.log for details"
    exit 1
}
echo "  ✓ First pass complete"

# BibTeX
echo ""
echo "[3/4] Processing bibliography..."
bibtex main > /dev/null 2>&1 || {
    echo "  ⚠ BibTeX warnings (normal for first compilation)"
}
echo "  ✓ Bibliography processed"

# Final passes
echo ""
echo "[4/4] Final LaTeX passes..."
pdflatex -interaction=nonstopmode main.tex > /dev/null
pdflatex -interaction=nonstopmode main.tex > /dev/null
echo "  ✓ Final passes complete"

# Check if PDF was created
if [ -f main.pdf ]; then
    echo ""
    echo "========================================"
    echo "SUCCESS: main.pdf created successfully!"
    echo "========================================"
    echo ""
    
    # Try to open PDF
    if command -v xdg-open &> /dev/null; then
        xdg-open main.pdf &
    elif command -v open &> /dev/null; then
        open main.pdf
    else
        echo "PDF created: $(pwd)/main.pdf"
    fi
else
    echo ""
    echo "ERROR: PDF compilation failed"
    echo "Check main.log for error details"
    exit 1
fi
