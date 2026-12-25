@echo off
chcp 65001 >nul
echo === LQO - Compilador automatico para Windows ===
echo.

if not exist ".venv" (
    echo [1/4] Creando entorno virtual Python...
    py -3.11 -m venv .venv 2>nul || python -m venv .venv
)

call .venv\Scripts\activate.bat

echo [2/4] Instalando dependencias (PySide6, RDKit, Pillow, PyInstaller)...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo [3/4] Convirtiendo icon.png a assets\icon.ico...
if exist "assets\icon.png" (
    python scripts\convert_icon.py
) else if exist "icon.png" (
    python scripts\convert_icon.py
) else (
    echo Aviso: no se encontro icon.png, se usara icono temporal.
)

echo [4/4] Compilando LQO.exe con PyInstaller...
pyinstaller LQO.spec --clean --noconfirm

echo.
echo LISTO! Tu ejecutable esta en: dist\LQO\LQO.exe
echo Para crear el instalador LQO-Setup.exe abre installer.iss en Inno Setup y pulsa Build.
pause
