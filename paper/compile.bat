@echo off
REM Batch file for compiling LaTeX paper on Windows

echo Compiling Simplicial LLM Verification Paper...
echo.

REM Check if pdflatex is available
where pdflatex >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: pdflatex not found in PATH
    echo Please install MiKTeX or TeX Live
    pause
    exit /b 1
)

REM Compile figures first
echo [1/4] Compiling figures...
pdflatex -interaction=nonstopmode architecture.tex
pdflatex -interaction=nonstopmode ablation_optimization.tex
pdflatex -interaction=nonstopmode case_study.tex

REM First pass
echo.
echo [2/4] First LaTeX pass...
pdflatex -interaction=nonstopmode main.tex
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: First pdflatex pass failed
    echo Check main.log for details
    pause
    exit /b 1
)

REM BibTeX
echo.
echo [3/4] Processing bibliography...
bibtex main
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: BibTeX encountered issues
    echo This is normal for first compilation
)

REM Second pass
echo.
echo [4/4] Final LaTeX passes...
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex

REM Check if PDF was created
if exist main.pdf (
    echo.
    echo ========================================
    echo SUCCESS: main.pdf created successfully!
    echo ========================================
    echo.
    echo Opening PDF...
    start main.pdf
) else (
    echo.
    echo ERROR: PDF compilation failed
    echo Check main.log for error details
    pause
    exit /b 1
)

pause
