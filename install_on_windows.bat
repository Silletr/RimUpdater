@echo off
cd /d "%~dp0"

python -m venv RimUpdaterVenv || exit /b 1
call RimUpdaterVenv\Scripts\activate.bat
python -m pip install poetry || exit /b 1
poetry install || exit /b 1

echo Activate with: RimUpdaterVenv\Scripts\activate.bat
echo Then run: python path\to\test.py
pause
