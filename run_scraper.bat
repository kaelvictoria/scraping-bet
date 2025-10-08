@echo off
echo ========================================
echo Kerala SEC Voters List Scraper
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo Python found. Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Dependencies installed successfully!
echo.

echo Running test script first...
python test_scraper.py

if errorlevel 1 (
    echo.
    echo WARNING: Some tests failed. Do you want to continue anyway? (y/n)
    set /p choice=
    if /i "%choice%" neq "y" (
        echo Scraping cancelled.
        pause
        exit /b 1
    )
)

echo.
echo Starting the scraper...
echo This may take several hours depending on the amount of data.
echo Progress will be saved after each district.
echo.
echo Press Ctrl+C to stop the scraper at any time.
echo.

python kerala_voters_scraper.py

if errorlevel 1 (
    echo.
    echo ERROR: Scraping failed. Check the logs for details.
    pause
    exit /b 1
)

echo.
echo Scraping completed successfully!
echo Data saved to kerala_voters_data.csv
echo.

echo Running data analysis...
python data_analyzer.py kerala_voters_data.csv

echo.
echo All done! Check the output files:
echo - kerala_voters_data.csv (main data)
echo - kerala_voters_data.json (backup)
echo - analysis_report.txt (data analysis)
echo - analysis_plots/ (visualizations)
echo.

pause 