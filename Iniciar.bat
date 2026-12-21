@echo off
setlocal
cd /d "%~dp0"
if exist "runtime\python.exe" (
    "runtime\python.exe" src\main.py
    if errorlevel 1 goto erro
    exit /b 0
)
if exist ".venv\Scripts\python.exe" goto instalar
where py >nul 2>&1
if errorlevel 1 goto sistema
py -3.12 -m venv .venv
if not errorlevel 1 goto instalar
py -3.13 -m venv .venv
if not errorlevel 1 goto instalar
:sistema
python -c "import sys;assert (3,12)<=sys.version_info[:2]<(3,14)"
if errorlevel 1 goto falta
python -m venv .venv
if errorlevel 1 goto erro
:instalar
".venv\Scripts\python.exe" -c "import importlib.metadata as m; assert m.version('flet')=='0.28.3' and m.version('flet-desktop')=='0.28.3' and m.version('python-docx')=='1.2.0' and m.version('reportlab')=='4.4.3'" >nul 2>&1
if not errorlevel 1 goto app
echo Instalando dependencias locais. Aguarde...
".venv\Scripts\python.exe" -m pip install .
if errorlevel 1 goto erro
:app
".venv\Scripts\python.exe" src\main.py
if errorlevel 1 goto erro
exit /b 0
:falta
echo Instale o Python 3.12 ou 3.13 de 64 bits com a opcao Add to PATH.
:erro
echo Nao foi possivel iniciar. Confira a mensagem acima e o README.md.
pause
exit /b 1
