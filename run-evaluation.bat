@echo off
REM Run Novel Similarity Evaluation Pipeline
REM This script runs the enhanced evaluation with 30-50+ files

echo ================================================================
echo Novel Similarity Evaluation Pipeline
echo ================================================================
echo.
echo This will:
echo   1. Load 30-50+ files from database (scaled testing)
echo   2. Calculate Precision, Recall, F1-Score
echo   3. Generate Confusion Matrix
echo   4. Perform Threshold Sensitivity Analysis
echo   5. Explain KNN system (Training Set, Labels, Ranking)
echo.
echo ================================================================
echo.

REM Set Python command
set PYTHON_CMD=python

REM Check if python3 exists
where python3 >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set PYTHON_CMD=python3
)

REM Navigate to backend directory
cd /d "%~dp0backend"

REM Check if database exists
if not exist "database" (
    echo [WARNING] Database folder not found at: .\database
    echo.
    echo Creating database structure...
    mkdir database\romance
    mkdir database\horror
    mkdir database\adventure
    echo.
    echo [INFO] Please add .txt files to:
    echo   - database\romance\
    echo   - database\horror\
    echo   - database\adventure\
    echo.
    echo Each folder should contain at least 10-20 files for robust testing.
    echo.
    pause
    exit /b 1
)

REM Create output directory
if not exist "output" mkdir output

echo [INFO] Starting evaluation pipeline...
echo.

REM Run evaluation with default settings (20 files per genre = ~60 total)
%PYTHON_CMD% evaluation_pipeline.py --db ./database --max_files 20 --k 5 --out ./output

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Evaluation pipeline failed!
    echo.
    echo Common issues:
    echo   1. Missing dependencies: pip install scikit-learn pandas numpy matplotlib seaborn
    echo   2. Not enough files in database (need 10+ per genre)
    echo   3. Python not found in PATH
    echo.
    pause
    exit /b 1
)

echo.
echo ================================================================
echo Evaluation Completed!
echo ================================================================
echo.
echo Generated files in .\backend\output\:
echo   - evaluation_report.json (Full report)
echo   - EVALUATION_REPORT.md (Human-readable report)
echo   - confusion_matrix.png (Confusion Matrix visualization)
echo   - threshold_sensitivity_analysis.png (Threshold analysis)
echo   - threshold_analysis.csv (Detailed threshold data)
echo.
echo ================================================================
echo.

REM Open output directory
start "" ".\output"

pause
