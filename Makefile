# Makefile for LaTeX paper compilation

# Main document
MAIN = main
FIGURES = architecture ablation_optimization case_study

# LaTeX compiler
LATEX = pdflatex
BIBTEX = bibtex

# Flags
LATEXFLAGS = -interaction=nonstopmode -halt-on-error

.PHONY: all clean figures quick view

# Default target: compile everything
all: figures $(MAIN).pdf

# Compile main document with bibliography
$(MAIN).pdf: $(MAIN).tex references.bib $(addsuffix .pdf,$(FIGURES))
	$(LATEX) $(LATEXFLAGS) $(MAIN)
	$(BIBTEX) $(MAIN)
	$(LATEX) $(LATEXFLAGS) $(MAIN)
	$(LATEX) $(LATEXFLAGS) $(MAIN)

# Quick compile (no bibliography update)
quick: $(MAIN).tex
	$(LATEX) $(LATEXFLAGS) $(MAIN)

# Compile figures
figures: $(addsuffix .pdf,$(FIGURES))

%.pdf: %.tex
	$(LATEX) $(LATEXFLAGS) $<

# View the PDF (platform-specific)
view: $(MAIN).pdf
	@if command -v xdg-open > /dev/null; then \
		xdg-open $(MAIN).pdf; \
	elif command -v open > /dev/null; then \
		open $(MAIN).pdf; \
	elif command -v start > /dev/null; then \
		start $(MAIN).pdf; \
	else \
		echo "Could not find PDF viewer"; \
	fi

# Clean auxiliary files
clean:
	rm -f *.aux *.log *.bbl *.blg *.out *.toc *.lof *.lot
	rm -f $(addsuffix .aux,$(FIGURES))
	rm -f $(addsuffix .log,$(FIGURES))

# Clean everything including PDFs
distclean: clean
	rm -f $(MAIN).pdf
	rm -f $(addsuffix .pdf,$(FIGURES))

# Help
help:
	@echo "LaTeX Paper Makefile"
	@echo "===================="
	@echo "Targets:"
	@echo "  all       - Compile paper with bibliography and figures (default)"
	@echo "  quick     - Quick compile without bibliography update"
	@echo "  figures   - Compile only the figures"
	@echo "  view      - Open the compiled PDF"
	@echo "  clean     - Remove auxiliary files"
	@echo "  distclean - Remove all generated files including PDFs"
	@echo "  help      - Show this help message"
