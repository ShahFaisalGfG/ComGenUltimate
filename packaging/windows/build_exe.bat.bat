@echo off
set SCRIPT_DIR=%~dp0
set PROJECT_DIR=%SCRIPT_DIR%..\..\
set SRC_DIR=%PROJECT_DIR%src

echo Installing dependencies...
pip install pyinstaller pyqt6 pyopencl torch

echo Building EXE...
pyinstaller --onefile --windowed --name "CombGenUltimate" --add-data "%SRC_DIR%\comb_gen_ultimate.py;." --icon "%SRC_DIR%\icon.ico" "%SRC_DIR%\comb_gen_ultimate.py"

echo Done! Check the dist folder.