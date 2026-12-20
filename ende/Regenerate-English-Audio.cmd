@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
set "PYTHONUTF8=1"
cd /d "%~dp0"
set "PYRUN="
py -3 --version >nul 2>&1
if not errorlevel 1 set "PYRUN=py -3"
if defined PYRUN goto bootstrap
python --version >nul 2>&1
if not errorlevel 1 set "PYRUN=python"
if not defined PYRUN goto no_python
:bootstrap
%PYRUN% -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)"
if errorlevel 1 goto no_python
if not exist ".venv\Scripts\python.exe" %PYRUN% -m venv ".venv"
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -c "import edge_tts, imageio_ffmpeg; imageio_ffmpeg.get_ffmpeg_exe()" >nul 2>&1
if not errorlevel 1 goto generate
".venv\Scripts\python.exe" -m pip install -r "tools\requirements.txt"
if errorlevel 1 goto failed
:generate
".venv\Scripts\python.exe" "tools\regenerate_audio.py" %*
if errorlevel 1 goto failed
echo Audio files saved in public/media. Run python validate.py --release before publication.
pause
exit /b 0
:no_python
echo Python 3.10+ is required. Install Python and run again.
pause
exit /b 1
:failed
echo Generation failed. Check the error and your Internet connection.
pause
exit /b 1
