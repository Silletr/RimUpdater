@echo off
cd /d "%~dp0"

python -m venv RimUpdaterVenv || exit /b 1
call RimUpdaterVenv\Scripts\activate.bat
python -m pip install poetry || exit /b 1
python -m pip install --only-binary :all: poetry || exit /b 1
set "POETRY_INSTALLER_ONLY_BINARY=:all:"
poetry install || exit /b 1

echo Activate with: RimUpdaterVenv\Scripts\activate.bat
echo Then run: python path\to\test.py
pause
