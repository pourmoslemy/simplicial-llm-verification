@echo off
REM Compile TikZ figures first

echo Compiling TikZ figures...
echo.

echo [1/3] Compiling architecture.tex...
pdflatex -interaction=nonstopmode architecture.tex
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: architecture.tex failed
    pause
    exit /b 1
)
echo   Done: architecture.pdf

echo [2/3] Compiling ablation_optimization.tex...
pdflatex -interaction=nonstopmode ablation_optimization.tex
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: ablation_optimization.tex failed
    pause
    exit /b 1
)
echo   Done: ablation_optimization.pdf

echo [3/3] Compiling case_study.tex...
pdflatex -interaction=nonstopmode case_study.tex
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: case_study.tex failed
    pause
    exit /b 1
)
echo   Done: case_study.pdf

echo.
echo ========================================
echo All figures compiled successfully!
echo ========================================
echo.
echo Now you can compile main.tex

pause
